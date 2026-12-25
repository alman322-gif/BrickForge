from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from urllib.request import Request, urlopen
from urllib.error import URLError, HTTPError
from pathlib import Path
import os

ROOT = Path(__file__).resolve().parent
PORT = int(os.environ.get("PORT", "10000"))
ALLOWED = {"sets.csv.gz", "inventories.csv.gz", "inventory_parts.csv.gz",
           "parts.csv.gz", "colors.csv.gz"}
CDN = "https://cdn.rebrickable.com/media/downloads/"

class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT), **kwargs)

    def do_GET(self):
        if self.path.startswith("/api/data/"):
            filename = self.path.split("?", 1)[0].rsplit("/", 1)[-1]
            if filename not in ALLOWED:
                self.send_error(404, "Unknown catalog file")
                return
            try:
                req = Request(CDN + filename, headers={"User-Agent": "BrickForge/0.6"})
                with urlopen(req, timeout=180) as upstream:
                    self.send_response(upstream.status)
                    self.send_header("Content-Type", "application/gzip")
                    length = upstream.headers.get("Content-Length")
                    if length:
                        self.send_header("Content-Length", length)
                    self.send_header("Cache-Control", "public, max-age=3600")
                    self.end_headers()
                    while True:
                        chunk = upstream.read(256 * 1024)
                        if not chunk:
                            break
                        self.wfile.write(chunk)
                return
            except HTTPError as e:
                self.send_error(e.code, "Catalog provider returned an error")
                return
            except (URLError, TimeoutError, OSError) as e:
                self.send_error(502, "Could not reach catalog provider: " + str(e))
                return
        return super().do_GET()

if __name__ == "__main__":
    print(f"BrickForge listening on 0.0.0.0:{PORT}", flush=True)
    ThreadingHTTPServer(("0.0.0.0", PORT), Handler).serve_forever()
