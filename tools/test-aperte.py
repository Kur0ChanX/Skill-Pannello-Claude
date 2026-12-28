#!/usr/bin/env python3
# Prova di .claude/hooks/aperte.py (C16, B426, B427), chiamato da da-solo.py: «aperte» dà alla chat la lista di questo
# progetto; al primo messaggio del giorno fine-turno.py torna a mostrarla intera; il controllo di chiusura, solo nella chat
# capo, trova le cose che nessun elenco tiene ed è muto quando è tutto a posto. Progetto finto.
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

QUI = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
rossi = 0


def controlla(vero, cosa):
    global rossi
    rossi += not vero
    print(('ok ' if vero else 'ERRORE: ') + cosa)


def scrivi(d, percorso, testo):
    os.makedirs(os.path.dirname(os.path.join(d, percorso)), exist_ok=True)
    with open(os.path.join(d, percorso), 'w', encoding='utf-8') as f:
        f.write(testo)


SANO = ('# Da fare\n## 0. Aspetta Mario\n- 20/12 · 🟡 Main r2 · 📮 B7 · ❓ C5: colore del bordo\n- 19/12 · 🔎 · 🟢 Main r2 · 📮 B6 · C5: prova mia\n\n'
        '## 1. Claude da solo\n- 21/12 · C6 · Pannello nuovo, in coda\n')
MALATO = SANO + '- 21/12 · C6 · Pulizia dei rami: correzione pronta, manca il sì di Mario\n'

