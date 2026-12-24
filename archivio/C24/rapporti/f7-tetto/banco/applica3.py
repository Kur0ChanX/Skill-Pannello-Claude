exec(open('/tmp/claude-0/s/221577547265/scratchpad/f7-tetto/banco/applica1.py').read().split("cambia('tools/cerca-chat.py'")[0])
cambia('.claude/hooks/ponte-riassunto.py',[
('''    """Fra `secondi` alza Tagliato, anche dentro un comando in attesa; 0 = spenta. Senza SIGALRM (Windows) niente."""
''','''    """Fra `secondi` alza Tagliato, anche dentro un comando in attesa, e poi ogni secondo finché non si spegne con 0 (se una
    parte la inghiotte, torna). Senza SIGALRM (Windows) niente."""
'''),
('signal.setitimer(signal.ITIMER_REAL, secondi)','signal.setitimer(signal.ITIMER_REAL, secondi, 1 if secondi else 0)'),
('''    if p.get('da') == da and 'utente' in p:
        return {**VUOTO, **p}, False
    if base and not''','''    if p.get('da') == da and 'utente' in p:
        if base and p.get('solo_coda'):  # C24 F7: il costruttore ha finito durante il riassunto: il ponte torna già intero
            p = {**dal_registro(cc, percorso, da, p['a'], base), 'n': numero(cc, percorso)}
        return {**VUOTO, **p}, False
    if base and not'''),
('manca, fisse, altre = sacco or ([], [], [])  #','manca, fisse, altre = sacco[:3] if sacco else ([], [], [])  #'),
('manca, _, altre = sacco or ([], [], [])','manca, _, altre = sacco[:3] if sacco else ([], [], [])'),
('''    manca, fisse, altre = sacco
    modo =''','''    manca, fisse, altre, p = sacco
    ultima = p[0]['utente'][-1:] if p and parte == 'A' else []
    modo ='''),
('''Rifai adesso il comando della riga MANCA.']
''','''Rifai adesso il comando della riga MANCA.' +
                    ''.join(f'\\nULTIMA RICHIESTA VERA (dal registro, {q} ora italiana): «{taglia_utente(t, 4000)}»' for q, t in ultima)]
'''),
('([], [], []), {}\n','([], [], [], []), {}\n'),
('''        p, ripiego = (rifatto(cc, percorso) if a_mano else None) or pronto_per(cc, percorso, None if a_mano else str(ingresso.get('session_id') or ''))
''','''        p, ripiego = (rifatto(cc, percorso) if a_mano else None) or pronto_per(cc, percorso, None if a_mano else str(ingresso.get('session_id') or ''))
        if sacco:
            sacco[3].append(p)
'''),
('''        return ''


def main():''','''        return ''
    except Tagliato:  # C24 F7
        sveglia(0)
        return ''


def main():'''),
])
