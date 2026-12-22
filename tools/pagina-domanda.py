#!/usr/bin/env python3
"""La pagina di una domanda e i link da toccare (C20, Mario 22/12: «mi piacerebbe avere anche le domande cliccabili e ti
manda nella chat e nella pagina della domanda completa … anche nelle sessioni»; B414 = 1).

Ogni domanda ha due file: `docs/domande/B<n>.txt` è il blocco com'è nel messaggio (lo rilegge tools/riproponi.py);
`docs/domande/B<n>.md` è la pagina per Mario su GitHub, fatta da quel blocco: titolo, link alla chat, contesto, scelte e,
quando ha risposto, la risposta. Un link apre un posto solo: quindi sempre due link, la chat e la domanda.

Uso: python3 -I tools/pagina-domanda.py B<n> [<file del blocco> | -] [--foto <file>]…   scrive la pagina (dal .txt; col
                                              file, o da stdin con «-», salva prima il blocco: cose da fare 👉)
     … --chiudi B<n> "<risposta di Mario>"    pagina «chiusa» con la risposta e riga tolta da «0. Aspetta Mario»
     … --mancanti                             le pagine che mancano alle domande aperte che hanno il blocco
     … --link B<n>                            la riga coi due link, da incollare
Il link di una pagina esce solo se la pagina è già su GitHub (letto dal git di qui, senza rete): mai un link rotto.
Opzioni: --progetto CARTELLA. Esce 0 = fatto, 1 = no (il perché in una riga). Prova: tools/test-pagina-domanda.py
"""
import argparse
import datetime
import glob
import json
import os
import re
import subprocess
import sys
import urllib.parse
import zoneinfo

sys.dont_write_bytecode = True
RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DA_FARE = os.path.join('docs', 'DA-FARE.md')
SEZIONE_0 = '## 0. Aspetta Mario'
CARTELLA = 'docs/domande'
CAPO = re.compile(r'^[\s>*_]*(?:❓|👉)[\s*_]*(?:DOMANDE|DA FARE TU)?[\s*_:]*$')
TESTA = re.compile(r'^[\s>*_]*(?:DOMANDA(?:\s+B\d+)?|B\d+)[\s*_]*(?:🛑)?[\s*_]*(?:[·:—-]\s*)?(.*)$')
PUNTINA = re.compile(r'^[\s>*_]*📌[\s*_]*Di cosa parliamo[\s*_]*:[\s*_]*(.*)$', re.I)
SCELTA = re.compile(r'^[\s>*_-]*(\d{1,2})\s*·\s*(.*)$')
PRO = re.compile(r'\s*(?:👍\s*|👎\s*)?\**\b(Pro|Contro):\**\s*')
LINK_PAGINA = '🔗 [Apri la pagina]({})'


def git(progetto, *comando):
    try:
        r = subprocess.run(['git', '-C', progetto, *comando], capture_output=True, text=True, timeout=10)
        return r.stdout.strip() if r.returncode == 0 else ''
    except (OSError, subprocess.SubprocessError):
        return ''


def ramo(progetto):
    try:
        with open(os.path.join(progetto, '.claude', 'ramo-di-lavoro.txt'), encoding='utf-8') as f:
            nome = f.read().strip().split('\n')[0].strip()
    except OSError:
        nome = ''
    return nome or git(progetto, 'branch', '--show-current')


def repo(progetto):
    """«proprietario/nome» dall'indirizzo di origin (anche quello del proxy, …/git/<proprietario>/<nome>), sennò ''."""
    pezzi = [p for p in re.split(r'[/:]', re.sub(r'\.git/?$', '', git(progetto, 'remote', 'get-url', 'origin'))) if p]
    buoni = len(pezzi) >= 3 and all(re.fullmatch(r'[A-Za-z0-9_.-]+', p) for p in pezzi[-2:])
    return '/'.join(pezzi[-2:]) if buoni else ''


def indirizzo(progetto, n, anche_non_salvata=False):
    """L'indirizzo della pagina di B<n>; '' se non è ancora su GitHub (`anche_non_salvata`: per il blocco appena scritto,
    che va nel messaggio dopo il push)."""
    rel, r, casa = f'{CARTELLA}/B{n}.md', ramo(progetto), repo(progetto)
    if not r or not casa:
        return ''
    if not anche_non_salvata and not git(progetto, 'ls-tree', '--name-only', f'refs/remotes/origin/{r}', '--', rel):
        return ''
    return f'https://github.com/{casa}/blob/{urllib.parse.quote(r)}/{rel}'


