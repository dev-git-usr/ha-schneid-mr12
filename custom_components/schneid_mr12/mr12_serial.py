from __future__ import annotations

import argparse
import json
import logging
from pathlib import Path
import pprint
import sys
import time
from datetime import datetime

if not __package__:
    module_dir = str(Path(__file__).resolve().parent)
    workspace_root = str(Path(__file__).resolve().parents[2])
    sys.path[:] = [
        entry
        for entry in sys.path
        if Path(entry or ".").resolve() != Path(module_dir)
    ]
    if workspace_root not in sys.path:
        sys.path.insert(0, workspace_root)

ADDRESS = 1
FRAME_LENGTH = 1208
BAUDRATE = 38400
UNAVAILABLE = 0x7FFE
OPERATION_MODE_PARAMETER = 215

OPERATION_MODES = {
    0: "Aus",
    1: "Absenkung",
    2: "Nur Heizung",
    3: "Automatik",
    4: "Nur Boiler",
    5: "Partymodus",
    6: "Wartung",
}

OPERATION_STATES = {
    0: "Aus",
    1: "Ein",
    2: "Rücklaufbegrenzung",
    3: "Leistungsbegrenzung",
    4: "Handbetrieb",
}

CIRCUIT_STATES = {
    0: "Aus/FS",
    1: "Heizen",
    2: "Restwärme",
    3: "Absenkung",
    4: "WW-Nachrang",
    5: "Frostschutz",
    6: "Sperre",
    7: "Handbetrieb",
    8: "Ausheizen",
    9: "0-10V Vorgabe",
    10: "Kühlen",
}

MIXER_STATES = {
    0: "Steht",
    1: "Auf",
    2: "Zu",
}

_LOGGER = logging.getLogger(__name__)

TRACE_LEVEL_DEBUG = "debug"
TRACE_LEVEL_ERROR = "error"


def xor_checksum(data: bytes | bytearray) -> int:
    result = 0
    for byte in data:
        result ^= byte
    return result & 0xFF


def build_request(address: int, subcommand: str) -> bytes:
    if subcommand not in ("S", "L"):
        raise ValueError("Subcommand must be S or L")
    if not 0 <= address <= 999:
        raise ValueError("Address must be in the range 0..999")

    return bytes(
        (
            0x50,
            (address >> 8) & 0xFF,
            address & 0xFF,
            ord(subcommand),
            0x01,
            0x01,
            0x00,
            0x00,
            0x50,
            0xAF,
        )
    )


def build_s_request(address: int = ADDRESS) -> bytes:
    return build_request(address, "S")


def build_l_request(address: int = ADDRESS) -> bytes:
    return build_request(address, "L")


def build_set_value_request(address: int, parameter: int, value: int) -> bytes:
    if not 0 <= address <= 0xFFFF:
        raise ValueError("Address must be in the range 0..65535")
    if not 0 <= parameter <= 0xFFFF:
        raise ValueError("Parameter must be in the range 0..65535")
    if not -0x8000 <= value <= 0xFFFF:
        raise ValueError("Value must fit into a signed/unsigned 16-bit field")

    value16 = value & 0xFFFF
    frame = bytearray(
        (
            ord("S"),
            (address >> 8) & 0xFF,
            address & 0xFF,
            ord("V"),
            parameter & 0xFF,
            (parameter >> 8) & 0xFF,
            value16 & 0xFF,
            (value16 >> 8) & 0xFF,
        )
    )
    checksum = xor_checksum(frame)
    frame.extend((checksum, checksum ^ 0xFF))
    return bytes(frame)


def build_operation_mode_request(address: int, mode: int) -> bytes:
    if mode not in OPERATION_MODES:
        raise ValueError(f"Operating mode must be one of {sorted(OPERATION_MODES)}")
    return build_set_value_request(address, OPERATION_MODE_PARAMETER, mode)

def _load_serialx():
    try:
        import serialx
    except ImportError as exc:
        raise RuntimeError(
            "serialx ist nicht installiert. "
            "Installiere die Abhaengigkeiten mit: pip install -r requirements.txt"
        ) from exc
    return serialx


