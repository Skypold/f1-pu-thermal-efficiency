"""Step 1 - prints the core results of the model. Run: python src/step1_report.py"""
import pu_model as m

ETA_LOW, ETA_HIGH = 0.45, 0.50

print("=== 1. Fuel power ===")
p_2025 = m.fuel_power_from_mass_flow(m.FUEL_MASS_FLOW_2014_2025)
p_2026 = m.fuel_power_from_energy_flow(m.FUEL_ENERGY_FLOW_2026)
print(f"2014-2025: 100 kg/h x {m.LHV_DEFAULT} MJ/kg -> {p_2025:.0f} kW")
print(f"2026     : 3000 MJ/h                  -> {p_2026:.0f} kW")

print("\n=== 2. Shaft power, 45% vs 50% ===")
for name, p in [("2014-2025", p_2025), ("2026", p_2026)]:
    lo, hi = m.shaft_power(p, ETA_LOW), m.shaft_power(p, ETA_HIGH)
    print(f"{name:9}: {lo:.0f} kW ({m.to_hp(lo):.0f} hp) -> {hi:.0f} kW ({m.to_hp(hi):.0f} hp)"
          f" | gain +{hi - lo:.0f} kW, +{(hi / lo - 1):.1%} | 1 pt = {m.kw_per_efficiency_point(p):.1f} kW")

print("\n=== 3. Sensitivity to fuel LHV (2014-2025 only) ===")
for lhv in (m.LHV_RANGE[0], m.LHV_DEFAULT, m.LHV_RANGE[1]):
    p = m.fuel_power_from_mass_flow(m.FUEL_MASS_FLOW_2014_2025, lhv)
    print(f"LHV {lhv:.1f} MJ/kg -> fuel {p:.0f} kW, shaft @50% {m.shaft_power(p, ETA_HIGH):.0f} kW")
print("2026: power does not depend on LHV, but the fuel mass needed does:")
for lhv in (m.LHV_RANGE[0], m.LHV_RANGE[1]):
    print(f"  LHV {lhv:.1f} MJ/kg -> {m.equivalent_mass_flow(m.FUEL_ENERGY_FLOW_2026, lhv):.1f} kg/h")

print("\n=== 4. Energy balance at 50% (2014-2025 fuel power) ===")
for k, v in m.energy_balance(p_2025, ETA_HIGH).items():
    print(f"{k:8}: {v:5.0f} kW ({v / p_2025:.0%})")
print("Loss split is an ASSUMPTION, not team data.")
