# p-n Junction Diode and AC Rectifier Explorer

This project models basic semiconductor diode behavior in Python: the Shockley I-V curve across materials and temperatures, an abrupt silicon p-n junction depletion profile, and simple half-wave and full-wave AC rectifiers.

## What it does and how it works

- `pn_junction.py` computes three things using simple numpy arrays and loops:
  - Diode I-V curves (`n = 1.0`) for Ge (`Eg = 0.67 eV`, `Is = 1e-6 A`), Si (`Eg = 1.12 eV`, `Is = 1e-12 A`) and GaAs (`Eg = 1.42 eV`, `Is = 1e-18 A`) at `300 K`, plus Silicon temperature scaling at `250`, `300`, `350` and `400 K`.
  - Charge density, electric field, built-in potential `V_bi`, and potential profile across an abrupt symmetric Silicon p-n junction (`Na = Nd = 1e16 cm^-3`, `ni = 1.5e10 cm^-3`, `eps_r = 11.7`), plus depletion width `W` at `+0.3 V`, `0 V` and `-3.0 V`.
  - Half-wave (1 diode drop of `0.7 V`) and full-wave bridge (2 diode drops of `1.4 V`) rectification of a `5 V` peak, `50 Hz` AC sine wave.
  It writes `results/diode_summary.csv` and verifies basic ordering and symmetry in `check_physics()`.
- `plots.py` saves the three figures in `figures/`.

## How to run

Install numpy and matplotlib:
```bash
pip install -r requirements.txt
```

Run the script and make the plots:
```bash
python pn_junction.py
```

## Results

![Diode I-V Curves](figures/diode_iv_curves.png)

![p-n Junction Profile](figures/junction_profile.png)

![AC Rectifier](figures/rectifier_ac.png)

At `I = 1 mA` (`n = 1.0`, `T = 300 K`), the turn-on voltage increases with bandgap: `0.179 V` (Ge), `0.536 V` (Si) and `0.893 V` (GaAs). Note that real diodes typically have `n > 1` and series resistance, so their practical turn-on knees appear slightly higher (around `0.3 V`, `0.7 V`, `1.1 V`). Raising temperature shifts the Silicon turn-on voltage down steadily: `0.645 V` (`250 K`), `0.536 V` (`300 K`), `0.425 V` (`350 K`) and `0.312 V` (`400 K`). For the Silicon junction, `V_bi = 0.693 V`, and the depletion width changes from `0.319 um` (forward `+0.3 V`) to `0.423 um` (`0 V`) to `0.977 um` (reverse `-3.0 V`). In the rectifier plot, a `5.00 V` AC peak outputs `4.30 V` (half-wave) and `3.60 V` (full-wave bridge).
