#!/usr/bin/env python3
"""Pagine Artifact che salvano dati: prima di pubblicarle, chi la usa e se ha l'account Claude (E654, C576).

Perché (Mario 08/12 17:00 «che figura doveva salvare da solo», 17:02 «mi fai fare figuracce»): la pagina «Domande per
la collega di HK» salvava le risposte col database della pagina (`claude.use("db")`), che per chi apre il link SENZA account Claude
è `null` (guida della piattaforma, skill `artifact-capabilities`, «db»). La collega ha risposto dal suo iPhone senza account:
risposte rimaste sul telefono, database vuoto. Il limite era noto, ma la pagina è stata provata solo con l'accesso a Claude.

PreToolUse (Artifact, e nel cloud mcp__claude-artifacts__publish_version, publish_files, edit_version: dal 12/2026 le pagine passano di lì e
il controllo, legato al solo «Artifact», non scattava più; Kit 148): una pubblicazione (action publish o assente, non `asset`) che dichiara `db`, `artifact`, `self`,
`comments` o `assets`, o il cui file chiama `use("db")` / `use("artifact")` / `use("self")`, passa solo se il file ha il
segno `chi-la-usa:` (di solito un commento HTML in cima) con UNA di queste:
- `con-account` → chi la usa ha sempre l'account Claude (es. Mario);
- `senza-account` + `provata-disconnessa` → qualcuno la apre senza account: i dati arrivano per un'altra strada (nostro
  server) e la pagina è stata provata dal link pubblico SENZA accesso, come la userà quella persona.
Senza il segno, o con `senza-account` senza `provata-disconnessa`: «deny» col motivo. Qualunque errore: silenzio, uscita 0.
Prova: python3 -I tools/test-artifact-salva.py
"""
import json
import os
import re
import sys

SALVANO = {'db', 'artifact', 'self', 'comments', 'assets'}
USA = re.compile(r"""use\(\s*["'](db|artifact|self)["']""")
SEGNO = re.compile(r'chi-la-usa:\s*([^\n>]*)', re.IGNORECASE)

MOTIVO = ("Pagina che salva dati (E654, C576 «che figura doveva salvare da solo»): chi apre il link SENZA account Claude "
          "non salva niente (`db` = null, anche `artifact` e `comments`). Prima di pubblicare scrivi nel file un commento "
          "`<!-- chi-la-usa: con-account -->` se chi la usa ha sempre l'account Claude (es. Mario), oppure "
          "`<!-- chi-la-usa: senza-account · <come arrivano i dati> · provata-disconnessa -->` se la apre anche chi non "
          "l'ha (colleghi, ospiti): i dati devono arrivare da soli per un'altra strada (nostro server), e la provi dal link "
          "pubblico SENZA accesso, come la userà lei. Se non si può: domanda 🛑 a Mario con l'effetto («le risposte restano "
          "sul suo telefono finché non tocca Manda»), prima di pubblicare. Poi rilancia.")
MOTIVO_PROVA = ("Pagina «senza-account» (E654): manca `provata-disconnessa` nel segno `chi-la-usa:`. Aprila dal link "
                "pubblico SENZA accesso a Claude (browser pulito), fai il giro della persona vera e controlla che i dati "
                "arrivino dove li leggi; poi aggiungi `provata-disconnessa` e rilancia.")


def testo_pubblicato(nome, ing, cwd):
    """→ (testo che sta per andare nella pagina, dichiara capacità che salvano?), per lo strumento vecchio e per quelli del cloud."""
    def leggi(percorso, estensioni=('.html', '.htm')):
        percorso = str(percorso or '')
        if not percorso.lower().endswith(estensioni):
            return ''
        try:
            with open(percorso if os.path.isabs(percorso) else os.path.join(cwd, percorso), encoding='utf-8', errors='ignore') as f:
                return f.read()
        except OSError:
            return ''
    if nome == 'Artifact':
        if str(ing.get('action') or 'publish') != 'publish' or ing.get('asset') or ing.get('type_url'):
            return '', False
        testo, capacita = leggi(ing.get('file_path')), ing.get('capabilities')
        return testo, bool(testo) and isinstance(capacita, dict) and bool(SALVANO & set(capacita))
    voci = lambda campo: [v for v in ing.get(campo) or [] if isinstance(v, dict)]
    if nome.endswith('__publish_version'):
        return str(ing.get('content') or ''), False
    if nome.endswith('__publish_files'):
        return '\n'.join(leggi(v.get('path'), ('.html', '.htm', '.js', '.mjs')) for v in voci('files')), False
    if nome.endswith('__edit_version'):  # conta solo ciò che la correzione aggiunge: il resto della pagina è già passato di qui
        nuovi = [v for v in voci('edits') if not USA.search(str(v.get('old_text') or ''))]
        return '\n'.join(str(v.get('new_text') or '') for v in nuovi), False
    return '', False


def nega(motivo):
    print(json.dumps({'hookSpecificOutput': {'hookEventName': 'PreToolUse', 'permissionDecision': 'deny',
                                             'permissionDecisionReason': motivo}}, ensure_ascii=False))


def main():
    try:
        dati = json.load(sys.stdin)
    except Exception:
        return 0
    testo, dichiara = testo_pubblicato(str(dati.get('tool_name') or ''), dati.get('tool_input') or {}, str(dati.get('cwd') or os.getcwd()))
    if not dichiara and not USA.search(testo):
        return 0
    segno = SEGNO.search(testo)
    if not segno:
        nega(MOTIVO)
        return 0
    valore = segno.group(1).lower()
    if 'senza-account' in valore and 'provata-disconnessa' not in valore:
        nega(MOTIVO_PROVA)
        return 0
    if 'con-account' not in valore and 'senza-account' not in valore:
        nega(MOTIVO)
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
