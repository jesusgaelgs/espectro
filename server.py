#!/usr/bin/env python3
"""Sirve index.html, cuenta visitas/usos y muestra /estadisticas con contraseña."""
import base64, datetime, hmac, os, re, sqlite3
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.environ.get('DATA', '/data')
DB = DATA + '/stats.db'
EVENTS = {'visita': 'Entraron', 'analizo': 'Analizaron una canción', 'corte': 'Descargaron un corte', 'imagen': 'Guardaron la imagen'}
HIT = re.compile(r'/c/(%s)/([0-9a-f-]{36})' % '|'.join(EVENTS))


def db():
    return sqlite3.connect(DB, timeout=10)


def today():  # México centro: UTC-6 todo el año
    return (datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(hours=6)).date()


def stats():
    def table(title, since):
        rows = dict((e, (p, n)) for e, p, n in con.execute(
            'SELECT event, COUNT(DISTINCT id), SUM(n) FROM hits WHERE day >= ? GROUP BY event', (since,)))
        body = ''.join('<tr><td>%s<td>%d<td>%d' % (label, *rows.get(e, (0, 0))) for e, label in EVENTS.items())
        return '<h2>%s</h2><table><tr><th><th>Personas<th>Veces%s</table>' % (title, body)

    with db() as con:
        t = today()
        html = table('Hoy', str(t)) + table('Últimos 7 días', str(t - datetime.timedelta(days=6))) + table('Desde el inicio', '')
    return ('<!DOCTYPE html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
            '<title>Estadísticas</title><style>body{background:#0a0710;color:#f2eefa;font:16px system-ui;max-width:520px;margin:auto;padding:16px}'
            'table{width:100%;border-collapse:collapse}td,th{padding:8px;border-bottom:1px solid #2e2542;text-align:right}'
            'td:first-child{text-align:left}</style><h1>Espectro</h1>' + html)


class Handler(BaseHTTPRequestHandler):
    timeout = 20

    def send(self, code, body=b'', headers=()):
        self.send_response(code)
        for k, val in headers:
            self.send_header(k, val)
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        if self.command != 'HEAD':
            self.wfile.write(body)

    def do_GET(self):
        path = self.path.split('?')[0]
        html = [('Content-Type', 'text/html; charset=utf-8'), ('Cache-Control', 'no-cache')]
        if path == '/':
            with open(HERE + '/index.html', 'rb') as f:
                return self.send(200, f.read(), html)
        if path == '/portada.png':  # imagen que aparece al compartir el enlace
            with open(HERE + '/portada.png', 'rb') as f:
                return self.send(200, f.read(), [('Content-Type', 'image/png'), ('Cache-Control', 'max-age=86400')])
        if path == '/estadisticas':
            if not os.path.exists(DATA + '/clave.txt'):  # sin contraseña no hay estadísticas
                return self.send(404)
            with open(DATA + '/clave.txt') as f:
                good = 'Basic ' + base64.b64encode(('gael:' + f.read().strip()).encode()).decode()
            if not hmac.compare_digest(self.headers.get('Authorization', '').encode(), good.encode()):
                return self.send(401, headers=[('WWW-Authenticate', 'Basic realm="Espectro"')])
            return self.send(200, stats().encode(), html)
        self.send(404)

    do_HEAD = do_GET

    def do_POST(self):
        m = HIT.fullmatch(self.path)
        if not m:
            return self.send(404)
        # ponytail: sin límite de peticiones; si alguien infla las cifras, poner una regla en Cloudflare
        with db() as con:
            con.execute('INSERT INTO hits VALUES (?,?,?,1) ON CONFLICT DO UPDATE SET n = n + 1', (str(today()), *m.groups()))
        self.send(204)

    def log_message(self, *args):
        pass


if __name__ == '__main__':
    with db() as con:
        con.execute('CREATE TABLE IF NOT EXISTS hits (day TEXT, event TEXT, id TEXT, n INTEGER, PRIMARY KEY (day, event, id))')
    ThreadingHTTPServer(('', int(os.environ.get('PORT', 80))), Handler).serve_forever()
