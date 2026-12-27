from __future__ import annotations

from homeassistant.components.sensor import SensorDeviceClass, SensorEntity
from homeassistant.const import UnitOfTemperature
from homeassistant.helpers.update_coordinator import (
    CoordinatorEntity,
    DataUpdateCoordinator,
)
from homeassistant.helpers.device_registry import DeviceInfo

from .const import CONF_NAME, DOMAIN


async def async_setup_entry(hass, entry, async_add_entities):
    coordinator = hass.data[DOMAIN][entry.entry_id]["coordinator"]
    entities = [
        MR12BaseSensor_Temperature(coordinator, entry, "outside_temperature", "MR12 outside temperature", "outside_temperature"),
        MR12BaseSensor_Temperature(coordinator, entry, "primary_return_temperature","MR12 primary return temperature","primary_return_temperature"),
        MR12BaseSensor_Temperature(coordinator, entry, "secondary_flow_temperature", "MR12 secondary flow temperature", "secondary_flow_temperature"),
        MR12BaseSensor_Temperature(coordinator, entry, "secondary_return_temperature","MR12 secondary return temperature","secondary_return_temperature"),
        MR12BaseSensor_Temperature(coordinator, entry, "secondary_flow_setpoint_temperature","MR12 secondary flow setpoint","secondary_flow_setpoint_temperature"),

        MR12BaseSensor_Temperature(coordinator, entry, "heat_meter_flow_temperature","MR12 heat meter flow temperature","heat_meter_flow_temperature"),
        MR12BaseSensor_Temperature(coordinator, entry, "heat_meter_return_temperature","MR12 heat meter return temperature", "heat_meter_return_temperature"),
        MR12BaseSensor_Temperature(coordinator, entry, "heat_meter_spread","MR12 heat meter spread","heat_meter_spread_temperature"),

        MR12HeatMeterPowerSensor(coordinator, entry),
        MR12HeatMeterFlowSensor(coordinator, entry),
        MR12HeatMeterEnergySensor(coordinator, entry),
        MR12HeatMeterVolumeSensor(coordinator, entry),
        MR12HeatMeterSerialnumberSensor(coordinator, entry),

        # MR12StorageTemperatureSensor(coordinator, entry),
        # MR12OperatingStateSensor(coordinator, entry),
        # MR12ErrorCountSensor(coordinator, entry),
        # MR12PrimaryValvePositionSensor(coordinator, entry),
        # MR12PrimaryFlowSensor(coordinator, entry),

        
        # MR12StorageSetpointSensor(coordinator, entry),
        # MR12BoilerChargeStatusSensor(coordinator, entry),
        # MR12CirculationPumpStatusSensor(coordinator, entry),
        # MR12HeatingCircuitFlowTemperatureSensor(coordinator, entry),
        # MR12HeatingCircuitSetpointSensor(coordinator, entry),
        # MR12HeatingCircuitPumpStatusSensor(coordinator, entry),
        # MR12HeatingCircuitStatusSensor(coordinator, entry),
        # MR12HeatingCircuitMixerStatusSensor(coordinator, entry),

    ]
#    entities.extend(
#        MR12ChannelTemperatureSensor(coordinator, entry, channel)
#        for channel in range(1, 7)
#    )
    async_add_entities(entities)


class MR12BaseSensor(CoordinatorEntity, SensorEntity):
    def __init__(
        self,
        coordinator: DataUpdateCoordinator,
        entry,
        key: str,
        name: str,
    ) -> None:
        super().__init__(coordinator)
        self._key = key
        self._attr_name = name
        self._attr_unique_id = f"{entry.entry_id}_{key}"
        entry_name = entry.options.get(
            CONF_NAME,
            entry.data.get(CONF_NAME, entry.title),
        )
        entry_name = str(entry_name).strip() or "SCHNEID MR12"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)},
            name=entry_name,
            manufacturer="SCHNEID",
            model="MR12",
        )