def chat(progetto, nome, numero=''):
    """L'indirizzo della chat «Nome r<N>»: la sessione dal contatore delle versioni (.claude/riassunti/<Nome>.json), quella
    che ha già quel numero (la più vecchia fra quelle arrivate lì), sennò l'ultima; '' se il contatore non c'è."""
    try:
        with open(os.path.join(progetto, '.claude', 'riassunti', re.sub(r'\s+', '-', nome.strip()) + '.json'), encoding='utf-8') as f:
            sessioni = json.load(f).get('sessioni') or {}
    except (OSError, ValueError, AttributeError):
        return ''
    n = int(numero[1:]) if re.fullmatch(r'r\d+', numero or '') else 0
    coppie = sorted((int(v.get('r') or 0), k) for k, v in sessioni.items() if isinstance(v, dict) and re.fullmatch(r'\w+', k))
    if not coppie:
        return ''
    buone = [c for c in coppie if n and c[0] >= n]
    return 'https://claude.ai/code/session_' + (buone[0] if buone else coppie[-1])[1]


def questa_chat():
    m = re.fullmatch(r'(?:cse_|session_)?(\w+)', os.environ.get('CLAUDE_CODE_REMOTE_SESSION_ID') or '')
    return f'https://claude.ai/code/session_{m.group(1)}' if m else ''


def riga_di(progetto, n):
    """La riga aperta di B<n> in «0. Aspetta Mario» (senza «- »), sennò ''."""
    try:
        with open(os.path.join(progetto, DA_FARE), encoding='utf-8') as f:
            testo = f.read()
    except OSError:
        return ''
    sezione = re.split(r'^## ', testo.split(SEZIONE_0, 1)[1], maxsplit=1, flags=re.M)[0] if SEZIONE_0 in testo else ''
    return next((r[2:] for r in sezione.split('\n') if r.startswith('- ') and re.search(rf'📮\s*B{n}\b', r)), '')


def maiuscola(t):
    return t[:1].upper() + t[1:]


def senza_segni(t):
    return re.sub(r'\*\*|__', '', t).strip()


def corpo(blocco):
    """→ (titolo, testo della pagina): via il capo del blocco, contesto e scelte ognuno sulla sua riga."""
    titolo, fuori, contesto, in_scelte = '', [], '', False
    for r in blocco.strip().split('\n'):
        if CAPO.match(r) or r.startswith('🔗 '):
            continue
        t = TESTA.match(r)
        if t and not titolo and not fuori:
            titolo = senza_segni(t.group(1)).strip(' ·')
            continue
        p = PUNTINA.match(r)
        if p:
            contesto = senza_segni(p.group(1))
            fuori += ['**📌 Di cosa parliamo**', '', maiuscola(p.group(1).strip())]
            continue
        s = SCELTA.match(r)
        if s:
            if not in_scelte:
                fuori += ['', '## Le scelte']
                in_scelte = True
            testa, *resto = PRO.split(s.group(2).strip())
            testa = testa.strip()
            if '**' not in testa:
                testa += '**'
            fuori += ['', f'**{s.group(1)} · {testa}' + ('<br>' if resto else '')]
            for i in range(0, len(resto), 2):
                fuori.append(f'*{resto[i]}:* {resto[i + 1].strip()}' + ('<br>' if i + 2 < len(resto) else ''))
            continue
        if in_scelte and r.strip():
            fuori.append('')
        fuori.append(r)
    if not titolo:
        titolo = re.split(r'(?<=[.!?])\s', contesto, maxsplit=1)[0].rstrip('.')
    return maiuscola(titolo), re.sub(r'\n{3,}', '\n\n', '\n'.join(fuori)).strip()


