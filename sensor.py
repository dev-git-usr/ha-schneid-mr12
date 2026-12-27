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
        MR12BaseSensor_Temperature(coordinator, entry, "outside_temperature", "outside temperature", "outside_temperature"),
        MR12BaseSensor_Temperature(coordinator, entry, "primary_return_temperature","primary return temperature","primary_return_temperature"),
        MR12BaseSensor_Temperature(coordinator, entry, "secondary_flow_temperature", "secondary flow temperature","secondary_flow_temperature"),
        MR12BaseSensor_Temperature(coordinator, entry, "secondary_return_temperature","secondary return temperature","secondary_return_temperature"),
        MR12BaseSensor_Temperature(coordinator, entry, "secondary_flow_setpoint_temperature","secondary flow setpoint","secondary_flow_setpoint_temperature"),

        MR12BaseSensor_Temperature(coordinator, entry, "heat_meter_flow_temperature","heat meter flow temperature","heat_meter_flow_temperature"),
        MR12BaseSensor_Temperature(coordinator, entry, "heat_meter_return_temperature","heat meter return temperature", "heat_meter_return_temperature"),
        MR12BaseSensor_Temperature(coordinator, entry, "heat_meter_spread","heat meter spread","heat_meter_spread_temperature"),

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

    ]
    heating_circuits = coordinator.data.get("heatingcircuits") or {}
    for circuit_key in sorted(
        heating_circuits,
        key=lambda value: int(value) if str(value).isdigit() else 999,
    ):
        if not str(circuit_key).isdigit():
            continue
        circuit_number = int(circuit_key)
        entities.extend(
            [
                MR12HeatingCircuitTemperatureSensor(
                    coordinator,
                    entry,
                    circuit_number,
                    "flow_temperature",
                    "flow temperature",
                ),
                MR12HeatingCircuitTemperatureSensor(
                    coordinator,
                    entry,
                    circuit_number,
                    "flow_setpoint_temperature",
                    "flow setpoint",
                ),
                MR12HeatingCircuitTemperatureSensor(
                    coordinator,
                    entry,
                    circuit_number,
                    "room_setpoint_temperature",
                    "room setpoint",
                ),
                MR12HeatingCircuitTemperatureSensor(
                    coordinator,
                    entry,
                    circuit_number,
                    "room_temperature",
                    "room temperature",
                ),
                MR12HeatingCircuitPercentSensor(
                    coordinator,
                    entry,
                    circuit_number,
                    "potentiometer_remotecontrol",
                    "potentiometer remote control",
                ),
                MR12HeatingCircuitStatusSensor(
                    coordinator,
                    entry,
                    circuit_number,
                    "state_pump",
                    "pump status",
                    "mdi:pump",
                ),
                MR12HeatingCircuitStatusSensor(
                    coordinator,
                    entry,
                    circuit_number,
                    "state_mode",
                    "status",
                    "mdi:radiator",
                ),
                MR12HeatingCircuitStatusSensor(
                    coordinator,
                    entry,
                    circuit_number,
                    "state_mixer",
                    "mixer status",
                    "mdi:valve",
                ),
            ]
        )

    base_modules = coordinator.data.get("basemodules") or {}
    temperature_keys = {
        "flow_temperature",
        "flow_setpoint_temperature",
        "room_setpoint_temperature",
        "room_temperature",
        "storage_upper",
        "storage_lower",
        "circulation_temperature",
    }
    for module_key in sorted(base_modules):
        module_data = base_modules.get(module_key) or {}
        for data_key in sorted(module_data):
            if data_key in temperature_keys:
                entity = MR12BaseModuleTemperatureSensor(
                    coordinator,
                    entry,
                    str(module_key),
                    data_key,
                )
            elif data_key == "potentiometer_remotecontrol":
                entity = MR12BaseModulePercentSensor(
                    coordinator,
                    entry,
                    str(module_key),
                    data_key,
                )
            else:
                entity = MR12BaseModuleStatusSensor(
                    coordinator,
                    entry,
                    str(module_key),
                    data_key,
                )
            entities.append(entity)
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
            "heat meter power",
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
            "heat meter flow",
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
            "heat meter total energy",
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
            "heat meter volume",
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
            "heat meter serialnumber",
        )

    @property
    def native_value(self):
        return self.coordinator.data.get("heat_meter_serialnumber")