class MR12SerialClient:
    def __init__(
        self,
        port: str,
        baudrate: int = BAUDRATE,
        address: int = ADDRESS,
        timeout: float = 0.2,
        trace_level: str = TRACE_LEVEL_ERROR,
    ) -> None:
        if not 0 <= address <= 999:
            raise ValueError("Address must be in the range 0..999")
        self.port = port
        self.baudrate = baudrate
        self.address = address
        self.timeout = timeout
        self.trace_level = trace_level.lower() if isinstance(trace_level, str) else TRACE_LEVEL_ERROR
        if self.trace_level not in (TRACE_LEVEL_DEBUG, TRACE_LEVEL_ERROR):
            self.trace_level = TRACE_LEVEL_ERROR
        _LOGGER.setLevel(logging.DEBUG if self.trace_level == TRACE_LEVEL_DEBUG else logging.ERROR)
        self.serial: serialx.BaseSerial | None = None

    @property
    def is_connected(self) -> bool:
        return self.serial is not None and self.serial.is_open

    def connect(self) -> None:
        if self.is_connected:
            return
        serialx = _load_serialx()
        ser = serialx.serial_for_url(
            self.port,
            baudrate=self.baudrate,
            byte_size=8,
            parity=serialx.Parity.NONE,
            stopbits=serialx.StopBits.ONE,
            timeout=self.timeout,
        )
        ser.open()
        self.serial = ser

    def disconnect(self) -> None:
        if self.serial is not None:
            self.serial.close()
            self.serial = None

    def __enter__(self) -> "MR12SerialClient":
        self.connect()
        return self

    def __exit__(self, exc_type, exc, tb) -> None:
        self.disconnect()

    def _require_serial(self) -> serialx.BaseSerial:
        if not self.is_connected:
            raise RuntimeError("MR12 serial port is not connected")
        assert self.serial is not None
        return self.serial

    def receive_frame(self, subcommand: str, timeout: float) -> bytes | None:
        if subcommand not in ("S", "L"):
            raise ValueError("Subcommand must be S or L")

        ser = self._require_serial()
        marker = bytes(
            (
                0x41,
                (self.address >> 8) & 0xFF,
                self.address & 0xFF,
                ord(subcommand),
            )
        )
        data = bytearray()
        deadline = time.monotonic() + timeout
        idle_deadline = time.monotonic() + 0.5

        while time.monotonic() < deadline:
            chunk = ser.read(256)
            if chunk:
                data.extend(chunk)
                if self.trace_level == TRACE_LEVEL_DEBUG:
                    _LOGGER.debug("RX raw: %s", bytes(chunk).hex(" ").upper())
                idle_deadline = time.monotonic() + 0.5
            elif data and time.monotonic() >= idle_deadline:
                break

        start = data.find(marker)
        if start < 0:
            _LOGGER.error("No valid MR12 frame received (subcommand %s)", subcommand)
            return None
        end = start + FRAME_LENGTH
        if end > len(data):
            _LOGGER.error("Invalid MR12 frame length: %s", data[start:].hex(" ").upper())
            return None

        frame = bytes(data[start:end])
        if self.trace_level == TRACE_LEVEL_DEBUG:
            _LOGGER.debug("RX frame: %s", frame.hex(" ").upper())
        checksum = xor_checksum(frame[:1206])
        if frame[1206] != checksum or frame[1207] != (checksum ^ 0xFF):
            _LOGGER.error("Invalid MR12 frame checksum")
            return None
        return frame

    def read_frames(self) -> tuple[bytes | None, bytes | None]:
        ser = self._require_serial()
        s_frame = None
        l_frame = None

        for subcommand, request in (
            ("S", build_s_request(self.address)),
            ("L", build_l_request(self.address)),
        ):
            ser.reset_read_buffer()
            if self.trace_level == TRACE_LEVEL_DEBUG:
                _LOGGER.debug("TX raw: %s", request.hex(" ").upper())
            ser.write(request)
            ser.flush()
            frame = self.receive_frame(subcommand, timeout=5.0)
            if subcommand == "S":
                s_frame = frame
            else:
                l_frame = frame
        return s_frame, l_frame

    def set_operation_mode(self, mode: int, response_timeout: float = 5.0) -> bytes:
        ser = self._require_serial()
        request = build_operation_mode_request(self.address, mode)
        ser.reset_read_buffer()
        ser.reset_write_buffer()
        if self.trace_level == TRACE_LEVEL_DEBUG:
            _LOGGER.debug("TX raw: %s", request.hex(" ").upper())
        ser.write(request)
        ser.flush()
        frame = self.receive_frame("S", timeout=response_timeout)
        if frame is None:
            raise TimeoutError("No valid S acknowledgement received")
        return frame

    @staticmethod
    def _timeslot_to_hhmm(value: str) -> int:
        if not isinstance(value, str):
            raise ValueError("Time values must use HH:MM format")
        parts = value.strip().split(":")
        if len(parts) != 2:
            raise ValueError("Time values must use HH:MM format")
        try:
            hour = int(parts[0])
            minute = int(parts[1])
        except ValueError as exc:
            raise ValueError("Time values must use HH:MM format") from exc
        if not 0 <= hour <= 23 or not 0 <= minute <= 59:
            raise ValueError("Time values must be between 00:00 and 23:59")
        return (hour * 100) + minute

    def set_timeslots(
        self,
        start_parameter: int,
        slots: list[dict],
        response_timeout: float = 5.0,
    ) -> None:
        if not 0 <= start_parameter <= 0xFFFF:
            raise ValueError("Start parameter must be between 0 and 65535")
        if not isinstance(slots, list) or not 1 <= len(slots) <= 3:
            raise ValueError("Between 1 and 3 timeslots are supported")

        normalized = []
        for slot in slots:
            if not isinstance(slot, dict) or "start" not in slot or "end" not in slot:
                raise ValueError("Each timeslot needs start and end values")
            start = self._timeslot_to_hhmm(slot["start"])
            end = self._timeslot_to_hhmm(slot["end"])
            normalized.append((start, end))

        while len(normalized) < 3:
            normalized.append((0, 0))

        ser = self._require_serial()
        for slot_index, (start, end) in enumerate(normalized):
            parameter = start_parameter + (slot_index * 4)
            for value in (start, end):
                request = build_set_value_request(
                    self.address,
                    parameter,
                    value,
                )
                ser.reset_read_buffer()
                ser.reset_write_buffer()
                if self.trace_level == TRACE_LEVEL_DEBUG:
                    _LOGGER.debug("TX raw: %s", request.hex(" ").upper())
                ser.write(request)
                ser.flush()
                frame = self.receive_frame("S", timeout=response_timeout)
                if frame is None:
                    raise TimeoutError("No valid S acknowledgement received")
                parameter += 2

    def read_data(self) -> dict:
        s_frame, l_frame = self.read_frames()
        raw_data = bytearray()
        raw_data[0:1200] = s_frame[6:1206] if s_frame is not None else [0] * 1200
        raw_data[1201:2401]= l_frame[6:1206] if l_frame is not None else [0] * 1200

        def read_integer(index: int, divider: int = 10, signed=True, endian="little") -> float | None:
            value = int.from_bytes(raw_data[index:index + 2], endian, signed=signed)
            return None if value == UNAVAILABLE else value / divider

        def read_uint8(index: int) -> int :
            value = raw_data[index]
            return value

        def read_uint32(index: int, divider: int = 10) -> float | None:
            value = int.from_bytes(raw_data[index:index + 4], "little", signed=False)
            return value / divider
        
        def read_boolean(index: int) -> str | None:
            value = raw_data[index]
            if value == UNAVAILABLE:
                return None
            if value == 0x00:
                return "aus"
            if value == 0x01:
                return "ein"
            return f"unbekannt ({value:#02x})"

        def read_hours_minutes(index: int) -> time:
            val = read_integer(index, divider= 1, signed=False, endian="little")
            return datetime.strptime(f"{int(val):04d}", "%H%M").time()

        def read_heating_times(index: int) -> dict:
            DAY_OF_WEEK = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
            heating_times = {}
            for i in range(7):
                start_index = index + i * 12
                heating_times[DAY_OF_WEEK[i]] = read_timeslot_array(start_index)
            return heating_times

        def read_timeslot_array(index: int, len: int = 3) -> list:
            timeslots = []
            for i in range(len):
                timeslots.append({
                                "start": read_hours_minutes(index + (i*4)),
                                "end": read_hours_minutes(index + 2 + (i*4))
                            })
            return timeslots

        def read_operationstate(index: int) -> dict | None:
            raw_mode = None if raw_data[index] == UNAVAILABLE else raw_data[index]
            if raw_mode is not None:
                return {
                    "raw_value": raw_mode,
                    "state": OPERATION_MODES.get(raw_mode, "unknown"),
                }
            return None

        def read_enum(index: int, states: dict[int, str]) -> str | None:
            value = raw_data[index]
            if value == UNAVAILABLE:
                return None
            return states.get(value, f"unbekannt ({value})")

        if self.trace_level == TRACE_LEVEL_DEBUG:
            _LOGGER.debug("RX processed raw data: %s", bytes(raw_data).hex(" ").upper())

        result: dict = {
            "Boilerladetemperatur?": read_integer(160, divider=1),
            "Boilderladezeiten": read_timeslot_array(444),
            "Heizzeiten Heizkreis 1":   read_heating_times(612),

            "Anpassung_Tag_alle": read_integer(426, divider=10,signed=True),
            "Anpassung_Nacht_alle": read_integer(428, divider=10,signed=True),
            "Anpassung_Nacht_1": read_integer(514, divider=10,signed=True),
            "Anpassung_Tag_1": read_integer(1600, divider=10,signed=True),

            "outside_temperature": read_integer(1200, divider=10),#
            "primary_return_temperature": read_integer(1202, divider=10),#
            "secondary_flow_temperature": read_integer(1204, divider=10),#
            "secondary_return_temperature": read_integer(1206, divider=10),#
            "secondary_flow_setpoint_temperature": read_integer(1208, divider=10),#
            "primary_return_temperature_max": read_integer(1210, divider=10),
            "state_operationmode": read_enum(1212, OPERATION_STATES),
            #Byte 1213: Status Übergabestation
            #scale unknown "bake_out_temperature": read_integer(1214, divider=10),
            #scale unknown "reference_temperature": read_integer(1216, divider=10),

            #Bytes 1232 ... 1329 -> Heizkreise 1...7
            "Buffer_on_upper_temperature": read_integer(1354, divider=10),
            "Buffer_off_lower_temperature": read_integer(1356, divider=10),
            #"speed_FPD_load_pump": read_uint8(1358),
            #"speed_solar_pump": read_uint8(1359),
            #byte 1360 Zubringpumpe ??
            "Valve_open": read_uint8(1361),
            #"Software_version": read_integer(1366,divider=1,signed=False),
            #"Software_version2": read_integer(1368,divider=1,signed=False),

            "Serviceebene": read_uint8(1367),

            "Hours_Minutes": read_hours_minutes(1369),
            "Day": read_uint8(1372),
            "Month": read_uint8(1373),
            "Year": read_uint8(1374),
            "HK_Module": read_uint8(1379),
            "Releaseinfo": read_uint8(1381),
            "outside_temperature_mean": read_integer(1382, divider=10, signed=True),
            "outside_temperature_mean_longterm": read_integer(1384, divider=10, signed=True),

            "heat_meter_energy": read_uint32(1387, divider=10),
            "heat_meter_volume": read_uint32(1391, divider=1),
            "heat_meter_power": read_uint32(1395, divider=1),
            #heat_meter_Stichtagszählerstand
            "heat_meter_serialnumber": int(read_uint32(1403, divider=1)),
            "heat_meter_flow": read_uint32(1407, divider=1),
            "heat_meter_return_temperature": read_integer(1419, divider=100, signed = True),
            "heat_meter_flow_temperature": read_integer(1421, divider=100, signed = True),
            "heat_meter_spread_temperature": read_integer(1423, divider=100, signed = True),
            "operating_state": read_operationstate(430),#
            #"primary_flow_temperature": read_integer(),

        } | {
            "basemodules": {
                "B": {
                    "flow_temperature": read_integer(1218, divider=10),
                    "flow_setpoint_temperature": read_integer(1220, divider=10),
                    "room_setpoint_temperature": read_integer(1222, divider=10),
                    "room_temperature": read_integer(1224, divider=10),
                    "potentiometer_remotecontrol": read_integer(1226, divider=10),
                    "state_pump": read_boolean(1228),
                    "state_mode": read_enum(1229, CIRCUIT_STATES),
                    "state_mixer": read_enum(1230, MIXER_STATES),
                },
                "C": {
                    "zirkulationszeiten": read_timeslot_array(468),
                    "storage_upper": read_integer(1330, divider=10),
                    "storage_lower": read_integer(1332, divider=10),
                    "flow_setpoint_temperature": read_integer(1334, divider=10),
                    "state_mode": read_enum(1336, CIRCUIT_STATES),
                    "state_pump": read_boolean(1337),
                    "flow_temperature": read_integer(1346, divider=10),
                    "circulation_temperature": read_integer(1350, divider=10),
                    "state_circulation_pump": read_boolean(1367),
                },
                "D": {
                    "storage_upper": read_integer(1338, divider=10),
                    "storage_lower": read_integer(1340, divider=10),
                    "flow_setpoint_temperature": read_integer(1342, divider=10),
                    "state_mode": read_enum(1344, CIRCUIT_STATES),
                    "state_pump": read_boolean(1345),
                    "flow_temperature": read_integer(1348, divider=10),
                    "circulation_temperature": read_integer(1352, divider=10),
                    "state_circulation_pump": read_boolean(1368),
                },
            },
            "heatingcircuits": {
                f"{i}": {
                    "flow_temperature": read_integer(1232 + ((i-1)*14),divider=10),
                    "flow_setpoint_temperature": read_integer(1234 + ((i-1)*14), divider=10),
                    "room_setpoint_temperature": read_integer(1236 + ((i-1)*14), divider=10),
                    "room_temperature": read_integer(1238 + ((i-1)*14),divider=10),
                    "potentiometer_remotecontrol": read_integer(1240 + ((i-1)*14), divider=10),
                    "state_pump": read_boolean(1242 + ((i-1)*14)),
                    "state_mode": read_enum(1243 + ((i-1)*14), CIRCUIT_STATES),
                    "state_mixer": read_enum(1244 + ((i-1)*14), MIXER_STATES),
                    #byte 1245 + ((i-1)*14) f"{i}_state_FBS":
                } for i in range(1,8)
            }
        }

        return result

