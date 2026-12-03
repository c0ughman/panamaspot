"""Local preview server for public/ (http://localhost:8765/...).

Same as `python -m http.server 8765`, but every response says Cache-Control: no-store.
Plain http.server sends no cache header, so Chrome guesses a lifetime from Last-Modified and
can show an older copy of a page we just rebuilt (seen 2026-12-03: the partner page opened with
last version's pill spacing). Netlify already revalidates HTML on every visit, so this only
matters locally.

Run from anywhere:  python3 scripts/serve_preview.py [port]
"""
import sys
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "public"


class NoStore(SimpleHTTPRequestHandler):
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
