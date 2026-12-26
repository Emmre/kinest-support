"""Serve the generated site at its GitHub Pages project path, locally."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import argparse

ROOT = Path(__file__).resolve().parents[1]
PREFIX = "/kinest-support"

class Handler(SimpleHTTPRequestHandler):
    def translate_path(self, path):
        if path == PREFIX or path.startswith(PREFIX + "/"):
            path = path[len(PREFIX):] or "/"
        return super().translate_path(path)

if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--port", type=int, default=8000)
    p.add_argument("--host", default="127.0.0.1")
    args = p.parse_args()
    print(f"Preview: http://{args.host}:{args.port}{PREFIX}/")
    ThreadingHTTPServer((args.host, args.port), partial(Handler, directory=str(ROOT))).serve_forever()
