import pandas as pd
import numpy as np

from datetime import datetime,timedelta

from transformer_config import Transformers

Days_history = 30
reading_hours = 1

end_time = datetime.now()
start_time = end_time - timedelta(days = Days_history)

time_stamps =pd.date_range(
    start=start_time,
    end=end_time,
    freq=f"{reading_hours}h"

)

#Generate data

data = []

for transformer_id, config in Transformers.items():
    for time_stamp in time_stamps:
        load =(config["base_load"] + np.random.normal(0,5))

        load = np.clip(load,20,100)

        voltage =(config["Voltage_kv"] + np.random.normal(0,2))

        # Current based on load
        current = (
            load / 100
        ) * 500

        current += np.random.normal(0, 5)


        # Temperature influenced by load
        temperature = (
            config["base_tempreture"]
            + (load - config["base_load"]) * 0.15
            + np.random.normal(0, 1)
        )


        # Oil temperature
        oil_temperature = (
            temperature
            - np.random.uniform(2, 5)
        )


        # Vibration
        vibration = (
            config["base vibration"]
            + np.random.normal(0, 0.2)
        )

        vibration = max(vibration, 0)


        # Power factor
        power_factor = (
            0.95
            + np.random.normal(0, 0.02)
        )

        power_factor = np.clip(
            power_factor,
            0.80,
            1.00
        )


        # Add record
        data.append({
            "timestamp": time_stamp,
            "transformer_id": transformer_id,
            "voltage_kv": round(voltage, 2),
            "current_a": round(current, 2),
            "load_percent": round(load, 2),
            "temperature_c": round(temperature, 2),
            "oil_temperature_c": round(oil_temperature, 2),
            "vibration_mm_s": round(vibration, 2),
            "power_factor": round(power_factor, 3)
        })


# -----------------------------------------
# CREATE DATAFRAME
# -----------------------------------------

df = pd.DataFrame(data)


# -----------------------------------------
# SAVE DATA
# -----------------------------------------

df.to_csv(
    "C:/Users/MteshaAP/Documents/PAMC_Visualisation_POC/Data/historical_telemetry.csv",
    index=False
)


print("Historical data generated successfully!")
print()
print(f"Number of records: {len(df)}")
print()
print("First 5 records:")
print(df.head())