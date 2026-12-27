from __future__ import annotations

from homeassistant.components.select import SelectEntity
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import CONF_NAME, CONF_PORT, DOMAIN
from .mr12_serial import OPERATION_MODES


async def async_setup_entry(hass, entry, async_add_entities):
    entry_data = hass.data[DOMAIN][entry.entry_id]
    coordinator = entry_data["coordinator"]
    mode_client = entry_data["mode_client"]
    async_add_entities(
        [MR12OperatingModeSelect(coordinator, entry, mode_client)]
    )


class MR12OperatingModeSelect(CoordinatorEntity, SelectEntity):
    _attr_icon = "mdi:state-machine"

    def __init__(self, coordinator, entry, mode_client) -> None:
        super().__init__(coordinator)
        self._mode_client = mode_client
        self._selected_option = None
        self._attr_name = "MR12 operating mode"
        self._attr_unique_id = f"{entry.entry_id}_operating_mode"
        self._attr_options = list(OPERATION_MODES.values())
        entry_name = entry.options.get(
            CONF_NAME,
            entry.data.get(CONF_NAME, entry.title),
        )
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)},
            name=str(entry_name).strip() or "SCHNEID MR12",
            manufacturer="SCHNEID",
            model="MR12",
        )

    @property
    def available(self) -> bool:
        return super().available and self._mode_client is not None

    @property
    def options(self) -> list[str]:
        return self._attr_options

    @property
    def current_option(self) -> str | None:
        if self._selected_option in self.options:
            return self._selected_option
        state = self.coordinator.data.get("operating_state")
        observed_state = state.get("state") if state else None
        return observed_state if observed_state in self.options else None

    async def async_select_option(self, option: str) -> None:
        mode = next(
            (value for value, label in OPERATION_MODES.items() if label == option),
            None,
        )
        if mode is None:
            raise HomeAssistantError(f"Unsupported MR12 operating mode: {option}")
        if self._mode_client is None:
            raise HomeAssistantError(
                f"Configure {CONF_PORT} before switching the operating mode"
            )

        try:
            await self.hass.async_add_executor_job(
                self._mode_client.set_operation_mode,
                mode,
            )
        except (OSError, TimeoutError, ValueError) as err:
            raise HomeAssistantError(
                f"Unable to switch MR12 operating mode: {err}"
            ) from err

        self._selected_option = option
        self.async_write_ha_state()
