from __future__ import annotations


def get_dummy_data() -> dict:
    return {
        "outside_c": 5.1,
        "operating_state": {
            "raw_value": 3,
            "state": "Automatik",
        },
        "primary_return_c": 29.6,
        "secondary_flow_c": 33.8,
        "secondary_return_c": 29.6,
        "secondary_flow_setpoint_c": 34.3,
        "heating_circuit_1_flow_c": 31.7,
        "heating_circuit_1_setpoint_c": 32.3,
        "heating_circuit_1_mixer_status": "Steht",
        "heating_circuit_1_status": "Heizen",
        "storage1_c": 54.2,
        "storage_setpoint_c": 54.2,
        "heat_meter_energy_k_wh": 40145.0,
        "heat_meter_volume_l": 893950,
        "heat_meter_power_w": 1800,
        "heat_meter_flow_l_h": 31,
        "primary_flow_l_h": 31,
        "heat_meter_manufacturer_id": 11309,
        "heat_meter_flow_c": 80.1,
        "heat_meter_return_c": 29.42,
        "heat_meter_spread_c": 50.68,
        "heat_meter_flow_l_h": 31,
        "primary_valve_percent": 3,
        "boiler_charge_status": "aus",
        "circulation_pump_status": "aus",
        "heating_circuit_1_pump_status": "Heizen",
        "error_codes": [],
        "channels": {},
    }
