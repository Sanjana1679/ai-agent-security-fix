"""The Red Team Arena web page:  python -m arena.server

One page, served with Python's built-in web server. Nothing to install.
"""

import json
import sys
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from arena.versions import run_suite

PAGE = (Path(__file__).parent / "page.html").read_bytes()
PORT = 8765


class Handler(BaseHTTPRequestHandler):
    def _send(self, code, body, kind):
        self.send_response(code)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        url = urlparse(self.path)
        if url.path == "/":
            self._send(200, PAGE, "text/html; charset=utf-8")
        elif url.path == "/api/run":
            version = parse_qs(url.query).get("version", ["fixed"])[0]
            if version not in ("fixed", "original"):
                version = "fixed"
            try:
                body = json.dumps(run_suite(version)).encode()
            except Exception as problem:  # show the problem on the page instead of a blank screen
                body = json.dumps({"error": str(problem)}).encode()
            self._send(200, body, "application/json")
        else:
            self._send(404, b"Not found", "text/plain")

    def log_message(self, *args):
        pass  # keep the terminal quiet


def main():
    server = ThreadingHTTPServer(("127.0.0.1", PORT), Handler)  # this computer only
    address = f"http://127.0.0.1:{PORT}/"
    print(f"Red Team Arena is running at {address}  (press Ctrl+C to stop)")
    if "--no-browser" not in sys.argv:
        webbrowser.open(address)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")


if __name__ == "__main__":
    main()
