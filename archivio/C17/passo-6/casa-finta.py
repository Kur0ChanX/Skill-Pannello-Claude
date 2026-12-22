#!/usr/bin/env python3
"""Server di prova: /<nome>/<ramo o commit>/<percorso> letto da un repo git locale. Si chiude da solo dopo <secondi>.
Uso: casa-finta.py <porta> <secondi> nome=cartella …"""
import http.server, subprocess, sys, threading, urllib.parse
RAMO = 'claude/kit-ramo-definitivo'
REPO = dict(x.split('=', 1) for x in sys.argv[3:])


class H(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        nome, _, resto = urllib.parse.unquote(self.path).lstrip('/').partition('/')
        ref, _, p = ('HEAD', '', resto[len(RAMO) + 1:]) if resto.startswith(RAMO + '/') else resto.partition('/')
        r = subprocess.run(['git', '-C', REPO.get(nome, '/'), 'show', f'{ref}:{p}'], capture_output=True)
        corpo = r.stdout if r.returncode == 0 else b''
        self.send_response(200 if r.returncode == 0 else 404)
        self.send_header('Content-Length', str(len(corpo)))
        self.end_headers()
        self.wfile.write(corpo)

    def log_message(self, *a):
        pass


s = http.server.ThreadingHTTPServer(('127.0.0.1', int(sys.argv[1])), H)
threading.Timer(float(sys.argv[2]), s.shutdown).start()
s.serve_forever()
