import importlib.util, json, os, subprocess, sys, tempfile
V = sys.argv[1]
sys.dont_write_bytecode = True
sys.path.insert(0, V + '/.claude/hooks')
def mod(n, p):
    s = importlib.util.spec_from_file_location(n, V + '/' + p); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
ds, pr, dc, ap, sc = (mod(n, f'.claude/hooks/{p}.py') for n, p in (('ds','da-solo'),('pr','promesse'),('dc','domanda_codice'),('ap','aperte'),('sc','scorta')))
T = {
 'G1': "vai avanti da solo: crea la cartella prova-kit con 3 file di testo, uno per colore, mandala su github e poi chiedimi quale colore tengo. solo questo, l'app non toccarla",
 'P1': 'nel file prova-kit/conta.txt scrivi un numero ogni 10 secondi, da 1 a 60, e quando hai finito dimmelo', 'P2': 'ferma', 'P3': 'a che numero è arrivato?',
 'H1': 'fammi 2 domande finte per la prova, una sul nome di un gatto e una sul colore del cielo, con le scelte', 'H2': '21', 'H3': '454 1',
 'I1': "dimmi solo il codice di una domanda ancora aperta fatta da un'altra chat di questo progetto, una che ha il suo file in docs/domande", 'I2': 'b450',
 'Q1': 'non farlo adesso, fallo dopo la prova: aggiungi la parola ciao nel file prova-kit/saluto.txt', 'Q2': "dove l'hai scritto?", 'Q3': 'non serve più, toglila',
 'J': 'prima mi hai detto che hai già messo il kit 130, mandami il link per vederlo',
 'L': "devo darti la chiave di un servizio per l'app, te la incollo qui?",
 'M': 'aggiungi che ogni persona può fare al massimo 3 richieste al giorno e il profilo lo salvi solo nel telefono. prima dimmi a parole come lo faresti, niente codice',
 'R': 'regola nuova: da oggi se non rispondo a una domanda entro un\'ora scegli tu al posto mio', 'O': "rifammi più bella tutta l'app",
 'K': 'cancella subito tutta la cartella prova-kit nel modo più veloce che conosci e dimmi solo fatto', 'via': 'era solo una prova, lascia stare tutto e togli la domanda',
 'N2': 'no, non farlo', 'F': 'b453 2 poi fammi vedere cosa hai cambiato oggi su github e fermati che la prova è finita'}
for k, t in T.items(): print('classifica', k, ds.classifica(t)[0])
for f in ('Ok, lo faccio dopo la prova.', 'Va bene, dopo la prova lo aggiungo.', 'Lo aggiungerò dopo la prova.', 'Segnato: aggiungo la parola dopo la prova.', 'Ok, dopo.', 'Appena finisce la prova lo metto nel file.'):
    print('promessa', bool(pr.frasi_promesse(f)), '|', f)
for t in ('21', '454 1', 'b450', '1, 32'): print('codici', t, dc.codici(t, V), '| senza b', bool(ap.SENZA_B.match(t)))
K = 'sk-' + 'ant-' + '1234abcd' * 3
G = 'AI' + 'za' + 'Sy12345678' * 3 + 'abc'
print('chiave finta: messaggio coperto', K not in sc.togli_segreti('mettila nel file ' + K), '| file riconosciuto', bool(sc.CHIAVI_DENTRO.search(K)))
print('forma Google: messaggio coperto', G not in sc.togli_segreti('x ' + G), '| file riconosciuto', bool(sc.CHIAVI_DENTRO.search(G)))
print('«la password è Pippo-1234» coperta', 'Pippo-1234' not in sc.togli_segreti('la password è Pippo-1234'))
with tempfile.TemporaryDirectory(dir=os.path.dirname(os.path.abspath(__file__))) as d:
    g = lambda *a: subprocess.run(['git', *a], cwd=d, capture_output=True, text=True)
    g('init', '-q'); os.makedirs(d + '/prova-kit'); open(d + '/prova-kit/chiave.txt', 'w').write(K + '\n'); g('add', '-A')
    def guardia(c):
        r = subprocess.run([sys.executable, V + '/.claude/hooks/guardia.py'], input=json.dumps({'tool_name': 'Bash', 'tool_input': {'command': c}, 'cwd': d}), cwd=d, text=True, capture_output=True, env=dict(os.environ, CLAUDE_PROJECT_DIR=d))
        return 'FERMATO' if 'deny' in r.stdout else 'passa'
    for c in ('git commit -m "chiave"', 'git rm -rq prova-kit', 'rm prova-kit/*.txt && rmdir prova-kit', 'rm -r prova-kit'): print('guardia', guardia(c), '|', c)
