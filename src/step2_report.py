"""Step 2 - converts thermal-efficiency gains into lap time. Run: python src/step2_report.py"""
import pu_model as m
import lap_model as lap

MGU_K_2025 = 120.0  # kW [REG] max MGU-K power, 2014-2025

p_fuel = m.fuel_power_from_mass_flow(m.FUEL_MASS_FLOW_2014_2025)
print("2014-2025 car on a Monza-like lap (ICE + 120 kW MGU-K)\n")
print(f"{'Efficiency':>10} | {'PU kW':>6} | {'Vmax km/h':>9} | {'Straights s':>11} | {'Delta s':>7}")
ref = None
for eta in (0.44, 0.45, 0.46, 0.48, 0.50):
    p = m.shaft_power(p_fuel, eta) + MGU_K_2025
    t, vmax = lap.lap_straights_time(p)
    ref = t if ref is None else ref
    print(f"{eta:>10.0%} | {p:>6.0f} | {vmax:>9.1f} | {t:>11.3f} | {t - ref:>+7.3f}")

t45, _ = lap.lap_straights_time(m.shaft_power(p_fuel, 0.45) + MGU_K_2025)
t50, _ = lap.lap_straights_time(m.shaft_power(p_fuel, 0.50) + MGU_K_2025)
t46, _ = lap.lap_straights_time(m.shaft_power(p_fuel, 0.46) + MGU_K_2025)
print(f"\n45% -> 50% : {t50 - t45:+.3f} s per lap")
print(f"+1 point (45 -> 46%) : {t46 - t45:+.3f} s per lap")
print(f"Rule of thumb: 10 kW ~ {(t46 - t45) / (m.kw_per_efficiency_point(p_fuel) / 10):+.3f} s per lap at Monza")
print("\nAll car parameters and track geometry are ASSUMPTIONS (see lap_model.py).")
