"""Local preview server for public/ (http://localhost:8765/...).

Same as `python -m http.server 8765`, but every response says Cache-Control: no-store.
Plain http.server sends no cache header, so Chrome guesses a lifetime from Last-Modified and
can show an older copy of a page we just rebuilt (seen 2026-12-03: the partner page opened with
last version's pill spacing). Netlify already revalidates HTML on every visit, so this only
matters locally.

/api/<name> runs netlify/functions/<name>.mjs with node (scripts/run_netlify_fn.mjs), like
Netlify does for a function whose config.path is /api/<name>. A POST anywhere else (the Netlify
form submissions) gets a plain 200, since there is no Netlify Forms locally.

Run from anywhere:  python3 scripts/serve_preview.py [port]
"""
import json
import subprocess
import sys
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
ROOT = BASE / "public"
FUNCS = BASE / "netlify" / "functions"
RUNNER = BASE / "scripts" / "run_netlify_fn.mjs"


class NoStore(SimpleHTTPRequestHandler):
    def do_GET(self):
        if self.path.startswith("/api/"):
            return self.function()
        return super().do_GET()

    def do_POST(self):
        self.send_response(200)
        self.send_header("Content-Length", "0")
        self.end_headers()

    def function(self):
        name = self.path[5:].split("?")[0]
        fn = FUNCS / f"{name}.mjs"
        if not name.replace("-", "").isalnum() or not fn.exists():
            return self.send_error(404)
        url = f"http://localhost:{self.server.server_port}{self.path}"
        run = subprocess.run(["node", str(RUNNER), str(fn), url], capture_output=True, text=True, timeout=60)
        if run.returncode:
            sys.stderr.write(run.stderr)
            return self.send_error(500)
        res = json.loads(run.stdout)
        body = res["body"].encode()
        self.send_response(res["status"])
        for k, v in res["headers"].items():
            if k.lower() not in ("cache-control", "content-length"):
                self.send_header(k, v)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def translate_path(self, path):
        # /partners -> partners.html, like Netlify's pretty URLs
        fs = super().translate_path(path)
        p = Path(fs)
        if not p.exists() and not p.suffix and p.with_suffix(".html").exists():
            return str(p.with_suffix(".html"))
        return fs

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8765
    ThreadingHTTPServer(("", port), partial(NoStore, directory=str(ROOT))).serve_forever()
