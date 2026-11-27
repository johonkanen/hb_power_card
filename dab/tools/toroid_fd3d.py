"""3-D magnetostatic finite-volume model of a sector-wound toroid (independent of MKF).

Method (T-Omega): H = T - grad(Omega). T is a source field with curl T = J: for a poloidal winding wrapped on
a toroidal tube with turn density nu(theta) [turns/rad], T = nu(theta) I / r (theta-directed) inside the tube
(the region enclosed by the wire centre lines) and 0 outside. A theta-directed field has no theta derivative in
its curl, so a nu that changes along theta (sectors, gaps) does not create spurious current. Then
div(mu (T - grad Omega)) = 0 is solved for Omega on a cylindrical (r, theta, z) grid, and the field energy
W = 1/2 integral mu H^2 gives the inductances. Not modelled: the one-turn "helical advance" of each winding
(cancels between windings in a short-circuit test when both advance the same way), discrete turn positions
(the winding is a smooth sheet over each sector arc), eddy currents.

Symmetry: z mirror at the midplane (Neumann), theta periodic over `period` radians (one P+S pair for alternating
sectors). Outer boundary (r = R_MAX, z = Z_MAX) Omega = 0.

Validation built in (run this file): an air-cored uniformly wound toroid against mu0 N^2 h ln(b/a) / 2pi, and the
cored toroid against the datasheet AL.
"""
from __future__ import annotations

import math
import time
from dataclasses import dataclass, field

import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spla

MU0 = 4e-7 * math.pi


def graded(points: list[tuple[float, float]], fine: float, grow: float = 1.25, coarse: float = 6e-3) -> np.ndarray:
    """Face coordinates: `points` is a sorted list of (coordinate, local cell size) knots that must be faces.
    Between knots the cell size grows geometrically from the smaller knot size, capped by `coarse`."""
    faces = [points[0][0]]
    for (a, ha), (b, hb) in zip(points[:-1], points[1:]):
        # march from both ends towards the middle
        left, right = [a], [b]
        h1, h2 = ha, hb
        while right[-1] - left[-1] > 1e-12:
            gap = right[-1] - left[-1]
            if h1 <= h2:
                if gap <= h1 * 1.5:
                    break
                left.append(left[-1] + h1)
                h1 = min(h1 * grow, coarse)
            else:
                if gap <= h2 * 1.5:
                    break
                right.append(right[-1] - h2)
                h2 = min(h2 * grow, coarse)
        seg = left + right[::-1]
        faces.extend(seg[1:])
    return np.array(faces)


@dataclass
class Geometry:
    r_core: tuple[float, float]          # bare magnetic material, radial
    z_core: tuple[float, float]          # upper half (z >= 0), e.g. (gap/2, gap/2 + 2 cores ...)
    r_tube: tuple[float, float]          # wire centre lines (inner, outer radius)
    z_tube: float                        # wire centre line height (top)
    mu: tuple[float, float, float] = (192.6, 192.6, 192.6)   # (mu_r, mu_theta, mu_z) of the core
    period: float = math.pi / 2
    n_theta: int = 90
    h_fine: float = 0.25e-3
    r_max: float = 0.12
    z_max: float = 0.10
    extra_z: list = field(default_factory=list)   # more z faces (e.g. a gap between stacked cores)


