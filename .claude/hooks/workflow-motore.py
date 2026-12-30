#!/usr/bin/env python3
"""Aiutanti dei Workflow mai su Fable o «max» ereditati (C9-4-2, 14/12; gemello S4 ~31 $/giorno). Per tutto il kit.

Il 13/12 28 aiutanti dei Workflow su 28 sono partiti col motore della chat (Fable, `modelNotNamed`) e 19 a «max»:
105 $ in un giorno. La guida dello strumento dice «Default to omitting [model]», quindi Claude non lo scrive.
`aiutanti.py` guarda solo l'Agent tool; questo guarda i copioni del Workflow (anche quelli lanciati con `scriptPath`:
14 lanci su 17 del 13/12).

PreToolUse su `Workflow`. Solo se la chat è su Fable (motore dell'ultima risposta nella trascrizione) o a «max»
(`effort.level` dell'hook o CLAUDE_EFFORT). Per ogni `agent(...)` del copione:
- chat su Fable: serve `model`, oppure un `agentType` dedicato (cercatore, analista: decide il loro file);
- chat a «max»: serve `effort`.
Scritto apposta = resta (anche `model: 'fable'` o `effort: 'max'`). Opzioni non leggibili (una variabile): passa.
Modo (`.claude/progetto.json` › "workflow_motore"): "nega" (di serie) = nega e dice quali righe; "metti" = solo per i
copioni in linea li riscrive lui (`updatedInput` + "allow"), con un aiutante `__kitAgent` che mette `model: 'opus'` e
`effort: 'high'` solo dove mancano; per `scriptPath` resta "nega"; "spento" = niente.
Un guasto dell'hook lascia passare (non ferma il lavoro: la regola «parte solo se lo scrivo io» resta a workflow-mario.py).
Prova: python3 -I tools/test-workflow-motore.py
"""
import json
import os
import re
import sys

GENERICI = {'', 'general-purpose', 'claude', 'workflow-subagent'}
LIVELLI = ('low', 'medium', 'high', 'xhigh', 'max')
MARCA = '__kitAgent'
CODA = 2_000_000  # byte letti dalla fine della trascrizione per trovare il motore della chat


def maschera(s):
    """→ lista di bool: True dove il carattere è codice (non stringa né commento). Le espressioni ${...} dei template
    sono codice. Le espressioni regolari non si riconoscono (rare nei copioni): un copione che confonde il conto
    finisce in parentesi sbilanciate e l'hook lascia passare."""
    m = [False] * len(s)
    i, n = 0, len(s)
    pila = []  # per ogni ${ aperto: profondità delle graffe dentro
    stato = 'c'
    while i < n:
        ch = s[i]
        if stato == 'c':
            if ch == '/' and s.startswith('//', i):
                stato = 'l'; i += 2; continue
            if ch == '/' and s.startswith('/*', i):
                stato = 'b'; i += 2; continue
            if ch in '\'"':
                stato = ch; i += 1; continue
            if ch == '`':
                stato = 't'; i += 1; continue
            if pila and ch == '{':
                pila[-1] += 1
            elif pila and ch == '}':
                if pila[-1] == 0:
                    pila.pop(); stato = 't'; i += 1; continue
                pila[-1] -= 1
            m[i] = True
            i += 1
        elif stato == 'l':
            if ch == '\n':
                stato = 'c'
            i += 1
        elif stato == 'b':
            if s.startswith('*/', i):
                stato = 'c'; i += 2; continue
            i += 1
        elif stato in '\'"':
            if ch == '\\':
                i += 2; continue
            if ch == stato or ch == '\n':
                stato = 'c'
            i += 1
        else:  # template
            if ch == '\\':
                i += 2; continue
            if ch == '`':
                stato = 'c'; i += 1; continue
            if s.startswith('${', i):
                pila.append(0); stato = 'c'; i += 2; continue
            i += 1
    return m


def argomenti(s, m, aperta):
    """→ (lista dei testi degli argomenti, posizione della ')') o None se sbilanciato."""
    prof, inizio, args = 0, aperta + 1, []
    for j in range(aperta + 1, len(s)):
        if not m[j]:
            continue
        c = s[j]
        if c in '([{':
            prof += 1
        elif c in ')]}':
            if prof == 0:
                if c != ')':
                    return None
                args.append(s[inizio:j])
                return [a for a in args if a.strip()], j
            prof -= 1
        elif c == ',' and prof == 0:
            args.append(s[inizio:j]); inizio = j + 1
    return None


CHIAMATA = re.compile(r'(?<![\w$.])agent\s*\(')


def chiamate(s):
    """→ [(riga, inizio, args)] per ogni agent( nel codice; None se il copione non si legge."""
    m = maschera(s)
    out = []
    for x in CHIAMATA.finditer(s):
        if not m[x.start()]:
            continue
        if re.search(r'function\s*$', s[max(0, x.start() - 20):x.start()]):
            continue  # una funzione propria chiamata agent: non è lo strumento
        r = argomenti(s, m, x.end() - 1)
        if r is None:
            return None
        out.append((s.count('\n', 0, x.start()) + 1, x.start(), r[0]))
    return out


def chiave(testo, nome):
    return re.search(r'(?<![\w$.])[\'"]?%s[\'"]?\s*[:,}]' % nome, testo) is not None


