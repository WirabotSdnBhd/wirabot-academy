#!/usr/bin/env python3
"""Launch the Duckbert web control page on Windows.

The upstream control scripts were written on macOS/Linux and discover boards
with glob('/dev/ttyACM*') / glob('/dev/cu.usbmodem*'). That finds nothing on
Windows, and the reconnect loop would then fall back to Wi-Fi instead of
reopening the USB port. This wrapper replaces board discovery with pyserial's
COM-port enumeration before importing the upstream web bridge, so both the
first connection and reconnects work when the ESP32-C3 resets and returns under
a new COM number.
"""
from __future__ import annotations

import argparse
import re
import socket
import sys
from pathlib import Path


def port_sort_key(device):
    """Natural order so COM2 sorts before COM10."""
    return [int(part) if part.isdigit() else part.lower() for part in re.split(r"(\d+)", device)]


def windows_board_ports():
    """Return likely robot ports, newest enumeration order."""
    try:
        from serial.tools import list_ports
    except Exception:
        return []

    ports = list(list_ports.comports())
    espressif = [p.device for p in ports if p.vid == 0x303A]

    known_words = (
        "usb serial",
        "usb jtag",
        "jtag/serial",
        "cp210",
        "ch340",
        "silicon labs",
        "espressif",
    )
    known = []
    for port in ports:
        text = ((port.description or "") + " " + (port.manufacturer or "") + " " + (port.product or "")).lower()
        if any(word in text for word in known_words):
            known.append(port.device)

    # Prefer Espressif native USB, then known USB-serial bridges. If neither is
    # present, fall back to any non-Bluetooth COM port so a forced --port can
    # still reconnect after the board resets under a new COM number.
    if espressif or known:
        return sorted(set(espressif or known), key=port_sort_key)
    return sorted(
        {p.device for p in ports if "bluetooth" not in ((p.description or "") + " " + (p.manufacturer or "")).lower()},
        key=port_sort_key,
    )


def free_port():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", required=True, help="course install root")
    parser.add_argument("--port", default=None, help="force a COM port, e.g. COM5")
    parser.add_argument("--usb", action="store_true", help="USB only (no Wi-Fi fallback)")
    parser.add_argument("--wifi", default=None, metavar="URL", help="Wi-Fi bridge URL, e.g. tcp://duckbert.local:2323")
    parser.add_argument("--http", type=int, default=0, help="local web port (0 = choose a free one)")
    parser.add_argument("--no-open", action="store_true", help="do not open a browser automatically")
    args = parser.parse_args()

    if args.usb and args.wifi:
        parser.error("--usb and --wifi are mutually exclusive")

    root = Path(args.root).resolve()
    control = root / "duckbert" / "control"
    if not (control / "duckbert_web.py").is_file():
        print(f"control folder not found: {control}")
        return 2

    sys.path.insert(0, str(control))

    # Patch board discovery before duckbert_web imports board_ports by value.
    import duckbert_console
    duckbert_console.board_ports = windows_board_ports

    import duckbert_web

    web_args = ["duckbert_web.py"]
    if args.wifi:
        web_args += ["--wifi", args.wifi]
    else:
        if args.usb:
            web_args.append("--usb")
        if args.port:
            web_args += ["--port", args.port]
    web_args += ["--http", str(args.http or free_port())]
    if args.no_open:
        web_args.append("--no-open")

    ports = windows_board_ports()
    if ports:
        print("USB robot port(s): " + ", ".join(ports))
    elif not args.wifi:
        print("No USB robot found yet - plug it in, or close this and choose the Wi-Fi option.")
    print("Starting the Lab 1 control page. Keep this window open.")

    sys.argv = web_args
    duckbert_web.main()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