def pagina(progetto, n, blocco, nome='', link='', risposta='', giorno='', foto=()):
    titolo, testo = corpo(blocco)
    cosa = '👉' if '👉' in blocco.split('\n')[0] else '❓'
    giorno = giorno or datetime.datetime.now(zoneinfo.ZoneInfo('Europe/Rome')).strftime('%d/%m/%Y')
    righe = [f'# {cosa} {titolo or f"B{n}"}', '']
    if link and not risposta:
        righe += [f'**[💬 Rispondi nella chat{": " + nome if nome else ""} ↗]({link})** · '
                  + ('scrivi solo il numero' if cosa == '❓' else 'scrivi «fatto» quando hai finito'), '']
    elif link:
        righe += [f'[💬 Apri la chat{": " + nome if nome else ""} ↗]({link})', '']
    stato = '✅ **chiusa**' if risposta else '🟡 **aperta**'
    righe += [f'{"Domanda" if cosa == "❓" else "Da fare"} B{n} · {giorno} · {stato}', '']
    if risposta:
        righe += [f'> **La tua risposta:** {" ".join(risposta.split())}', '']
    righe += ['---', '', testo]
    for i, f in enumerate(foto, 1):
        righe += ['', f'**Foto {i}**', '', f'![Foto {i}](../../{urllib.parse.quote(f)})']
    return '\n'.join(righe) + '\n'


def percorsi(progetto, n):
    base = os.path.join(progetto, *CARTELLA.split('/'), f'B{n}')
    return base + '.txt', base + '.md'


def leggi(p):
    try:
        with open(p, encoding='utf-8') as f:
            return f.read()
    except OSError:
        return ''


def scrivi(progetto, n, nome='', link='', foto=()):
    """Scrive la pagina dal blocco salvato. → True se c'è il blocco. Una pagina già scritta tiene la sua chat e il giorno."""
    txt, md = percorsi(progetto, n)
    blocco, prima = leggi(txt), leggi(md)
    if not blocco.strip():
        return False
    m = re.search(r'\[💬 [^\]:]*(?:: ([^\]]*?))? ↗\]\((https://[^)]+)\)', prima)
    if m:
        nome, link = nome or m.group(1) or '', link or m.group(2)
    g = re.search(rf'B{n} · (\d\d/\d\d/\d{{4}}) · ', prima)
    foto = foto or [urllib.parse.unquote(x) for x in re.findall(r'!\[Foto \d+\]\(\.\./\.\./([^)]+)\)', prima)]
    with open(md, 'w', encoding='utf-8') as f:
        f.write(pagina(progetto, n, blocco, nome, link, giorno=g.group(1) if g else '', foto=foto))
    return True


def chat_della_riga(progetto, riga):
    """→ (Nome, indirizzo) della chat scritta nella riga («… 📒 Casa del Kit r44 · 📮 B414 · …»)."""
    m = re.search(r'([^\W\d_][\w’\' ]*?) (r?\d+)\s*·\s*📮', riga)
    return (m.group(1).strip(), chat(progetto, m.group(1), m.group(2))) if m else ('', '')


def chiudi(progetto, n, risposta):
    """La pagina diventa «chiusa» con la risposta; la riga esce da Da fare. → cosa ho fatto, in una riga."""
    riga, fatto = riga_di(progetto, n), []
    if leggi(percorsi(progetto, n)[1]) or leggi(percorsi(progetto, n)[0]):
        scrivi(progetto, n, *chat_della_riga(progetto, riga))
        testo = leggi(percorsi(progetto, n)[1])
        adesso = datetime.datetime.now(zoneinfo.ZoneInfo('Europe/Rome')).strftime('%d/%m %H:%M')
        testo = re.sub(r'\*\*\[💬 Rispondi nella chat(.*?\))\*\* · [^\n]*', r'[💬 Apri la chat\1', testo, count=1)
        testo = testo.replace('🟡 **aperta**\n', f'✅ **chiusa** il {adesso}\n\n> **La tua risposta:** {" ".join(risposta.split())}\n', 1)
        with open(percorsi(progetto, n)[1], 'w', encoding='utf-8') as f:
            f.write(testo)
        fatto.append(f'pagina B{n} chiusa')
    if riga:
        p = os.path.join(progetto, DA_FARE)
        testo = leggi(p).replace('- ' + riga + '\n', '', 1)
        with open(p, 'w', encoding='utf-8') as f:
            f.write(testo)
        fatto.append(f'riga tolta da {DA_FARE}')
    return ' · '.join(fatto)


