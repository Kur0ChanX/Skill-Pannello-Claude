"""Estrae dai registri TUTTI i messaggi O13 dell'Officina (messaggi 1-4 e RINVIO 1-4) senza rileggerli a mano.
Uso: python3 -I estrai-o13c.py <cartella-uscita> <registro.jsonl> [altri registri...]
Per ogni file tiene il primo pezzo che ha byte e sha256 uguali a quelli scritti nel suo marcatore; i pezzi
sbagliati li salva a parte (pezzi-ko/). Alla fine unisce i pezzi in ordine di nome e stampa byte e sha256 della patch intera."""
import json, re, sys, base64, zlib, hashlib, os
out, regs = sys.argv[1], sys.argv[2:]
MITT = 'session_01WTjqUwDj55izbQA6yefCWA'
DOPO = '2026-12-18T23:58'
for d in ('pezzi', 'pezzi-ko', 'messaggi'):
    os.makedirs(os.path.join(out, d), exist_ok=True)


def testi(o):
    if isinstance(o, str):
        yield o
    elif isinstance(o, dict):
        for v in o.values():
            yield from testi(v)
    elif isinstance(o, list):
        for v in o:
            yield from testi(v)


BLOCCO = re.compile(r'----- INIZIO (\S+) · pezzo di patch (\d+) byte · sha256 ([0-9a-f]{64}) -----(.*?)----- FINE \1 -----', re.S)
INIZI = re.compile(r'----- INIZIO (\S+) · pezzo di patch')
MSG = re.compile(r'<cross-session-message from-session="' + MITT + r'">(.*?)</cross-session-message>', re.S)
visti, msg = set(), []
for reg in regs:
    for line in open(reg, encoding='utf-8', errors='ignore'):
        if MITT not in line or 'cross-session-message' not in line:
            continue
        try:
            d = json.loads(line)
        except Exception:
            continue
        if (d.get('timestamp') or '') < DOPO:
            continue
        for s in testi(d):
            if MITT not in s:
                continue
            for pezzo in MSG.findall(s):
                t = '\n'.join(r[4:] if r.startswith('    ') else r for r in pezzo.split('\n')).strip('\n')
                corpo = t.split('\n\n', 1)[-1] if 'To reply' in t[:900] else t
                h = hashlib.sha256(re.sub(r'\s+', '', corpo).encode()).hexdigest()
                if h in visti:
                    continue
                visti.add(h)
                m = re.search(r'O13[^\n]{0,12}?(messaggio|RINVIO) (\d) di 4', corpo[:300])
                nome = (('m' if m.group(1) == 'messaggio' else 'rinvio') + m.group(2)) if m else f'nota{len(msg) + 1}'
                msg.append((nome, d.get('timestamp', '')[:19], corpo))
buoni, ko, dichiarati = {}, [], {}
for nome, quando, t in msg:
    open(os.path.join(out, 'messaggi', nome + '.txt'), 'w', encoding='utf-8').write(t + '\n')
    blocchi = BLOCCO.findall(t)
    aperti = INIZI.findall(t)
    print(f'--- {nome} · {quando} UTC · {len(t)} caratteri · pezzi chiusi {len(blocchi)} di {len(aperti)} aperti' + ('' if blocchi or aperti else ' · inizio: ' + t[:150].replace('\n', ' ⏎ ')))
    for f, nbyte, sha_d, b64 in blocchi:
        dichiarati[f] = (int(nbyte), sha_d)
        try:
            gz = base64.b64decode(re.sub(r'\s+', '', b64), validate=True)
            raw = zlib.decompressobj(-15).decompress(gz[10:])
        except Exception as e:  # noqa: BLE001
            raw, err = None, repr(e)[:60]
        ok = raw is not None and len(raw) == int(nbyte) and hashlib.sha256(raw).hexdigest() == sha_d
        if ok:
            buoni.setdefault(f, (nome, raw))
        else:
            ko.append((f, nome))
            open(os.path.join(out, 'pezzi-ko', nome + '-' + f.replace('/', '__') + '.b64'), 'w').write(b64.strip('\n') + '\n')
        print(f'    {"OK" if ok else "KO"} {f} · scritti {nbyte} byte' + ('' if ok else f' · venuti {len(raw) if raw is not None else err}'))
print('=== FILE:', len(dichiarati), 'dichiarati ·', len(buoni), 'buoni')
intera = b''
for f in sorted(dichiarati):
    if f in buoni:
        open(os.path.join(out, 'pezzi', f.replace('/', '__') + '.patch'), 'wb').write(buoni[f][1])
        intera += buoni[f][1]
    else:
        print('    MANCA', f, '· tentativi falliti in:', [n for (g, n) in ko if g == f])
open(os.path.join(out, 'patch-intera.patch'), 'wb').write(intera)
print(f'patch intera: {len(intera)} byte (attesi 144286) · sha256 {hashlib.sha256(intera).hexdigest()}')
print('attesa:       3084961ab306d60846026efa2e1e7e741befeab7802c06cbe8dcde3255308fd6')