class Model:
    def __init__(self, g: Geometry):
        self.g = g
        h = g.h_fine
        rk = sorted({0.0, g.r_tube[0], g.r_core[0], g.r_core[1], g.r_tube[1], g.r_max})
        rp = [(x, (8 * h if x in (0.0,) else h)) for x in rk]
        rp[-1] = (g.r_max, 6e-3)
        self.rf = graded(rp, h)
        zk = sorted({0.0, *g.z_core, g.z_tube, *g.extra_z, g.z_max})
        zp = [(x, h) for x in zk]
        zp[-1] = (g.z_max, 6e-3)
        self.zf = graded(zp, h)
        self.tf = np.linspace(0, g.period, g.n_theta + 1)
        self.rc = 0.5 * (self.rf[1:] + self.rf[:-1])
        self.zc = 0.5 * (self.zf[1:] + self.zf[:-1])
        self.tc = 0.5 * (self.tf[1:] + self.tf[:-1])
        self.dr = np.diff(self.rf)
        self.dz = np.diff(self.zf)
        self.dt = g.period / g.n_theta
        Nr, Nt, Nz = len(self.rc), g.n_theta, len(self.zc)
        self.shape = (Nr, Nt, Nz)
        R, Z = np.meshgrid(self.rc, self.zc, indexing="ij")
        incore = (R > g.r_core[0]) & (R < g.r_core[1]) & (Z > g.z_core[0]) & (Z < g.z_core[1])
        self.incore = incore
        self.intube = (R > g.r_tube[0]) & (R < g.r_tube[1]) & (Z < g.z_tube)
        mu = [np.where(incore, m, 1.0) for m in g.mu]          # (Nr, Nz) per direction, theta independent
        self.mu = mu
        self._assemble()

    def _assemble(self):
        Nr, Nt, Nz = self.shape
        rc, rf, zc, zf, dr, dz, dt = self.rc, self.rf, self.zc, self.zf, self.dr, self.dz, self.dt
        mur, mut, muz = self.mu
        idx = np.arange(Nr * Nt * Nz).reshape(self.shape)
        rows, cols, vals = [], [], []
        diag = np.zeros(self.shape)
        # r faces between i and i+1
        d_lo = rf[1:-1] - rc[:-1]                      # (Nr-1,)
        d_hi = rc[1:] - rf[1:-1]
        muf = (d_lo + d_hi)[:, None] / (d_lo[:, None] / mur[:-1] + d_hi[:, None] / mur[1:])   # (Nr-1, Nz)
        Gr = muf * (rf[1:-1, None] * dt * dz[None, :]) / (d_lo + d_hi)[:, None]
        self.Gr = Gr
        Gr3 = np.broadcast_to(Gr[:, None, :], (Nr - 1, Nt, Nz))
        a, b = idx[:-1], idx[1:]
        rows += [a.ravel(), b.ravel()]; cols += [b.ravel(), a.ravel()]; vals += [-Gr3.ravel(), -Gr3.ravel()]
        diag[:-1] += Gr3; diag[1:] += Gr3
        # outer r boundary (Dirichlet 0)
        Grb = mur[-1] * (rf[-1] * dt * dz) / (rf[-1] - rc[-1])
        self.Grb = Grb
        diag[-1] += Grb[None, :]
        # theta faces (periodic), face j+1/2 between j and j+1
        mutf = mut                                       # same cell type on both sides of a theta face
        Gt = mutf * (dr[:, None] * dz[None, :]) / (rc[:, None] * dt)   # (Nr, Nz)
        self.Gt = Gt
        a = idx
        b = np.roll(idx, -1, axis=1)
        Gt3 = np.broadcast_to(Gt[:, None, :], self.shape)
        rows += [a.ravel(), b.ravel()]; cols += [b.ravel(), a.ravel()]; vals += [-Gt3.ravel(), -Gt3.ravel()]
        diag += 2 * Gt3
        # z faces between k and k+1
        d_lo = zf[1:-1] - zc[:-1]
        d_hi = zc[1:] - zf[1:-1]
        mzf = (d_lo + d_hi)[None, :] / (d_lo[None, :] / muz[:, :-1] + d_hi[None, :] / muz[:, 1:])
        area = 0.5 * (rf[1:] ** 2 - rf[:-1] ** 2) * dt
        Gz = mzf * area[:, None] / (d_lo + d_hi)[None, :]
        self.Gz = Gz
        Gz3 = np.broadcast_to(Gz[:, None, :], (Nr, Nt, Nz - 1))
        a, b = idx[:, :, :-1], idx[:, :, 1:]
        rows += [a.ravel(), b.ravel()]; cols += [b.ravel(), a.ravel()]; vals += [-Gz3.ravel(), -Gz3.ravel()]
        diag[:, :, :-1] += Gz3; diag[:, :, 1:] += Gz3
        Gzb = muz[:, -1] * area / (zf[-1] - zc[-1])
        self.Gzb = Gzb
        diag[:, :, -1] += Gzb[:, None]
        n = Nr * Nt * Nz
        rows.append(idx.ravel()); cols.append(idx.ravel()); vals.append(diag.ravel())
        self.A = sp.csr_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))), shape=(n, n))
        self.Minv = 1.0 / diag.ravel()

    def t_face(self, nu_faces: np.ndarray) -> np.ndarray:
        """T_theta on theta faces (Nr, Nt, Nz) for turn density nu at the faces j+1/2 (length Nt, turns/rad x A)."""
        return (self.intube / self.rc[:, None])[:, None, :] * nu_faces[None, :, None]

    def solve(self, nu_faces: np.ndarray, tol=1e-9, maxiter=20000, x0=None):
        """nu_faces: ampere-turns per radian at theta faces j+1/2 (j = 0..Nt-1, face j+1/2 at tf[j+1])."""
        T = self.t_face(nu_faces)
        F = self.mu[1][:, None, :] * T * (self.dr[:, None] * self.dz[None, :])[:, None, :]   # mu A T, at face j+1/2
        b = -(F - np.roll(F, 1, axis=1))
        M = spla.LinearOperator(self.A.shape, matvec=lambda v: self.Minv * v)
        bn = np.linalg.norm(b.ravel())
        if bn == 0:
            return 0.0, np.zeros(self.shape)
        x, info = spla.cg(self.A, b.ravel(), rtol=tol, maxiter=maxiter, M=M, x0=x0)
        if info != 0:
            raise RuntimeError(f"CG did not converge ({info})")
        om = x.reshape(self.shape)
        return self.energy(om, T), om

    def energy(self, om, T):
        """Field energy of the modelled domain (one period, z >= 0) in J."""
        rc, rf, dz, dr, dt = self.rc, self.rf, self.dz, self.dr, self.dt
        W = 0.0
        # r faces: H = -dOmega/dr ; G = mu A / d -> energy 1/2 G dOmega^2
        dOm = om[1:] - om[:-1]
        W += 0.5 * np.sum(self.Gr[:, None, :] * dOm ** 2)
        W += 0.5 * np.sum(self.Grb[None, None, :] * om[-1] ** 2)
        # theta faces: H = T - (Om_{j+1} - Om_j)/(r dt); energy 1/2 mu H^2 A d = 1/2 G (T r dt - dOm)^2
        dOm = np.roll(om, -1, axis=1) - om
        W += 0.5 * np.sum(self.Gt[:, None, :] * (T * (rc[:, None, None] * dt) - dOm) ** 2)
        dOm = om[:, :, 1:] - om[:, :, :-1]
        W += 0.5 * np.sum(self.Gz[:, None, :] * dOm ** 2)
        W += 0.5 * np.sum(self.Gzb[:, None, None] * om[:, :, -1] ** 2)
        return W

    def h_cells(self, om, T):
        """H (A/m, per the solve's ampere-turns) at cell centres: (Hr, Ht, Hz), each (Nr, Nt, Nz), from the face
        values averaged over the two faces of a cell (boundary faces from the Dirichlet / Neumann conditions)."""
        rc, zc, dt = self.rc, self.zc, self.dt
        # r faces
        Hf = -(om[1:] - om[:-1]) / (rc[1:] - rc[:-1])[:, None, None]
        Hlo = np.concatenate([np.zeros_like(om[:1]), Hf])                      # r = 0 face: no flux
        Hhi = np.concatenate([Hf, (om[-1:] / (self.rf[-1] - rc[-1]))])          # Omega = 0 at r_max
        Hr = 0.5 * (Hlo + Hhi)
        # theta faces j+1/2: T - dOmega/(r dtheta)
        Hf = T - (np.roll(om, -1, axis=1) - om) / (rc[:, None, None] * dt)
        Ht = 0.5 * (Hf + np.roll(Hf, 1, axis=1))
        Hf = -(om[:, :, 1:] - om[:, :, :-1]) / (zc[1:] - zc[:-1])[None, None, :]
        Hlo = np.concatenate([np.zeros_like(om[:, :, :1]), Hf], axis=2)         # mirror plane
        Hhi = np.concatenate([Hf, om[:, :, -1:] / (self.zf[-1] - zc[-1])], axis=2)
        Hz = 0.5 * (Hlo + Hhi)
        return Hr, Ht, Hz

    def full_scale(self, W):
        """Energy (J) of the whole device from one period and one half (the conductances use mu_r; x mu0 here)."""
        return MU0 * W * 2 * (2 * math.pi / self.g.period)

    def nu_from_sectors(self, sectors: list[tuple[float, float, float]]) -> np.ndarray:
        """sectors: (theta_start, theta_end, ampere_turns) inside one period; turns spread evenly over the arc.
        Returns ampere-turns per radian at the theta faces j+1/2 = tf[j+1], averaged over each face's cell pitch
        so that a sector edge between faces is weighted correctly."""
        tf = self.tf[1:]
        nu = np.zeros(len(tf))
        for t0, t1, at in sectors:
            dens = at / (t1 - t0)
            # overlap of [tf - dt/2, tf + dt/2] with [t0, t1], periodic
            for shift in (-self.g.period, 0.0, self.g.period):
                lo = np.maximum(tf - self.dt / 2, t0 + shift)
                hi = np.minimum(tf + self.dt / 2, t1 + shift)
                nu += dens * np.clip(hi - lo, 0, None) / self.dt
        return nu


