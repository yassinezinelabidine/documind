import json
import webbrowser
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

from engine import LIMIT, extract, search
class Handler(BaseHTTPRequestHandler):
    def respond(self, data, status=200, mime='application/json'):
        body = data if isinstance(data, bytes) else json.dumps(data).encode()
        self.send_response(status)
        self.send_header('Content-Type', mime)
        self.send_header('Cache-Control', 'no-store')
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path != '/':
            return self.respond({}, 404)
        self.respond(Path(__file__).with_name('index.html').read_bytes(),
                     mime='text/html; charset=utf-8')

    def do_POST(self):
        if self.headers.get('X-DocuMind') != 'local' or self.headers.get('Host') != '127.0.0.1:8765':
            return self.respond({}, 403)
        try:
            size = int(self.headers.get('Content-Length', '0'))
            if not 0 < size <= LIMIT:
                raise ValueError('Select a file up to 10 MB.')
            body = self.rfile.read(size)
            if self.path == '/extract':
                return self.respond(extract(body))
            if self.path == '/search':
                req = json.loads(body)
                return self.respond(search(req['pages'], req['question'][:500]))
            self.respond({}, 404)
        except (ValueError, KeyError, TypeError, AttributeError) as exc:
            self.respond({'error': str(exc)}, 400)


if __name__ == '__main__':
    with HTTPServer(('127.0.0.1', 8765), Handler) as server:
        print('DocuMind at http://127.0.0.1:8765/  |  Ctrl+C to stop')
        webbrowser.open('http://127.0.0.1:8765/')
        server.serve_forever()
