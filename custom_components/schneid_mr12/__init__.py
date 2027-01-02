from __future__ import annotations

from datetime import timedelta
import logging
from pathlib import Path
from datetime import time as datetime_time

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator
import homeassistant.helpers.config_validation as cv
import voluptuous as vol

from .const import (
    CONF_ADDRESS,
    CONF_BAUDRATE,
    CONF_DUMMY_MODE,
    CONF_NAME,
    CONF_PORT,
    CONF_TRACE_LEVEL,
    DOMAIN,
    PLATFORMS,
    DEFAULT_ADDRESS,
    DEFAULT_BAUDRATE,
    TRACE_LEVEL_DEBUG,
    TRACE_LEVEL_ERROR,
)
from .dummy import get_dummy_data
from .mr12_serial import MR12SerialClient

_LOGGER = logging.getLogger(__name__)

CARD_URL = "/schneid_mr12/schneid-mr12-hydraulics.js?v=0.1.31"

SET_TIMESLOTS_SERVICE = "set_timeslots"

TIMESLOT_SCHEMA = vol.Schema(
    {
        vol.Required("start"): cv.string,
        vol.Required("end"): cv.string,
    }
)

SET_TIMESLOTS_SERVICE_SCHEMA = vol.Schema(
    {
        vol.Required("entity_id"): cv.entity_id,
        vol.Required("slots"): vol.All(
            [TIMESLOT_SCHEMA],
            vol.Length(min=1, max=3),
        ),
        vol.Optional("day"): vol.All(vol.Coerce(int), vol.Range(min=0, max=6)),
    }
)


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


def parse_timeslot_time(value: str) -> datetime_time:
    try:
        hour_text, minute_text = str(value).strip().split(":")
        hour = int(hour_text)
        minute = int(minute_text)
    except (AttributeError, TypeError, ValueError) as exc:
        raise ValueError("Time values must use HH:MM format") from exc
    if not 0 <= hour <= 23 or not 0 <= minute <= 59:
        raise ValueError("Time values must be between 00:00 and 23:59")
    return datetime_time(hour, minute)


def register_schedule_services(hass: HomeAssistant) -> None:
    if hass.services.has_service(DOMAIN, SET_TIMESLOTS_SERVICE):
        return

    async def async_set_timeslots(call) -> None:
        entity_id = call.data["entity_id"]
        state = hass.states.get(entity_id)
        if state is None:
            raise HomeAssistantError(f"Entity {entity_id} is not available")

        attributes = state.attributes
        if attributes.get("schedule_type") != "timeslots":
            raise HomeAssistantError(f"{entity_id} is not a timeslot schedule")

        entry_id = attributes.get("entry_id")
        if not entry_id:
            raise HomeAssistantError(f"{entity_id} has no integration entry")
        entry_data = hass.data.get(DOMAIN, {}).get(entry_id)
        if not entry_data:
            raise HomeAssistantError(f"No integration data found for {entity_id}")

        slots = call.data["slots"]
        normalized = []
        for slot in slots:
            start = parse_timeslot_time(slot["start"])
            end = parse_timeslot_time(slot["end"])
            normalized.append(
                {
                    "start": start.strftime("%H:%M"),
                    "end": end.strftime("%H:%M"),
                }
            )

        parameter_index = int(attributes.get("parameter_index", 468))
        module_key = attributes.get("module_key")
        schedule_id = attributes.get("schedule_id")
        data_key = attributes.get("data_key")
        coordinator = entry_data["coordinator"]
        day = call.data.get("day")
        days = attributes.get("days")
        day_name = days[day] if isinstance(days, list) and day is not None and 0 <= day < len(days) else None

        if entry_data.get("dummy_mode"):
            updated_slots = [
                {
                    "start": parse_timeslot_time(slot["start"]),
                    "end": parse_timeslot_time(slot["end"]),
                }
                for slot in normalized
            ]
            while len(updated_slots) < 3:
                updated_slots.append(
                    {"start": datetime_time(0, 0), "end": datetime_time(0, 0)}
                )
            if module_key:
                base_modules = coordinator.data.setdefault("basemodules", {})
                module = base_modules.setdefault(str(module_key), {})
                module[schedule_id] = updated_slots
            elif data_key and day_name:
                week = coordinator.data.setdefault(data_key, {})
                week[day_name] = updated_slots
            else:
                coordinator.data[data_key or schedule_id] = updated_slots
            coordinator.async_set_updated_data(coordinator.data)
            return

        client = entry_data.get("client")
        if client is None:
            raise HomeAssistantError(
                f"Configure the serial port before editing {entity_id}"
            )
        try:
            await hass.async_add_executor_job(
                client.set_timeslots,
                parameter_index + ((day or 0) * 12),
                normalized,
            )
            await coordinator.async_request_refresh()
        except (OSError, TimeoutError, ValueError) as err:
            raise HomeAssistantError(
                f"Unable to update timeslots for {entity_id}: {err}"
            ) from err

    hass.services.async_register(
        DOMAIN,
        SET_TIMESLOTS_SERVICE,
        async_set_timeslots,
        schema=SET_TIMESLOTS_SERVICE_SCHEMA,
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
    register_schedule_services(hass)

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
    trace_level = entry.options.get(
        CONF_TRACE_LEVEL,
        entry.data.get(CONF_TRACE_LEVEL, TRACE_LEVEL_ERROR),
    )
    _LOGGER.setLevel(
        logging.DEBUG if trace_level == TRACE_LEVEL_DEBUG else logging.ERROR
    )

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
            trace_level=trace_level,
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
        "dummy_mode": dummy_mode,
    }
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    unloaded = True
    for platform in PLATFORMS:
        if not await hass.config_entries.async_forward_entry_unload(entry, platform):
            unloaded = False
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