def alternating_sectors(n_pairs: int, n1: int, n2: int, gap_deg: float, i1: float, i2: float, period=None):
    """Return the per-period sector list for n_pairs P sectors and n_pairs S sectors alternating evenly around
    360 deg: each sector spans (360/(2 n_pairs) - gap) deg, centred. Ampere-turns per sector n1 i1 / n_pairs etc."""
    pitch = math.pi / n_pairs              # P or S sector pitch
    g = math.radians(gap_deg)
    s = [(g / 2, pitch - g / 2, n1 * i1 / n_pairs), (pitch + g / 2, 2 * pitch - g / 2, n2 * i2 / n_pairs)]
    return s


def inductance_matrix(model: Model, sectors_fn, n1, n2, tol=1e-9):
    """L11, L22, L12 from three solves; sectors_fn(i1, i2) -> sector list for one period."""
    W = {}
    for key, (i1, i2) in {"11": (1.0, 0.0), "22": (0.0, 1.0), "sc": (1.0, -n1 / n2)}.items():
        nu = model.nu_from_sectors(sectors_fn(i1, i2))
        w, _ = model.solve(nu, tol=tol)
        W[key] = model.full_scale(w)
    L11, L22 = 2 * W["11"], 2 * W["22"]
    a = n1 / n2
    # W_sc = 1/2 (L11 + a^2 L22 - 2 a L12)  ->  L12
    Ls = 2 * W["sc"]
    L12 = (L11 + a * a * L22 - Ls) / (2 * a)
    return np.array([[L11, L12], [L12, L22]]), Ls


