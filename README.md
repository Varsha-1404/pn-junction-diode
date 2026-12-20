# p-n Junction Diode, Rectifier, and Measured I-V Analysis

This project models textbook semiconductor diode behavior in Python (Shockley I-V curves, an abrupt Silicon p-n junction depletion profile, and half-wave / full-wave AC rectifiers), and then compares the ideal `n = 1.0` Shockley line against real bench-measured I-V sweeps for commercial Germanium and Silicon diodes.

## What it does and how it works

- `pn_junction.py` plots ideal `n = 1.0` Shockley I-V curves for Ge (`Eg = 0.67 eV`), Si (`Eg = 1.12 eV`) and GaAs (`Eg = 1.42 eV`) at `300 K`, Silicon temperature drift from `250 K` to `400 K`, charge/field/potential across an abrupt symmetric Si junction (`Na = Nd = 1e16 cm^-3`), and half-wave/full-wave rectification of a `5 V`, `50 Hz` AC wave.
- `plots.py` saves the three theoretical figures in `figures/`.
- `compare_experiment.py` loads real measured diode sweeps from `data/` (`1N34A_DO35.csv` Germanium, `1N4148.csv` Silicon signal, `1N4007.csv` Silicon rectifier) and plots each against (1) the ideal textbook Shockley curve (`n = 1.0`) and (2) a fitted Shockley curve (`n`, `Is`) on the low-current region (`I < 2 mA`), showing both recombination (`n > 1`) and series resistance bending at higher currents.

## Data source

Real bench-measured diode CSV files in `data/` (`1N34A_DO35.csv`, `1N4148.csv`, `1N4007.csv`, `1N5819.csv`) are from `dvhx/spice-diode-model-js` on GitHub (`https://github.com/dvhx/spice-diode-model-js`, GPL-3.0).

## How to run

Install numpy and matplotlib:
```bash
pip install -r requirements.txt
```

Run the theoretical diode and rectifier explorer:
```bash
python pn_junction.py
```

Run the ideal Shockley vs measured diode comparison:
```bash
python compare_experiment.py
```

## Results

![Diode I-V Curves](figures/diode_iv_curves.png)

![p-n Junction Profile](figures/junction_profile.png)

![AC Rectifier](figures/rectifier_ac.png)

In the ideal `n = 1.0`, `T = 300 K` model at `1 mA`, turn-on rises with bandgap: `0.179 V` (Ge), `0.536 V` (Si) and `0.893 V` (GaAs). Raising Silicon temperature shifts turn-on down: `0.645 V` (`250 K`), `0.536 V` (`300 K`), `0.425 V` (`350 K`) and `0.312 V` (`400 K`). For the Si junction, `V_bi = 0.693 V`, and depletion width `W` moves from `0.319 um` (`+0.3 V`) to `0.423 um` (`0 V`) to `0.977 um` (`-3.0 V`). Rectifier peaks drop from `5.00 V` AC to `4.30 V` (half-wave) and `3.60 V` (full-wave bridge).

### Theory vs Practical Lab Data

![Theory vs Measured Diodes](figures/theory_vs_experiment.png)

Real diodes deviate clearly from the ideal `n = 1.0` dashed Shockley line in two ways:
- **Gentler slope (recombination, `n > 1`):**
  - `1N34A (Ge, 30 points)`: fitted **`n = 1.158`**, `Is = 6.085e-08 A`
  - `1N4148 (Si signal, 37 points)`: fitted **`n = 1.971`**, `Is = 5.363e-09 A`
  - `1N4007 (Si rectifier, 30 points)`: fitted **`n = 1.731`**, `Is = 1.906e-09 A`
- **High-current droop (series resistance `Rs`):** Above a few mA, all three measured curves bend clearly below the straight exponential Shockley line, especially `1N34A`.
