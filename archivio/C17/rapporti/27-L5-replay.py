#!/usr/bin/env python3
"""L5 (C17): per ogni blocco di fine turno delle voci che si ripetono, cosa è successo PRIMA e DOPO nello stesso turno.
Serve a provare le cause (rapporto 27). Legge soltanto.
Uso: python3 -I archivio/C17/rapporti/27-L5-replay.py <registro.jsonl> [cartella del progetto]
Per ogni blocco stampa: ora italiana, voce, i gesti del turno prima del blocco (titoli dati, tocchi a DA-FARE.md,
strumenti delle domande, lettura delle notifiche, ora dell'ultimo strumento), e i gesti dopo il blocco.
Per «Promessa senza voce» ripassa il messaggio nel controllo di ADESSO (.claude/hooks/promesse.py) e dice se la frase
fermerebbe ancora, e quale regola la prende."""
import datetime
import importlib.util
import json
import os
import re
import sys

STOP = re.compile(r'\[command hook (\d+)\]:\s*([^\n]*)')
VOCI = ('Promessa a Mario senza voce', 'Segno delle domande nel titolo', 'Il turno finisce con una',
        'Notifica non letta', 'Domanda a Mario poco chiara', 'righe di oggi')
STRUMENTI_DOMANDE = ('titolo.py', 'domanda.py', 'prevolo.py', 'numero-scheda.py')
CITATA = re.compile(r'«([^»]{6,})»')
IN_CODA = re.compile(r'in coda dalle (\d\d:\d\d)')


def testo_di(v):
    c = (v.get('message') or {}).get('content')
    if isinstance(c, list):
        return ' '.join(str(p.get('text') or '') for p in c if isinstance(p, dict) and p.get('type') == 'text')
    return str(c or '')


def ora(v):
    try:
        t = datetime.datetime.fromisoformat(str(v.get('timestamp')).replace('Z', '+00:00'))
        return (t + datetime.timedelta(hours=1)).strftime('%d/%m %H:%M:%S')
    except ValueError:
        return '?'


def gesti(v):
    """[(nome, cosa)] degli strumenti chiamati in una voce «assistant» della chat (non di un aiutante)."""
    fuori = []
    c = (v.get('message') or {}).get('content')
    for p in c if isinstance(c, list) else []:
        if not isinstance(p, dict) or p.get('type') != 'tool_use':
            continue
        nome, dati = str(p.get('name')), p.get('input') or {}
        if nome.endswith('set_session_title'):
            fuori.append(('TITOLO', str(dati.get('title'))))
        elif nome in ('Edit', 'Write') and str(dati.get('file_path', '')).endswith('docs/DA-FARE.md'):
            fuori.append(('DA-FARE', nome))
        elif nome == 'Bash':
            comando = str(dati.get('command'))
            usati = [s for s in STRUMENTI_DOMANDE if s in comando]
            if 'DA-FARE.md' in comando and re.search(r'sed -i|>>|python3', comando):
                usati.append('tocca DA-FARE')
            fuori.append(('Bash', ','.join(usati)) if usati else ('altro', ''))
        elif nome == 'ReadNotifications':
            fuori.append(('NOTIFICHE', ''))
        else:
            fuori.append(('altro', ''))
    return fuori


def vera_di_mario(v):
    """Un messaggio che apre un turno: di Mario, una sveglia o una notifica (non un risultato di strumento né un hook)."""
    if v.get('type') != 'user' or v.get('isMeta'):
        return False
    c = (v.get('message') or {}).get('content')
    if isinstance(c, list) and any(isinstance(p, dict) and p.get('type') == 'tool_result' for p in c):
        return False
    return True


def riassumi(lista):
    parti, altri = [], 0
    for nome, cosa in lista:
        if nome == 'altro':
            altri += 1
        else:
            parti.append(f'{nome}«{cosa[:70]}»' if cosa else nome)
    return ' · '.join(parti + ([f'altri strumenti {altri}'] if altri else [])) or 'nessuno strumento'


def main(registro, progetto):
    voci = []
    with open(registro, encoding='utf-8', errors='replace') as f:
        for riga in f:
            try:
                v = json.loads(riga)
            except ValueError:
                continue
            if v.get('isSidechain'):
                continue
            if v.get('type') in ('user', 'assistant'):
                voci.append(v)
    promesse = None
    try:
        spec = importlib.util.spec_from_file_location('promesse', os.path.join(progetto, '.claude', 'hooks', 'promesse.py'))
        promesse = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(promesse)
    except Exception as e:  # il controllo di adesso non si carica: lo dico, il resto va avanti
        print(f'(promesse.py non caricato: {e})')
    for i, v in enumerate(voci):
        if v.get('type') != 'user' or not v.get('isMeta'):
            continue
        testo = testo_di(v)
        if not testo.startswith('Stop hook feedback'):
            continue
        for numero, corpo in STOP.findall(testo):
            voce = next((n for n in VOCI if n in corpo), None)
            if not voce:
                continue
            prima, finale, ultimo_strumento, k = [], '', '', i - 1
            while k >= 0 and not vera_di_mario(voci[k]) and not testo_di(voci[k]).startswith('Stop hook feedback'):
                if voci[k].get('type') == 'assistant':
                    g = gesti(voci[k])
                    prima = g + prima
                    if g and not ultimo_strumento:
                        ultimo_strumento = ora(voci[k])
                    if not finale and testo_di(voci[k]).strip():
                        finale = testo_di(voci[k])
                k -= 1
            dopo, risposta, k = [], '', i + 1
            while k < len(voci) and not vera_di_mario(voci[k]) and not testo_di(voci[k]).startswith('Stop hook feedback'):
                if voci[k].get('type') == 'assistant':
                    dopo += gesti(voci[k])
                    if testo_di(voci[k]).strip():
                        risposta = testo_di(voci[k])
                k += 1
            print(f'== {ora(v)} · Stop {numero} · {voce}')
            print(f'   prima: {riassumi(prima)} · ultimo strumento {ultimo_strumento or "—"} · messaggio di {len(finale)} caratteri')
            print(f'   dopo:  {riassumi(dopo)} · risposta: «{" ".join(risposta.split())[:160]}»')
            if voce.startswith('Notifica'):
                m = IN_CODA.search(corpo)
                print(f'   in coda dalle {m.group(1) if m else "?"} · ultimo strumento prima del messaggio: {ultimo_strumento[6:11] or "—"}')
            if voce.startswith('Promessa') and promesse is not None:
                citata = (CITATA.search(corpo) or [None, ''])[1]
                try:
                    adesso = promesse.frasi_promesse(finale)
                except Exception as e:
                    adesso = [f'(errore: {e})']
                ancora = any(citata[:25] in a or a[:25] in citata for a in adesso) if citata else False
                regola = next((n for n, r in enumerate(promesse.PROMESSE) if r.search(citata)), None)
                print(f'   frase: «{citata[:110]}» · regola n. {regola} · col controllo di adesso ferma ancora: {"SÌ" if ancora else "no"}')


if __name__ == '__main__':
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else '.')
