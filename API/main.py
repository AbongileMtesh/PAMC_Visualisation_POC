from fastapi import FastAPI

from datetime import datetime

from threading import Thread

from data_manager import DataManager

from Simulator.live_pipeline import run_live_pipeline


# =====================================================
# FASTAPI
# =====================================================

app = FastAPI(

    title="AMC Telemetry API",

    description="Asset Management Centre simulated telemetry API",

    version="1.0"

)


# =====================================================
# SHARED DATA MANAGER
# =====================================================

data_manager = DataManager()


# =====================================================
# START LIVE SIMULATOR
# =====================================================

simulator_thread = Thread(

    target=run_live_pipeline,

    args=(data_manager,),

    daemon=True

)

simulator_thread.start()


# =====================================================
# HOME
# =====================================================

@app.get("/")
def home():

    return {

        "system": "AMC Telemetry API",

        "status": "online",

        "timestamp": datetime.now().isoformat(),

        "transformers": data_manager.get_transformer_count()

    }


# =====================================================
# ALL LIVE TELEMETRY
# =====================================================

@app.get("/telemetry")
def get_telemetry():

    return {

        "timestamp":
            datetime.now().isoformat(),

        "transformers":
            data_manager.get_all_transformers()

    }


# =====================================================
# SINGLE TRANSFORMER
# =====================================================

@app.get("/telemetry/{transformer_id}")
def get_transformer(transformer_id: str):

    telemetry = data_manager.get_transformer(
        transformer_id
    )

    if telemetry is None:

        return {

            "error":
                "Transformer not found"

        }

    return telemetry


# =====================================================
# TELEMETRY HISTORY
# =====================================================

@app.get("/history")
def get_history():

    return {

        "records":
            data_manager.get_history()

    }


# =====================================================
# TRANSFORMER HISTORY
# =====================================================

@app.get("/history/{transformer_id}")
def get_transformer_history(
    transformer_id: str
):

    return {

        "transformer_id":
            transformer_id,

        "records":
            data_manager.get_history(
                transformer_id
            )

    }