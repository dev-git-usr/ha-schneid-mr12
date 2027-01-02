from __future__ import annotations

import voluptuous as vol

from homeassistant import config_entries
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import callback

try:
    from homeassistant.helpers.selector import SerialPortSelector
except ImportError:
    SerialPortSelector = None

from .const import (
    CONF_ADDRESS,
    CONF_BAUDRATE,
    CONF_DUMMY_MODE,
    CONF_NAME,
    CONF_PORT,
    CONF_TRACE_LEVEL,
    DEFAULT_ADDRESS,
    DEFAULT_BAUDRATE,
    DOMAIN,
    TRACE_LEVEL_ERROR,
    TRACE_LEVELS,
)


def serial_port_selector():
    if SerialPortSelector is not None:
        return SerialPortSelector()
    return str


class SchneidMR12ConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 3

    async def async_step_user(self, user_input=None):
        errors = {}
        if user_input is not None:
            name = str(user_input.get(CONF_NAME, "")).strip() or "SCHNEID MR12"
            user_input[CONF_NAME] = name
            port = str(user_input.get(CONF_PORT, "")).strip()
            user_input[CONF_PORT] = port
            if not user_input.get(CONF_DUMMY_MODE) and not port:
                errors["base"] = "serial_port_required"
            else:
                return self.async_create_entry(title=name, data=user_input)

        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema(
                {
                    vol.Optional(CONF_NAME, default="SCHNEID MR12"): str,
                    vol.Optional(CONF_DUMMY_MODE, default=False): bool,
                    vol.Optional(
                        CONF_PORT,
                        default="",
                    ): serial_port_selector(),
                    vol.Optional(CONF_ADDRESS, default=DEFAULT_ADDRESS): vol.All(
                        vol.Coerce(int),
                        vol.Range(min=0, max=999),
                    ),
                    vol.Optional(CONF_BAUDRATE, default=DEFAULT_BAUDRATE): vol.In(
                        [38400]
                    ),
                    vol.Optional(CONF_TRACE_LEVEL, default=TRACE_LEVEL_ERROR): vol.In(
                        TRACE_LEVELS
                    ),
                }
            ),
            errors=errors,
        )

    @staticmethod
    @callback
    def async_get_options_flow(
        config_entry: ConfigEntry,
    ) -> "SchneidMR12OptionsFlow":
        return SchneidMR12OptionsFlow()


class SchneidMR12OptionsFlow(config_entries.OptionsFlowWithReload):
    async def async_step_init(self, user_input=None):
        errors = {}
        if user_input is not None:
            name = str(user_input.get(CONF_NAME, "")).strip()
            if not name:
                name = "SCHNEID MR12"
            user_input[CONF_NAME] = name
            port = str(user_input.get(CONF_PORT, "")).strip()
            user_input[CONF_PORT] = port
            if not user_input.get(CONF_DUMMY_MODE) and not port:
                errors["base"] = "serial_port_required"
            else:
                return self.async_create_entry(title="", data=user_input)

        current = self.config_entry.options.get(
            CONF_DUMMY_MODE,
            self.config_entry.data.get(CONF_DUMMY_MODE, False),
        )
        current_name = self.config_entry.options.get(
            CONF_NAME,
            self.config_entry.data.get(CONF_NAME, self.config_entry.title),
        )
        current_name = str(current_name).strip() or "SCHNEID MR12"
        current_port = self.config_entry.options.get(
            CONF_PORT,
            self.config_entry.data.get(CONF_PORT, ""),
        )
        current_address = self.config_entry.options.get(
            CONF_ADDRESS,
            self.config_entry.data.get(CONF_ADDRESS, DEFAULT_ADDRESS),
        )
        current_trace_level = self.config_entry.options.get(
            CONF_TRACE_LEVEL,
            self.config_entry.data.get(CONF_TRACE_LEVEL, TRACE_LEVEL_ERROR),
        )

        return self.async_show_form(
            step_id="init",
            data_schema=vol.Schema(
                {
                    vol.Optional(CONF_NAME, default=current_name): str,
                    vol.Optional(CONF_DUMMY_MODE, default=current): bool,
                    vol.Optional(
                        CONF_PORT,
                        default=str(current_port),
                    ): serial_port_selector(),
                    vol.Optional(CONF_ADDRESS, default=current_address): vol.All(
                        vol.Coerce(int),
                        vol.Range(min=0, max=999),
                    ),
                    vol.Optional(
                        CONF_TRACE_LEVEL,
                        default=current_trace_level,
                    ): vol.In(TRACE_LEVELS),
                }
            ),
            errors=errors,
        )
     