"""
F1 power unit - thermal efficiency model (internal combustion engine only).

Every input is tagged:
  [REG]  = FIA regulation value
  [ASSUMPTION] = typical value from public literature, not team data
"""

# --- Regulation inputs -----------------------------------------------------
FUEL_MASS_FLOW_2014_2025 = 100.0   # kg/h  [REG] max mass flow above 10,500 rpm
FUEL_ENERGY_FLOW_2026 = 3000.0     # MJ/h  [REG] max energy flow, 2026 rules

# --- Assumptions -----------------------------------------------------------
LHV_DEFAULT = 43.4                 # MJ/kg [ASSUMPTION] lower heating value, typical gasoline
LHV_RANGE = (42.0, 44.0)           # MJ/kg [ASSUMPTION] plausible band for race fuels

# Share of fuel energy that is NOT turned into shaft work, split by destination.
# [ASSUMPTION] orders of magnitude for a high-efficiency turbocharged engine.
# Values are fractions of the total loss (they sum to 1).
LOSS_SPLIT = {
    "exhaust": 0.60,   # hot gas leaving the engine (partly recovered by a turbo / MGU-H)
    "cooling": 0.30,   # heat to water and oil radiators
    "other":   0.10,   # radiation, incomplete combustion, ancillaries
}

KW_PER_HP = 0.7355  # metric horsepower (ch / PS)


def fuel_power_from_mass_flow(mass_flow_kg_h, lhv_mj_kg=LHV_DEFAULT):
    """Chemical power carried by the fuel (kW) for a mass-flow limit."""
    return mass_flow_kg_h * lhv_mj_kg * 1000 / 3600


def fuel_power_from_energy_flow(energy_flow_mj_h):
    """Chemical power carried by the fuel (kW) for an energy-flow limit."""
    return energy_flow_mj_h * 1000 / 3600


def shaft_power(fuel_power_kw, efficiency):
    """Theoretical crankshaft power (kW) = efficiency x fuel power."""
    return efficiency * fuel_power_kw


def kw_per_efficiency_point(fuel_power_kw):
    """Power gained for +1 percentage point of thermal efficiency (kW)."""
    return fuel_power_kw / 100


def equivalent_mass_flow(energy_flow_mj_h, lhv_mj_kg):
    """Fuel mass flow (kg/h) that delivers a given energy flow."""
    return energy_flow_mj_h / lhv_mj_kg


def energy_balance(fuel_power_kw, efficiency, loss_split=LOSS_SPLIT):
    """Where the fuel power goes (kW): shaft work + each loss channel."""
    losses = fuel_power_kw * (1 - efficiency)
    balance = {"shaft": fuel_power_kw * efficiency}
    for name, share in loss_split.items():
        balance[name] = losses * share
    return balance


def to_hp(kw):
    return kw / KW_PER_HP
