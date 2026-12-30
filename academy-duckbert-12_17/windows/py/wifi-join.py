#!/usr/bin/env python3
"""Join a Duckbert to Wi-Fi over USB on Windows.

The upstream wifi_join.py only discovers /dev/* boards. This wrapper chooses a
Windows COM port with pyserial and then delegates to the upstream script, which
prompts for the network name and hidden password and sends them over USB. The
password is never written to disk by this wrapper.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path


def port_sort_key(device):
    """Natural order so COM2 sorts before COM10."""
    return [int(part) if part.isdigit() else part.lower() for part in re.split(r"(\d+)", device)]


def board_ports():
    """Return (ports, used_generic_fallback)."""
    from serial.tools import list_ports

    ports = list(list_ports.comports())
    espressif = [p.device for p in ports if p.vid == 0x303A]
    known_words = ("usb serial", "usb jtag", "jtag/serial", "cp210", "ch340", "silicon labs", "espressif")
    known = []
    for port in ports:
        text = ((port.description or "") + " " + (port.manufacturer or "") + " " + (port.product or "")).lower()
        if any(word in text for word in known_words):
            known.append(port.device)
    if espressif or known:
        return sorted(set(espressif or known), key=port_sort_key), False
    generic = sorted(
        {p.device for p in ports if "bluetooth" not in ((p.description or "") + " " + (p.manufacturer or "")).lower()},
        key=port_sort_key,
    )
    return generic, True


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", required=True, help="course install root")
    parser.add_argument("--port", default=None, help="force a COM port, e.g. COM5")
    args = parser.parse_args()

    root = Path(args.root).resolve()
    control = root / "duckbert" / "control"
    if not (control / "wifi_join.py").is_file():
        print(f"wifi_join.py not found under {control}")
        return 2

    ports, guessed = board_ports()
    port = args.port or (ports[0] if ports else None)
    if guessed and port and not args.port:
        print(
            f"WARNING: no Espressif/USB-serial robot found; falling back to generic COM port {port}. "
            "If this is the wrong device, close other serial programs and try again."
        )
    if ports:
        print("USB robot port(s): " + ", ".join(ports))
    if not port:
        print("No USB robot found. Plug the robot in with a data cable and try again.")
        return 2

    sys.path.insert(0, str(control))
    import wifi_join

    sys.argv = ["wifi_join.py", "--port", port]
    wifi_join.main()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