def mancano(args, fable, massimo):
    """→ insieme di 'model'/'effort' che mancano a una chiamata; vuoto = a posto o non si sa."""
    if len(args) < 2:
        opz = '{}'
    else:
        opz = args[1].strip()
    if not opz.startswith('{'):
        return set()  # una variabile o una chiamata: non si sa, passa
    if re.search(r'\.\.\.\s*[A-Za-z_$]', opz):
        # spread di una variabile (...BASE): può contenere model/effort; solo il letterale si giudica
        return set()
    via = set()
    if fable and not chiave(opz, 'model'):
        t = re.search(r'agentType\s*:\s*([\'"`])([^\'"`]*)\1', opz)
        if not chiave(opz, 'agentType') or (t and t.group(2) in GENERICI):
            via.add('model')
    if massimo and not chiave(opz, 'effort'):
        via.add('effort')
    return via


def chat_su_fable(percorso):
    """Motore dell'ultima risposta della chat principale (None = non si sa)."""
    with open(percorso, 'rb') as f:
        f.seek(0, 2)
        f.seek(max(0, f.tell() - CODA))
        righe = f.read().decode('utf-8', 'replace').splitlines()
    for riga in reversed(righe):
        if '"assistant"' not in riga:
            continue
        try:
            v = json.loads(riga)
        except ValueError:
            continue
        if v.get('type') != 'assistant' or v.get('isSidechain'):
            continue
        mod = str((v.get('message') or {}).get('model') or '')
        if mod and mod != '<synthetic>':
            return 'fable' in mod.lower()
    return None


def modo(cwd):
    try:
        with open(os.path.join(cwd or '.', '.claude', 'progetto.json'), encoding='utf-8') as f:
            v = json.load(f).get('workflow_motore', 'nega')
        return v if v in ('nega', 'metti', 'spento') else 'nega'
    except Exception:
        return 'nega'


def aiutante(fable, massimo):
    righe = ['', '// Aggiunto dall\'hook workflow-motore.py del kit (C9-4-2): mette solo ciò che manca, scritto apposta resta.',
             'function %s(p, o) {' % MARCA, '  const x = Object.assign({}, o || {})']
    if fable:
        righe.append("  if (x.model === undefined && (x.agentType === undefined || %s.includes(x.agentType))) x.model = 'opus'"
                     % json.dumps(sorted(GENERICI)))
    if massimo:
        righe.append("  if (x.effort === undefined) x.effort = 'high'")
    righe += ['  return agent(p, x)', '}', '']
    return '\n'.join(righe)


def riscrivi(s, fable, massimo):
    """Ogni agent( del codice diventa __kitAgent(; la funzione va in fondo (le dichiarazioni salgono in cima da sole)."""
    m = maschera(s)
    pezzi, ultimo = [], 0
    for x in CHIAMATA.finditer(s):
        if not m[x.start()] or re.search(r'function\s*$', s[max(0, x.start() - 20):x.start()]):
            continue
        pezzi += [s[ultimo:x.start()], MARCA]
        ultimo = x.start() + len('agent')
    pezzi.append(s[ultimo:])
    return ''.join(pezzi).rstrip('\n') + '\n' + aiutante(fable, massimo)


def esci(uscita):
    print(json.dumps({'hookSpecificOutput': dict(hookEventName='PreToolUse', **uscita)}, ensure_ascii=False))
    return 0


def main():
    try:
        d = json.load(sys.stdin)
    except Exception:
        return 0
    if d.get('tool_name') != 'Workflow':
        return 0
    m = modo(d.get('cwd'))
    if m == 'spento':
        return 0
    i = d.get('tool_input') or {}
    liv = str((d.get('effort') or {}).get('level') or os.environ.get('CLAUDE_EFFORT') or '')
    massimo = liv == 'max'
    try:
        fable = bool(chat_su_fable(d.get('transcript_path') or ''))
    except Exception:
        fable = False
    if not (fable or massimo):
        return 0
    if isinstance(i.get('script'), str):
        testo, dove = i['script'], 'nel copione'
    elif isinstance(i.get('scriptPath'), str):
        with open(i['scriptPath'], encoding='utf-8') as f:
            testo = f.read()
        dove, m = 'nel file %s' % i['scriptPath'], 'nega'
    else:
        return 0  # workflow salvato per nome: il copione non si vede da qui
    if MARCA in testo:
        return 0  # già riscritto da questo hook
    cc = chiamate(testo)
    if not cc:
        return 0  # nessun agent() o copione che non si legge: passa
    buchi = [(r, mancano(a, fable, massimo)) for r, _, a in cc]
    buchi = [(r, v) for r, v in buchi if v]
    if not buchi:
        return 0
    if m == 'metti' and 'script' in i:
        nuovo = dict(i, script=riscrivi(testo, fable, massimo))
        return esci(dict(permissionDecision='allow', updatedInput=nuovo,
                         permissionDecisionReason='workflow-motore: motore/livello messi dove mancavano'))
    elenco = '; '.join('riga %d: manca %s' % (r, ' e '.join('`%s`' % k for k in sorted(v))) for r, v in buchi[:6])
    if len(buchi) > 6:
        elenco += '; e altre %d' % (len(buchi) - 6)
    cosa = []
    if fable:
        cosa.append("`model` (la chat è su Fable: senza, ogni aiutante eredita Fable; 'sonnet' per il lavoro meccanico, "
                    "'opus' per giudizio e verifiche, 'fable' solo per un pensatore della skill fable-opus)")
    if massimo:
        cosa.append("`effort` (la chat è a «max»: senza, ogni aiutante va a «max»; di solito 'high', 'max' solo apposta)")
    return esci(dict(permissionDecision='deny', permissionDecisionReason=(
        'Workflow fermo (C9-4-2, 13/12: 28 aiutanti su Fable e 19 a «max» ereditati = 105 $ in un giorno): scrivi '
        + ' e '.join(cosa) + ' in ogni agent() ' + dove + ' (' + elenco + '), poi rilancia. Un agentType dedicato '
        '(cercatore, analista) vale come motore scritto.')))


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