def voce(progetto, nome, numero, titolo):
    """La riga di «⚠️ Aspettano te» coi link: [chat](…) · [B<n> · domanda](…). Quello che non ha indirizzo resta scritto."""
    capo = ' '.join(x for x in (nome, numero) if x)
    c = chat(progetto, nome, numero) if nome else ''
    m = re.match(r'B(\d+)\b', titolo)
    u = indirizzo(progetto, m.group(1)) if m else ''
    pulito = titolo.replace('[', '(').replace(']', ')')
    return (f'[{capo}]({c})' if c else capo) + ' · ' + (f'[{pulito}]({u})' if u else titolo)


def con_link(progetto, n, blocco, anche_non_salvata=False):
    """Il blocco della domanda con «🔗 Apri la pagina» sotto la riga «DOMANDA» (lo legge anche il pannello Sessioni)."""
    u = indirizzo(progetto, n, anche_non_salvata)
    righe = blocco.split('\n')
    i = next((k for k, r in enumerate(righe) if re.search(rf'DOMANDA B{n}\b', r)), None)
    if not u or i is None or any(r.startswith('🔗 ') for r in righe):
        return blocco
    return '\n'.join(righe[:i + 1] + [LINK_PAGINA.format(u)] + righe[i + 1:])


def main():
    a = argparse.ArgumentParser(description='La pagina di una domanda e i link da toccare.')
    a.add_argument('numero', nargs='?')
    a.add_argument('testo', nargs='?', help='file del blocco («-» = stdin); con --chiudi la risposta di Mario')
    a.add_argument('--chiudi', action='store_true')
    a.add_argument('--mancanti', action='store_true')
    a.add_argument('--link', action='store_true')
    a.add_argument('--foto', action='append', default=[])
    a.add_argument('--progetto', default=os.environ.get('CLAUDE_PROJECT_DIR') or RADICE)
    arg = a.parse_args()
    progetto = os.path.abspath(arg.progetto)
    if arg.mancanti:
        fatte = []
        for p in sorted(glob.glob(os.path.join(progetto, *CARTELLA.split('/'), 'B*.txt'))):
            n = os.path.basename(p)[1:-4]
            riga = riga_di(progetto, n) if n.isdigit() and not os.path.exists(p[:-4] + '.md') else ''
            if riga and scrivi(progetto, n, *chat_della_riga(progetto, riga)):
                fatte.append(f'B{n}')
        print('pagine scritte: ' + (', '.join(fatte) or 'nessuna, ci sono già tutte'))
        return 0
    m = re.fullmatch(r'B?(\d+)', arg.numero or '')
    if not m:
        print('pagina-domanda.py: dimmi il numero (es. B414)')
        return 1
    n = m.group(1)
    if arg.chiudi:
        fatto = chiudi(progetto, n, arg.testo) if (arg.testo or '').strip() else ''
        print(fatto or f'pagina-domanda.py: B{n} non chiusa ({"non c’è né pagina né riga" if arg.testo else "manca la risposta di Mario"})')
        return 0 if fatto else 1
    nome, link = chat_della_riga(progetto, riga_di(progetto, n))
    if arg.link:
        titolo = re.search(r'^# \S+ (.*)$', leggi(percorsi(progetto, n)[1]), re.M)
        u = indirizzo(progetto, n)
        if not u:
            print(f'pagina-domanda.py: la pagina di B{n} non è su GitHub (scrivila, commit e push)')
            return 1
        print((f'[{nome}]({link}) · ' if link else '') + f'[B{n} · {titolo.group(1) if titolo else "domanda"}]({u})')
        return 0
    if arg.testo:
        blocco = sys.stdin.read() if arg.testo == '-' else leggi(arg.testo)
        if not blocco.strip():
            print('pagina-domanda.py: blocco vuoto o illeggibile')
            return 1
        os.makedirs(os.path.dirname(percorsi(progetto, n)[0]), exist_ok=True)
        with open(percorsi(progetto, n)[0], 'w', encoding='utf-8') as f:
            f.write(blocco.strip() + '\n')
    mancano = [f for f in arg.foto if not os.path.isfile(os.path.join(progetto, f))]
    if mancano:
        print(f'pagina-domanda.py: foto che non ci sono nel progetto: {", ".join(mancano)}')
        return 1
    if not scrivi(progetto, n, nome, link or questa_chat(), arg.foto):
        print(f'pagina-domanda.py: manca {CARTELLA}/B{n}.txt (passa il file del blocco)')
        return 1
    print(f'{CARTELLA}/B{n}.md scritta · commit e push, poi: python3 -I tools/pagina-domanda.py --link B{n}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
