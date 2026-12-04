"""
Straight-line performance model: how much lap time is a kW worth?

Method: integrate the car's acceleration along each full-throttle section of
a Monza-like lap, with constant power, aero drag, rolling resistance and a
traction limit. Corners and braking zones are assumed identical between the
two cases compared, so only the straights change the lap time.

Tags: [REG] regulation value, [ASSUMPTION] public-order-of-magnitude value.
"""
import math

RHO = 1.20          # kg/m3 air density                     [ASSUMPTION] ~20 C, sea level
G = 9.81
CAR = {
    "mass": 800.0,       # kg, car + driver + avg fuel   [ASSUMPTION] min 798 kg in 2025 [REG]
    "cda": 1.10,         # m2, drag area, low-drag trim   [ASSUMPTION]
    "cla": 3.0,          # m2, lift (downforce) area      [ASSUMPTION]
    "crr": 0.015,        # rolling resistance coeff.      [ASSUMPTION]
    "mu": 1.6,           # tyre grip coefficient          [ASSUMPTION]
    "driveline_eff": 0.92,  # gearbox + diff losses       [ASSUMPTION]
}

# Full-throttle sections of a Monza-like lap: (name, length m, entry speed km/h)
# [ASSUMPTION] approximate geometry, not measured telemetry.
MONZA_STRAIGHTS = [
    ("Parabolica -> T1",        1100, 210),
    ("T2 -> Roggia",            1000, 110),
    ("Roggia -> Lesmo 1",        450, 120),
    ("Lesmo 2 -> Ascari",       1000, 180),
    ("Ascari -> Parabolica",     600, 220),
]


def acceleration(v, power_kw, car=CAR):
    """Longitudinal acceleration (m/s2) at speed v (m/s)."""
    downforce = 0.5 * RHO * car["cla"] * v ** 2
    drag = 0.5 * RHO * car["cda"] * v ** 2
    rolling = car["crr"] * (car["mass"] * G + downforce)
    f_engine = power_kw * 1000 * car["driveline_eff"] / max(v, 1.0)
    f_grip = car["mu"] * (car["mass"] * G + downforce)
    return (min(f_engine, f_grip) - drag - rolling) / car["mass"]


def straight_time(length_m, v_entry_kmh, power_kw, car=CAR, ds=0.5):
    """Time (s) and exit speed (km/h) to cover a straight at full throttle."""
    v = v_entry_kmh / 3.6
    t, s = 0.0, 0.0
    while s < length_m:
        a = acceleration(v, power_kw, car)
        v_new = math.sqrt(max(v ** 2 + 2 * a * ds, 1.0))  # v^2 = v0^2 + 2 a ds
        t += 2 * ds / (v + v_new)
        v, s = v_new, s + ds
    return t, v * 3.6


def lap_straights_time(power_kw, straights=MONZA_STRAIGHTS, car=CAR):
    """Total time on all straights (s) and the top speed reached (km/h)."""
    total, vmax = 0.0, 0.0
    for _, length, v0 in straights:
        t, v_exit = straight_time(length, v0, power_kw, car)
        total += t
        vmax = max(vmax, v_exit)
    return total, vmax


def top_speed(power_kw, car=CAR):
    """Theoretical terminal speed (km/h): engine power = drag + rolling power."""
    v = 50.0
    for _ in range(200):  # simple fixed-point iteration
        p_res = (0.5 * RHO * car["cda"] * v ** 3
                 + car["crr"] * (car["mass"] * G + 0.5 * RHO * car["cla"] * v ** 2) * v)
        v *= (power_kw * 1000 * car["driveline_eff"] / p_res) ** (1 / 3)
    return v * 3.6
