Scenarios = {
    "normal": {
        "description": "Normal transformer",
        "load_change": 0,
        "tempreture_change":0,
        "vibration change": 0,
        "voltag_change": 0
    },
    "overload": {
        "description": "Transformer overloading",
        "load_change": 25,
        "tempreture_change":10,
        "vibration change": 0.5,
        "voltag_change": 0
    },
    "thermal": {
        "description": "Abnormal tempreture rise",
        "load_change": 0,
        "tempreture_change":25,
        "vibration change": 0,
        "voltag_change": 0
    },
    "vibration": {
        "description": "Incrased vibration",
        "load_change": 0,
        "tempreture_change":0,
        "vibration change": 4,
        "voltag_change": 0
    },
    "voltage": {
        "description": "Voltage unstable",
        "load_change": 0,
        "tempreture_change":0,
        "vibration change": 0,
        "voltag_change": 15
    },
}