def build_argument_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Lokaler MR12 COM-C Serial-Client (ohne Home Assistant)"
    )
    parser.add_argument(
        "--port",
        default="COM5",
        help="Serielle Schnittstelle oder serialx-URL (Standard: COM5)",
    )
    parser.add_argument("--baud", type=int, default=BAUDRATE)
    parser.add_argument("--address", type=int, default=ADDRESS)
    parser.add_argument("--timeout", type=float, default=0.2)

    parser.add_argument(
        "--watch",
        action="store_true",
        help="Mehrere Messungen ausführen statt nur einmal",
    )
    parser.add_argument(
        "--interval",
        type=float,
        default=5.0,
        help="Abfrageintervall im Watch-Modus in Sekunden (Standard: 5)",
    )
    parser.add_argument(
        "--set-mode",
        type=int,
        choices=sorted(OPERATION_MODES),
        metavar="{0,1,2,3,4,5,6}",
        help="Betriebsart einmal setzen und danach beenden",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Ausgabe als JSON statt Pretty-Print",
    )
    parser.add_argument(
        "--trace-level",
        choices=(TRACE_LEVEL_ERROR, TRACE_LEVEL_DEBUG),
        default=TRACE_LEVEL_ERROR,
        help="Trace-Level (Standard: error)",
    )
    return parser