class MR12HeatingCircuitSensor(MR12BaseSensor):
    def __init__(
        self,
        coordinator,
        entry,
        circuit_number: int,
        data_key: str,
        name_suffix: str,
    ) -> None:
        key = f"heating_circuit_{circuit_number}_{data_key}"
        super().__init__(
            coordinator,
            entry,
            key,
            f"heating circuit {circuit_number} {name_suffix}",
        )
        self._circuit_number = str(circuit_number)
        self._data_key = data_key
        self._attr_unique_id = (
            f"{entry.entry_id}_heating_circuit_{circuit_number}_{data_key}"
        )

        entry_name = entry.options.get(
            CONF_NAME,
            entry.data.get(CONF_NAME, entry.title),
        )
        entry_name = str(entry_name).strip() or "SCHNEID MR12"
        self._attr_device_info = DeviceInfo(
            identifiers={
                (
                    DOMAIN,
                    f"{entry.entry_id}_heating_circuit_{circuit_number}",
                )
            },
            name=f"{entry_name} Heizkreis {circuit_number}",
            manufacturer="SCHNEID",
            model="MR12 Heizkreis",
            via_device=(DOMAIN, entry.entry_id),
        )

    @property
    def native_value(self):
        heating_circuits = self.coordinator.data.get("heatingcircuits") or {}
        circuit = heating_circuits.get(self._circuit_number, {})
        return circuit.get(self._data_key)


class MR12HeatingCircuitTemperatureSensor(MR12HeatingCircuitSensor):
    _attr_device_class = SensorDeviceClass.TEMPERATURE
    _attr_native_unit_of_measurement = UnitOfTemperature.CELSIUS


class MR12HeatingCircuitPercentSensor(MR12HeatingCircuitSensor):
    _attr_native_unit_of_measurement = "%"
    _attr_icon = "mdi:tune"


class MR12HeatingCircuitStatusSensor(MR12HeatingCircuitSensor):
    def __init__(
        self,
        coordinator,
        entry,
        circuit_number: int,
        data_key: str,
        name_suffix: str,
        icon: str,
    ) -> None:
        super().__init__(
            coordinator,
            entry,
            circuit_number,
            data_key,
            name_suffix,
        )
        self._attr_icon = icon


class MR12BaseModuleSensor(MR12BaseSensor):
    def __init__(
        self,
        coordinator,
        entry,
        module_key: str,
        data_key: str,
    ) -> None:
        module_key = str(module_key)
        name_suffix = data_key.replace("_", " ")
        key = f"basemodule_{module_key.lower()}_{data_key}"
        super().__init__(
            coordinator,
            entry,
            key,
            name_suffix,
        )
        self._module_key = module_key
        self._data_key = data_key
        self._attr_unique_id = (
            f"{entry.entry_id}_basemodule_{module_key.lower()}_{data_key}"
        )

        entry_name = entry.options.get(
            CONF_NAME,
            entry.data.get(CONF_NAME, entry.title),
        )
        entry_name = str(entry_name).strip() or "SCHNEID MR12"
        self._attr_device_info = DeviceInfo(
            identifiers={
                (
                    DOMAIN,
                    f"{entry.entry_id}_basemodule_{module_key.lower()}",
                )
            },
            name=f"{entry_name} Basismodul {module_key}",
            manufacturer="SCHNEID",
            model="MR12 Basismodul",
            via_device=(DOMAIN, entry.entry_id),
        )

    @property
    def native_value(self):
        base_modules = self.coordinator.data.get("basemodules") or {}
        module = base_modules.get(self._module_key, {})
        value = module.get(self._data_key)
        if isinstance(value, (dict, list)):
            return str(value)
        return value


class MR12BaseModuleTemperatureSensor(MR12BaseModuleSensor):
    _attr_device_class = SensorDeviceClass.TEMPERATURE
    _attr_native_unit_of_measurement = UnitOfTemperature.CELSIUS


class MR12BaseModulePercentSensor(MR12BaseModuleSensor):
    _attr_native_unit_of_measurement = "%"
    _attr_icon = "mdi:tune"


class MR12BaseModuleStatusSensor(MR12BaseModuleSensor):
    def __init__(
        self,
        coordinator,
        entry,
        module_key: str,
        data_key: str,
    ) -> None:
        super().__init__(coordinator, entry, module_key, data_key)
        if data_key.startswith("state_pump"):
            self._attr_icon = "mdi:pump"
        elif data_key.startswith("state_circulation_pump"):
            self._attr_icon = "mdi:pump"
        elif data_key == "state_mode":
            self._attr_icon = "mdi:radiator"
        elif data_key == "state_mixer":
            self._attr_icon = "mdi:valve"
        elif data_key == "zirkulationszeiten":
            self._attr_icon = "mdi:clock-outline"
    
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