def _selftest():
    import mp7109 as C
    t0 = time.time()
    # 1) air toroid, uniform winding, tube = core outline -> L = mu0 N^2 h ln(b/a) / 2pi (field confined exactly)
    a, b, hh = 0.019, 0.028, 0.0075
    g = Geometry(r_core=(a, b), z_core=(0.0, hh), r_tube=(a, b), z_tube=hh, mu=(1, 1, 1), period=math.pi / 2,
                 n_theta=8, h_fine=0.5e-3)
    m = Model(g)
    N = 20
    nu = m.nu_from_sectors([(0, g.period, N * 1.0 / 4)])
    w, _ = m.solve(nu)
    L = 2 * m.full_scale(w)
    Lth = MU0 * N * N * 2 * hh * math.log(b / a) / (2 * math.pi)
    print(f"air toroid: FD {L*1e9:.2f} nH  analytic {Lth*1e9:.2f} nH  ({(L/Lth-1)*100:+.2f} %)  cells {m.A.shape[0]}")
    # 2) cored, two stacked MP7109, uniform tight winding at the bare core -> AL pair
    gap = 2 * C.COAT
    g = Geometry(r_core=(C.R_IN, C.R_OUT), z_core=(gap / 2, gap / 2 + C.H1), r_tube=(C.R_IN, C.R_OUT),
                 z_tube=gap / 2 + C.H1, mu=(C.mu_geometric(),) * 3, extra_z=[gap / 2 + C.H1 + gap / 2], n_theta=8,
                 h_fine=0.5e-3)
    m = Model(g)
    nu = m.nu_from_sectors([(0, g.period, 1.0 / 4)])
    w, _ = m.solve(nu)
    print(f"MP7109 pair, uniform winding on the bare core: AL {2*m.full_scale(w)*1e9:.1f} nH/N2 "
          f"(datasheet 2 x {C.AL1*1e9:.1f} = {C.AL*1e9:.1f}; the FD adds the inter-core gap)  {time.time()-t0:.0f} s")


if __name__ == "__main__":
    _selftest()
