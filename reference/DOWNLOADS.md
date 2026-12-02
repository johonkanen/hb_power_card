# Third-party files (not in the repository)

The documents and scripts refer to these files at the paths below. They are copyrighted by their publishers and are
not redistributed here; download them from the source and put them at the path given (the folders are in
`.gitignore`).

## reference/infineon_spice/ (needed by sim/loop.py, sim/check_model.py, dab/tools/dab_spice.py)

- `infineon-coolsic-mosfet-650-v-g2-spice-simulationmodels-v1380-en.lib`: Infineon CoolSiC MOSFET 650 V G2 SPICE
  library, version 1380 (contains IMLT65R020M2H_L1 / _L3), from the IMLT65R020M2H product page, "Simulation models".
- `infineon-coolsic-g2-650v-v1380-ngspice.lib`: generated from the file above with `python3 sim/pspice2ngspice.py`.

## reference/datasheets/

- `infineon-imlt65r020m2h-datasheet-en.pdf`, `infineon-imlt65r040m2h-datasheet-en.pdf`: Infineon IMLT65R020M2H /
  IMLT65R040M2H datasheets (infineon.com).
- `metglas_microlite_toroids_bulletin.pdf`: Metglas MICROLITE toroids bulletin (MP7109MDGC data; used by
  dab/tools/mp7109.py).
- `mlcc_commercial_midvoltage_en.pdf`: TDK commercial mid-voltage MLCC catalogue.
- `tdk_C5750X6S2W225K250KA/*.csv` (impedance, esr, capacitance_vs_f, dc_bias, temperature, ripple_temp_rise): TDK
  characteristic data for C5750X6S2W225K250KA exported from TDK's product page (used by dab/tools/tdk_cap.py).
- `samtec_*.pdf`: Samtec PET / PES / PETC catalogue pages, prints and footprints (PET-RA print Rev K, footprint
  Rev C; PES-VT print Rev J; PETC catalogue F-226; PES-PET product spec; PEXX mated views), samtec.com.

## reference/papers/

- `deleon_2014_sector_winding_leakage.pdf`: F. de León, S. Purushothaman, L. Qaseer, "Leakage Inductance Design of
  Toroidal Transformers by Sector Winding", IEEE Transactions on Power Electronics, 2014.
