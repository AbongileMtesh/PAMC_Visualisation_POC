from analytics_engine import (
    calculate_temperature_score,
    calculate_load_score,
    calculate_vibration_score,
    calculate_voltage_score,
    calculate_health_index,
    determine_condition
)


# ------------------------------------------------
# SIMULATED TRANSFORMER READING
# ------------------------------------------------

temperature = 84
load = 82
vibration = 2.1
voltage = 274.5
nominal_voltage = 275


# ------------------------------------------------
# CALCULATE SCORES
# ------------------------------------------------

temperature_score = calculate_temperature_score(
    temperature
)

load_score = calculate_load_score(
    load
)

vibration_score = calculate_vibration_score(
    vibration
)

voltage_score = calculate_voltage_score(
    voltage,
    nominal_voltage
)


# ------------------------------------------------
# HEALTH INDEX
# ------------------------------------------------

health_index = calculate_health_index(

    temperature_score,

    load_score,

    vibration_score,

    voltage_score

)


# ------------------------------------------------
# CONDITION
# ------------------------------------------------

condition = determine_condition(
    health_index
)


# ------------------------------------------------
# DISPLAY
# ------------------------------------------------

print()
print("----------------------------------------")
print("       AMC ANALYTICS TEST")
print("----------------------------------------")
print()

print(f"Temperature Score : {temperature_score}")
print(f"Load Score        : {load_score}")
print(f"Vibration Score   : {vibration_score}")
print(f"Voltage Score     : {voltage_score}")

print()

print(f"Health Index      : {health_index}")
print(f"Condition         : {condition}")

print()