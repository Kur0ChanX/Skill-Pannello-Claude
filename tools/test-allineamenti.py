#!/usr/bin/env python3
"""Prove di tools/allineamenti.mjs (C531, kit): una pagina finta con 16 casi GIUSTI (cerchio coperto a metà da un pezzo fisso
nella foto della pagina intera, segno a fine riga col reparto che ha sempre una riga sua, scritta nella casella con la
striscia dentro una cella colorata (Codice 44), il «?» nel cerchio, icona e scritta
in riga, tasti a segmenti uniti, numerino sopra l'angolo, riga sulla base del testo, eccezione `data-allinea="libero"`,
segni con la scritta nello stesso contenitore, numero grande da solo con la frase a capo sotto, 3 bollini in fila con spazi
uguali, scritta al centro del suo tasto, barra a colonne uguali, scritta disegnata dallo stile con `::after`, riga tagliata a 2 con un pezzo nascosto sotto) e 7 STORTI (icona fuori centro, numero nel cerchio 5 px più giù, bollino
7 px più su, scritta attaccata 1 px, segno a fine riga con la scritta a capo, un bollino in fila con lo spazio più largo,
icona del tasto spostata dal margine per una scritta nascosta): devono uscire SOLO i 7 storti, uno per caso. Poi la stessa pagina corretta (tutto a posto, uscita 0), l'errore d'uso (uscita 2), il segno della misura solo
dentro `.git` e le foto solo nella cartella data. Senza Playwright o senza browser la prova si salta, dicendolo."""
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile

QUI = pathlib.Path(__file__).resolve().parent
PROGRAMMA = QUI / 'allineamenti.mjs'
sbagli = []

