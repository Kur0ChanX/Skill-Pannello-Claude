#!/usr/bin/env python3
"""Fa il pacco del kit unico (C26): un file solo da scaricare e il suo puntatore.

    python3 -I casa/guscio/impacchetta.py <cartella d'uscita> [--canale stabile|prova] [--numero N] [--tieni N]
    python3 -I casa/guscio/impacchetta.py --testo [--canale prova]    il testo da incollare nello script d'avvio

Dentro il pacco: i file «uguale» di casa/elenco.txt (senza le prove del kit, che servono solo in casa), `attiva.py`,
`unico/impostazioni.json` (la tabella dei controlli coi percorsi del kit unico) e `unico/collegamenti.json`.
Stesso contenuto = stesso file, al byte: l'impronta cambia solo se cambia il kit."""
import argparse, gzip, hashlib, io, json, os, re, subprocess, sys, tarfile, tempfile

QUI = os.path.dirname(os.path.abspath(__file__))
RADICE = os.path.dirname(os.path.dirname(QUI))
SEGNALE = '.claude/kit-unico.json'
# col kit unico non c'è niente da installare: questi due controlli non servono più
INUTILI = ('kit-aggiorna.py', 'kit-sentinella.py')
PROVE_CHE_SERVONO = ('tools/test-guardia.py',)          # la lanciano i progetti con le loro «difese»
RESTANO = ('.mcp.json', '.claude/kit/guscio.py')         # servono prima che il kit ci sia: restano file veri del progetto
GUSCIO, INSTALLATO = '.claude/kit/guscio.py', 'docs/kit-progetto/INSTALLATO.txt'
PROGETTO = '"$CLAUDE_PROJECT_DIR/.claude/hooks/'
UNICO = '"$HOME/.kit-ynoy/corrente/.claude/hooks/'
SOLO_PRONTI = f'[ -f "$CLAUDE_PROJECT_DIR/{SEGNALE}" ] || exit 0; '
# la guardia vale anche in una chat con più progetti (lì la cartella della chat è quella che li contiene)
QUI_O_SOTTO = f'ls "$CLAUDE_PROJECT_DIR/{SEGNALE}" "$CLAUDE_PROJECT_DIR"/*/{SEGNALE} 2>/dev/null | grep -q . || exit 0; '
# il passaggio può arrivare con un «git pull» a metà turno, dove il kit unico non c'è ancora: la guardia lo prende, sennò negherebbe tutto
PRENDILO = '[ -e "$HOME/.kit-ynoy/corrente" ] || python3 -I "$CLAUDE_PROJECT_DIR/.claude/kit/guscio.py" UserPromptSubmit </dev/null >/dev/null 2>&1; '
# file che ogni progetto tiene suoi: il pacco porta il modello, e il progetto viene avvisato quando cambia
PROPRI = {'.mcp.json': '.mcp.json', 'CLAUDE.md': 'casa/modelli/CLAUDE.md.modello', 'docs/ERRORI.md': 'casa/modelli/docs/ERRORI.md',
          '.github/workflows/pulisci-scorte.yml': 'casa/modelli/.github/workflows/pulisci-scorte.yml.modello'}
# un «git checkout» o un'unione tolgono i collegamenti fino al messaggio dopo: tornano subito dopo il comando
RIMETTI = {'matcher': 'Bash', 'hooks': [{'type': 'command', 'timeout': 20, 'command': SOLO_PRONTI + '[ ! -e "$CLAUDE_PROJECT_DIR/docs/kit-progetto/REGOLE.md" ] '
           '|| exit 0; python3 -I "$HOME/.kit-ynoy/corrente/attiva.py" evento PostToolUse dopo uguale >/dev/null 2>&1 || true'}]}


def leggi(p):
    with open(os.path.join(RADICE, p), 'rb') as f:
        return f.read()


