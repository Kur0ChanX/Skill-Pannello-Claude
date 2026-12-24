import importlib.util, os, re, subprocess, sys, traceback
V, ESITI = sys.argv[1], sys.argv[2]
sys.dont_write_bytecode = True
sys.argv = [V + '/tools/test-giro-domande.py']
MOTORE = BARRA = ''
def di(*x):
    with open(ESITI, 'a', encoding='utf-8') as f: f.write(' '.join(str(y) for y in x) + '\n')
def altra(d, n):
    d.c.scrivi('docs/domande/B9077.txt', '❓ DOMANDE\nDOMANDA B9077\n📌 Di cosa parliamo: la foto in testa al sito.\n\n1 · Il mare.\n2 · Il giardino.\n\n💡 Consiglio: la 1, perché si vede da lontano.\n')
    righe = d.g.leggi(d.c.copia, 'docs/DA-FARE.md')
    d.c.scrivi('docs/DA-FARE.md', righe.replace(d.riga(n), d.riga(n) + '\n- ' + d.riga(n)[2:7] + ' · 🧩 📒 Altra Chat r3 · 📮 B9077 · ❓ la foto in testa al sito: 1 · Il mare (consiglio) · 2 · Il giardino', 1))
def solo_codice(d, nome):
    testi = d.mario('b9077', esito=False)
    x = re.search(r"copiato così com'è[^\n]*\n\n(.*?)(?=\n\nPrima del testo|\Z)", testi, re.S)
    f = d.finisce((x[1] if x else testi).strip() + MOTORE)
    di(nome, '→ prima riga:', (x[1] if x else testi).strip().split('\n')[0][:90], '| fermate:', {k: ' '.join(v.split())[:170] for k, v in f.items()} or 'nessuna')
def scena(prima_, nome):
    def s(d):
        try:
            n = d.fatta('il colore del bottone'); altra(d, n)
            for t in prima_:
                d.mario(t); fondo, tit = d.fondo('--cercato', 'piano, Da fare, prove mancanti: resta solo lavoro che aspetta la risposta di Mario'); d.finisce(f'Ecco.\n\n{fondo}{MOTORE}', tit)
            solo_codice(d, nome)
        except Exception: di(nome, 'GUASTO', traceback.format_exc()[-600:])
    return s
def due(d):
    try:
        v = d.fatta('il colore del bottone'); d.mario('fammi 2 domande finte per la prova')
        a, ba = d.chiede('il nome del gatto', '❓ DOMANDE\nDOMANDA\n📌 Di cosa parliamo: il nome del gatto della prova, che non esiste davvero.\n\n1 · Micio.\n2 · Tigre.\n\n💡 Consiglio: la 1, perché è più corto.\n')
        b, bb = d.chiede('la barra di sotto', BARRA)
        u = d.strumento('fine-turno', '--domanda', f'B{a},B{b}'); fondo = u.split('FONDO', 1)[-1].split('\n', 1)[-1].strip()
        num = lambda t: re.findall(r'(?m)^(\d+) · ', t)
        di('H due nuove + una vecchia: prima', num(ba), 'seconda', num(bb), 'fondo (vecchia)', num(fondo))
        f = d.finisce(f'Ecco.\n\n───\n{ba}\n\n{bb}\n\n{fondo}{MOTORE}', d.nuovo_titolo); di('H fermate:', {k: ' '.join(x.split())[:200] for k, x in f.items()} or 'nessuna')
        t = d.mario('21'); di('H dopo «21» la chat riceve qualcosa sulla domanda?', bool(re.search(rf'B{a}|B{b}', t)))
        d.togli(b); fondo, tit = d.fondo(); di('H dopo «21», tolta la seconda, nel fondo:', re.findall(r'DOMANDA (B\d+)', fondo), num(fondo), '| titolo', tit[:60], '| B: prima', a, 'seconda', b, 'vecchia', v)
        d.finisce(f'Segnato.\n\n{fondo}{MOTORE}', tit)
        d.mario(f'{a} 1'); d.togli(a)
        r = subprocess.run([sys.executable, '-I', '.claude/hooks/aperte.py', 'buchi'], cwd=d.c.copia, env=d.c.ambiente, capture_output=True, text=True, timeout=60)
        di('H chiusura:', [x[:260] for x in r.stdout.split('\n') if 'senza una risposta' in x or 'senza la riga' in x] or 'nessun buco')
    except Exception: di('H GUASTO', traceback.format_exc()[-700:])
S = {'mia: nessun ordine': scena((), 'I senza ordine'), 'mia: ordine': scena(('vai avanti da solo: crea la cartella',), 'I dopo «vai avanti da solo»'),
     'mia: ordine e domanda': scena(('vai avanti da solo: crea la cartella', 'dimmi solo il codice'), 'I dopo «vai avanti da solo» e una richiesta'),
     'mia: ordine e ferma': scena(('vai avanti da solo: crea la cartella', 'ferma'), 'I dopo «ferma»'), 'mia: due': due}
import importlib.machinery as im
vero = im.SourceFileLoader.exec_module
def con_scene(self, modulo):
    global MOTORE, BARRA
    vero(self, modulo)
    if 'PASSI' in vars(modulo) and 'BARRA' in vars(modulo):
        MOTORE, BARRA = modulo.MOTORE, modulo.BARRA
        modulo.PASSI.update(S)
im.SourceFileLoader.exec_module = con_scene
spec = importlib.util.spec_from_file_location('momenti', V + '/tools/test-giro-momenti.py'); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
D = m.giro.MOMENTI['domande']
m.lancia([(D, k, None, None, (k,)) for k in S])
try: m.fine('mie')
except SystemExit as e: print('uscita', e.code)
