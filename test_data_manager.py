from data_manager import DataManager


# =====================================================
# CREATE DATA MANAGER
# =====================================================

manager = DataManager()


# =====================================================
# SIMULATED TRANSFORMER DATA
# =====================================================

transformer_1 = {

    "timestamp": "2026-08-19T19:45:00",

    "load_percent": 65.2,

    "temperature_c": 72.4,

    "vibration_mm_s": 1.52,

    "voltage_kv": 275.3,

    "current_a": 326.4,

    "power_factor": 0.96

}


transformer_2 = {

    "timestamp": "2026-08-19T19:45:00",

    "load_percent": 84.7,

    "temperature_c": 87.2,

    "vibration_mm_s": 2.81,

    "voltage_kv": 274.1,

    "current_a": 423.5,

    "power_factor": 0.94

}


# =====================================================
# STORE DATA
# =====================================================

manager.update_transformer(
    "TRF-001",
    transformer_1
)


manager.update_transformer(
    "TRF-002",
    transformer_2
)


# =====================================================
# TEST ONE TRANSFORMER
# =====================================================

print()
print("----------------------------------------")
print("       DATA MANAGER TEST")
print("----------------------------------------")
print()

print("TRF-001:")

print(
    manager.get_transformer("TRF-001")
)


# =====================================================
# TEST ALL TRANSFORMERS
# =====================================================

print()

print("All transformers:")

print(
    manager.get_all_transformers()
)


# =====================================================
# TEST COUNT
# =====================================================

print()

print(
    "Transformer count:",
    manager.get_transformer_count()
)