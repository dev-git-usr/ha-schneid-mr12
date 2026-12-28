from __future__ import annotations

from datetime import time


def get_dummy_data() -> dict:
    timeslots = [
        {"start": time(5, 30), "end": time(9, 30)},
        {"start": time(16, 30), "end": time(22, 30)},
        {"start": time(0, 0), "end": time(0, 0)},
    ]

    return {
        "Boilerladetemperatur?": 54.0,
        "Boilderladezeiten": timeslots,
        **{
            f"Heizzeiten Heizkreis {circuit_number}": {
                day: timeslots
                for day in (
                    "Monday",
                    "Tuesday",
                    "Wednesday",
                    "Thursday",
                    "Friday",
                    "Saturday",
                    "Sunday",
                )
            }
            for circuit_number in range(1, 8)
        },
        "Anpassung_Tag_alle": 0.0,
        "Anpassung_Nacht_alle": -2.0,
        "Anpassung_Tag_1": 0.0,
        "Anpassung_Nacht_1": -2.0,
        "outside_temperature": 5.1,
        "primary_return_temperature": 29.6,
        "secondary_flow_temperature": 33.8,
        "secondary_return_temperature": 29.6,
        "secondary_flow_setpoint_temperature": 34.3,
        "primary_return_temperature_max": 35.0,
        "state_operationmode": "Automatik",
        "Buffer_on_upper_temperature": 55.0,
        "Buffer_off_lower_temperature": 48.0,
        "speed_FPD_load_pump": 65,
        "speed_solar_pump": 40,
        "Valve_open": 3.0,
        "Software_version": 120,
        "Software_version2": 1,
        "Serviceebene": 1,
        "Hours_Minutes": time(19, 56),
        "Day": 27,
        "Month": 12,
        "Year": 26,
        "HK_Module": 7,
        "Releaseinfo": 1,
        "outside_temperature_mean": 4.8,
        "outside_temperature_mean_longterm": 6.2,
        "heat_meter_energy": 40145.0,
        "heat_meter_volume": 893950,
        "heat_meter_power": 1800,
        "heat_meter_serialnumber": 11309,
        "heat_meter_flow": 31,
        "heat_meter_return_temperature": 29.42,
        "heat_meter_flow_temperature": 80.1,
        "heat_meter_spread_temperature": 50.68,
        "operating_state": {
            "raw_value": 3,
            "state": "Automatik",
        },
        "basemodules": {
            "B": {
                "flow_temperature": 31.7,
                "flow_setpoint_temperature": 32.3,
                "room_setpoint_temperature": 21.0,
                "room_temperature": 20.5,
                "potentiometer_remotecontrol": 50,
                "state_pump": "ein",
                "state_mode": "Heizen",
                "state_mixer": "Steht",
            },
            "C": {
                "zirkulationszeiten": timeslots,
                "storage_upper": 54.2,
                "storage_lower": 48.0,
                "flow_setpoint_temperature": 50.0,
                "state_mode": "Heizen",
                "state_pump": "ein",
                "flow_temperature": 49.5,
                "circulation_temperature": 45.0,
                "state_circulation_pump": "aus",
            },
            "D": {
                "storage_upper": 54.2,
                "storage_lower": 48.0,
                "flow_setpoint_temperature": 50.0,
                "state_mode": "Heizen",
                "state_pump": "ein",
                "flow_temperature": 49.5,
                "circulation_temperature": 45.0,
                "state_circulation_pump": "aus",
            },
        },
        "heatingcircuits": {
            str(circuit_number): {
                "flow_temperature": 31.7,
                "flow_setpoint_temperature": 32.3,
                "room_setpoint_temperature": 21.0,
                "room_temperature": 20.5,
                "potentiometer_remotecontrol": 50,
                "state_pump": "ein",
                "state_mode": "Heizen",
                "state_mixer": "Steht",
            }
            for circuit_number in range(1, 8)
        },
    }
