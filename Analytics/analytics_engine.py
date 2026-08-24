def calculate_temperature_score(temperature):
    """
    Calculate a synthetic temperature health score.
    """

    if temperature <= 70:
        return 100

    elif temperature <= 80:
        return 90

    elif temperature <= 90:
        return 70

    elif temperature <= 100:
        return 40

    else:
        return 10


def calculate_load_score(load):
    """
    Calculate a synthetic loading health score.
    """

    if load <= 70:
        return 100

    elif load <= 80:
        return 90

    elif load <= 90:
        return 70

    elif load <= 100:
        return 40

    else:
        return 10


def calculate_vibration_score(vibration):
    """
    Calculate a synthetic vibration health score.
    """

    if vibration <= 2:
        return 100

    elif vibration <= 3:
        return 80

    elif vibration <= 4:
        return 60

    elif vibration <= 5:
        return 40

    else:
        return 10


def calculate_voltage_score(voltage, nominal_voltage):
    """
    Calculate a synthetic voltage health score.
    """

    deviation = abs(voltage - nominal_voltage)

    percentage_deviation = (
        deviation / nominal_voltage
    ) * 100


    if percentage_deviation <= 2:
        return 100

    elif percentage_deviation <= 5:
        return 85

    elif percentage_deviation <= 8:
        return 60

    elif percentage_deviation <= 12:
        return 40

    else:
        return 10


def calculate_health_index(
    temperature_score,
    load_score,
    vibration_score,
    voltage_score
):
    """
    Calculate overall synthetic Health Index.
    """

    health_index = (

        temperature_score * 0.35

        + load_score * 0.25

        + vibration_score * 0.20

        + voltage_score * 0.20

    )

    return round(health_index, 2)


def determine_condition(health_index):

    if health_index >= 80:
        return "NORMAL"

    elif health_index >= 60:
        return "Look Into It"

    else:
        return "CRITICAL"