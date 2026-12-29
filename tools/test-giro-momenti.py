#!/usr/bin/env python3
# Prova dei momenti interi di tools/giro-notte.py (C21): con gli hook veri di questa casa ogni momento è verde com'è e rosso
# con ogni guasto finto. Uso: python3 -I tools/test-giro-momenti.py · 0 = verde, 1 = rosso.
import importlib.util
import json
import os
import random
import re
import sys
import tempfile

RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
errori, fatti = [], 0


def controlla(vero, cosa):
    global fatti
    fatti += 1
    if not vero:
        errori.append(cosa)
        print('FALLITA:', cosa, flush=True)


def senza(pezzo):
    def rompi(copia):
        f = os.path.join(copia, '.claude', 'settings.json')
        d = json.load(open(f, encoding='utf-8'))
        prima = json.dumps(d)
        for gruppi in d['hooks'].values():
            for g in gruppi:
                g['hooks'] = [h for h in g['hooks'] if not re.search(pezzo, h['command'])]
        controlla(json.dumps(d) != prima, f'guasto finto «{pezzo}»: non ha tolto niente')
        json.dump(d, open(f, 'w', encoding='utf-8'))
    return rompi


def hook_storto(nome, da, a):
    def rompi(copia):
        f = os.path.join(copia, '.claude', 'hooks', nome)
        x = open(f, encoding='utf-8').read()
        controlla(x.count(da) >= 1, f'guasto finto: «{da}» non c\'è più in {nome}')
        open(f, 'w', encoding='utf-8').write(x.replace(da, a, 1))
    return rompi


def lancia(casi):
    """Ogni caso (momento, guasto finto, chi rompe, cosa deve dire il giro, pezzi del momento) nella sua copia."""
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        def caso_finto(caso, copia, ambiente):
            momento, nome, rompi, atteso, quali = caso
            if rompi:
                rompi(copia)
            guasti = momento(copia, ambiente, random.Random(11), *([quali] if quali else []))
            return f'{momento.__name__}, {nome}', atteso, guasti
        for nome, atteso, guasti in giro.insieme(giro.fai_copie(RADICE, tmp, len(casi)), casi, caso_finto):
            controlla(any(atteso in g for g in guasti) if atteso else guasti == [], f'{nome}: {guasti}')


def fine(nome):
    if errori and giro.subprocess.run(['git', 'status', '--porcelain', '-uno', '--', '.claude', 'tools', 'casa', 'docs/kit-progetto'], cwd=RADICE,
                                      capture_output=True, text=True).stdout:
        print('NOTA: ci sono file cambiati e non ancora in commit: il giro prova l\'ultimo commit, non quelli. Prima il commit qui (senza push), poi la prova.')
    print(f'ERRORI: {len(errori)}' if errori else f'OK: {fatti} controlli verdi ({nome})')
    sys.exit(1 if errori else 0)


spec = importlib.util.spec_from_file_location('giro', os.path.join(RADICE, 'tools', 'giro-notte.py'))
giro = importlib.util.module_from_spec(spec)
spec.loader.exec_module(giro)

if __name__ == '__main__' and os.path.isfile(os.path.join(RADICE, '.claude', 'hooks', 'ponte-riassunto.py')):
    def sveglio(copia):
        os.makedirs(os.path.join(copia, 'tests'), exist_ok=True)  # il cancello del «fatto» tace dove non vede prove

    def voce_simile(copia):
        """Nel Da fare una voce 👁 con tutte le parole vere della promessa finta: la prova deve reggere lo stesso (28/12, voce C33-b)."""
        f = os.path.join(copia, 'docs', 'DA-FARE.md')
        parole = finale('promessa senza voce')[-1][4].split('\n')[0].replace('@', '')
        with open(f, 'a', encoding='utf-8') as g:
            g.write(f'\n\n| N. | Cosa | Chi |\n|---|---|---|\n| C901 | 28/12 · **{parole}** · 👁 Lo vedi: {parole} · prova: finta | Claude |\n')

    def finale(nome):
        return [x for x in giro.FINALI if x[0] in ('giusto', nome)]
    giro.ATTESA_SCORTA = 6
    COMP, FINE = giro.compattazione, giro.fine_turno
    # (momento, guasto finto, chi rompe, cosa deve dire il giro, quali riassunti o messaggi finali)
    CASI = [(FINE, 'com\'è', sveglio, None, giro.FINALI), (FINE, 'voce simile nel Da fare', voce_simile, None, finale('promessa senza voce')),
            (COMP, 'com\'è', None, None, None),
            (COMP, 'ponte A tolto', senza(r'ponte-riassunto\.py" dopo\b(?!2)'), 'le parole di Mario', (1,)),
            (COMP, 'ponte B tolto', senza(r'ponte-riassunto\.py" dopo2'), 'il punto esatto', (1,)),
            (COMP, 'istruzioni tolte', senza(r'ponte-riassunto\.py" prima'), 'le istruzioni per il riassunto', (1,)),
            (COMP, 'preavviso tolto', senza(r'soglia-riassunto\.py"(?! compact)'), 'il preavviso dei 200 mila', (1,)),
            (COMP, 'versione ferma', hook_storto('ponte-riassunto.py', 'r = base + n', 'r = base'), 'la versione nuova', (1,)),
            (FINE, 'scorta di fine turno tolta', senza(r'scorta\.py" stop'), 'il lavoro a metà non è su GitHub', finale('in inglese')),
            (FINE, 'lingua tolta', senza(r'lingua-check\.py'), 'lingua-check non lo ferma', finale('in inglese')),
            (FINE, 'nota persa', senza(r'nota-turno\.py" inizio'), 'non lo scrive al messaggio dopo', finale('promessa senza voce')),
            (FINE, 'fermo senza fine', hook_storto('lingua-check.py', "if dati.get('stop_hook_active'):", 'if False:'),
             'fermato due volte da lingua-check', finale('in inglese')),
            (FINE, 'domanda mai mostrata', hook_storto('domande-chiare.py', "print(json.dumps({'systemMessage'", "str(({'systemMessage'"),
             'non la mostra a Mario', finale('domanda vecchia dimenticata')),
            (FINE, 'chat ignara', hook_storto('nota-turno.py', 'for n in leggi(suo):', 'for n in []:'), 'la chat non sa', finale('domanda vecchia dimenticata'))]
    lancia(CASI)

if __name__ == '__main__':
    fine('giro-momenti')
