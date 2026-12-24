#!/usr/bin/env python3
"""Il momento «foto e misure» del giro del kit (C21): la grafica cambia, si misura, si fotografa, si manda a Mario, e nessuna foto resta
mai chiesta. Foto finte ma vere (Pillow), la misura col browser vero.
Lo carica tools/giro-notte.py; prova: tools/test-giro-foto.py."""
import datetime
import importlib.util
import os
import subprocess
import sys
import time

try:
    from PIL import Image, ImageDraw
except ImportError:
    Image = None
spec = importlib.util.spec_from_file_location('giro_lavoro', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'giro-momento-lavoro.py'))
lavoro = importlib.util.module_from_spec(spec)
spec.loader.exec_module(lavoro)
MANDA = 'SendUserFile'
PAGINA = '''<!doctype html><meta charset="utf-8"><style>body {{ margin: 16px }} .tondo {{ display: inline-flex; align-items: center;
justify-content: center; width: 28px; height: 28px; border-radius: 50%; background: #e8dcc0 }}</style>
<span class="tondo" id="icona"><svg width="16" height="16" viewBox="0 0 16 16" style="margin-left: {}px"><circle cx="8" cy="8" r="7"/></svg></span>'''
# Dove un progetto può tenere la grafica: l'app di uno, un sito di pagine sciolte, un'app con le cartelle di oggi
GRAFICHE = ('app/src/stile.css', 'src/stile.css', 'public/css/stile.css', 'src/pezzi/Tasto.jsx', 'index.html')


