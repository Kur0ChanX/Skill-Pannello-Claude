#!/usr/bin/env python3
"""Guardia delle foto a Mario (E294, Mario 04/11 18:2x: «mi stai rimandando le foto con lo scroll … a bassa risoluzione»).
PreToolUse su SendUserFile: ogni foto (PNG, JPG, WebP: C21-foto) mandata a Mario dev'essere in alta risoluzione (larghezza almeno 700 px, cioè
telefono a 2x) e NON una foto lunga da scroll (altezza oltre 2,2 volte la larghezza): quelle si tagliano con
tools/taglia-foto.py (skill `foto`). Le foto delle prove (`fullPage: true`) sono per le prove, non per Mario.
E313 (Mario 09/11 19:11 «le foto porter mi sembrano uguali … fai in modo che vedi il cambiamento più chiaro»):
una foto «prima» e una «dopo» mandate separate si bloccano: si manda UN confronto fatto con
tools/confronta-foto.py (zona cambiata ingrandita, PRIMA e DOPO con l'etichetta, riquadro rosso).
E433 (Mario 13/11 «tu guardi le immagini piccole … attenzione ai token»): PreToolUse su Read di un'immagine troppo grande
→ blocca. E454 (Giri 70, Mario 13/11 20:2x «mettiamo la regola»): il costo di un'immagine sono i PIXEL, non i KB
(documentazione Claude «Vision», letta 13/11/2026: ⌈larghezza/28⌉ × ⌈altezza/28⌉ token; misurato nel registro della
sessione: 1092×1092 px da 22 KB = ~1.500 token). Si blocca sopra TETTO_TOKEN; i KB contano solo se i pixel non si leggono.
B77 (Mario 10/12 «1», C531): una foto NUOVA (non in git o cambiata) fatta DOPO l'ultimo cambio della grafica
(`file_grafica`: la voce «grafica» di `.claude/progetto.json`, sennò `app/src`, sennò stile e pagine dovunque; ora in cui il file è cambiato sul disco) si blocca se l'ultima misura
di `tools/allineamenti.mjs` (`.git/allineamenti.json` › `ultima`, la scrivono anche le prove `centrature`) è più vecchia
di quel cambio. Foto che non è dell'app: «nonapp» nel nome del file.
Zero dipendenze: legge solo l'intestazione della foto, la grandezza del file e i nomi. Esce 2 (blocca) con il motivo."""
import json
import os
import re
import struct
import subprocess
import sys
import time

LARGHEZZA_MIN = 700
RAPPORTO_MAX = 2.2
PRIMA = re.compile(r'(^|[-_. ])(prima|before)([-_. ]|$)', re.I)
DOPO = re.compile(r'(^|[-_. ])(dopo|after)([-_. ]|$)', re.I)
CONFRONTO = re.compile(r'confronto|compare', re.I)
IMMAGINI = ('.png', '.jpg', '.jpeg', '.webp', '.gif')
LETTURA_MAX = 40_000  # byte: solo se le misure non si leggono (E433)
TETTO_TOKEN = 1600  # token visivi: ~1100×1100 px o 800×1500 (E454)


def misura_png(percorso):
    try:
        with open(percorso, 'rb') as f:
            testa = f.read(24)
        if testa[:8] != b'\x89PNG\r\n\x1a\n':
            return None
        return struct.unpack('>II', testa[16:24])
    except OSError:
        return None


def misura_jpeg(percorso):
    try:
        with open(percorso, 'rb') as f:
            b = f.read(262_144)
    except OSError:
        return None
    if b[:2] != b'\xff\xd8':
        return None
    i = 2
    while i + 9 < len(b):
        if b[i] != 0xFF:
            return None
        m = b[i + 1]
        if m in (0xD8, 0x01) or 0xD0 <= m <= 0xD7:
            i += 2
            continue
        n = struct.unpack('>H', b[i + 2:i + 4])[0]
        if 0xC0 <= m <= 0xCF and m not in (0xC4, 0xC8, 0xCC):
            h, w = struct.unpack('>HH', b[i + 5:i + 9])
            return w, h
        i += 2 + n
    return None


