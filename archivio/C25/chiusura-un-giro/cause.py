import re,collections,io,contextlib,sys
sys.argv=['giri.py'];src=open('/tmp/claude-0/s/765275681647/scratchpad/giri.py').read()
src=src.replace("G[i].add(tipo(b))","G[i].add(tipo(b));B.append((d['timestamp'][5:16],i,tipo(b),b['name'].split('__')[-1],b['input'].get('command','')))")
B=[];g={'B':B,'__name__':'x'}
with contextlib.redirect_stdout(io.StringIO()):exec(src,g)
G=g['G'];sole=[i for i,t in G.items() if t and 'lavoro' not in t]   # carte + piattaforma + titolo + push da soli
per=collections.defaultdict(list)
for x in B:per[x[1]].append(x)
C=collections.Counter();es=collections.defaultdict(list)
ids=list(G)
for i in sole:
    s=' \n '.join(x[4] for x in per[i]);n={x[3] for x in per[i]};prima=per.get(ids[ids.index(i)-1],[]) if ids.index(i) else []
    sp=' \n '.join(x[4] for x in prima)
    if '--help' in s and 'riga' not in s:k='chiede come si usa un comando (--help)'
    elif 'fine-turno' in s and 'fine-turno' in sp:k='fine-turno RIFATTO subito dopo un altro'
    elif 'fine-turno' in s and 'git commit' in s:k='fine-turno insieme al resto (giusto)'
    elif 'fine-turno' in s and ('git push' in s):k='fine-turno con push (giusto)'
    elif 'fine-turno' in s:k='fine-turno da solo'
    elif re.search('git push',s) and len(s)<140:k='push da solo'
    elif 'git commit' in s:k='scrive note e salva'
    elif re.search(r'riga|righe|punto|domanda\.py|sed -i|write\(',s):k='scrive note, senza salvare'
    elif s.strip():k='legge le note'
    else:k='piattaforma: '+'+'.join(sorted(n))[:50]
    C[k]+=1;es[k].append(per[i][0][0] if per[i] else '')
print(len(sole),'su',len(G))
for k,n in C.most_common(16):print(n,k,es[k][:3])