class MR12BaseSensor_Temperature(MR12BaseSensor):
    _attr_device_class = SensorDeviceClass.TEMPERATURE
    _attr_native_unit_of_measurement = UnitOfTemperature.CELSIUS

    def __init__(
        self,
        coordinator,
        entry,
        key: str,
        name: str,
        data_key: str,
    ) -> None:
        super().__init__(coordinator, entry, key, name)
        self._data_key = data_key

    @property
    def native_value(self):
        return self.coordinator.data.get(self._data_key)

class MR12HeatMeterPowerSensor(MR12BaseSensor):
    _attr_native_unit_of_measurement = "W"
    _attr_icon = "mdi:flash"

    def __init__(self, coordinator, entry) -> None:
        super().__init__(
            coordinator,
            entry,
            "heat_meter_power",
            "MR12 heat meter power",
        )

    @property
    def native_value(self):
        return self.coordinator.data.get("heat_meter_power")

class MR12HeatMeterFlowSensor(MR12BaseSensor):
    _attr_native_unit_of_measurement = "l/h"
    _attr_icon = "mdi:waves-arrow-right"

    def __init__(self, coordinator, entry) -> None:
        super().__init__(
            coordinator,
            entry,
            "heat_meter_flow",
            "MR12 heat meter flow",
        )

    @property
    def native_value(self):
        return self.coordinator.data.get("heat_meter_flow")

class MR12HeatMeterEnergySensor(MR12BaseSensor):
    _attr_native_unit_of_measurement = "kWh"
    _attr_icon = "mdi:counter"

    def __init__(self, coordinator, entry) -> None:
        super().__init__(
            coordinator,
            entry,
            "heat_meter_total_energy",
            "MR12 heat meter total energy",
        )

    @property
    def native_value(self):
        return self.coordinator.data.get("heat_meter_energy")

class MR12HeatMeterVolumeSensor(MR12BaseSensor):
    _attr_native_unit_of_measurement = "l"
    _attr_icon = "mdi:water"

    def __init__(self, coordinator, entry) -> None:
        super().__init__(
            coordinator,
            entry,
            "heat_meter_volume",
            "MR12 heat meter volume",
        )

    @property
    def native_value(self):
        return self.coordinator.data.get("heat_meter_volume")

class MR12HeatMeterSerialnumberSensor(MR12BaseSensor):
    _attr_icon = "mdi:factory"

    def __init__(self, coordinator, entry) -> None:
        super().__init__(
            coordinator,
            entry,
            "heat_meter_serialnumber",
            "MR12 heat meter serialnumber",
        )

    @property
    def native_value(self):
        return self.coordinator.data.get("heat_meter_serialnumber")
    
# class MR12StorageTemperatureSensor(MR12BaseSensor):
#     _attr_device_class = SensorDeviceClass.TEMPERATURE
#     _attr_native_unit_of_measurement = UnitOfTemperature.CELSIUS

#     def __init__(self, coordinator, entry) -> None:
#         super().__init__(
#             coordinator, entry, "storage_temperature_1", "MR12 storage temperature 1"
#         )

#     @property
#     def native_value(self):
#         return self.coordinator.data.get("storage1_c")





# class MR12OperatingStateSensor(MR12BaseSensor):
#     def __init__(self, coordinator, entry) -> None:
#         super().__init__(coordinator, entry, "operating_state", "MR12 operating state")

#     @property
#     def native_value(self):
#         state = self.coordinator.data.get("operating_state")
#         return state.get("state") if state else None


# class MR12ErrorCountSensor(MR12BaseSensor):
#     def __init__(self, coordinator, entry) -> None:
#         super().__init__(coordinator, entry, "error_count", "MR12 error count")

#     @property
#     def native_value(self):
#         return len(self.coordinator.data.get("error_codes", []))





# class MR12PrimaryValvePositionSensor(MR12BaseSensor):
#     _attr_native_unit_of_measurement = "%"
#     _attr_icon = "mdi:valve"

