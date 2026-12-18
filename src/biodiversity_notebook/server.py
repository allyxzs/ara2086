"""Local HTTP server for ARA 2086 (127.0.0.1 only)."""
import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from .core import DEMO, analyze
from .web import PAGE
PORT = 20860

class Handler(BaseHTTPRequestHandler):
    def _send(self, code, body, ctype="application/json"):
        raw = body if isinstance(body, bytes) else body.encode("utf-8")
        self.send_response(code); self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(raw))); self.end_headers()
        self.wfile.write(raw)
    def do_GET(self):
        if self.path == "/":
            self._send(200, PAGE, "text/html; charset=utf-8")
        elif self.path == "/api/health":
            self._send(200, json.dumps({"ok": True, "agente": "ara2086", "porta": PORT}))
        elif self.path == "/api/demo":
            self._send(200, json.dumps(analyze(DEMO)))
        else:
            self._send(404, json.dumps({"error": "not found"}))
    def do_POST(self):
        if self.path != "/api/notebook":
            self._send(404, json.dumps({"error": "not found"})); return
        try:
            length = int(self.headers.get("Content-Length") or 0)
            payload = json.loads(self.rfile.read(length) or b"{}")
            self._send(200, json.dumps(analyze(payload["records"])))
        except Exception as exc:
            self._send(400, json.dumps({"error": str(exc)}))
    def log_message(self, *args):
        pass

def serve(port=PORT):
    print(f"ARA 2086 at http://127.0.0.1:{port}")
    HTTPServer(("127.0.0.1", port), Handler).serve_forever()
