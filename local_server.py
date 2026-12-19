"""Loopback-only JSON server and optional, operator-configured chat adapter."""
import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.error import URLError
from urllib.parse import urlsplit
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parent


def configured():
    return bool(os.getenv("AI_CHAT_URL") and os.getenv("AI_MODEL"))


def generate(messages):
    """The owner supplies the exact chat-completions URL and model ID."""
    url = os.environ["AI_CHAT_URL"]
    parts = urlsplit(url)
    if parts.scheme != "https" and not (
        parts.scheme == "http" and parts.hostname in {"localhost", "127.0.0.1", "::1"}
    ):
        raise ValueError("Configure an HTTPS model URL or a loopback HTTP endpoint.")
    headers = {"Content-Type": "application/json"}
    if key := os.getenv("AI_API_KEY"):
        headers["Authorization"] = "Bearer " + key
    body = json.dumps({"model": os.environ["AI_MODEL"], "messages": messages}).encode()
    try:
        with urlopen(Request(url, data=body, headers=headers), timeout=35) as response:
            result = json.loads(response.read(1_000_000))["choices"][0]["message"]["content"]
        if isinstance(result, str) and result.strip():
            return result.strip()[:16000]
    except (URLError, OSError, KeyError, IndexError, ValueError, TypeError):
        pass
    raise ValueError("The model did not return a reply. Check your settings or use local mode.")


def serve(handle, port):
    class Web(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass  # Don't log user input.

        def send_body(self, code, data, mime="application/json"):
            if mime == "application/json":
                data = json.dumps(data, allow_nan=False).encode()
            self.send_response(code)
            self.send_header("Content-Type", mime + "; charset=utf-8")
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Content-Security-Policy",
                             "default-src 'self'; frame-ancestors 'none'; object-src 'none'; base-uri 'none'")
            self.end_headers()
            self.wfile.write(data)

        def allowed(self):
            host = self.headers.get("Host", "")
            origin = self.headers.get("Origin", "http://" + host)
            return (host in {f"127.0.0.1:{port}", f"localhost:{port}"}
                    and origin == "http://" + host)

        def do_GET(self):
            if not self.allowed():
                return self.send_body(403, {})
            if self.path == "/settings":
                return self.send_body(200, {"configured": configured()})
            files = {"/": ("index.html", "text/html"), "/app.js": ("app.js", "text/javascript"),
                     "/style.css": ("style.css", "text/css")}
            if self.path not in files:
                return self.send_body(404, {})
            name, mime = files[self.path]
            self.send_body(200, (ROOT / name).read_bytes(), mime)

        def do_POST(self):
            if not self.allowed() or self.path != "/api":
                return self.send_body(403, {})
            try:
                size = int(self.headers.get("Content-Length", "0"))
                if not 0 < size <= 2_100_000 or self.headers.get_content_type() != "application/json":
                    raise ValueError("Expected a JSON request up to 2 MB.")
                payload = json.loads(self.rfile.read(size))
                if not isinstance(payload, dict):
                    raise ValueError("Expected a JSON object.")
                self.send_body(200, handle(payload))
            except (ValueError, RecursionError) as exc:
                self.send_body(400, {"error": str(exc)[:200]})
            except Exception:
                self.send_body(500, {"error": "Unable to process this request."})

    with ThreadingHTTPServer(("127.0.0.1", port), Web) as server:
        print(f"Open http://127.0.0.1:{port} in your browser", flush=True)
        server.serve_forever()
