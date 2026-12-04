"""
2026 hybrid power unit on a Monza-like lap: ICE + 350 kW MGU-K with a
limited electrical energy budget per lap.

Tags: [REG] regulation value (source in README), [ANNOUNCED] value from the
FIA/F1 announcements that may have been tweaked since, [ASSUMPTION].
"""
import math
import pu_model as m
import lap_model as lap

MGU_K_MAX = 350.0        # kW  [REG]
ENERGY_PER_LAP = 8.0     # MJ  [REG] recharge limit per lap (7 MJ in qualifying after Miami 2026 tweak)
TAPER_START = 290.0      # km/h [ANNOUNCED 2024] MGU-K power starts to fall
TAPER_END = 355.0        # km/h [ANNOUNCED 2024] MGU-K power reaches zero (linear assumed)

CAR_2026 = dict(lap.CAR, mass=775.0, cda=0.95)
# mass: [ASSUMPTION] ~30 kg lighter than 2025 [ANNOUNCED] + fuel
# cda : [ASSUMPTION] active aero 'straight mode' lowers drag


def mguk_limit(v_kmh):
    """Max MGU-K power (kW) allowed at a given speed (linear taper assumed)."""
    if v_kmh <= TAPER_START:
        return MGU_K_MAX
    if v_kmh >= TAPER_END:
        return 0.0
    return MGU_K_MAX * (TAPER_END - v_kmh) / (TAPER_END - TAPER_START)


def lap_2026(efficiency, energy_mj=ENERGY_PER_LAP, car=CAR_2026, ds=0.5, trace=None):
    """
    Time on the straights (s), top speed (km/h) and electrical energy used (MJ).
    Strategy [ASSUMPTION]: deploy the maximum allowed power from the first
    straight onwards until the energy budget is empty (no re-harvest on straights).
    If `trace` is a list, (distance m, speed km/h, MGU-K kW) points are appended to it.
    """
    p_ice = m.shaft_power(m.fuel_power_from_energy_flow(m.FUEL_ENERGY_FLOW_2026), efficiency)
    budget = energy_mj * 1e6  # J
    total_t, vmax, dist = 0.0, 0.0, 0.0
    for _, length, v0 in lap.MONZA_STRAIGHTS:
        v, s = v0 / 3.6, 0.0
        while s < length:
            p_k = mguk_limit(v * 3.6) if budget > 0 else 0.0
            a = lap.acceleration(v, p_ice + p_k, car)
            v_new = math.sqrt(max(v ** 2 + 2 * a * ds, 1.0))
            dt = 2 * ds / (v + v_new)
            budget -= p_k * 1000 * dt
            total_t += dt
            v, s = v_new, s + ds
            vmax = max(vmax, v * 3.6)
            if trace is not None:
                trace.append((dist + s, v * 3.6, p_k))
        dist += length
    used = energy_mj - max(budget, 0) / 1e6
    return total_t, vmax, used, p_ice