def misura_webp(percorso):
    """I tre modi di scrivere un WebP (VP8 con perdita, VP8L senza, VP8X esteso)."""
    try:
        with open(percorso, 'rb') as f:
            b = f.read(30)
    except OSError:
        return None
    if len(b) < 30 or b[:4] != b'RIFF' or b[8:12] != b'WEBP':
        return None
    if b[12:16] == b'VP8 ':
        w, h = struct.unpack('<HH', b[26:30])
        return w & 0x3FFF, h & 0x3FFF
    if b[12:16] == b'VP8L':
        n = int.from_bytes(b[21:25], 'little')
        return (n & 0x3FFF) + 1, (n >> 14 & 0x3FFF) + 1
    if b[12:16] == b'VP8X':
        return int.from_bytes(b[24:27], 'little') + 1, int.from_bytes(b[27:30], 'little') + 1
    return None


def misura(percorso):
    return misura_png(percorso) or misura_jpeg(percorso) or misura_webp(percorso)


def token_immagine(w, h):
    """Token visivi (documentazione Claude «Vision»): un token ogni 28×28 px, al massimo 4784 (lato lungo 2576)."""
    return min(4784, -(-w // 28) * -(-h // 28))


GRAFICA = ('app/src/*.css', 'app/src/**/*.css', 'app/src/ui', 'app/src/ospite')
# C21-foto: i progetti che non tengono l'app in `app/src`: stile e pagine dovunque, fuori da documenti, prove e attrezzi
GRAFICA_OVUNQUE = (*('*.' + x for x in ('css', 'scss', 'less', 'html', 'jsx', 'tsx', 'vue', 'svelte')),
                   *(f':(exclude,glob)**/{x}/**' for x in ('docs', 'archivio', 'tests', 'test', 'tools', 'proposte', '.claude',
                                                          'node_modules', 'dist', 'build')),
                   ':(exclude)*.test.*', ':(exclude)*.spec.*')
NON_APP = re.compile(r'non-?app', re.I)


def _git(radice, *argomenti):
    try:
        r = subprocess.run(['git', '-c', 'core.quotepath=off', '-C', radice, *argomenti], capture_output=True, text=True, errors='replace', timeout=10)
        return r.stdout if r.returncode == 0 else None
    except (OSError, subprocess.SubprocessError):
        return None


def voce_grafica(radice):
    """→ (elenco, avviso): la voce «grafica» di `.claude/progetto.json`. Un testo solo vale come elenco di una voce; una voce
    che non è testo né elenco di testi non vale, e si dice (C24 F1: era ignorata in silenzio)."""
    try:
        with open(os.path.join(radice, '.claude', 'progetto.json'), encoding='utf-8') as f:
            sue = json.load(f).get('grafica')
    except (OSError, ValueError, AttributeError):
        sue = None
    if isinstance(sue, str):
        sue = [sue]
    if sue is not None and not (isinstance(sue, list) and all(isinstance(x, str) for x in sue)):
        return [], (f'⚠️ .claude/progetto.json › "grafica" è scritta male ({json.dumps(sue, ensure_ascii=False)[:80]}) e non vale: '
                    'uso le cartelle di serie. Forma giusta, un elenco di cartelle o file: "grafica": ["web", "public/css"]')
    return [x for x in sue or [] if x.strip()], ''


def file_grafica(radice):
    """I file della grafica: la voce «grafica» di `.claude/progetto.json` (elenco di cartelle o file), sennò `app/src`,
    sennò stile e pagine dovunque siano."""
    for dove in (voce_grafica(radice)[0], GRAFICA, GRAFICA_OVUNQUE):
        elenco = dove and _git(radice, 'ls-files', '-com', '--exclude-standard', '--', *dove)
        if elenco:
            return set(elenco.splitlines())
    return set()


def ultimo_cambio_grafica(radice):
    """Secondi: l'ora più recente in cui un file della grafica è cambiato sul disco (lavoro, merge di un'altra chat).
    Non l'ora del commit: si misura PRIMA del commit, e il commit non cambia il file."""
    t = 0.0
    for nome in file_grafica(radice):
        try:
            t = max(t, os.path.getmtime(os.path.join(radice, nome)))
        except OSError:
            pass
    return t


def ultima_misura(radice):
    try:
        with open(os.path.join(radice, '.git', 'allineamenti.json'), encoding='utf-8') as f:
            return float(json.load(f).get('ultima') or 0) / 1000
    except (OSError, ValueError, AttributeError, TypeError):
        return 0.0


def foto_nuova(radice, percorso):
    """Vera se la foto non è in git o è cambiata (le foto vecchie dell'archivio passano)."""
    if not os.path.isabs(percorso):
        percorso = os.path.join(radice, percorso)
    rel = os.path.relpath(percorso, radice)
    if rel.startswith('..'):
        return True
    if _git(radice, 'ls-files', '--error-unmatch', '--', rel) is None:
        return True
    return bool((_git(radice, 'status', '--porcelain', '--', rel) or '').strip())


def foto_non_misurate(file, radice):
    """B77: nomi delle foto nuove dell'app fatte dopo un cambio della grafica mai misurato."""
    cambio = None
    fuori = []
    for p in file:
        p = str(p)
        if not p.lower().endswith(IMMAGINI) or NON_APP.search(os.path.basename(p)):
            continue
        pieno = p if os.path.isabs(p) else os.path.join(radice, p)
        try:
            quando = os.path.getmtime(pieno)
        except OSError:
            continue
        if cambio is None:
            cambio = ultimo_cambio_grafica(radice)
            if not cambio or ultima_misura(radice) >= cambio:
                return []
        if quando >= cambio and foto_nuova(radice, pieno):
            fuori.append(os.path.basename(p))
    return fuori


def main():
    try:
        dati = json.load(sys.stdin)
    except ValueError:
        return 0
    entrata = dati.get('tool_input') or {}
    if dati.get('tool_name') == 'Read':
        p = str(entrata.get('file_path') or '')
        if not p.lower().endswith(IMMAGINI):
            return 0
        m = misura(p)
        if m:
            t = token_immagine(*m)
            if t > TETTO_TOKEN:
                print(f'IMMAGINE TROPPO GRANDE DA LEGGERE (E454): {os.path.basename(p)} è {m[0]}×{m[1]} px = ~{t} token, '
                      f'il tetto è {TETTO_TOKEN} (contano i pixel, non i KB). Fai una copia nella scratchpad: '
                      'convert <foto> -resize 1000x1000 <copia.jpg> e leggi quella. A Mario le foto buone con lo strumento dei file.',
                      file=sys.stderr)
                return 2
            return 0
        try:
            peso = os.path.getsize(p)
        except OSError:
            return 0
        if peso > LETTURA_MAX:
            print(f'IMMAGINE TROPPO GRANDE DA LEGGERE (E433): {os.path.basename(p)} pesa {peso // 1000} KB, il tetto è '
                  f'{LETTURA_MAX // 1000} KB. Fai una copia nella scratchpad: convert <foto> -resize 600x -quality 60 <copia.jpg> '
                  '(o più piccola) e leggi quella. A Mario le foto buone con lo strumento dei file.', file=sys.stderr)
            return 2
        return 0
    file = entrata.get('files') or []
    problemi = []
    for p in file:
        if not str(p).lower().endswith(('.png', '.jpg', '.jpeg', '.webp')):
            continue
        m = misura(p)
        if not m:
            continue
        w, h = m
        nome = os.path.basename(p)
        if w < LARGHEZZA_MIN and nome.lower().endswith('.png'):
            # Un PNG lo facciamo noi (schermata, grafico): si rifà, e «nonapp» nel nome non lo salva. L'avviso propone solo
            # rimedi che funzionano (C24 F1b: proponeva «nonapp» anche qui, e la chat rinominava a vuoto).
            jpg = os.path.splitext(nome)[0] + ('' if NON_APP.search(nome) else '-nonapp') + '.jpg'
            problemi.append(f'{nome}: {w}×{h}, bassa risoluzione (serve deviceScaleFactor 2: almeno {LARGHEZZA_MIN} px di larghezza; '
                            'un grafico o un disegno si rifà più grande; nei PNG «nonapp» nel nome non basta: una foto non nostra, '
                            f'che non si può rifare, va in JPG: convert {nome} {jpg})')
        elif w < LARGHEZZA_MIN and not NON_APP.search(nome):
            problemi.append(f'{nome}: {w}×{h}, bassa risoluzione (serve deviceScaleFactor 2: almeno {LARGHEZZA_MIN} px di larghezza; '
                            'foto di un prodotto o di un sito, non nostra: «nonapp» nel nome del file)')
        elif h > RAPPORTO_MAX * w:
            problemi.append(f'{nome}: {w}×{h}, foto lunga da scroll: tagliala con python3 -I tools/taglia-foto.py e manda i pezzi')
    nomi = [os.path.splitext(os.path.basename(str(p)))[0] for p in file
            if str(p).lower().endswith(('.png', '.jpg', '.jpeg', '.webp'))]
    sciolte = [n for n in nomi if not CONFRONTO.search(n)]
    if any(PRIMA.search(n) for n in sciolte) and any(DOPO.search(n) for n in sciolte):
        problemi.append('foto «prima» e «dopo» separate: sul telefono sembrano uguali (E313). Manda UN confronto: '
                        'python3 -I tools/confronta-foto.py <prima> <dopo> [uscita] --testo "cosa guardare"')
    radice = os.environ.get('CLAUDE_PROJECT_DIR') or os.getcwd()
    avviso = ''
    if os.path.isdir(os.path.join(radice, '.git')):
        if any(not NON_APP.search(n) for n in nomi):
            avviso = voce_grafica(radice)[1]
        storte = foto_non_misurate(file, radice)
        if storte:
            cambio = time.strftime('%d/%m %H:%M', time.localtime(ultimo_cambio_grafica(radice)))
            problemi.append(f'foto dell\'app non misurate ({", ".join(storte)}): la grafica è cambiata il {cambio}, dopo '
                            'l\'ultima misura degli allineamenti (B77, C531). Prima: node tools/allineamenti.mjs <pagina> '
                            '(o le prove centrature), correggi gli storti, rifai la foto. Non è una foto dell\'app: '
                            '«nonapp» nel nome del file. La grafica sta in altre cartelle: elencale in .claude/progetto.json › "grafica"')
    if problemi:
        print('FOTO BLOCCATA (skill foto, E294 E313): ' + ' · '.join(problemi + [avviso] * bool(avviso)), file=sys.stderr)
        return 2
    if avviso:  # la foto parte: l'avviso arriva alla chat senza fermarla
        print(json.dumps({'hookSpecificOutput': {'hookEventName': 'PreToolUse', 'additionalContext': avviso}}, ensure_ascii=False))
    return 0


if __name__ == '__main__':
    try:
        sys.exit(main())
    except Exception as guasto:  # noqa: BLE001
        try:  # il guasto resta scritto: lo mostra tools/controlli-rotti.py (B385)
            with open(os.path.join(os.environ['CLAUDE_PROJECT_DIR'], '.git', 'hook-guasti.log'), 'a', encoding='utf-8') as g:
                g.write(f'{os.path.basename(__file__)} · {type(guasto).__name__}: {guasto}\n')
        except Exception:  # noqa: BLE001
            pass
        sys.exit(0)