with tempfile.TemporaryDirectory() as d:
    for c in ('.claude/hooks', 'tools'):
        shutil.copytree(os.path.join(QUI, c), os.path.join(d, c), ignore=shutil.ignore_patterns('__pycache__', 'test-*'))
    subprocess.run(['git', 'init', '-q', d], check=True)
    scrivi(d, '.claude/progetto.json', '{"titoli": {"sigla": "ABC"}}')
    scrivi(d, 'docs/DA-FARE.md', SANO)
    scrivi(d, 'docs/lavori-in-corso/C5-bordo.md', '# C5 · Bordo\n')
    registro = os.path.join(d, 'chat.jsonl')

    def titolo(testo):
        with open(registro, 'w', encoding='utf-8') as f:
            f.write(json.dumps({'type': 'user', 'message': {'role': 'user', 'content': 'ciao'}}) + '\n')
            f.write(json.dumps({'type': 'assistant', 'message': {'role': 'assistant', 'content': [
                {'type': 'tool_use', 'id': 't1', 'name': 'mcp__claude-code-remote__set_session_title',
                 'input': {'session_id': 'session_01A', 'title': testo}}]}}, ensure_ascii=False) + '\n')
            f.write(json.dumps({'type': 'user', 'message': {'role': 'user', 'content': [
                {'type': 'tool_result', 'tool_use_id': 't1', 'content': '{"ok": true}'}]}}) + '\n')

    def manda(testo, giorno='2026-12-22', **altro):
        r = subprocess.run([sys.executable, '-I', os.path.join(d, '.claude/hooks/da-solo.py'), 'prompt'], capture_output=True, text=True, timeout=30,
                           input=json.dumps({'prompt': testo, 'session_id': 's1', 'cwd': d, 'transcript_path': registro, **altro}),
                           env=dict(os.environ, CLAUDE_PROJECT_DIR=d, APERTE_OGGI=giorno, DA_SOLO_ORA='2026-12-22T10:00:00+00:00'))
        return json.loads(r.stdout)['hookSpecificOutput']['additionalContext'] if r.stdout.strip() else ''

    def buchi():
        r = subprocess.run([sys.executable, '-I', os.path.join(d, '.claude/hooks/aperte.py'), 'buchi'], capture_output=True, text=True, timeout=30,
                           env=dict(os.environ, CLAUDE_PROJECT_DIR=d, APERTE_OGGI='2026-12-22'))
        return r.stdout.strip()

    def ricordo(metti=False):
        """Ciò che fine-turno.py ricorda di aver già mostrato: `metti` lo scrive, sennò dice se c'è ancora."""
        file = [os.path.join(d, '.git', n) for n in ('fondo-visto.json', 'ti-devo-visto.json')]
        if metti:
            for f in file:
                open(f, 'w').write('{}')
        return all(os.path.exists(f) for f in file)

    titolo('🔔 🟢 ABC Main r2 · bordo')
    n = manda('aperte')
    controlla('B7' in n and 'Aspettano te' in n, '«aperte»: le cose di questo progetto')
    controlla('list_sessions' not in n, 'le altre chat non si leggono (B427 = 2)')
    controlla('B6' not in n, 'le prove 🔎 non sono cose di Mario')
    controlla(all('B7' in manda(t) for t in ('Aperte?', 'cose aperte', 'domande aperte', 'Cosa è rimasto aperto?')), 'altri modi di scriverlo')
    controlla(all('B7' not in manda(t) for t in ('aperte le finestre?', 'le domande aperte vanno chiuse', 'apri')), 'una frase normale non è il comando')

    ricordo(True)
    controlla(manda('sistema il bordo', '2026-12-23') == '' and not ricordo(), 'primo messaggio del giorno: la lista torna intera, senza testo in più')
    ricordo(True)
    controlla(manda('e adesso il titolo', '2026-12-23') == '' and ricordo(), 'secondo messaggio dello stesso giorno: resta corta')
    controlla(manda('<task-notification>finito</task-notification>', '2026-12-24') == '' and ricordo(), 'un avviso del sistema non è Mario')
    controlla(manda('da solo: riprendi dal punto esatto', '2026-12-24') == '' and ricordo(), 'la mia sveglia non è Mario')
    controlla(manda('brief', '2026-12-24', agent_id='a1') == '' and ricordo(), 'il brief di un aiutante non conta')
    controlla(manda('ciao', '2026-12-24') == '' and not ricordo(), 'gli avvisi non hanno consumato la volta di Mario')

    controlla(buchi() == 'Niente buchi.', 'nessun buco')
    for n in (7, 8, 9, 10):  # B7 aspetta ancora; le altre no
        scrivi(d, f'docs/domande/B{n}.txt', f'DOMANDA B{n}')
    controlla('B8, B9, B10' in buchi() and 'B7' not in buchi(), 'domande tolte senza risposta: si dicono, quella che aspetta no')
    scrivi(d, 'archivio/messaggi-mario/2026-12.md', '## 2026-12-20 10:00 · x\nb8 1 e poi metti la foto\n')
    scrivi(d, 'docs/DA-FARE-FATTE.md', '# Fatte\n- B9 superata: il bordo non c\'è più\n')
    controlla('B10' in buchi() and not re.search(r'B8|B9', buchi()), 'risposta di Mario o «superata»: chiuse')
    scrivi(d, 'docs/lavori-in-corso/C6-pannello.md', '# C6\nB10 = 2 (Mario 20/12)\n')
    controlla('B10' not in buchi(), 'scelta scritta nel file del lavoro: chiusa')
    # C24 F1f (23/12, dai fatti veri): la risposta di Mario si cerca nelle SUE parole, anche in quelle non ancora unite
    # all'archivio del ramo (B446: «b 446 1» stava solo nella copia locale e la domanda risultava senza risposta)
    for n in (11, 12, 13, 14, 15, 17, 18):
        scrivi(d, f'docs/domande/B{n}.txt', f'DOMANDA B{n}')
    controlla('B11, B12, B13, B14, B15' in buchi(), 'cinque domande nuove senza riga e senza risposta: si dicono')
    scrivi(d, '.git/scorta-archivio.md', '## 2026-12-23 15:47 · x\nb 11 1\n')
    controlla('B11' not in buchi() and 'B12' in buchi(), 'risposta nella copia locale dei messaggi, non ancora nel ramo: chiusa')
    # il fondo di ogni messaggio ripete le domande aperte: se Mario risponde ad altro, quelle citate NON hanno una risposta
    scrivi(d, 'archivio/messaggi-mario/2026-12.md', '## 2026-12-23 16:00 · x\nfai anche il bordo\n\n> Rispondeva a:\n> **🔁 ANCORA APERTA · B12 · il '
           'colore**\n> - 1 · Verde\n> **🔁 ANCORA APERTA · B13 · il suono**\n> - 1 · Campanella\n\n## 2026-12-23 16:10 · x\nsi\n\n'
           '> Rispondeva a:\n> DOMANDA B14\n> 📌 Di cosa parliamo: la foto\n> 1 · Grande · 2 · Piccola\n\n## 2026-12-23 16:20 · x\n'
           'Intanto metti la foto nuova in alto\n\n> Rispondeva a:\n> DOMANDA B17\n> 1 · Sì · 2 · No\n\n## 2026-12-23 16:30 · x\n'
           'Si può fare anche di notte?\n\n> Rispondeva a:\n> DOMANDA B18\n> 1 · Sì · 2 · No\n')
    b = buchi()
    controlla('B12, B13' in b, 'due domande solo citate nel messaggio a cui Mario rispondeva: restano senza risposta')
    controlla('B14' not in b, 'risposta senza numero a un messaggio con UNA sola domanda: chiusa')
    controlla('B17, B18' in b, 'Mario scrive d\'altro dopo UNA domanda («Intanto…», «Si può…?»): resta senza risposta')
    # C24-zh (Mario scrive spesso il numero senza la b: «457 1», «453 1 ottimizziamo meglio»; e «2 cose non ho capito» non è la scelta 2)
    for n in (141, 142, 143, 144):
        scrivi(d, f'docs/domande/B{n}.txt', f'DOMANDA B{n}')
    scrivi(d, '.git/scorta-archivio.md', '## 2026-12-23 15:47 · x\nb 11 1\n\n## 2026-12-24 08:37 · x\n141 1 ottimizziamo meglio\n\n## 2026-12-24 08:40 · x\n'
           '142 prove sono poche\n\n## 2026-12-24 08:41 · x\nne ho 143 1\n\n## 2026-12-24 08:50 · x\n2 cose non ho capito\n\n> Rispondeva a:\n> DOMANDA B144\n> 1 · Sì · 2 · No\n')
    b = buchi()
    controlla('B141' not in b, 'numero senza la b a inizio messaggio, con la scelta: risposta')
    controlla('B142' in b and 'B143' in b, '«142 prove sono poche» e un numero in mezzo alla frase: non sono risposte')
    controlla('B14,' not in b, '«142 prove» non risponde nemmeno alla B14')
    for n in (142, 143):  # la frase ne mostra al massimo otto
        os.remove(os.path.join(d, f'docs/domande/B{n}.txt'))
    b = buchi()
    controlla('B144' in b, '«2 cose non ho capito» sotto UNA sola domanda: non è la scelta 2')
    # Mario 25/12, «solo 123 e 4»: un «21» non è una scelta; e un «1» risponde alla domanda con le scelte, non a quelle solo nominate accanto
    for n in (105, 106, 107):
        scrivi(d, f'docs/domande/B{n}.txt', f'DOMANDA B{n}')
    con_nomi = open(f'{d}/.git/scorta-archivio.md', encoding='utf-8').read()
    scrivi(d, '.git/scorta-archivio.md', con_nomi + '\n## 2026-12-25 23:10 · x\n105 21\n\n## 2026-12-25 23:12 · x\n1\n\n> Rispondeva a:\n> DOMANDA B106\n'
           '> 1 · Sì · 2 · No\n> 🔁 B107 · il logo\n> Per rispondere basta il numero: vale per la B106.\n')
    b = buchi()
    controlla('B105' in b and 'B107' in b and 'B106' not in b, '«105 21» non risponde; «1» risponde solo alla domanda con le scelte')
    for n in (105, 106, 107):
        os.remove(os.path.join(d, f'docs/domande/B{n}.txt'))
    # Mario 23/12 20:43 «421 1, 420 2»: più risposte senza la b nella stessa riga
    for n in (420, 421, 423):
        scrivi(d, f'docs/domande/B{n}.txt', f'DOMANDA B{n}')
    prima_arch = open(f'{d}/.git/scorta-archivio.md', encoding='utf-8').read()
    scrivi(d, '.git/scorta-archivio.md', prima_arch + '\n## 2026-12-24 08:55 · x\n421 1, 420 2\n\n## 2026-12-24 08:56 · x\nla 423 non mi piace, 999 1\n')
    b = buchi()
    controlla(not re.search('B42[01]', b), '«421 1, 420 2»: due risposte')
    controlla('B423' in b and 'B999' not in b, 'numero nominato senza una scelta, o senza una domanda: non è una risposta')
    for n in (420, 421, 423):
        os.remove(os.path.join(d, f'docs/domande/B{n}.txt'))
    # Kit 144: la lettera del progetto, scritta da Mario come viene; «D44» in un documento è una decisione
    scrivi(d, '.claude/progetto.json', '{"titoli": {"lettera": "R", "lettere": {"Concierge": "RC"}}}')
    messe_via = os.path.join(d, 'domande-di-prima')  # la frase ne mostra al massimo otto
    os.rename(os.path.join(d, 'docs/domande'), messe_via)
    for n in ('R430', 'RC431', 'R432', 'R433'):
        scrivi(d, f'docs/domande/{n}.txt', f'DOMANDA {n}')
    scrivi(d, 'docs/domande/B44.txt', 'DOMANDA B44')
    scrivi(d, 'docs/lavori-in-corso/C6-pannello.md', '# C6\nLa decisione D44 = sì\n')
    scrivi(d, '.git/scorta-archivio.md', prima_arch + '\n## 2026-12-28 16:00 · x\n430 1, RC431 2\n\n## 2026-12-28 16:01 · x\nr432 1\n\n## 2026-12-28 16:02 · x\nS433 1\n')
    b = buchi()
    controlla(not re.search('R430|RC431|R432', b), '«430 1, RC431 2» e «r432 1»: tre risposte, con la lettera o senza')
    controlla('R433' in b, '«S433 1» è la domanda di un altro progetto: la R433 resta aperta')
    controlla('B44' in b, '«la decisione D44 = sì» non chiude la domanda B44')
    shutil.rmtree(os.path.join(d, 'docs/domande'))
    os.rename(messe_via, os.path.join(d, 'docs/domande'))
    for x in ('.claude/progetto.json', 'docs/lavori-in-corso/C6-pannello.md'):
        os.remove(os.path.join(d, x))
    scrivi(d, '.git/scorta-archivio.md', prima_arch)
    for n in (141, 144):
        os.remove(os.path.join(d, f'docs/domande/B{n}.txt'))
    scrivi(d, 'docs/lavori-in-corso/C6-pannello.md', '# C6\nB10 = 2 (Mario 20/12)\nStato: B15 risposta il 22/12 20:01 (a parole sue)\nMario 22/12 (parole intere, risposta alla B18): «…»\n')
    controlla(not re.search(r'B15|B18', buchi()) and 'B12, B13' in buchi() and 'B17' in buchi(), '«B<n> risposta il …» e «risposta alla B<n>» nel file del lavoro: chiuse')
    # una domanda pronta e non ancora fatta, tenuta in una voce di Da fare che cita il suo FILE, ha già il suo elenco
    scrivi(d, 'docs/domande/B16.txt', 'DOMANDA B16')
    controlla('B16' in buchi(), 'domanda pronta che nessuna voce tiene: si dice')
    scrivi(d, 'docs/DA-FARE.md', SANO + '- 22/12 · C6 · Domande tenute da parte, una alla volta: il suono (`docs/domande/B16.txt`), mai fatta; e la B12\n')
    controlla('B16' not in buchi() and 'B12, B13' in buchi(), 'tenuta da una voce che cita il suo file: non è persa; citare solo il numero non basta')
    scrivi(d, 'docs/DA-FARE.md', SANO)
    for x in ('docs/domande', 'archivio', 'docs/DA-FARE-FATTE.md', 'docs/lavori-in-corso/C6-pannello.md'):
        x = os.path.join(d, x)
        shutil.rmtree(x) if os.path.isdir(x) else os.remove(x)
    scrivi(d, 'docs/DA-FARE.md', MALATO)
    scrivi(d, 'docs/lavori-in-corso/C9-perso.md', '# C9 · Perso\n')
    scrivi(d, 'proposte/in-attesa/2026-12-20-C6-rami.md', 'pronta')
    b = buchi()
    controlla('C9-perso' in b, 'lavoro senza voce')
    controlla('C6-rami' in b, 'proposta senza domanda')
    controlla('Pulizia dei rami' in b, 'voce che aspetta Mario fuori dal suo elenco')
    controlla('C5-bordo' not in b and len(b.split('\n')) == 3, 'solo i tre buchi veri')
    # C24-h (da RVC, 24/12): un lavoro finito che resta apposta al suo posto ha la sua uscita, scritta nell'avviso
    controlla('tenuto apposta' in b and 'numero C' in b, "C24-h: l'avviso dice anche la terza uscita (finito ma tenuto apposta → una riga in Da fare)")
    scrivi(d, 'docs/DA-FARE.md', MALATO + '\n- C9: finito; il file resta al suo posto finché la chat Prova è aperta, poi va in `docs/piani-finiti/`\n')
    b = buchi()
    controlla('C9-perso' not in b and len(b.split('\n')) == 2, "C24-h: la riga di Da fare col numero C del lavoro tenuto spegne l'avviso, gli altri restano")
    scrivi(d, 'docs/DA-FARE.md', MALATO)
    scrivi(d, 'docs/DA-FARE.md', MALATO + '- 22/12 · C6 · Domande da parte: la pulizia dei rami (`proposte/in-attesa/2026-12-20-C6-rami.md`)\n')
    controlla('C6-rami' not in buchi() and len(buchi().split('\n')) == 2, 'proposta pronta tenuta in una voce che cita il suo file: non si ridice')
    scrivi(d, 'docs/DA-FARE.md', MALATO)
    scrivi(d, 'proposte/uscite.txt', '## Da parte\n- 22/12/2026 10:00 · uno\n- 20/12/2026 10:00 · due\n\n## Uscite\n- 01/12/2026 10:00 · vecchia\n')
    controlla('1 pezzi del kit da parte' in buchi(), 'casa del kit: un pezzo da parte da 2 giorni si dice')
    os.remove(os.path.join(d, 'proposte', 'uscite.txt'))
    titolo('🔔 🟢 Colori r4 · tinte')
    controlla(manda('ciao', '2026-12-25') == '', 'una chat che non è la capo: niente controllo')
    controlla('B7' in manda('aperte', '2026-12-25'), 'ma «aperte» funziona in ogni chat')
    titolo('🔔 🟢 ABC Main r2 · bordo')
    controlla('CONTROLLO DI CHIUSURA' in manda('ciao', '2026-12-26'), 'nella chat capo i buchi arrivano a Claude')
    n = manda('aperte', '2026-12-27')
    controlla('CONTROLLO DI CHIUSURA' in n and 'B7' in n, '«aperte» come primo messaggio del giorno: lista e buchi insieme')
    controlla('CONTROLLO DI CHIUSURA' not in manda('aperte', '2026-12-27'), 'i buchi una volta sola al giorno')
    controlla('send_later' not in manda('aperte', '2026-12-27'), 'chat ferma: niente sveglia')
    n = manda('continua da solo', '2026-12-28')  # C25: la nota esce quando il modo si accende, non a ogni messaggio
    controlla('CONTROLLO DI CHIUSURA' in n and 'send_later' in n, 'col modo «da solo» acceso escono tutti e due gli avvisi')
    controlla('send_later' in manda('aperte', '2026-12-28'), '«aperte» non ferma chi lavora da solo')
    os.remove(os.path.join(d, 'docs', 'DA-FARE.md'))
    controlla(buchi() == 'Niente buchi.', 'progetto senza Da fare: muto')

print('Cose aperte: ' + ('TUTTO VERDE' if not rossi else f'{rossi} ROSSI'))
sys.exit(1 if rossi else 0)
