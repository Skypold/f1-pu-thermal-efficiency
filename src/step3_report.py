"""Step 3 - 2026 hybrid: what thermal efficiency is worth when the battery is limited."""
import hybrid_2026 as h

print("2026 car, Monza-like lap, ICE + MGU-K (8 MJ per lap)\n")
print(f"{'Eff.':>5} | {'ICE kW':>6} | {'Vmax':>6} | {'Straights s':>11} | {'E used MJ':>9}")
base = None
for eta in (0.44, 0.45, 0.46, 0.48, 0.50):
    t, vmax, used, p_ice = h.lap_2026(eta)
    base = base or t
    print(f"{eta:>5.0%} | {p_ice:>6.0f} | {vmax:>6.1f} | {t:>11.3f} | {used:>9.2f}")

t45 = h.lap_2026(0.45)[0]
t50 = h.lap_2026(0.50)[0]
t46 = h.lap_2026(0.46)[0]
print(f"\n45% -> 50% : {t50 - t45:+.3f} s per lap   (+1 pt: {t46 - t45:+.3f} s)")

print("\nTrade-off: electrical energy vs thermal efficiency")
for e in (6.0, 7.0, 8.0, 9.0):
    print(f"  {e:.0f} MJ/lap -> 45%: {h.lap_2026(0.45, e)[0]:.3f} s | 50%: {h.lap_2026(0.50, e)[0]:.3f} s")
t_45_9 = h.lap_2026(0.45, 9.0)[0]
print(f"+1 MJ of battery energy at 45%: {t_45_9 - h.lap_2026(0.45, 8.0)[0]:+.3f} s per lap")
print("\nEnergy strategy, car data and taper shape are ASSUMPTIONS.")
