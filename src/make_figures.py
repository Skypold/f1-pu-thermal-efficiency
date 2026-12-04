"""Generates every figure of the README into figures/. Run: python src/make_figures.py"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

import pu_model as m
import lap_model as lap
import hybrid_2026 as h

OUT = Path(__file__).resolve().parent.parent / "figures"
OUT.mkdir(exist_ok=True)

C_2025, C_2026 = "#257de0", "#f47230"          # series colours (era identity)
INK, INK2, GRID = "#191919", "#666666", "#e6e6e6"
GREYS = ["#8a8a8a", "#b3b3b3", "#d4d4d4"]     # loss channels

plt.rcParams.update({
    "figure.dpi": 150, "savefig.dpi": 200, "font.size": 10,
    "axes.edgecolor": GRID, "axes.labelcolor": INK2, "axes.titlecolor": INK,
    "axes.titleweight": "bold", "axes.titlesize": 12, "axes.titlelocation": "left",
    "xtick.color": INK2, "ytick.color": INK2, "axes.grid": True,
    "grid.color": GRID, "grid.linewidth": 0.8, "axes.spines.top": False,
    "axes.spines.right": False, "legend.frameon": False, "lines.linewidth": 2,
})

P25 = m.fuel_power_from_mass_flow(m.FUEL_MASS_FLOW_2014_2025)
P26 = m.fuel_power_from_energy_flow(m.FUEL_ENERGY_FLOW_2026)
ETAS = [x / 1000 for x in range(400, 551, 5)]
MGU_K_2025 = 120.0


def note(fig, text):
    fig.text(0.01, -0.03, text, fontsize=7.5, color=INK2, ha="left", va="bottom")


def save(fig, name):
    fig.savefig(OUT / name, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("saved", name)


# 1. Shaft power vs thermal efficiency -------------------------------------
fig, ax = plt.subplots(figsize=(7.5, 4.4))
for p, c, lbl in [(P25, C_2025, "2014-2025: 100 kg/h fuel"), (P26, C_2026, "2026: 3,000 MJ/h fuel")]:
    ax.plot([e * 100 for e in ETAS], [m.shaft_power(p, e) for e in ETAS], color=c, label=lbl)
    for e in (0.45, 0.50):
        ax.plot(e * 100, m.shaft_power(p, e), "o", ms=7, color=c, mec="white", mew=2)
    lo, hi = m.shaft_power(p, 0.45), m.shaft_power(p, 0.50)
    ax.annotate(f"+{hi - lo:.0f} kW", xy=(50, hi), xytext=(51, hi - 18), color=INK, fontsize=9)
ax.axvspan(45, 50, color="#f2f2f2", zorder=0)
ax.set(xlabel="Thermal efficiency (%)", ylabel="ICE shaft power (kW)")
ax.set_title("Same fuel flow, more efficiency = more power")
ax.legend(loc="upper left")
note(fig, f"Fuel LHV {m.LHV_DEFAULT} MJ/kg (assumption) for 2014-2025. ICE only, no electrical power.")
save(fig, "01_power_vs_efficiency.png")

# 2. Where the fuel energy goes --------------------------------------------
fig, ax = plt.subplots(figsize=(7.5, 2.8))
rows = [("45 %", m.energy_balance(P25, 0.45)), ("50 %", m.energy_balance(P25, 0.50))]
labels = {"shaft": "Shaft work", "exhaust": "Exhaust heat", "cooling": "Cooling", "other": "Other"}
colors = {"shaft": C_2025, "exhaust": GREYS[0], "cooling": GREYS[1], "other": GREYS[2]}
for y, (name, bal) in enumerate(rows):
    left = 0
    for k, v in bal.items():
        ax.barh(y, v, left=left, color=colors[k], edgecolor="white", linewidth=2, height=0.6,
                label=labels[k] if y == 0 else None)
        if v > 90:
            ax.text(left + v / 2, y, f"{v:.0f} kW", ha="center", va="center", fontsize=8.5,
                    color="white" if k == "shaft" else INK)
        left += v
ax.set_yticks([0, 1], [r[0] for r in rows])
ax.invert_yaxis()
ax.set_xlabel("Power (kW) - 100 kg/h of fuel = %.0f kW" % P25)
ax.set_title("Where the fuel energy goes")
ax.grid(axis="y", visible=False)
ax.legend(ncol=4, loc="upper center", bbox_to_anchor=(0.5, -0.32))
note(fig, "Split of the losses between exhaust, cooling and other is an assumption, not team data.")
fig.subplots_adjust(bottom=0.35)
save(fig, "02_energy_balance.png")

# 3. Lap time gained vs efficiency, both eras ------------------------------
etas = [x / 100 for x in range(44, 53)]
t25_ref = lap.lap_straights_time(m.shaft_power(P25, 0.45) + MGU_K_2025)[0]
t26_ref = h.lap_2026(0.45)[0]
d25 = [lap.lap_straights_time(m.shaft_power(P25, e) + MGU_K_2025)[0] - t25_ref for e in etas]
d26 = [h.lap_2026(e)[0] - t26_ref for e in etas]
fig, ax = plt.subplots(figsize=(7.5, 4.4))
ax.plot([e * 100 for e in etas], d25, "-o", ms=5, color=C_2025, label="2014-2025 (ICE + 120 kW MGU-K)")
ax.plot([e * 100 for e in etas], d26, "-o", ms=5, color=C_2026, label="2026 (ICE + 350 kW MGU-K, 8 MJ/lap)")
ax.axhline(0, color=INK2, lw=1)
ax.annotate(f"{d25[6]:+.2f} s", xy=(50, d25[6]), xytext=(50.15, d25[6] + 0.06), fontsize=9, color=INK)
ax.annotate(f"{d26[6]:+.2f} s", xy=(50, d26[6]), xytext=(49.25, d26[6] - 0.22), fontsize=9, color=INK)
ax.set(xlabel="Thermal efficiency (%)", ylabel="Lap time vs 45 % (s)")
ax.set_title("What efficiency is worth at Monza")
ax.legend(loc="lower left")
note(fig, "Monza-like lap, straights only. Car data and track geometry are assumptions.")
save(fig, "03_lap_time_vs_efficiency.png")

# 4. 2026 speed trace: battery runs out, the ICE carries the car -----------
fig, ax = plt.subplots(figsize=(8.5, 4.4))
for e, ls in [(0.45, "--"), (0.50, "-")]:
    tr = []
    h.lap_2026(e, trace=tr)
    xs, ys = [], []
    for a, b in zip(tr, tr[1:] + [None]):       # break the line between straights
        xs.append(a[0]); ys.append(a[1])
        if b is not None and b[1] < a[1] - 30:
            xs.append(float("nan")); ys.append(float("nan"))
    ax.plot(xs, ys, ls, color=C_2026, lw=1.8, label=f"ICE efficiency {e:.0%}")
    if e == 0.50:
        empty = next(p[0] for p in tr if p[2] == 0 and p[1] < h.TAPER_END - 1)
        ax.axvspan(empty, tr[-1][0], color="#f2f2f2", zorder=0)
        ax.text(empty + 40, 150, "Battery budget used\n(50 % case): ICE only", fontsize=8.5, color=INK2)
start = 0
short = ["Main straight", "To Roggia", "To Lesmo", "To Ascari", "To Parabolica"]
for i, (name, length, _) in enumerate(lap.MONZA_STRAIGHTS):
    ax.axvline(start, color=GRID, lw=1)
    ax.text(start + 15, 352 if i != 2 else 340, short[i], fontsize=7.5, color=INK2)
    start += length
ax.set(xlabel="Distance along the straights (m, corners removed)", ylabel="Speed (km/h)", ylim=(90, 365))
ax.set_title("2026: with 8 MJ per lap, the last straights rely on the ICE")
ax.legend(loc="lower left")
note(fig, "Deployment strategy (all energy as early as possible) and MGU-K taper 290-355 km/h are assumptions.")
save(fig, "04_speed_trace_2026.png")

# 5. Trade-off: electrical energy vs thermal efficiency --------------------
energies = [6.0, 6.5, 7.0, 7.5, 8.0, 8.5, 9.0]
etas = [0.44, 0.45, 0.46, 0.47, 0.48, 0.49, 0.50]
ref = h.lap_2026(0.45, 8.0)[0]
grid = [[h.lap_2026(e, en)[0] - ref for e in etas] for en in energies]
fig, ax = plt.subplots(figsize=(7.5, 4.6))
im = ax.imshow(grid, cmap="Blues_r", aspect="auto", origin="lower")
ax.set_xticks(range(len(etas)), [f"{e:.0%}" for e in etas])
ax.set_yticks(range(len(energies)), [f"{x:g}" for x in energies])
for i, row in enumerate(grid):
    for j, v in enumerate(row):
        ax.text(j, i, f"{v:+.1f}", ha="center", va="center", fontsize=8,
                color="white" if v < -1.6 else INK)
ax.grid(False)
ax.set(xlabel="ICE thermal efficiency", ylabel="Electrical energy per lap (MJ)")
ax.set_title("2026 lap time vs reference (45 %, 8 MJ), seconds")
fig.colorbar(im, ax=ax, shrink=0.8, label="s (negative = faster)")
note(fig, "Monza-like lap, straights only. Model output, not measured data.")
save(fig, "05_energy_vs_efficiency_2026.png")
