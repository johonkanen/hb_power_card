#!/usr/bin/env python3
"""Convert Infineon's PSpice CoolSiC G2 650 V model library to plain ngspice syntax (no compatibility mode needed).

  python3 sim/pspice2ngspice.py [IN.lib] [OUT.lib]

Default IN:  reference/infineon_spice/infineon-coolsic-mosfet-650-v-g2-spice-simulationmodels-v1380-en.lib
Default OUT: reference/infineon_spice/infineon-coolsic-g2-650v-v1380-ngspice.lib

What changes (everything else, including every number, is copied as it is):
  - E / G sources with VALUE = {expr}  ->  B sources (V = expr / I = expr), same nodes and polarity
  - IF(c, a, b)                        ->  ((c) ? (a) : (b))       (nested, any case)
  - LIMIT(x, lo, hi)                   ->  min(max((x), (lo)), (hi))
  - ARCTAN(                            ->  atan(
  - TEMP (the simulation temperature)  ->  temper
  - .FUNC f(a) = expr without braces   ->  .func f(a) = {expr}
  - PARAMS: on .SUBCKT and X lines     ->  dropped (ngspice takes name=value after the nodes)
  - V source "DC=0"                    ->  "dc 0"
  - a ** b, b not a number             ->  max(a, 1e-30) ** b   (ngspice's derivative of a**b is NaN at a = 0)
ngspice 47 itself rejects the original even in PSpice mode (no function 'arctan'); the converted file is checked by
sim/check_model.py (output and transfer curves against the data sheet values).
Transients need .options abstol=1e-9 vntol=1e-5 chgtol=1e-13 and a maximum time step of about 50 ps at hard
switching (ngspice stops with 'timestep too small' otherwise); see sim/check_model.py.
"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REF = os.path.join(ROOT, "reference", "infineon_spice")
IN = sys.argv[1] if len(sys.argv) > 1 else os.path.join(REF, "infineon-coolsic-mosfet-650-v-g2-spice-simulationmodels-v1380-en.lib")
OUT = sys.argv[2] if len(sys.argv) > 2 else os.path.join(REF, "infineon-coolsic-g2-650v-v1380-ngspice.lib")


def split_args(s, i):
    """s[i] is just after '('. Return (list of top-level argument strings, index after the closing ')')."""
    depth, args, start = 0, [], i
    while i < len(s):
        c = s[i]
        if c == "(":
            depth += 1
        elif c == ")":
            if depth == 0:
                args.append(s[start:i])
                return args, i + 1
            depth -= 1
        elif c == "," and depth == 0:
            args.append(s[start:i])
            start = i + 1
        i += 1
    raise ValueError(f"unbalanced parentheses: {s}")


def rewrite_calls(s, name, build):
    """Replace every call NAME(...) (case-insensitive, whole word) with build(args), innermost arguments first."""
    pat = re.compile(r"(?<![A-Za-z0-9_])" + name + r"\s*\(", re.I)
    while True:
        m = pat.search(s)
        if not m:
            return s
        args, end = split_args(s, m.end())
        args = [rewrite_calls(a, name, build) for a in args]
        s = s[:m.start()] + build(args) + s[end:]


def operand_left(s, i):
    """Start index of the operand that ends just before s[i] (a parenthesised group, a call, a name or a number)."""
    j = i
    while j > 0 and s[j - 1] == " ":
        j -= 1
    if s[j - 1] == ")":
        depth, k = 0, j - 1
        while k >= 0:
            depth += {")": 1, "(": -1}.get(s[k], 0)
            if depth == 0:
                break
            k -= 1
        while k > 0 and (s[k - 1].isalnum() or s[k - 1] == "_"):
            k -= 1
        return k
    k = j
    while k > 0 and (s[k - 1].isalnum() or s[k - 1] in "_."):
        k -= 1
    return k


def operand_right(s, i):
    """(start, end) of the operand that starts at s[i] (after optional blanks / a sign)."""
    j = i
    while j < len(s) and s[j] == " ":
        j += 1
    if j < len(s) and s[j] in "+-":
        j += 1
    k = j
    while k < len(s) and (s[k].isalnum() or s[k] in "_."):
        k += 1
    if k < len(s) and s[k] == "(":
        _, k = split_args(s, k + 1)
    return j, k


def safe_powers(s):
    """a ** b with b depending on node voltages: ngspice differentiates a**b also with respect to b
    (a**b * ln a * db), which is NaN where a = 0 (e.g. the body diode current IDpnTMP ** GAMMA(T, VG) while the
    diode is off). Such powers become max(a, 1e-30) ** b; powers with a numeric exponent stay as they are."""
    out, i = s, 0
    while True:
        i = out.find("**", i)
        if i < 0:
            return out
        a0 = operand_left(out, i)
        b0, b1 = operand_right(out, i + 2)
        base, ex = out[a0:i].strip(), out[b0:b1]
        if not re.search(r"[A-Za-z]", ex):
            i += 2
            continue
        new = f"max({base}, 1e-30)**{ex}"
        out = out[:a0] + new + out[b1:]
        i = a0 + len(new)


def expr(s):
    s = safe_powers(s)
    s = rewrite_calls(s, "IF", lambda a: f"(({a[0].strip()}) ? ({a[1].strip()}) : ({a[2].strip()}))")
    s = rewrite_calls(s, "LIMIT", lambda a: f"min(max(({a[0].strip()}), ({a[1].strip()})), ({a[2].strip()}))")
    s = re.sub(r"(?<![A-Za-z0-9_])ARCTAN\s*\(", "atan(", s, flags=re.I)
    s = re.sub(r"(?<![A-Za-z0-9_$])TEMP(?![A-Za-z0-9_])", "temper", s, flags=re.I)
    return s


def join_lines(text):
    """Logical lines: '+' continuation lines appended to the line before (comments and blank lines kept apart)."""
    out = []
    for raw in text.splitlines():
        line = raw.rstrip()
        st = line.lstrip()
        if st.startswith("+") and out and not out[-1].lstrip().startswith("*"):
            out[-1] = out[-1] + " " + st[1:]
        else:
            out.append(line)
    return out


def convert_line(line):
    st = line.strip()
    if not st or st.startswith("*"):
        return line
    low = st.lower()
    ind = line[:len(line) - len(line.lstrip())]
    if low.startswith(".subckt") or low[0] == "x":
        return ind + re.sub(r"\s+PARAMS:\s*", " ", expr(st), flags=re.I)
    if low.startswith(".param"):
        return ind + expr(st)
    if low.startswith(".func"):
        m = re.match(r"\.func\s+(\w+\s*\([^)]*\))\s*(=)?\s*(.*)$", st, re.I)
        body = m.group(3).strip()
        if not body.startswith("{"):
            body = "{" + body + "}"
        return f"{ind}.func {m.group(1)} = {expr(body)}"
    if low[0] in "eg":
        m = re.match(r"(\S+)\s+(\S+)\s+(\S+)\s+value\s*=?\s*\{(.*)\}\s*$", st, re.I)
        if m:
            kind = "V" if low[0] == "e" else "I"
            return f"{ind}B{m.group(1)} {m.group(2)} {m.group(3)} {kind} = {expr(m.group(4))}"
        raise ValueError(f"unhandled E/G source: {st}")
    if low[0] == "v":
        return ind + re.sub(r"\bDC\s*=\s*", "dc ", st, flags=re.I)
    if low[0] in "rlc":
        return ind + expr(st)
    return line


def main():
    text = open(IN, encoding="latin-1").read()
    lines = join_lines(text)
    head = ["* Converted to plain ngspice syntax by sim/pspice2ngspice.py from",
            f"* {os.path.basename(IN)} (Infineon, unchanged numbers; see the header below).",
            "* Changes: E/G VALUE -> B sources, IF -> ?:, LIMIT -> min/max, ARCTAN -> atan, TEMP -> temper,",
            "* PARAMS: dropped, DC= -> dc, node-dependent powers a**b -> max(a,1e-30)**b. Load with .include.",
            "* Transients: .options abstol=1e-9 vntol=1e-5 chgtol=1e-13 and a maximum step of about 50 ps at hard",
            "* switching (see sim/check_model.py).", "*"]
    out = head + [convert_line(l) for l in lines]
    open(OUT, "w").write("\n".join(out) + "\n")
    n_b = sum(1 for l in out if l.strip()[:2].upper() in ("BE", "BG"))
    print(f"pspice2ngspice: {len(lines)} lines, {n_b} behavioural sources -> {os.path.relpath(OUT, ROOT)}")


if __name__ == "__main__":
    main()