STILE = """
  body { font: 15px/1.4 "DejaVu Sans", sans-serif; margin: 16px; color: #222; background: #fff; }
  section { margin: 0 0 18px; }
  .riga { display: flex; align-items: center; gap: 8px; }
  .tondo { display: inline-flex; align-items: center; justify-content: center; width: 28px; height: 28px;
           border-radius: 50%; background: #e8dcc0; box-sizing: border-box; }
  .tondo svg { width: 16px; height: 16px; }
  .pallino { display: inline-block; width: 10px; height: 10px; border-radius: 50%; background: #c33; }
  .tasti { display: flex; }
  .tasti button { font: inherit; padding: 6px 12px; border: 1px solid #888; background: #f4f4f4; border-radius: 0; margin: 0; }
  .tasti button + button { border-left: 0; }
  .avviso { position: relative; display: inline-flex; }
  .bollo { position: absolute; top: -6px; right: -8px; min-width: 16px; height: 16px; border-radius: 8px; background: #c33;
           color: #fff; font-size: 11px; line-height: 16px; text-align: center; }
  .coppia { display: inline-flex; align-items: center; gap: 6px; white-space: nowrap; }
  .stretta { width: 150px; display: flex; flex-wrap: wrap; align-items: center; column-gap: 6px; }
  .emo { width: 8em; margin: 0; font: 16px/1.4 monospace; }  /* «Porterxxx…» non sta nella riga: va a capo per forza */
  .chip { padding: 4px 10px; border-radius: 12px; background: #eee; }
  .tasto { display: inline-flex; align-items: center; justify-content: center; width: 120px; height: 40px;
           border-radius: 10px; background: #e8dcc0; }
  .colonne { display: grid; grid-template-columns: repeat(3, 100px); justify-content: center; background: #eee; }
  .colonne span { text-align: center; }
  .breve { display: inline-flex; align-items: center; font-size: 0; }
  .breve svg { margin-right: 6px; }
  .breve::after { content: attr(data-breve); font-size: 15px; }
  .nudo { display: inline-block; font: inherit; padding: 6px 12px; border: 1px solid #888; background: #f4f4f4; margin: 0; }
  .ic { display: inline-block; }
  .ic svg { display: block; }
  .largo > :first-child { margin-right: 6px; }
  .taglio { margin: 0; width: 130px; line-height: 18px; display: -webkit-box; -webkit-box-orient: vertical; -webkit-line-clamp: 2;
            overflow: hidden; }
"""
CERCHIO = '<svg viewBox="0 0 16 16"><circle cx="8" cy="8" r="7" fill="#555"/></svg>'
CERCHIO16 = '<svg width="16" height="16" viewBox="0 0 16 16"><circle cx="8" cy="8" r="7" fill="#555"/></svg>'
FOTINA = '<img width="16" height="16" alt="" src="data:image/gif;base64,R0lGODlhAQABAAAAACH5BAEKAAEALAAAAAABAAEAAAICTAEAOw==">'
GIUSTI = f"""
<section id="ok-coperto"><div style="position:fixed; top:0; left:0; width:60px; height:32px; background:#4a6"></div><span
  class="tondo">E</span></section>
<section id="ok-rigasua" class="stretta" style="width:220px; align-items:baseline"><b>Elena</b><span>{CERCHIO16}</span><small
  style="flex-basis:100%">Ricevimento</small></section>
<section id="ok-cella"><span style="display:inline-flex; align-items:center; justify-content:center; width:60px; height:52px;
  background:#eef"><span style="display:flex; align-items:center; justify-content:center; width:56px; height:40px;
  box-sizing:border-box; padding:0 4px; border-left:6px solid #c80; background:#fff">7–15</span></span></section>
<section id="ok-tondo"><span class="tondo">?</span></section>
<section id="ok-riga" class="riga">{CERCHIO16}<span>Camere di oggi</span></section>
<section id="ok-tasti" class="tasti"><button>Giorno</button><button>Notte</button></section>
<section id="ok-sopra" class="riga"><span class="avviso"><span class="tondo"><svg viewBox="0 0 16 16"><rect x="2" y="2"
  width="12" height="12" fill="#555"/></svg></span><span class="bollo">3</span></span><span>Avvisi</span></section>
<section id="ok-base" style="display:flex; align-items:baseline; gap:8px"><span style="font-size:28px">12</span>
  <span>camere libere</span></section>
<section id="ok-libero" class="riga"><span class="tondo">{CERCHIO}</span><span data-allinea="libero"
  style="margin-left:-9px">+2</span><span>ospiti</span></section>
<section id="ok-coppie" class="stretta"><span class="coppia"><span class="pallino"></span><span>Da fare</span></span>
  <span class="coppia"><span class="pallino"></span><span>Da controllare</span></span></section>
<section id="ok-grande" class="stretta"><span style="font-size:32px; font-weight:700">23</span>
  <span>su 23 · 0 finite · 0 in corso</span></section>
<section id="ok-fila" class="riga"><span class="chip">Lun</span><span class="chip">Mar</span><span class="chip">Mer</span></section>
<section id="ok-lati"><span class="tasto">Salva</span></section>
<nav id="ok-colonne" class="colonne"><span>Oggi</span><span>Mar</span><span>Calendario</span></nav>
<section id="ok-dopo"><span class="tasto"><span class="breve" data-breve="5stelle">{CERCHIO16}Carica dati 5stelle</span></span></section>
<section id="ok-taglio" class="riga"><span class="tasto">Planner</span><p class="taglio">Dati di 5stelle mai caricati finora
  e ancora una riga <span class="tondo">?</span></p></section>
<section id="ok-nudo-virgolette"><p>Tocca «{CERCHIO16}» o ({CERCHIO16} Porter), poi {CERCHIO16}.</p></section>
<section id="ok-nudo-spazio" style="font-size:12px">{CERCHIO16} Camere di oggi {CERCHIO16}</section>
<section id="ok-nudo-imbottita"><button class="nudo">{CERCHIO16.replace('<svg', '<svg style="padding-right:6px; box-sizing:content-box"')}Salva</button></section>
<section id="ok-nudo-segmenti"><button class="nudo">{CERCHIO16.replace('<svg', '<svg style="display:block"')}</button><button class="nudo">Notte</button></section>
<section id="ok-nudo-acapo"><button class="nudo">{CERCHIO16}<br>Mappa</button></section>
<section id="ok-nudo-bollino"><button class="nudo">{CERCHIO16.replace('<svg', '<svg style="margin-right:3px"')}Ok</button></section>
<section id="ok-nudo-sopra"><button class="nudo" style="display:inline-flex; position:relative; padding-left:30px"><span
  style="position:absolute; left:13px">{CERCHIO16}</span>Cerca</button></section>
<section id="ok-emoji-dopo"><p class="emo">aaaa 🛎 Porterxxxxxxxxxxxx</p></section>
<section id="ok-emoji-blocco"><p class="emo">Apri: 🧳</p><p class="emo">Porterxxxxxxxxxxxx</p></section>
"""
STORTI = f"""
<section id="no-icona"><span class="tondo" style="padding-left:6px">{CERCHIO}</span></section>
<section id="no-numero"><span class="tondo" style="padding-top:10px">7</span></section>
<section id="no-bollino" class="riga"><span class="pallino" style="position:relative; top:-7px"></span>
  <span>Da controllare</span></section>
<section id="no-scritte"><button class="nudo"><b>Nome</b><span>in turno fino alle 16</span></button></section>
<section id="no-scritte-frase"><p>Oggi: <b>Nome</b><i>in turno</i></p></section>
<section id="no-attaccata" class="riga" style="gap:1px">{CERCHIO16}<span>Pronta</span></section>
<section id="no-capo" class="stretta"><span style="flex: none; width: 120px">Legenda</span><span class="pallino"></span>
  <span>Da controllare</span></section>
<section id="no-fila" class="riga"><span class="chip">Lun</span><span class="chip" style="margin-right:6px">Mar</span>
  <span class="chip">Mer</span></section>
<section id="no-lati"><span class="tasto"><svg width="16" height="16" viewBox="0 0 16 16" style="margin-right:8px"><circle
  cx="8" cy="8" r="7" fill="#555"/></svg><span style="display:none">Impostazioni</span></span></section>
<section id="no-nudo"><button class="nudo">{CERCHIO16}Salva</button></section>
<section id="no-nudo-prima"><button class="nudo">Avanti{CERCHIO16}</button></section>
<section id="no-nudo-fila"><button class="nudo" style="display:inline-flex; align-items:center">{CERCHIO16}Stampa</button></section>
<section><button id="no-nudo-avvolta" class="nudo"><span class="ic">{CERCHIO16}</span><b>Chiudi</b></button></section>
<section id="no-nudo-foto"><button class="nudo">{FOTINA}Carica</button></section>
<section style="position:relative; height:44px"><div style="position:absolute; left:0; top:0"><button id="no-nudo-foglio"
  class="nudo">{CERCHIO16}Salva</button></div></section>
<section id="no-nudo-largo"><button class="nudo" style="width:240px">{CERCHIO16.replace('<svg', '<svg style="margin-right:3px"')}Manda</button></section>
<section id="no-emoji"><p class="emo">aaaa → 🧳 Porterxxxxxxxxxxxx</p></section>
"""
# Gli stessi 15 casi, corretti come si farebbe nell'app.
CORRETTI = f"""
<section id="si-icona"><span class="tondo">{CERCHIO}</span></section>
<section id="si-numero"><span class="tondo">7</span></section>
<section id="si-bollino" class="riga"><span class="pallino"></span><span>Da controllare</span></section>
<section id="si-scritte"><button class="nudo"><b>Nome</b> <span>in turno fino alle 16</span></button></section>
<section id="si-scritte-margine"><button class="nudo"><b>Nome</b><span style="margin-left:5px">in turno</span></button></section>
<section id="si-scritte-blocco"><button class="nudo"><b style="display:block">Nome</b><span>in turno</span></button></section>
<section id="si-scritte-parola"><p>pre<b>fisso</b> <span>Mar</span><mark>io</mark> <b>12</b><small>px</small> <b>Nome</b><span>: Casa</span> <b>n</b><sup>ro</sup></p></section>
<section id="si-scritte-minuta" style="font-size:9px"><p><b>Nome</b> <span>in turno</span></p></section>
<section id="si-scritte-libera"><p data-allinea="libero"><b>Casa</b><i>Verde</i></p></section>
<section id="si-attaccata" class="riga" style="gap:6px">{CERCHIO16}<span>Pronta</span></section>
<section id="si-capo" class="stretta"><span style="flex: none; width: 120px">Legenda</span><span class="coppia">
  <span class="pallino"></span><span>Da controllare</span></span></section>
<section id="si-fila" class="riga"><span class="chip">Lun</span><span class="chip">Mar</span><span class="chip">Mer</span></section>
<section id="si-lati"><span class="tasto">{CERCHIO16}<span style="display:none">Impostazioni</span></span></section>
<section id="si-nudo"><button class="nudo largo">{CERCHIO16}Salva</button></section>
<section id="si-nudo-prima"><button class="nudo">Avanti <span style="margin-left:4px">{CERCHIO16}</span></button></section>
<section id="si-nudo-fila"><button class="nudo" style="display:inline-flex; align-items:center; gap:6px">{CERCHIO16}Stampa</button></section>
<section id="si-nudo-avvolta"><button class="nudo largo"><span class="ic">{CERCHIO16}</span><b>Chiudi</b></button></section>
<section id="si-nudo-foto"><button class="nudo largo">{FOTINA}Carica</button></section>
<section style="position:relative; height:44px"><div style="position:absolute; left:0; top:0"><button id="si-nudo-foglio"
  class="nudo largo">{CERCHIO16}Salva</button></div></section>
<section id="si-nudo-largo"><button class="nudo largo" style="width:240px">{CERCHIO16}Manda</button></section>
<section id="si-emoji"><p class="emo">aaaa → <span style="white-space:nowrap">🧳 Porterxxxxxxxxxxxx</span></p></section>
"""