def elenco():
    righe = [r.split(None, 1) for r in leggi('casa/elenco.txt').decode().split('\n') if r.strip() and not r.startswith('#')]
    return sorted(p for tipo, p in righe if tipo == 'uguale'
                  and (not re.match(r'tools/test-', p) or p in PROVE_CHE_SERVONO) and os.path.basename(p) not in INUTILI and p not in RESTANO)


def quale(nome):
    """K = il file da far girare: quello del kit, o quello del progetto se è un file suo (non un collegamento, e non una delle copie
    tenute pari per GitHub, scritte in «restano» del segnale)."""
    return (f'K={PROGETTO}{nome}"; {{ [ -f "$K" ] && [ ! -L "$K" ] && ! grep -qs "hooks/{nome}" "$CLAUDE_PROJECT_DIR/{SEGNALE}"; }} '
            f'|| K={UNICO}{nome}"; ')


def impostazioni():
    s = json.loads(leggi('casa/modelli/.claude/settings.json.modello'))
    ganci = {}
    for ev, gruppi in s['hooks'].items():
        for g in gruppi:
            buoni = []
            for h in g['hooks']:
                if any(x in h['command'] for x in INUTILI):
                    continue
                if PROGETTO not in h['command']:
                    sys.exit(f'comando senza percorso del kit in {ev}: {h["command"][:120]}')
                nome = re.search(re.escape(PROGETTO) + r'([\w-]+\.py)"', h['command']).group(1)
                buoni.append(dict(h, command=(QUI_O_SOTTO + PRENDILO if nome == 'guardia.py' else SOLO_PRONTI) + quale(nome)
                                  + h['command'].replace(f'{PROGETTO}{nome}"', '"$K"')))
            if buoni:
                ganci.setdefault(ev, []).append(dict(g, hooks=buoni))
    ganci.setdefault('PostToolUse', []).insert(0, RIMETTI)
    altre = {k: v for k, v in s.items() if k in ('autoCompactWindow', 'skillOverrides', 'deniedMcpServers')}
    return {'hooks': ganci, 'deny': s['permissions'].get('deny', []), 'altre': altre}


def data_finta(b):
    """Una data del 1970 presa dal contenuto: sempre la stessa per lo stesso file (il pacco resta uguale al byte), diversa se cambia.
    Python riconosce un `.pyc` vecchio da data e peso: con la data «0» per tutti, un kit nuovo con un file cambiato ma lungo uguale
    faceva girare quello di prima (tools/__pycache__ nel progetto)."""
    return 2 + int(hashlib.sha256(b).hexdigest()[:6], 16)


def pacco(numero):
    file = {p: leggi(p) for p in elenco()}
    collegati = [p for p in elenco() if not p.startswith('.claude/agents/')] + [INSTALLATO]
    righe = ((hashlib.sha256(file[p]).hexdigest()[:16], p) for p in sorted(file))  # lo legge file-snelli.py: «questo è del kit»
    file[INSTALLATO] = ''.join(f'{h}  {h}  {p}\n' for h, p in righe).encode()
    file['attiva.py'] = leggi('casa/guscio/attiva.py')
    file['unico/guscio.py'] = leggi(GUSCIO)
    propri = {p: leggi(m) for p, m in PROPRI.items() if os.path.isfile(os.path.join(RADICE, m))}
    file.update({'unico/propri/' + p: b for p, b in propri.items()})
    file['unico/propri.json'] = json.dumps({p: hashlib.sha256(b).hexdigest()[:16] for p, b in sorted(propri.items())}).encode()
    file['kit.json'] = json.dumps({'numero': numero}).encode()
    file['unico/collegamenti.json'] = json.dumps(sorted(collegati), ensure_ascii=False, indent=0).encode()
    file['unico/impostazioni.json'] = json.dumps(impostazioni(), ensure_ascii=False, indent=0).encode()
    grezzo = io.BytesIO()
    with tarfile.open(fileobj=grezzo, mode='w', format=tarfile.PAX_FORMAT) as t:
        for p in sorted(file):
            i = tarfile.TarInfo(p)
            i.size, i.mode, i.mtime = len(file[p]), 0o644, data_finta(file[p])
            t.addfile(i, io.BytesIO(file[p]))
    fuori = io.BytesIO()
    with gzip.GzipFile(fileobj=fuori, mode='wb', mtime=0, compresslevel=9) as z:
        z.write(grezzo.getvalue())
    return fuori.getvalue()