#     def __init__(self, coordinator, entry) -> None:
#         super().__init__(
#             coordinator,
#             entry,
#             "primary_valve_position",
#             "MR12 primary valve position",
#         )

#     @property
#     def native_value(self):
#         return self.coordinator.data.get("primary_valve_percent")


# class MR12PrimaryFlowSensor(MR12BaseSensor):
#     _attr_native_unit_of_measurement = "l/h"
#     _attr_icon = "mdi:water-pump"

#     def __init__(self, coordinator, entry) -> None:
#         super().__init__(coordinator, entry, "primary_flow", "MR12 primary flow")

#     @property
#     def native_value(self):
#         return self.coordinator.data.get("primary_flow_l_h")





# class MR12StorageSetpointSensor(MR12TemperatureDataSensor):
#     def __init__(self, coordinator, entry) -> None:
#         super().__init__(
#             coordinator,
#             entry,
#             "storage_setpoint",
#             "MR12 storage setpoint",
#             "storage_setpoint_c",
#         )


# class MR12BoilerChargeStatusSensor(MR12BaseSensor):
#     _attr_icon = "mdi:pump"

#     def __init__(self, coordinator, entry) -> None:
#         super().__init__(
#             coordinator,
#             entry,
#             "boiler_charge_status",
#             "MR12 boiler charge status",
#         )

#     @property
#     def native_value(self):
#         return self.coordinator.data.get("boiler_charge_status")


# class MR12CirculationPumpStatusSensor(MR12BaseSensor):
#     _attr_icon = "mdi:pump"

#     def __init__(self, coordinator, entry) -> None:
#         super().__init__(
#             coordinator,
#             entry,
#             "circulation_pump_status",
#             "MR12 circulation pump status",
#         )

#     @property
#     def native_value(self):
#         return self.coordinator.data.get("circulation_pump_status")


# class MR12HeatingCircuitFlowTemperatureSensor(MR12TemperatureDataSensor):
#     def __init__(self, coordinator, entry) -> None:
#         super().__init__(
#             coordinator,
#             entry,
#             "heating_circuit_1_flow_temperature",
#             "MR12 heating circuit 1 flow temperature",
#             "heating_circuit_1_flow_c",
#         )


# class MR12HeatingCircuitSetpointSensor(MR12TemperatureDataSensor):
#     def __init__(self, coordinator, entry) -> None:
#         super().__init__(
#             coordinator,
#             entry,
#             "heating_circuit_1_setpoint",
#             "MR12 heating circuit 1 setpoint",
#             "heating_circuit_1_setpoint_c",
#         )


# class MR12HeatingCircuitPumpStatusSensor(MR12BaseSensor):
#     _attr_icon = "mdi:pump"

#     def __init__(self, coordinator, entry) -> None:
#         super().__init__(
#             coordinator,
#             entry,
#             "heating_circuit_1_pump_status",
#             "MR12 heating circuit 1 pump status",
#         )

#     @property
#     def native_value(self):
#         return self.coordinator.data.get("heating_circuit_1_pump_status")


# class MR12HeatingCircuitStatusSensor(MR12BaseSensor):
#     def __init__(self, coordinator, entry) -> None:
#         super().__init__(
#             coordinator,
#             entry,
#             "heating_circuit_1_status",
#             "MR12 heating circuit 1 status",
#         )

#     @property
#     def native_value(self):
#         return self.coordinator.data.get("heating_circuit_1_status")


# class MR12HeatingCircuitMixerStatusSensor(MR12BaseSensor):
#     _attr_icon = "mdi:valve"

#     def __init__(self, coordinator, entry) -> None:
#         super().__init__(
#             coordinator,
#             entry,
#             "heating_circuit_1_mixer_status",
#             "MR12 heating circuit 1 mixer status",
#         )

#     @property
#     def native_value(self):
#         return self.coordinator.data.get("heating_circuit_1_mixer_status")



