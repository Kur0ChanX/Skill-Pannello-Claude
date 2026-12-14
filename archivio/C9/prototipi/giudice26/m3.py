import json,re,collections,statistics as S
src=open('/tmp/claude-0/s/232122482971/scratchpad/c9/attriti/misura.py').read().split('# classi')[0]
exec(src)
n=collections.Counter(e['n'] for e in evi if e['k']=='T')
print('--- strumenti usati in 3 giorni:',{k:n[k] for k in ['SendUserFile','PushNotification','Artifact','mcp__claude-code-remote__send_later','mcp__claude-code-remote__set_session_title','ReadNotifications','Agent','Workflow']})
# chiusura corta dopo un resoconto lungo nello stesso «turno di Mario»
casi=[]
for tr in turns:
    xs=tr['xs']
    if len(xs)<2: continue
    ult=xs[-1]['s']
    if len(ult)<200:
        prima=[x for x in xs[:-1] if len(x['s'])>600]
        if prima:
            casi.append((tr['m']['t'],len(ult),len(prima[-1]['s']),ult[:70].replace('\n',' ')))
print('--- turni dove l\'ultimo testo è una chiusura corta (<200) e il resoconto (>600) sta sopra:',len(casi),'su',len(turns))
for c in casi[:14]: print('  ',c[0].strftime('%d/%m %H:%M'),c[1],'car. · resoconto sopra',c[2],'car. ·',c[3])
fin=[tr['xs'][-1]['s'] for tr in turns if tr['xs']]
col=[]
for s in fin:
    righe=[r for r in s.split('\n') if r.strip().startswith('|') and '---' not in r]
    if righe: col.append((max(r.count('|')-1 for r in righe),max(len(r) for r in righe)))
print('--- finali con tabella:',len(col),'colonne:',collections.Counter(c for c,_ in col),'riga più larga, mediana car.:',S.median([l for _,l in col]) if col else 0,'max',max([l for _,l in col]) if col else 0)
# posizione del primo blocco: quanti caratteri prima di arrivare alla cosa che Mario deve fare
dom=[s for s in fin if re.search(r'(?m)^[\s>*_#]*(?:❓\s*DOMANDE|👉\s*DA FARE TU)',s)]
pos=[re.search(r'(?m)^[\s>*_#]*(?:❓\s*DOMANDE|👉\s*DA FARE TU)',s).start() for s in dom]
print('--- messaggi finali con domanda o passo:',len(dom),'caratteri da leggere PRIMA della domanda: mediana',S.median(pos) if pos else 0,'max',max(pos) if pos else 0)
# blocchi fine turno «Stop hook feedback» per giorno e quante chiusure corte generano