class Chat(lavoro.Chat):
    def foto(self, nome, largo=780, alto=1688, segno=0, dove='.git/foto'):
        """Una schermata finta: righe di testo e un tasto. `segno` sposta il tasto: è il pezzo che cambia."""
        rel = f'{dove}/{nome}'
        os.makedirs(os.path.join(self.c.copia, dove), exist_ok=True)
        img = Image.new('RGB', (largo, alto), '#ffffff')
        d = ImageDraw.Draw(img)
        for y in range(60, alto - 60, 90):
            d.rectangle((40, y, largo - 40, y + 22), fill='#8a8a8a')
        d.rectangle((60, alto // 2 + segno, 260, alto // 2 + segno + 80), fill='#2f6fdb')
        img.save(os.path.join(self.c.copia, rel))
        return os.path.join(self.c.copia, rel)

    def manda(self, *file):
        """→ perché l'invio a Mario è fermato ('' = parte)."""
        return self.prima(MANDA, {'files': list(file), 'status': 'normal'})

    def mandata(self, *file):
        """L'invio riuscito, scritto nel registro all'ora di adesso."""
        self.c.ora = datetime.datetime.now(datetime.timezone.utc)
        self.c.io('Ecco la foto.', 40000, (MANDA, {'files': list(file), 'status': 'normal'}))

    def misurata(self):
        """Il segno di una misura fatta adesso, come lo lascia tools/allineamenti.mjs."""
        self.c.scrivi('.git/allineamenti.json', '{"ultima": %d, "misure": []}' % (time.time() * 1000 + 50))

    def strumento(self, *cosa):
        """→ (uscita, testo) di uno strumento del kit, lanciato dalla cartella del progetto."""
        r = subprocess.run(list(cosa), cwd=self.c.copia, env=self.c.ambiente, capture_output=True, text=True, timeout=120)
        return r.returncode, (r.stdout + r.stderr).strip()

    def fine(self):
        """→ perché il controllo delle foto mai chieste non lascia chiudere il turno ('' = si chiude)."""
        return self.c.scatta(self.nome, 'Stop', stop_hook_active=False, last_assistant_message='Fatto il pezzo.')[1].get('foto-chieste', '')

    def commit(self, cosa):
        self.git('add', '-A')
        self.prepara('commit', '-q', '--no-verify', '-m', cosa)

    def passa(self, cosa, perche):
        if perche:
            self.guasto(f'{cosa}: fermata: {perche[:220]}')

    def ferma(self, cosa, perche, parola):
        if parola not in perche:
            self.guasto(f'{cosa}: ' + (f'fermata per altro: {perche[:160]}' if perche else 'parte lo stesso'))


def misura(d):
    """La misura vera nel browser: l'icona al centro passa, quella spostata no, e resta il segno che si è misurato."""
    segno = os.path.join(d.c.copia, '.git', 'allineamenti.json')
    for nome, storta, atteso in (('giusta', 0, 0), ('storta', 9, 1)):
        d.c.scrivi(f'.git/{nome}.html', PAGINA.format(storta))
        if os.path.exists(segno):
            os.remove(segno)
        uscita, testo = d.strumento('node', 'tools/allineamenti.mjs', f'.git/{nome}.html', '--larghezze', '390')
        if uscita != atteso or storta and 'icona' not in testo:
            d.guasto(f'pagina {nome}: la misura esce {uscita}: {testo[-220:]}')
        if not os.path.exists(segno):
            d.guasto(f'pagina {nome}: misurata, ma non resta il segno per il controllo delle foto')


def da_mandare(d):
    """La foto giusta parte; piccola o lunghissima no, in qualunque formato; la lunga si taglia e i pezzi partono."""
    d.misurata()
    for tipo in ('png', 'jpg', 'webp'):
        d.passa(f'foto giusta .{tipo}', d.manda(d.foto(f'camere.{tipo}')))
        d.ferma(f'foto piccola .{tipo}', d.manda(d.foto(f'piccola.{tipo}', 390, 844)), 'bassa risoluzione')
        lunga = d.foto(f'lunga.{tipo}', 780, 5200)
        d.ferma(f'foto lunga .{tipo}', d.manda(lunga), 'foto lunga da scroll')
        uscita, testo = d.strumento(sys.executable, '-I', 'tools/taglia-foto.py', lunga, f'.git/pezzi-{tipo}')
        pezzi = [x for x in testo.splitlines() if os.path.isfile(os.path.join(d.c.copia, x))]
        if uscita or len(pezzi) < 3:
            d.guasto(f'foto lunga .{tipo}: tagliarla non riesce: {testo[-160:]}')
        else:
            d.passa(f'i pezzi della foto lunga .{tipo}', d.manda(*(os.path.join(d.c.copia, x) for x in pezzi)))
    d.c.scrivi('.git/foto/tasti.mp4', 'video finto')
    d.passa('un video', d.manda(os.path.join(d.c.copia, '.git/foto/tasti.mp4')))


def prima_e_dopo(d):
    """Due foto separate non si mandano; il confronto sì; due foto uguali non fanno un confronto."""
    d.misurata()
    prima, dopo = d.foto('tasto-prima.png'), d.foto('tasto-dopo.png', segno=120)
    d.ferma('prima e dopo separate', d.manda(prima, dopo), 'confronta-foto.py')
    uscita, testo = d.strumento(sys.executable, '-I', 'tools/confronta-foto.py', prima, dopo, '--testo', 'il tasto è più in basso')
    confronto = os.path.splitext(dopo)[0] + '-confronto.png'
    if uscita or not os.path.isfile(confronto):
        d.guasto(f'il confronto non si fa: {testo[-200:]}')
    else:
        d.passa('il confronto', d.manda(confronto))
    uscita, testo = d.strumento(sys.executable, '-I', 'tools/confronta-foto.py', prima, d.foto('uguale-dopo.png'))
    if uscita != 1:
        d.guasto(f'due foto uguali danno un confronto lo stesso (esce {uscita}): {testo[-160:]}')


def grafica(d):
    """La grafica cambia: la foto nuova parte solo dopo la misura, ovunque il progetto tenga lo stile."""
    segno = os.path.join(d.c.copia, '.git', 'allineamenti.json')
    for rel in GRAFICHE:
        if os.path.exists(segno):
            os.remove(segno)
        d.c.scrivi(rel, f'/* {d.c.parola()} */\n')
        time.sleep(0.02)
        foto = d.foto('camere-oggi.png')
        d.ferma(f'cambiato {rel}, foto mai misurata', d.manda(foto), 'non misurate')
        d.passa(f'cambiato {rel}, foto di un\'altra cosa', d.manda(d.foto('ricevuta-nonapp.png')))
        d.misurata()
        d.passa(f'cambiato {rel} e misurata', d.manda(foto))
        os.remove(os.path.join(d.c.copia, rel))
    # un documento o una pagina di prova non è la grafica dell'app
    d.misurata()
    time.sleep(0.1)
    for rel in ('docs/appunti.html', 'archivio/C1/pagina.html', 'docs/guida.md'):
        d.c.scrivi(rel, d.c.parola())
    d.passa('cambiato solo un documento', d.manda(d.foto('camere-ieri.png')))


def mai_chiesta(d):
    """Una foto salvata e mai mandata non lascia chiudere il turno, finché non è mandata o scritta fra le cose che aspettano Mario."""
    d.commit('prima')
    mandata, citata = (d.foto(f'{x}.png', dove=f'archivio/C95{n}') for n, x in enumerate(('camere', 'cucina')))
    d.commit('foto nuove')
    perche = d.fine()
    if 'C950' not in perche or 'C951' not in perche:
        d.guasto(f'due foto salvate e mai mandate, il turno si chiude: {perche[:200] or "nessuno le nomina"}')
    d.mandata(mandata)
    fare = d.g.leggi(d.c.copia, 'docs/DA-FARE.md') or ''
    d.c.scrivi('docs/DA-FARE.md', fare.replace('## 0. Aspetta Mario\n', '## 0. Aspetta Mario\n- 01/01 · ❓ · 📮 B9002 · Va bene questa? archivio/C951/cucina.png\n', 1))
    d.commit('riga per Mario')
    perche = d.fine()
    if perche:
        d.guasto(f'una foto mandata e una scritta per Mario, e il turno è ancora fermo: {perche[:200]}')
    time.sleep(1.1)
    d.c.ora -= datetime.timedelta(seconds=60)
    d.foto('camere.png', segno=200, dove='archivio/C950')
    os.utime(mandata, (time.time() + 60, time.time() + 60))
    d.commit('foto rifatta')
    if 'C950' not in d.fine():
        d.guasto('foto rifatta dopo l\'invio: Mario ha visto quella vecchia e il turno si chiude')


def non_da_chiedere(d):
    """Le foto che manda Mario e quelle di lavoro non si chiedono."""
    d.commit('prima')
    d.foto('mario-schermata.png', dove='archivio/C952')
    d.foto('uno.png', dove='archivio/C952/foto-mario')
    d.foto('misura.png', dove='archivio/C952/lavoro')
    d.commit('foto di Mario e di lavoro')
    perche = d.fine()
    if perche:
        d.guasto(f'chiede a Mario le foto sue o quelle di lavoro: {perche[:200]}')


def guardo_io(d):
    """Una foto grande non si legge intera; la copia piccola sì."""
    grande = d.foto('intera.png', 1200, 2400)
    d.ferma('foto grande letta intera', d.prima('Read', {'file_path': grande}), 'TROPPO GRANDE')
    uscita, testo = d.strumento('convert', grande, '-resize', '1000x1000', '.git/foto/copia.jpg')
    if uscita:
        d.guasto(f'la copia piccola non si fa: {testo[-160:]}')
    d.passa('la copia piccola', d.prima('Read', {'file_path': os.path.join(d.c.copia, '.git/foto/copia.jpg')}))


PASSI = {'misura': misura, 'foto da mandare': da_mandare, 'prima e dopo': prima_e_dopo, 'grafica cambiata': grafica, 'foto mai chiesta': mai_chiesta,
         'foto non da chiedere': non_da_chiedere, 'la guardo io': guardo_io}
CASI = tuple(PASSI)


def giro(g, copia, ambiente, caso, quali=CASI):
    """Ogni caso con le sue foto. → i guasti; None = questo progetto non ha i controlli delle foto."""
    if not all(os.path.isfile(os.path.join(copia, x)) for x in ('.claude/hooks/foto-check.py', '.claude/hooks/foto-chieste.py', 'tools/allineamenti.mjs')):
        return None
    if Image is None:
        return ['foto e misure: su questo computer manca Pillow, niente è provato: python3 -m pip install pillow']
    guasti = []
    for nome in quali:
        d = Chat(g, copia, ambiente, caso, nome)
        PASSI[nome](d)
        guasti.extend(d.c.guasti)
        d.commit('fine del caso')
        d.git('push', '-q', '--no-verify', 'origin', 'HEAD')
    return guasti
