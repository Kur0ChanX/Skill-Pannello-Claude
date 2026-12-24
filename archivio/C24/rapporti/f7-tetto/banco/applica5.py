exec(open('/tmp/claude-0/s/221577547265/scratchpad/f7-tetto/banco/applica1.py').read().split("cambia('tools/cerca-chat.py'")[0])
cambia('.claude/hooks/ponte-riassunto.py',[
('''    """Byte che la lettura intera aprirebbe: registro e tutto quello che sta nella sua cartella della storia."""
    d = cc.cartella(percorso)
''','''    """Byte che la lettura intera aprirebbe: registro e tutto quello che sta nella sua cartella della storia (che qui non nasce:
    l'avvio lancia `costruisci` per ogni chat)."""
    d = os.path.join(cc.COPIE, os.path.splitext(os.path.basename(percorso))[0])
''')])
