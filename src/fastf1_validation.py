"""
Validation against real data (FastF1): Monza 2025 race.

Compares the model's top speed with measured top speeds on laps where DRS
was closed, then finds the drag area (CdA) that makes the model match.
Power and CdA cannot be separated with speed alone: this checks that the
model is CONSISTENT with reality, it does not measure engine power.

Requires: pip install fastf1   |   Run: python src/fastf1_validation.py
"""
import json
import statistics
from pathlib import Path

import fastf1

import pu_model as m
import lap_model as lap

YEAR, EVENT, SESSION = 2025, "Monza", "R"
ASSUMED_EFFICIENCY = 0.50   # [ASSUMPTION] for the 2025 ICE
MGU_K_2025 = 120.0          # kW [REG]
DRS_OPEN = 10               # FastF1 DRS channel: values >= 10 mean flap open

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / "cache"
CACHE.mkdir(exist_ok=True)
fastf1.Cache.enable_cache(str(CACHE))


def measured_top_speeds():
    """Median per-lap max speed (km/h) with DRS closed, per driver."""
    session = fastf1.get_session(YEAR, EVENT, SESSION)
    session.load(laps=True, telemetry=True, weather=False, messages=False)
    result = {}
    for drv in session.laps["Driver"].unique():
        speeds = []
        for _, lp in session.laps.pick_drivers(drv).pick_quicklaps().iterlaps():
            try:
                car = lp.get_car_data()
            except Exception:
                continue
            closed = car[car["DRS"] < DRS_OPEN]
            if len(closed):
                speeds.append(closed["Speed"].max())
        if speeds:
            result[drv] = statistics.median(speeds)
    return result


def model_main_straight_vmax(power_kw, cda):
    car = dict(lap.CAR, cda=cda)
    name, length, v0 = lap.MONZA_STRAIGHTS[0]   # Parabolica -> T1, the fastest point
    return lap.straight_time(length, v0, power_kw, car)[1]


def calibrate_cda(power_kw, target_kmh, lo=0.6, hi=1.8):
    """Bisection: CdA such that the model's main-straight speed = target."""
    for _ in range(40):
        mid = (lo + hi) / 2
        if model_main_straight_vmax(power_kw, mid) > target_kmh:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def main():
    speeds = measured_top_speeds()
    field = statistics.median(speeds.values())
    p = m.shaft_power(m.fuel_power_from_mass_flow(m.FUEL_MASS_FLOW_2014_2025),
                      ASSUMED_EFFICIENCY) + MGU_K_2025
    v_model = model_main_straight_vmax(p, lap.CAR["cda"])
    cda_fit = calibrate_cda(p, field)

    print("Measured top speed, DRS closed (median of clean laps):")
    for drv, v in sorted(speeds.items(), key=lambda x: -x[1]):
        print(f"  {drv}: {v:.1f} km/h")
    print(f"\nField median: {field:.1f} km/h")
    print(f"Model ({p:.0f} kW, CdA {lap.CAR['cda']}): {v_model:.1f} km/h "
          f"-> error {v_model - field:+.1f} km/h")
    print(f"CdA that matches the field median: {cda_fit:.3f} m2")

    out = ROOT / "results" / "fastf1_validation.json"
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps({
        "session": f"{YEAR} {EVENT} {SESSION}",
        "measured_top_speed_by_driver_kmh": {k: round(v, 1) for k, v in speeds.items()},
        "field_median_kmh": round(field, 1),
        "model_power_kw": round(p, 1),
        "model_top_speed_kmh": round(v_model, 1),
        "calibrated_cda_m2": round(cda_fit, 3),
    }, indent=2))
    print(f"\nSaved to {out}")


if __name__ == "__main__":
    main()
