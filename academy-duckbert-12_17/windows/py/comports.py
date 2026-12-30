#!/usr/bin/env python3
"""List Windows COM ports as JSON for the course launchers."""
import json
import sys

try:
    from serial.tools import list_ports
except Exception as exc:  # pyserial is installed with the course kit
    # Keep stdout valid JSON for callers that parse it. An error object would
    # look like a COM-port record to them.
    print(f"comports.py: {exc}", file=sys.stderr)
    print("[]")
    raise SystemExit(0)

ports = []
for port in list_ports.comports():
    ports.append({
        "device": port.device,
        "description": port.description or "",
        "manufacturer": port.manufacturer or "",
        "product": port.product or "",
        "vid": port.vid,
        "pid": port.pid,
        "hwid": port.hwid or "",
    })
print(json.dumps(ports))
