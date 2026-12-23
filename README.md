# F1 power unit: what is thermal efficiency worth?

[![live demo](https://img.shields.io/badge/live-demo-e10600?style=flat-square)](https://skypold.github.io/f1-pu-thermal-efficiency/dashboard/) ![MIT](https://img.shields.io/badge/licence-MIT-blue?style=flat-square) ![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=flat-square&logo=python&logoColor=white) [![FastF1](https://img.shields.io/badge/data-FastF1-ff8000?style=flat-square)](https://github.com/theOehrly/Fast-F1) ![No build](https://img.shields.io/badge/HTML-single%20file%2C%20no%20build-555?style=flat-square)

Fuel flow in Formula 1 is capped, so the only way to get more power from the same fuel is to burn it more efficiently. This project models how much power, and how much lap time, one point of internal combustion engine (ICE) thermal efficiency is worth, under the 2014–2025 rules (100 kg/h fuel mass flow) and the 2026 rules (3,000 MJ/h fuel energy flow, 350 kW MGU-K).

**[▶ Open the interactive dashboard](https://skypold.github.io/f1-pu-thermal-efficiency/dashboard/)**: move the inputs and every chart, figure and table updates live. One self-contained HTML file, no build, no library.

![2026 speed trace](figures/04_speed_trace_2026.png)

## Key results

| | 2014–2025 | 2026 |
|---|---|---|
| Fuel power at the limit | 1,206 kW (100 kg/h × 43.4 MJ/kg) | 833 kW (3,000 MJ/h) |
| ICE power at 45 % → 50 % | 543 → 603 kW | 375 → 417 kW |
| Value of 1 efficiency point | 12.1 kW (≈ 16 hp) | 8.3 kW (≈ 11 hp) |
| Lap time, 45 % → 50 %, Monza-like lap | −1.25 s | −1.53 s |
| Lap time per efficiency point | −0.26 s | −0.34 s |

1. **Power scales linearly with efficiency.** At a fixed fuel flow, going from 45 % to 50 % is +11 % power in both eras.
2. **Efficiency matters more in 2026, not less.** Each point is worth fewer kW (the fuel allowance is ~30 % lower), but more lap time: with 8 MJ of electrical energy per lap the battery empties mid-lap, and the last straights run on the ICE alone.
3. **Battery energy and efficiency trade off.** In this model, losing 1 MJ of electrical energy per lap costs about as much as 1.5 points of ICE efficiency, and gaining 1 MJ is worth about 3 points (the MGU-K taper above 290 km/h makes the extra energy less useful).

![Lap time vs efficiency](figures/03_lap_time_vs_efficiency.png)

## Method

- **Fuel power** = fuel flow × lower heating value (LHV). Under the 2026 energy-flow limit, the LHV no longer changes power, only the fuel mass burned (68–71 kg/h for 42–44 MJ/kg).
- **Shaft power** = thermal efficiency × fuel power (ICE only).
- **Energy balance**: the losses (1 − efficiency) are split between exhaust, cooling and other. The split is an assumption.
- **Lap time**: the car's acceleration is integrated every 0.5 m along the five full-throttle sections of a Monza-like lap, with constant power, aerodynamic drag, rolling resistance and a grip limit. Corners and braking zones are assumed identical between the cases compared, so only the straights change the lap time.
- **2026 hybrid**: MGU-K up to 350 kW, tapered linearly from 290 to 355 km/h, until the 8 MJ per-lap budget is used. Strategy: deploy everything as early as possible.

| Figure | |
|---|---|
| ![](figures/01_power_vs_efficiency.png) | ![](figures/02_energy_balance.png) |
| ![](figures/05_energy_vs_efficiency_2026.png) | |

## What is measured, regulated or assumed

| Input | Value | Status |
|---|---|---|
| Fuel mass flow, 2014–2025 | 100 kg/h | FIA regulation |
| Fuel energy flow, 2026 | 3,000 MJ/h | FIA regulation |
| MGU-K power | 120 kW (2014–2025), 350 kW (2026) | FIA regulation |
| Electrical recharge per lap, 2026 | 8 MJ (7 MJ in qualifying since Miami 2026) | FIA regulation |
| MGU-K taper 290–355 km/h | linear | 2024 announcement, may have changed |
| Fuel LHV | 43.4 MJ/kg | Assumption (typical gasoline) |
| Loss split exhaust / cooling / other | 60 / 30 / 10 % | Assumption |
| CdA, ClA, mass, tyre grip, driveline efficiency | see `src/lap_model.py` | Assumption |
| Monza straights (length, entry speed) | see `src/lap_model.py` | Assumption, not telemetry |

## Limitations

- Car parameters and track geometry are public orders of magnitude, not team data. Absolute lap times are not meaningful; deltas are.
- Braking distance is not recomputed when top speed rises, so the gain is probably slightly overestimated.
- The 2014–2025 model gives the MGU-K a constant 120 kW (fed by the MGU-H) and ignores the 4 MJ per-lap deployment limit from the battery.
- The 2026 energy strategy is naive: no harvesting on straights, no optimisation of where the energy is spent.
- Top speed alone cannot separate power from drag. `src/fastf1_validation.py` checks the model against measured Monza 2025 top speeds (DRS closed) and fits the drag area; it does not measure engine power.

## Run it

```bash
pip install -r requirements.txt
python src/step1_report.py      # fuel power, 45 % vs 50 %, LHV sensitivity, energy balance
python src/step2_report.py      # lap time, 2014-2025
python src/step3_report.py      # lap time, 2026 hybrid
python src/make_figures.py      # regenerates figures/
python src/fastf1_validation.py # needs internet access to the F1 live timing API
```

Open `dashboard/index.html` in any browser. Its JavaScript engine reproduces the Python results to 0.001 s.

## Sources

- [Formula 1: 2026 power unit regulations explained](https://www.formula1.com/en/latest/article/explained-2026-power-unit-regulations-fia.68izKQ2tn1voQPWvgLVMXN)
- [Formula 1: refinements to the 2026 regulations (April 2026)](https://formula1.com/en/latest/article/refinements-to-2026-f1-regulations-agreed-by-all-stakeholders.1xA0TRau0DvyId6R7oZjFv)
- [F1 Chronicle: fuel flow in 2026](https://f1chronicle.com/f1-fuel-flow-2026-explained)
- [FastF1](https://github.com/theOehrly/Fast-F1) for timing and telemetry data

## Author

Paul-Émile Ducatel, industrial engineer (EILCO). Built as part of a learning path towards race strategy and performance engineering. Licence: MIT.

<!-- portfolio -->
## Other F1 projects

- [Pit Wall Strategy](https://github.com/Skypold/pit-wall-strategy) · race strategy simulator calibrated on the 2026 season
- [Race Engineer](https://github.com/Skypold/f1-race-engineer) · 2026 session replay, pit stops, strategy and analyst
- [Prediction from free practice](https://github.com/Skypold/f1-prediction-essais-libres) · qualifying and race prediction from FP1–FP3 (in French)
- [Braking Lab](https://github.com/Skypold/f1-braking-lab) · two drivers' braking compared corner by corner
- [Twin Garage](https://github.com/Skypold/f1-twin-garage) · 3D garage for an F1 2026 digital twin
- [Ride Height vs Plank Wear](https://github.com/Skypold/f1-ride-height-plank) · ground effect, ride height and plank wear model
- [Le Muret](https://github.com/Skypold/le-muret-releases) · simracing telemetry and strategy app (formerly Pit Wall Télémétrie) for AC EVO, F1 25, Forza Horizon 6 and F1 Manager 2024
