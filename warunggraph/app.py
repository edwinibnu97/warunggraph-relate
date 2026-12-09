"""WarungGraph web UI — zero-dependency (Python stdlib only).

Serves the single-page UI and a tiny JSON API on top of the same
persistent Relate store (data/warung.rl) the CLI uses:

    python3 -m warunggraph.app        # http://localhost:8000

    GET  /api/stats                  headline counts + total debt
    GET  /api/ask?q=...              plain-language question -> Cypher answer
    GET  /api/graph                 nodes + edges for the graph view
    GET  /api/lists                 warung / supplier / product names
    POST /api/purchase               {warung, supplier, product, amount_idr, due}
                                     records a credit purchase (OWES edge)
"""

from __future__ import annotations

import json
import os
import urllib.parse
from http.server import BaseHTTPRequestHandler, HTTPServer

from . import graph
from .questions import PRESET_QUESTIONS, answer
from .seed_data import seed

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STATIC = os.path.join(BASE, "static")

# Relate is single-writer / single-process per store AND thread-affine
# (DB-API threadsafety = 1): ONE shared connection, used only on the
# server's single thread. Hence HTTPServer (not ThreadingHTTPServer)
# and a lock is unnecessary — requests are serialised by the server.
_DB = None


def get_db():
    global _DB
    if _DB is None:
        _DB = graph.connect()
        if graph.count_nodes(_DB) == 0:
            seed(_DB)
    return _DB


def _json(handler, payload, status=200):
    body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    handler.send_response(status)
    handler.send_header("Content-Type", "application/json; charset=utf-8")
    handler.send_header("Content-Length", str(len(body)))
    handler.end_headers()
    handler.wfile.write(body)


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):  # keep the console clean
        pass

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        path, qs = parsed.path, urllib.parse.parse_qs(parsed.query)
        if path == "/":
            path = "/index.html"
        if path.startswith("/api/"):
            if True:  # single-threaded server: no lock needed
                db = get_db()
                if path == "/api/stats":
                    payload = graph.stats(db)
                elif path == "/api/ask":
                    payload = answer(db, qs.get("q", [""])[0])
                elif path == "/api/graph":
                    payload = graph.full_graph(db)
                elif path == "/api/lists":
                    payload = {
                        "warungs": graph.warung_names(db),
                        "suppliers": graph.supplier_names(db),
                        "products": graph.product_names(db),
                        "presets": PRESET_QUESTIONS,
                    }
                else:
                    return _json(self, {"error": "unknown api"}, 404)
            return _json(self, payload)
        # static file
        fpath = os.path.join(STATIC, path.lstrip("/"))
        if os.path.isfile(fpath):
            ctype = ("text/html" if fpath.endswith(".html") else
                     "text/css" if fpath.endswith(".css") else
                     "application/javascript" if fpath.endswith(".js") else
                     "application/octet-stream")
            data = open(fpath, "rb").read()
            self.send_response(200)
            self.send_header("Content-Type", ctype + "; charset=utf-8")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)
            return
        return _json(self, {"error": "not found"}, 404)

    def do_POST(self):
        parsed = urllib.parse.urlparse(self.path)
        if parsed.path != "/api/purchase":
            return _json(self, {"error": "unknown api"}, 404)
        length = int(self.headers.get("Content-Length", 0))
        try:
            payload = json.loads(self.rfile.read(length) or b"{}")
            if True:  # single-threaded server: no lock needed
                db = get_db()
                result = graph.record_purchase(
                    db, payload["warung"], payload["supplier"], payload["product"],
                    int(payload["amount_idr"]), payload.get("due", ""))
                result = {"ok": True, **result, "stats": graph.stats(db)}
            return _json(self, result)
        except Exception as exc:  # noqa: BLE001 - surface as JSON
            return _json(self, {"ok": False, "error": str(exc)}, 400)


def main(port: int = 8000) -> None:
    get_db()  # opens (and seeds, if empty) the persistent store
    print(f"WarungGraph running at http://localhost:{port}  (Ctrl+C to stop)")
    HTTPServer(("127.0.0.1", port), Handler).serve_forever()


if __name__ == "__main__":
    main(int(os.environ.get("PORT", "8000")))