def print_result(data: dict, json_output: bool) -> None:
    if json_output:
        print(json.dumps(data, ensure_ascii=False, sort_keys=True))
    else:
        pprint.pprint(data, sort_dicts=False)


def main(argv: list[str] | None = None) -> int:
    parser = build_argument_parser()
    args = parser.parse_args(argv)

    if args.interval < 0.1:
        parser.error("--interval muss mindestens 0.1 Sekunden betragen")
    if args.timeout <= 0:
        parser.error("--timeout muss groesser als 0 sein")
    if args.set_mode is not None and args.dummy:
        parser.error("--set-mode kann nicht zusammen mit --dummy verwendet werden")

    try:
        with MR12SerialClient(
            args.port,
            baudrate=args.baud,
            address=args.address,
            timeout=args.timeout,
            trace_level=args.trace_level,
        ) as mr12:
            if args.set_mode is not None:
                frame = mr12.set_operation_mode(args.set_mode)
                data = {
                    "mode": args.set_mode,
                    "state": OPERATION_MODES[args.set_mode],
                    "acknowledgement": frame.hex(" ").upper(),
                }
                print_result(data, args.json)
                return 0

            if not args.watch:
                print_result(mr12.read_data(), args.json)
                return 0

            print(
                f"MR12 Monitor: {args.port} @ {args.baud} 8N1, "
                f"Adresse {args.address}, Zyklus {args.interval:.1f} s",
                file=sys.stderr,
            )
            while True:
                print_result(mr12.read_data(), args.json)
                time.sleep(args.interval)
    except KeyboardInterrupt:
        return 0
    except (OSError, RuntimeError, TimeoutError) as exc:
        print(f"Fehler: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    SystemExit(main())