def prova(b):
    """La stessa prova lampo che farà ogni guscio: un pacco che non la supera non esce da qui."""
    with tempfile.TemporaryDirectory() as d:
        with tarfile.open(fileobj=io.BytesIO(b)) as t:
            t.extractall(d, filter='data')
        r = subprocess.run([sys.executable, '-I', os.path.join(d, 'attiva.py'), 'prova'], capture_output=True, text=True, timeout=120)
        return (r.stdout + r.stderr).strip()[-600:] if r.returncode else ''


def testo(canale):
    """Le righe da incollare: il guscio com'è (si legge), i divieti di base, la prima copia. Mai fermare l'avvio."""
    guscio = leggi(GUSCIO).decode()
    assert '\nFINE_GUSCIO\n' not in guscio
    return f'''# ── Kit Ynoy, contenitore unico · inizio ──
mkdir -p "$HOME/.kit-ynoy" && printf '%s\\n' {canale} > "$HOME/.kit-ynoy/canale"
cat > "$HOME/.kit-ynoy/guscio.py" <<'FINE_GUSCIO'
{guscio.rstrip()}
FINE_GUSCIO
python3 -I "$HOME/.kit-ynoy/guscio.py" installa || true
# ── Kit Ynoy, contenitore unico · fine ──
'''


def main():
    a = argparse.ArgumentParser()
    a.add_argument('uscita', nargs='?')
    a.add_argument('--canale', default='stabile', choices=('stabile', 'prova'))
    a.add_argument('--numero', type=int)
    a.add_argument('--tieni', type=int, help='toglie dalla cartella i pacchi vecchi: restano gli ultimi N')
    a.add_argument('--senza-prova', action='store_true', help='solo per test-guscio.py, che fa apposta kit rotti')
    a.add_argument('--testo', action='store_true')
    o = a.parse_args()
    if o.testo:
        print(testo(o.canale), end='')
        return
    if not o.uscita:
        a.error('manca la cartella d\'uscita')
    n = o.numero or int(re.search(r'\d+', leggi('docs/kit-progetto/VERSIONE').decode()).group())
    b = pacco(n)
    difetto = '' if o.senza_prova else prova(b)
    if difetto:
        sys.exit(f'pacco difettoso, non lo scrivo: {difetto}')
    sha = hashlib.sha256(b).hexdigest()
    nome = f'kit-{n}-{sha[:8]}.tgz'
    os.makedirs(o.uscita, exist_ok=True)
    with open(os.path.join(o.uscita, nome), 'wb') as f:
        f.write(b)
    with open(os.path.join(o.uscita, o.canale + '.json'), 'w', encoding='utf-8') as f:
        f.write(json.dumps({'numero': n, 'file': nome, 'sha256': sha}) + '\n')
    if o.tieni:
        numero = lambda x: int(re.match(r'kit-(\d+)-', x).group(1))
        nominati = {json.loads(open(os.path.join(o.uscita, x), encoding='utf-8').read())['file'] for x in os.listdir(o.uscita) if x.endswith('.json')}
        pacchi = sorted((x for x in os.listdir(o.uscita) if re.match(r'kit-\d+-\w+\.tgz$', x)), key=numero, reverse=True)
        for x in pacchi[max(o.tieni, 1):]:
            if x not in nominati:
                os.unlink(os.path.join(o.uscita, x))
    print(f'{nome} · {len(b) // 1024} KB · {len(elenco())} file · canale {o.canale}')


if __name__ == '__main__':
    main()