SCOSSA = """<script>
let volte = 1;
new MutationObserver(() => {
  if (!volte || !document.getElementById('allinea-trasparente')) return;
  volte--; document.body.style.marginTop = '5px';
  setTimeout(() => { document.body.style.marginTop = ''; }, 300);
}).observe(document.head, { childList: true });
</script>"""


def pagina(corpo):
    return ('<!doctype html><html lang="it"><head><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width, initial-scale=1"><title>Prova allineamenti</title>'
            f'<style>{STILE}</style></head><body>{corpo}</body></html>')


def ok(cond, cosa):
    print(('ok   ' if cond else 'ROSSA') + ' ' + cosa)
    if not cond:
        sbagli.append(cosa)


def lancia(cartella, *arg):
    # Sempre da una cartella temporanea: il programma non deve scrivere dove parte (E453).
    r = subprocess.run(['node', str(PROGRAMMA), *arg], cwd=cartella, capture_output=True, text=True, timeout=180)
    return r.returncode, r.stdout + r.stderr


def browser_pronto(cartella):
    prova = ('import(process.argv[1]).then(async (m) => { const b = await m.apriBrowser(); await b.close(); })'
             '.then(() => process.exit(0), (e) => { console.error(e.message); process.exit(3); });')
    try:
        r = subprocess.run(['node', '-e', prova, PROGRAMMA.as_uri()], cwd=cartella, capture_output=True, text=True, timeout=120)
    except (OSError, subprocess.TimeoutExpired) as e:
        return str(e)
    return '' if r.returncode == 0 else (r.stderr.strip().splitlines() or ['errore'])[-1]


