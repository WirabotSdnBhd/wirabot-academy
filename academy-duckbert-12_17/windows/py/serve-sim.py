#!/usr/bin/env python3
"""Serve the built Duckbert browser simulator without Node.js or internet.

The simulator uses threaded WebAssembly, so the browser needs
SharedArrayBuffer and cross-origin isolation. This server adds the same
COOP/COEP headers that the GitHub Pages deployment and `npm run serve` use.
"""
from __future__ import annotations

import argparse
import functools
import mimetypes
import threading
import webbrowser
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

mimetypes.add_type("application/wasm", ".wasm")
mimetypes.add_type("text/javascript", ".mjs")
mimetypes.add_type("application/octet-stream", ".data")
mimetypes.add_type("model/gltf-binary", ".glb")
mimetypes.add_type("model/gltf+json", ".gltf")
mimetypes.add_type("model/stl", ".stl")
mimetypes.add_type("application/json", ".json")


class SimHandler(SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header("Cross-Origin-Opener-Policy", "same-origin")
        self.send_header("Cross-Origin-Embedder-Policy", "require-corp")
        self.send_header("Cross-Origin-Resource-Policy", "cross-origin")
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def log_message(self, fmt, *args):
        # Keep the console readable; a 404 still prints.
        if args and str(args[1]).startswith("4"):
            super().log_message(fmt, *args)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", required=True, help="course install root")
    parser.add_argument("--port", type=int, default=8768)
    parser.add_argument("--bind", default="127.0.0.1")
    parser.add_argument("--no-open", action="store_true")
    args = parser.parse_args()

    dist = Path(args.root).resolve() / "duckbert" / "dist"
    if not (dist / "index.html").is_file():
        print(f"simulator build not found: {dist}")
        return 2

    handler = functools.partial(SimHandler, directory=str(dist))
    try:
        server = ThreadingHTTPServer((args.bind, args.port), handler)
    except OSError:
        server = ThreadingHTTPServer((args.bind, 0), handler)

    port = server.server_address[1]
    url = f"http://{args.bind}:{port}/"
    print(f"Serving {dist}")
    print(f"Open {url}")
    print("Press Ctrl+C to stop.")

    if not args.no_open:
        threading.Timer(0.8, lambda: webbrowser.open(url)).start()

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
