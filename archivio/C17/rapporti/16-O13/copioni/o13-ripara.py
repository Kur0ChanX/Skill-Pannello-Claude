"""Ripara un pezzo O13 con un errore di copiatura nel base64: prova le correzioni piccole e tiene SOLO quella
il cui risultato ha la sha256 scritta nel marcatore (la prova è l'impronta, non il tentativo).
Uso: python3 -I o13-ripara.py <messaggio.txt> <nome-file> <uscita>"""
import re, sys, base64, zlib, hashlib, time
t = open(sys.argv[1], encoding='utf-8').read()
nome = sys.argv[2]
m = re.search(r'----- INIZIO ' + re.escape(nome) + r' · pezzo di patch (\d+) byte · sha256 ([0-9a-f]{64}) -----(.*?)----- FINE ' + re.escape(nome) + r' -----', t, re.S)
nbyte, sha_d = int(m.group(1)), m.group(2)
righe = [r.strip() for r in m.group(3).strip('\n').split('\n')]
b64 = ''.join(righe)
ALF = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/'
inizio = [0]
for r in righe:
    inizio.append(inizio[-1] + len(r))


def prova(s):
    try:
        gz = base64.b64decode(s)
        raw = zlib.decompressobj(-15).decompress(gz[10:])
    except Exception:
        return None
    if len(raw) == nbyte and hashlib.sha256(raw).hexdigest() == sha_d:
        return raw
    return None


def fine(raw, come):
    open(sys.argv[3], 'wb').write(raw)
    print('RIPARATO:', come, '·', len(raw), 'byte · sha256 uguale a quella scritta')
    sys.exit(0)


t0 = time.time()
strane = [i for i, r in enumerate(righe[:-1]) if len(r) != 76]
print('righe strane (da 1):', [i + 1 for i in strane])
a, b = inizio[max(0, strane[0] - 3)], inizio[min(len(righe), strane[-1] + 4)]
# 1) un carattere sbagliato vicino alle righe strane
for p in range(a, b):
    for c in ALF:
        if c != b64[p]:
            raw = prova(b64[:p] + c + b64[p + 1:])
            if raw:
                fine(raw, f'un carattere cambiato alla posizione {p} (riga {next(i for i in range(len(righe)) if inizio[i + 1] > p) + 1}): «{b64[p]}» → «{c}»')
print('1) un carattere vicino alle righe strane: niente ·', round(time.time() - t0), 's')
# 2) due caratteri vicini scambiati, ovunque
for p in range(len(b64) - 1):
    if b64[p] != b64[p + 1]:
        raw = prova(b64[:p] + b64[p + 1] + b64[p] + b64[p + 2:])
        if raw:
            fine(raw, f'due caratteri scambiati alla posizione {p}')
print('2) scambio di due vicini: niente ·', round(time.time() - t0), 's')
# 3) un carattere perso in una riga strana e uno in più nell'altra (e il contrario)
ra, rb = strane[0], strane[-1]
for (corta, lunga) in ((ra, rb), (rb, ra)):
    if len(righe[corta]) >= len(righe[lunga]):
        continue
    for q in range(inizio[lunga], inizio[lunga + 1]):
        senza = b64[:q] + b64[q + 1:]
        for p in range(inizio[corta], inizio[corta + 1] + 1):
            pp = p if p <= q else p - 1
            for c in ALF:
                raw = prova(senza[:pp] + c + senza[pp:])
                if raw:
                    fine(raw, f'tolto un carattere alla posizione {q} e messo «{c}» alla {p}')
print('3) uno perso e uno in più fra le due righe strane: niente ·', round(time.time() - t0), 's')
sys.exit(1)
