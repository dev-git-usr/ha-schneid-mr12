from __future__ import annotations

from datetime import timedelta
import logging
from pathlib import Path

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator

from .const import (
    CONF_ADDRESS,
    CONF_BAUDRATE,
    CONF_DUMMY_MODE,
    CONF_NAME,
    CONF_PORT,
    DOMAIN,
    DEFAULT_ADDRESS,
    DEFAULT_BAUDRATE,
)
from .dummy import get_dummy_data
from .mr12_serial import MR12SerialClient

_LOGGER = logging.getLogger(__name__)

CARD_URL = "/schneid_mr12/schneid-mr12-hydraulics.js?v=0.1.22"


def register_frontend_resource(hass: HomeAssistant) -> None:
    domain_data = hass.data.setdefault(DOMAIN, {})
    if domain_data.get("_frontend_registered"):
        return

    try:
        from homeassistant.components.frontend import add_extra_js_url

        add_extra_js_url(hass, CARD_URL)
        domain_data["_frontend_registered"] = True
        _LOGGER.info("Registered SCHNEID MR12 custom card as frontend module")
    except (AttributeError, KeyError, ImportError) as err:
        _LOGGER.warning(
            "Unable to register SCHNEID MR12 custom card frontend module: %s",
            err,
        )


async def async_setup(hass: HomeAssistant, config: dict) -> bool:
    static_dir = Path(__file__).parent / "www"
    domain_data = hass.data.setdefault(DOMAIN, {})

    if not domain_data.get("_static_registered"):
        try:
            from homeassistant.components.http import StaticPathConfig

            await hass.http.async_register_static_paths(
                [
                    StaticPathConfig(
                        "/schneid_mr12",
                        str(static_dir),
                        False,
                    )
                ]
            )
        except (AttributeError, ImportError):
            hass.http.register_static_path(
                "/schneid_mr12",
                str(static_dir),
                cache_headers=False,
            )

        domain_data["_static_registered"] = True
        _LOGGER.info("Registered SCHNEID MR12 Lovelace resources at /schneid_mr12")

    register_frontend_resource(hass)

    return True


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    register_frontend_resource(hass)
    entry_name = entry.options.get(
        CONF_NAME,
        entry.data.get(CONF_NAME, entry.title),
    )
    entry_name = str(entry_name).strip() or "SCHNEID MR12"
    if entry.title != entry_name:
        hass.config_entries.async_update_entry(entry, title=entry_name)
    hass.data.setdefault(DOMAIN, {})[entry.entry_id] = {"name": entry_name}

    dummy_mode = entry.options.get(
        CONF_DUMMY_MODE,
        entry.data.get(CONF_DUMMY_MODE, False),
    )
    client = None
    mode_client = None

    if not dummy_mode:
        port = entry.options.get(
            CONF_PORT,
            entry.data.get(CONF_PORT, ""),
        )
        if not port:
            raise ValueError("SERIAL port is required when dummy mode is disabled")
        baudrate = entry.options.get(
            CONF_BAUDRATE,
            entry.data.get(CONF_BAUDRATE, DEFAULT_BAUDRATE),
        )
        address = entry.options.get(
            CONF_ADDRESS,
            entry.data.get(CONF_ADDRESS, DEFAULT_ADDRESS),
        )
        client = MR12SerialClient(
            port=port,
            baudrate=baudrate,
            address=address,
            timeout=0.2,
        )
        mode_client = client

    async def update_data():
        if dummy_mode:
            return get_dummy_data()
        if client is not None and not client.is_connected:
            await hass.async_add_executor_job(client.connect)
        return await hass.async_add_executor_job(client.read_data)

    coordinator = DataUpdateCoordinator(
        hass,
        _LOGGER,
        name="SCHNEID MR12",
        update_method=update_data,
        update_interval=timedelta(seconds=30),
    )
    await coordinator.async_config_entry_first_refresh()
    hass.data.setdefault(DOMAIN, {})[entry.entry_id] = {
        "coordinator": coordinator,
        "client": client,
        "mode_client": mode_client,
        "name": entry_name,
    }
    await hass.config_entries.async_forward_entry_setups(
        entry,
        ["sensor", "select"],
    )
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    unloaded = await hass.config_entries.async_forward_entry_unload(
        entry,
        ["sensor", "select"],
    )
    if unloaded:
        entry_data = hass.data[DOMAIN].pop(entry.entry_id)
        client = entry_data["client"]
        if client is not None:
            await hass.async_add_executor_job(client.disconnect)

        domain_data = hass.data[DOMAIN]
        remaining_entries = [
            value
            for key, value in domain_data.items()
            if not key.startswith("_")
        ]
        if not remaining_entries:
            try:
                from homeassistant.components.frontend import remove_extra_js_url

                remove_extra_js_url(hass, CARD_URL)
            except (AttributeError, ImportError):
                pass
            domain_data["_frontend_registered"] = False
    return unloaded
