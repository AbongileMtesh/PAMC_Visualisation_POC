import time
import random
from datetime import datetime

from transformer_config import Transformers


# =========================================================
# SETTINGS
# =========================================================

EVENT_PROBABILITY = 0.10

MIN_EVENT_DURATION = 10
MAX_EVENT_DURATION = 30


# =========================================================
# STORE CURRENT VALUES
# =========================================================

current_values = {}


for transformer_id, config in Transformers.items():

    current_values[transformer_id] = {

        "load": config["base_load"],

        "temperature": config["base_tempreture"],

        "vibration": config["base vibration"],

        "scenario": "normal",

        "scenario_remaining": 0

    }


# =========================================================
# START MESSAGE
# =========================================================

print("----------------------------------------")
print("      AMC LIVE TELEMETRY SIMULATOR")
print("----------------------------------------")
print()

print("Generating telemetry every 1 second...")
print("Press CTRL+C to stop.")
print()


# =========================================================
# LIVE TELEMETRY LOOP
# =========================================================

try:

    while True:

        timestamp = datetime.now()


        # =================================================
        # PROCESS EACH TRANSFORMER
        # =================================================

        for transformer_id, config in Transformers.items():

            transformer = current_values[transformer_id]


            # =================================================
            # EVENT / SCENARIO MANAGEMENT
            # =================================================

            if transformer["scenario_remaining"] > 0:

                transformer["scenario_remaining"] -= 1

            else:

                event_probability = random.random()


                if event_probability < EVENT_PROBABILITY:

                    transformer["scenario"] = random.choice(

                        [
                            "overload",
                            "thermal",
                            "vibration",
                            "voltage"
                        ]

                    )

                    transformer["scenario_remaining"] = random.randint(

                        MIN_EVENT_DURATION,

                        MAX_EVENT_DURATION

                    )

                else:

                    transformer["scenario"] = "normal"


            scenario = transformer["scenario"]


            # =================================================
            # LOAD
            # =================================================

            load_change = random.uniform(-1.5, 1.5)

            transformer["load"] += load_change

            load = transformer["load"]


            # OVERLOAD EVENT

            if scenario == "overload":

                load += random.uniform(0.5, 1.5)


            load = max(20, min(load, 100))

            transformer["load"] = load


            # =================================================
            # TEMPERATURE
            # =================================================

            temperature_target = (

                config["base_tempreture"]

                + (load - config["base_load"]) * 0.15

            )


            # THERMAL EVENT

            if scenario == "thermal":

                temperature_target += 25


            # OVERLOAD ALSO INCREASES TEMPERATURE

            if scenario == "overload":

                temperature_target += 10


            temperature = (

                transformer["temperature"]

                + (

                    temperature_target

                    - transformer["temperature"]

                ) * 0.05

                + random.uniform(-0.2, 0.2)

            )


            transformer["temperature"] = temperature


            # =================================================
            # VIBRATION
            # =================================================

            vibration = (

                transformer["vibration"]

                + random.uniform(-0.05, 0.05)

            )


            # VIBRATION EVENT

            if scenario == "vibration":

                vibration += 0.15


            vibration = max(0.1, vibration)

            transformer["vibration"] = vibration


            # =================================================
            # VOLTAGE
            # =================================================

            voltage = (

                config["Voltage_kv"]

                + random.uniform(-1.5, 1.5)

            )


            # VOLTAGE EVENT

            if scenario == "voltage":

                voltage += random.uniform(-15, 15)


            # =================================================
            # CURRENT
            # =================================================

            current = (

                (load / 100) * 500

                + random.uniform(-3, 3)

            )


            # =================================================
            # OIL TEMPERATURE
            # =================================================

            oil_temperature = (

                temperature

                - random.uniform(2, 5)

            )


            # =================================================
            # POWER FACTOR
            # =================================================

            power_factor = random.uniform(0.92, 0.98)


            # =================================================
            # DISPLAY
            # =================================================

            print(

                f"{timestamp.strftime('%H:%M:%S')} | "

                f"{transformer_id} | "

                f"{scenario:9} | "

                f"Load: {load:5.1f}% | "

                f"Temp: {temperature:5.1f}°C | "

                f"Oil: {oil_temperature:5.1f}°C | "

                f"Vibration: {vibration:4.2f} | "

                f"Voltage: {voltage:6.2f} kV | "

                f"Current: {current:6.1f} A | "

                f"PF: {power_factor:.3f}"

            )


        # =================================================
        # WAIT ONE SECOND
        # =================================================

        time.sleep(1)


except KeyboardInterrupt:

    print()

    print("Live telemetry simulator stopped.")