def comune_del_computer(t):
    """C21-foto: nel progetto Playwright non c'è, sul computer sì (NODE_PATH, come nel contenitore cloud): si usa quello."""
    finto = t / 'comuni' / 'playwright'
    finto.mkdir(parents=True)
    (finto / 'package.json').write_text('{"name": "playwright", "main": "index.js"}', encoding='utf-8')
    (finto / 'index.js').write_text("exports.chromium = { launch: async () => { throw new Error('preso dal computer'); } };", encoding='utf-8')
    (t / 'allineamenti.mjs').write_text(PROGRAMMA.read_text(encoding='utf-8'), encoding='utf-8')
    (t / 'pagina.html').write_text('<p>ciao</p>', encoding='utf-8')
    r = subprocess.run(['node', 'allineamenti.mjs', 'pagina.html'], cwd=t, capture_output=True, text=True, timeout=60,
                       env={**os.environ, 'NODE_PATH': str(t / 'comuni')})
    ok('preso dal computer' in r.stdout + r.stderr, f'senza Playwright nel progetto si usa quello del computer: {(r.stdout + r.stderr)[-200:]}')
    shutil.rmtree(t)


def main():
    with tempfile.TemporaryDirectory() as t:
        t = pathlib.Path(t)
        comune_del_computer(t / 'senza-suo')
        perche = browser_pronto(t)
        if perche:
            print(f'SALTATA: niente browser per le misure ({perche}). Si prova dove c\'è Playwright col suo browser.')
            return 1 if sbagli else 0

        finta = t / 'finta.html'
        finta.write_text(pagina(GIUSTI + STORTI), encoding='utf-8')
        e, testo = lancia(t, str(finta), '--larghezze', '390')
        righe = [r for r in testo.splitlines() if r.startswith('390 px · ')]
        ok(e == 1, f'pagina con i 17 storti: esce 1 (uscita {e})')
        ok(len(righe) == 17, f'esattamente 17 problemi (trovati {len(righe)}):\n' + testo)
        ok(not any('ok-' in r for r in righe), 'nessun caso giusto segnalato (falsi)')
        attesi = [('dentro', 'no-icona'), ('dentro', 'no-numero'), ('in riga', 'no-bollino'),
                  ('staccato', 'no-attaccata'), ('insieme', 'no-capo'), ('simmetria', 'no-fila'), ('simmetria', 'no-lati'),
                  ('insieme', 'no-emoji'),
                  # C24 24/12, da RVC Main: icona attaccata alla scritta nuda, 4 tasti andati online con «a posto»
                  ('staccato', 'no-nudo'), ('staccato', 'no-nudo-prima'), ('staccato', 'no-nudo-fila'), ('staccato', 'no-nudo-avvolta'), ('staccato', 'no-nudo-largo'),
                  ('staccato', 'no-nudo-foto'), ('staccato', 'no-nudo-foglio'),
                  # 30/12, da RVC Main: «Nomein turno fino alle 16», nome e nota a 0 px in un tasto non flessibile, «a posto»
                  ('staccato', 'no-scritte'), ('staccato', 'no-scritte-frase')]
        for tipo, dove in attesi:
            ok(any(f'· {tipo}: ' in r and re.search(re.escape(dove) + r'(?![\w-])', r) for r in righe), f'trovato «{tipo}» in #{dove}')
        numero = next((r for r in righe if 'no-numero' in r), '')
        ok('in verticale' in numero and ' 0 px in orizzontale' in numero, 'il numero è spostato solo in verticale')
        ok(not (t / '.git').exists() and sorted(p.name for p in t.iterdir()) == ['finta.html'],
           'senza .git nessun file scritto nella cartella di partenza')

        giusta = t / 'giusta.html'
        giusta.write_text(pagina(GIUSTI + CORRETTI), encoding='utf-8')
        (t / '.git').mkdir()
        e, testo = lancia(t, str(giusta), '--larghezze', '390,1366', '--foto', str(t / 'foto'))
        ok(e == 0 and 'Allineamenti a posto (390, 1366 px).' in testo, f'pagina corretta: a posto (uscita {e}):\n' + testo)
        ok(sorted(p.name for p in (t / 'foto').iterdir()) == ['allineamenti-1366.png', 'allineamenti-390.png'],
           'foto solo nella cartella data, una per larghezza')
        try:
            segno = json.loads((t / '.git' / 'allineamenti.json').read_text(encoding='utf-8'))
        except (OSError, ValueError):
            segno = {}
        misure = segno.get('misure', [])
        ok(len(misure) == 2 and all(m.get('problemi') == 0 for m in misure) and segno.get('ultima'),
           'segno della misura in .git/allineamenti.json (2 misure, 0 problemi)')

        # C24-za: la pagina si muove per un istante fra le due foto, una volta sola → la seconda misura non conferma: a posto
        scossa = t / 'scossa.html'
        scossa.write_text(pagina(GIUSTI + CORRETTI + SCOSSA), encoding='utf-8')
        e, testo = lancia(t, str(scossa), '--larghezze', '390')
        ok(e == 0, f'disturbo di un istante: nessun falso «fuori centro» (uscita {e}):\n' + testo)

        # causa provata in RVC (E802): la pagina cambia altezza fra le due foto. Due volte di fila: la seconda misura «confermava» il falso
        for volte, atteso in ((2, 0), (99, 1)):
            scossa.write_text(pagina(GIUSTI + CORRETTI + SCOSSA.replace('volte = 1', f'volte = {volte}')), encoding='utf-8')
            e, testo = lancia(t, str(scossa), '--larghezze', '390')
            ok(e == atteso and 'fuori centro' not in testo and ('pagina che si muove' in testo) == bool(atteso),
               f'pagina che cambia altezza fra le foto, {volte} volte: ' + ('si rimisura, a posto' if not atteso else '«pagina che si muove», mai un numero falso') + f' (uscita {e}):\n' + testo)

        e, testo = lancia(t)
        ok(e == 2 and 'Uso:' in testo, 'senza pagina: errore d\'uso (uscita 2)')
        e, testo = lancia(t, str(giusta), '--sconosciuta')
        ok(e == 2, 'opzione sconosciuta: uscita 2')

    print('TUTTO VERDE' if not sbagli else f'{len(sbagli)} ROSSE')
    return 1 if sbagli else 0


if __name__ == '__main__':
    sys.exit(main())
