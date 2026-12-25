"""Il registro della chat letto dal fondo (C24-i, 25/12): chi cerca solo l'ultimo turno non rilegge tutto il file.
Il 25/12, con 365 MB di registro, i controlli di fine messaggio arrivavano a 10 secondi su 10. Lo usano da-solo.py,
domande-chiare.py, nastro-check.py e promesse.py. Non è un hook: si importa."""

PEZZO = 4 << 20  # byte letti per volta


def righe_dal_fondo(percorso, pezzo=PEZZO):
    """Le righe del file dall'ultima alla prima, una per volta: chi chiama si ferma quando ha trovato."""
    with open(percorso, 'rb') as h:
        dove, resto = h.seek(0, 2), b''
        while dove:
            n = min(pezzo, dove)
            dove -= n
            h.seek(dove)
            resto, *parti = (h.read(n) + resto).split(b'\n')  # la prima può essere tagliata a metà: si finisce al giro dopo
            for r in reversed(parti):
                if r.strip():
                    yield r.decode('utf-8', 'replace')
        if resto.strip():
            yield resto.decode('utf-8', 'replace')
