exec(open('/tmp/claude-0/s/221577547265/scratchpad/f7-tetto/banco/applica1.py').read().split("cambia('tools/cerca-chat.py'")[0])
cambia('.claude/hooks/ponte-riassunto.py',[
('''            cc.aggiorna_diario(percorso)  # tutti i confini: se la coda non si attaccava al diario, da qui il numero torna
            da, righe = cc.ultimo_confine(percorso), cc.MEMORIA[percorso]
''','''            da = cc.ultimo_confine(percorso)  # legge tutto PRIMA di chiudere a chiave il diario: sennò l'hook aspetta qui (7 s)
            cc.aggiorna_diario(percorso)  # tutti i confini: se la coda non si attaccava al diario, da qui il numero torna
            righe = cc.MEMORIA[percorso]
''')])
