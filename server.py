from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from urllib.request import Request, urlopen
from urllib.error import URLError, HTTPError
from urllib.parse import urlparse, parse_qs, quote
from pathlib import Path
import json, os, time

ROOT = Path(__file__).resolve().parent
PORT = int(os.environ.get('PORT', '10000'))
CDN = 'https://cdn.rebrickable.com/media/downloads/'
ALLOWED = {'sets.csv.gz', 'inventories.csv.gz', 'inventory_parts.csv.gz', 'parts.csv.gz', 'colors.csv.gz'}
API = 'https://rebrickable.com/api/v3'

class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT), **kwargs)

    def send_json(self, status, data):
        body = json.dumps(data, ensure_ascii=False).encode('utf-8')
        self.send_response(status)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Content-Length', str(len(body)))
        self.send_header('Cache-Control', 'no-store')
        self.end_headers()
        self.wfile.write(body)

    def rb_get(self, path, params=None):
        key = os.environ.get('REBRICKABLE_API_KEY', '').strip()
        if not key:
            self.send_json(503, {'error': 'REBRICKABLE_API_KEY fehlt in den Render-Umgebungsvariablen.'})
            return
        from urllib.parse import urlencode
        url = API + path + (('?' + urlencode(params)) if params else '')
        req = Request(url, headers={'Authorization': 'key ' + key, 'User-Agent': 'BrickForge/0.9'})
        try:
            with urlopen(req, timeout=35) as response:
                payload = response.read()
            self.send_response(200)
            self.send_header('Content-Type', 'application/json; charset=utf-8')
            self.send_header('Content-Length', str(len(payload)))
            self.send_header('Cache-Control', 'public, max-age=300')
            self.end_headers()
            self.wfile.write(payload)
        except HTTPError as e:
            message = 'Rebrickable API Fehler'
            if e.code == 401: message = 'API-Key ungültig. Bitte in Render prüfen.'
            elif e.code == 429: message = 'Rebrickable drosselt gerade Anfragen. Bitte kurz warten.'
            self.send_json(e.code, {'error': message, 'status': e.code})
        except (URLError, TimeoutError, OSError) as e:
            self.send_json(502, {'error': 'Rebrickable ist gerade nicht erreichbar.'})

    def do_GET(self):
        parsed = urlparse(self.path)
        path = parsed.path
        if path == '/api/rb/status':
            self.send_json(200, {'configured': bool(os.environ.get('REBRICKABLE_API_KEY', '').strip())})
            return
        if path == '/api/rb/sets':
            query = parse_qs(parsed.query).get('search', [''])[0].strip()
            if not query:
                self.send_json(400, {'error': 'Suchbegriff fehlt.'}); return
            self.rb_get('/lego/sets/', {'search': query, 'page_size': 30, 'ordering': '-year'})
            return
        if path.startswith('/api/rb/sets/') and path.endswith('/parts'):
            set_num = path[len('/api/rb/sets/'):-len('/parts')].strip('/')
            if not set_num or any(c not in '0123456789-_' for c in set_num):
                self.send_json(400, {'error': 'Ungültige Setnummer.'}); return
            self.rb_get('/lego/sets/' + quote(set_num, safe='') + '/parts/', {'page_size': 1000, 'inc_part_details': 1})
            return
        if path.startswith('/api/data/'):
            filename = path.rsplit('/', 1)[-1]
            if filename not in ALLOWED:
                self.send_error(404, 'Unknown catalog file'); return
            try:
                req = Request(CDN + filename, headers={'User-Agent': 'BrickForge/0.9'})
                with urlopen(req, timeout=180) as upstream:
                    self.send_response(upstream.status)
                    self.send_header('Content-Type', 'application/gzip')
                    length = upstream.headers.get('Content-Length')
                    if length: self.send_header('Content-Length', length)
                    self.send_header('Cache-Control', 'public, max-age=3600')
                    self.end_headers()
                    while True:
                        chunk = upstream.read(256 * 1024)
                        if not chunk: break
                        self.wfile.write(chunk)
                return
            except HTTPError as e:
                self.send_error(e.code, 'Catalog provider returned an error'); return
            except (URLError, TimeoutError, OSError):
                self.send_error(502, 'Could not reach catalog provider'); return
        return super().do_GET()

if __name__ == '__main__':
    print(f'BrickForge listening on 0.0.0.0:{PORT}', flush=True)
    ThreadingHTTPServer(('0.0.0.0', PORT), Handler).serve_forever()
