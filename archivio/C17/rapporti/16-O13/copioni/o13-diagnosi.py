"""Diagnosi di un pezzo O13 che non passa il controllo gzip: gonfia il flusso grezzo senza la coda (CRC) e confronta byte e sha256."""
import re, sys, base64, zlib, hashlib
t = open(sys.argv[1], encoding='utf-8').read()
nome = sys.argv[2]
m = re.search(r'----- INIZIO ' + re.escape(nome) + r' · pezzo di patch (\d+) byte · sha256 ([0-9a-f]{64}) -----(.*?)----- FINE ' + re.escape(nome) + r' -----', t, re.S)
nbyte, sha_d, b64 = int(m.group(1)), m.group(2), re.sub(r'\s+', '', m.group(3))
righe = [r.strip() for r in m.group(3).strip('\n').split('\n')]
lung = sorted(set(len(r) for r in righe))
print('righe base64:', len(righe), '· lunghezze diverse:', lung[:8], '· righe non da 76 (esclusa ultima):', [(i + 1, len(r)) for i, r in enumerate(righe[:-1]) if len(r) != 76][:10])
gz = base64.b64decode(b64, validate=True)
print('gzip:', len(gz), 'byte · testa', gz[:4].hex(), '· coda CRC', gz[-8:-4].hex(), 'ISIZE', int.from_bytes(gz[-4:], 'little'))
d = zlib.decompressobj(-15)
try:
    raw = d.decompress(gz[10:])
    print('gonfiato:', len(raw), 'byte (attesi', nbyte, ') · finito:', d.eof, '· avanzo:', len(d.unused_data), '· crc32 vero', format(zlib.crc32(raw), '08x'), '· sha uguale:', hashlib.sha256(raw).hexdigest() == sha_d)
    open(sys.argv[3], 'wb').write(raw)
except zlib.error as e:
    print('ERRORE nel flusso:', e)
