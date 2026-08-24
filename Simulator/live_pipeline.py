import time
import random

from datetime import datetime

from Simulator.transformer_config import Transformers

from Analytics.analytics_engine import (
    calculate_temperature_score,
    calculate_load_score,
    calculate_vibration_score,
    calculate_voltage_score,
    calculate_health_index,
    determine_condition
)


# =====================================================
# SETTINGS
# =====================================================

EVENT_PROBABILITY = 0.10

MIN_EVENT_DURATION = 10

MAX_EVENT_DURATION = 30


# =====================================================
# LIVE PIPELINE
# =====================================================

def run_live_pipeline(data_manager):

    # =================================================
    # CURRENT TRANSFORMER STATE
    # =================================================

    current_values = {}


    for transformer_id, config in Transformers.items():

        current_values[transformer_id] = {

            "load": config["base_load"],

            "temperature": config["base_tempreture"],

            "vibration": config["base vibration"],

            "scenario": "normal",

            "scenario_remaining": 0

        }


    # =================================================
    # START
    # =================================================

    print("----------------------------------------")

    print("       AMC LIVE DATA PIPELINE")

    print("----------------------------------------")

    print()

    print("Generating telemetry every 1 second...")

    print("Simulator → Data Manager → Analytics")

    print("Press CTRL+C to stop.")

    print()


    # =================================================
    # MAIN LOOP
    # =================================================

    while True:

        timestamp = datetime.now()


        # =================================================
        # EACH TRANSFORMER
        # =================================================

        for transformer_id, config in Transformers.items():

            transformer = current_values[
                transformer_id
            ]


            # =============================================
            # EVENT MANAGEMENT
            # =============================================

            if transformer["scenario_remaining"] > 0:

                transformer["scenario_remaining"] -= 1

            else:

                if random.random() < EVENT_PROBABILITY:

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


            # =============================================
            # LOAD
            # =============================================

            load_change = random.uniform(
                -1.5,
                1.5
            )

            transformer["load"] += load_change

            load = transformer["load"]


            if scenario == "overload":

                load += random.uniform(
                    0.5,
                    1.5
                )


            load = max(
                20,
                min(load, 100)
            )

            transformer["load"] = load


            # =============================================
            # TEMPERATURE
            # =============================================

            temperature_target = (

                config["base_tempreture"]

                + (
                    load
                    - config["base_load"]
                ) * 0.15

            )


            if scenario == "thermal":

                temperature_target += 25


            if scenario == "overload":

                temperature_target += 10


            temperature = (

                transformer["temperature"]

                + (

                    temperature_target
                    - transformer["temperature"]

                ) * 0.05

                + random.uniform(
                    -0.2,
                    0.2
                )

            )


            transformer["temperature"] = temperature


            # =============================================
            # VIBRATION
            # =============================================

            vibration = (

                transformer["vibration"]

                + random.uniform(
                    -0.05,
                    0.05
                )

            )


            if scenario == "vibration":

                vibration += 0.15


            vibration = max(
                0.1,
                vibration
            )

            transformer["vibration"] = vibration


            # =============================================
            # VOLTAGE
            # =============================================

            voltage = (

                config["Voltage_kv"]

                + random.uniform(
                    -1.5,
                    1.5
                )

            )


            if scenario == "voltage":

                voltage += random.uniform(
                    -15,
                    15
                )


            # =============================================
            # CURRENT
            # =============================================

            current = (

                (load / 100) * 500

                + random.uniform(
                    -3,
                    3
                )

            )


            # =============================================
            # OIL TEMPERATURE
            # =============================================

            oil_temperature = (

                temperature
                - random.uniform(
                    2,
                    5
                )

            )


            # =============================================
            # POWER FACTOR
            # =============================================

            power_factor = random.uniform(
                0.92,
                0.98
            )


            # =============================================
            # ANALYTICS
            # =============================================

            temperature_score = (

                calculate_temperature_score(
                    temperature
                )

            )


            load_score = (

                calculate_load_score(
                    load
                )

            )


            vibration_score = (

                calculate_vibration_score(
                    vibration
                )

            )


            voltage_score = (

                calculate_voltage_score(
                    voltage,
                    config["Voltage_kv"]
                )

            )


            health_index = (

                calculate_health_index(

                    temperature_score,

                    load_score,

                    vibration_score,

                    voltage_score

                )

            )


            condition = determine_condition(
                health_index
            )


            # =============================================
            # CREATE TELEMETRY RECORD
            # =============================================

            telemetry = {

                "timestamp":
                    timestamp.isoformat(),

                "transformer_id":
                    transformer_id,

                "scenario":
                    scenario,

                "load_percent":
                    round(load, 2),

                "temperature_c":
                    round(temperature, 2),

                "oil_temperature_c":
                    round(oil_temperature, 2),

                "vibration_mm_s":
                    round(vibration, 3),

                "voltage_kv":
                    round(voltage, 2),

                "current_a":
                    round(current, 2),

                "power_factor":
                    round(power_factor, 3),

                "temperature_score":
                    temperature_score,

                "load_score":
                    load_score,

                "vibration_score":
                    vibration_score,

                "voltage_score":
                    voltage_score,

                "health_index":
                    health_index,

                "condition":
                    condition

            }


            # =============================================
            # SEND TO DATA MANAGER
            # =============================================

            data_manager.update_transformer(

                transformer_id,

                telemetry

            )


            # =============================================
            # DISPLAY
            # =============================================

            print(

                f"{timestamp.strftime('%H:%M:%S')} | "

                f"{transformer_id} | "

                f"{scenario:9} | "

                f"Load: {load:5.1f}% | "

                f"Temp: {temperature:5.1f}°C | "

                f"Health: {health_index:5.1f} | "

                f"{condition}"

            )


        # =================================================
        # WAIT ONE SECOND
        # =================================================

        time.sleep(1)