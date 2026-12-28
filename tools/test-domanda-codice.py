#!/usr/bin/env python3
# Prova di .claude/hooks/domanda_codice.py (chiamato da da-solo.py prompt): «B400» da solo fa arrivare alla chat il testo
# intero della domanda, da copiare, con le sue foto. Progetto finto.
import json, os, re, subprocess, sys, tempfile

QUI = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HOOK = os.path.join(QUI, '.claude', 'hooks', 'da-solo.py')
rossi = []


def controlla(cond, nome):
    print(('ok ' if cond else 'ERRORE: ') + nome)
    if not cond:
        rossi.append(nome)


def scrivi(percorso, testo):
    os.makedirs(os.path.dirname(percorso), exist_ok=True)
    with open(percorso, 'w', encoding='utf-8') as f:
        f.write(testo)


with tempfile.TemporaryDirectory() as d:
    domanda = lambda c, t: f'❓ DOMANDE\n**DOMANDA {c} · {t}?**\n📌 Di cosa parliamo: prova.\n1 · Sì\n2 · No\n\n💡 Consiglio: la 1, perché basta.'
    scrivi(f'{d}/docs/domande/B400.txt', domanda('B400', 'Che colore'))
    scrivi(f'{d}/docs/domande/B401.txt', domanda('B401', 'Che forma'))
    scrivi(f'{d}/docs/domande/B402.txt', domanda('B402', 'Che misura'))
    scrivi(f'{d}/docs/DA-FARE.md', '## 0. Aspetta Mario\n- 22/12 · 📮 B400 · ❓ colore\n')
    scrivi(f'{d}/docs/DA-FARE-FATTE.md', '- 22/12 · 📮 B401 · ❓ forma ✅ Mario 22/12 20:36: «401 1»\n- 22/12 · 📮 B402 · ❓ misura, tolta\n')
    scrivi(f'{d}/archivio/colori.jpg', 'x')
    riga = lambda tipo, pezzi: json.dumps({'type': tipo, 'message': {'content': pezzi}}, ensure_ascii=False, separators=(',', ':'))
    testo = lambda t: [{'type': 'text', 'text': t}]
    registro = f'{d}/registro.jsonl'
    scrivi(registro, '\n'.join([
        riga('user', testo('fammi vedere')),
        riga('assistant', [{'type': 'tool_use', 'name': 'SendUserFile', 'input': {'files': ['archivio/colori.jpg', 'note.txt']}}]),
        riga('assistant', testo(domanda('B500', 'Quale foto') + '\n\n⚙️ Motore: resta')),
        riga('user', testo('altro')),
        riga('assistant', testo('❓ DOMANDE\n🔁 DOMANDA B500 · una rimasta indietro\n📌 Quale foto.\n1 · Prima\n2 · Seconda\n───\n📋 Piano')),  # C24: ripetuta corta, senza foto
        riga('assistant', testo(domanda('B501', 'Solo in chat') + '\n───\n📋 Piano')),
        riga('assistant', testo('⚠️ Aspettano te: 1\n- B502 · nominata e basta\nResta la **DOMANDA B501**, sopra.'))]))

    def manda(p, **altro):
        r = subprocess.run([sys.executable, '-I', HOOK, 'prompt'], input=json.dumps({'session_id': 's', 'prompt': p, 'transcript_path': registro, 'cwd': d, **altro}),
                           capture_output=True, text=True, env={**os.environ, 'CLAUDE_PROJECT_DIR': d}, timeout=20)
        try:
            return json.loads(r.stdout)
        except ValueError:
            return {}
    nota = lambda r: (r.get('hookSpecificOutput') or {}).get('additionalContext', '')

    for p in ('B400', 'b 400?', 'domanda B400', '400', ' B400. '):
        r = manda(p)
        controlla('decision' not in r and 'Che colore' in nota(r) and '1 · Sì\n\n2 · No' in nota(r) and 'scrivi: B400 1' in nota(r), f'«{p}»: la domanda torna intera')
    controlla(re.search(r'(?m)^🔁 DOMANDA B400\b', nota(r)) and not re.search(r'(?m)^\W*DOMANDA B400\b', nota(r).replace('🔁 DOMANDA B400', '')),
              'un titolo solo, nella forma delle domande rifatte: due righe facevano chiedere allo Stop anche le altre (24/12)')
    r = manda('B401')
    controlla('decision' not in r and 'Hai già risposto: Mario 22/12 20:36: «401 1»' in nota(r) and 'Per rispondere' not in nota(r), 'già risposta: lo dice, e non chiede di rispondere')
    r = manda('B402')  # C24-y: chiusa senza «✅ …» nella riga
    controlla('✅ Questa è già chiusa.' in nota(r) and 'Hai già risposto' not in nota(r), 'chiusa senza la risposta scritta: «già chiusa», mai «Hai già risposto:» col vuoto dopo')
    r = manda('B400 e B501')
    controlla('decision' not in r and 'Che colore' in nota(r) and 'Solo in chat' not in nota(r) and 'Appena rispondi ti do la B501' in nota(r),
              'due codici insieme: le scelte di una sola, l\'altra al messaggio dopo (Mario 25/12)')
    r = manda('B501')
    controlla('decision' not in r and 'Solo in chat' in nota(r) and '📋' not in nota(r), 'quella solo in chat viene dal registro')
    for p in ('B400 1', '400 1', 'B400 1, B401 2', '423 1', '1', '21', '999', 'B400 non mi piace', 'metti B400 nel kit', 'vai'):
        r = manda(p)
        controlla(r.get('decision') is None and 'rivedere una domanda' not in nota(r) and 'Non trovo il testo' not in nota(r), f'«{p}»: è una risposta o un ordine, arriva alla chat')
    r = manda('B500')
    controlla(r.get('decision') is None and 'archivio/colori.jpg' in nota(r) and 'note.txt' not in nota(r) and 'Quale foto' in nota(r), 'domanda con foto, ripetuta corta: testo e foto della prima volta')
    r = manda('B502')
    controlla(r.get('decision') is None and 'Non trovo il testo di B502' in nota(r), 'testo che non si trova: la chat lo cerca, mai una domanda inventata')
    controlla('send_later' not in nota(manda('B400')), 'modo «da solo» spento: nessuna sveglia')
    subprocess.run(['git', 'init', '-q', d], check=True)
    manda('continua da solo')
    controlla('send_later' in nota(manda('B400')), 'modo «da solo» acceso: la domanda rifatta non ferma il lavoro')
    controlla(manda('B400', agent_id='a1') == {}, 'il messaggio a un aiutante non è di Mario')
    # Kit 144 (Mario 28/12 «R e poi il suo numero»): la lettera del progetto, scritta come viene
    os.makedirs(f'{d}/.claude', exist_ok=True)
    scrivi(f'{d}/.claude/progetto.json', '{"titoli": {"lettera": "R", "lettere": {"Concierge": "RC"}}}')
    scrivi(f'{d}/docs/domande/R506.txt', domanda('R506', 'Il numero nuovo'))
    for p in ('R506', 'r506', 'r 506?', '506', 'B506', 'domanda R506'):
        controlla('Il numero nuovo' in nota(manda(p)), f'«{p}»: torna la R506')
    for p in ('B400', '400', 'R400'):
        controlla('Che colore' in nota(manda(p)), f'«{p}»: la domanda chiusa prima delle lettere, rimasta B400')
    prima_fare = open(f'{d}/docs/DA-FARE.md', encoding='utf-8').read()
    scrivi(f'{d}/docs/DA-FARE.md', prima_fare + '\n- 26/12 · 🟡 Concierge r1 · 📮 RC507 · 👉 dal portatile aprire una chat\n')
    for p in ('RC507', 'rc507', '507'):
        controlla('RC507' in nota(manda(p)), f'«{p}»: una cosa da fare aperta, senza il testo salvato, si riconosce dalla sua riga')
    scrivi(f'{d}/docs/DA-FARE.md', prima_fare)
    controlla('Che colore' not in nota(manda('S400')), 'la S400 è di un altro progetto: mai la B400 di qui')

print(f'Domanda a richiesta: {"TUTTO VERDE" if not rossi else str(len(rossi)) + " ROSSI"}')
sys.exit(1 if rossi else 0)
