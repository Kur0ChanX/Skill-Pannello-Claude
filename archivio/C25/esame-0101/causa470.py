import importlib.util as u,json,sys
B='/tmp/claude-0/s/765275681647/scratchpad/wt-cura/.claude/hooks/'
sys.path.insert(0,B)
def carica(n):
    s=u.spec_from_file_location(n.replace('-','_'),B+n+'.py');m=u.module_from_spec(s);s.loader.exec_module(m);return m
tg=carica('titolo-giallo');ms=tg.messaggio
righe=['- 25/12 · 📒 Casa del Kit r174 · 📮 MC470 · 👉 [regola su `main`](https://x): creare la regola','- 30/12 · 📒 Casa del Kit r177 · 📮 MC530 · 👉 C25']
d=json.load(open('/tmp/claude-0/s/765275681647/scratchpad/esame/ultimi.json'))
m31=next(x['testo'] for x in d if x['ora'][5:16]=='12-31T02:18' and len(x['testo'])>500)
m29=next(x['testo'] for x in d if x['ora'][5:16]=='12-29T13:12' and len(x['testo'])>500)
fin=m31.rsplit('\n\n',1)
V={'31 vero':m31,'31 senza frase finale':fin[0],'31 col 🔁 nella testata':m31.replace('👉 DA FARE TU\n','👉 DA FARE TU · 🔁\n'),'31 con 🔁 come prima riga':m31.replace('A cosa serve: a impedire','🔁 A cosa serve: a impedire'),'31 senza la riga A cosa serve':'\n'.join(r for r in m31.split('\n') if not r.startswith('A cosa serve')),
 '29 vero':m29}
for k,t in V.items():
    ch=ms.chiede(t);su=tg.righe_sue(t,righe)
    print(f'{k:34} chiede={ch} righe riconosciute={len(su)} →','FERMA' if ch and not su else 'passa')
print([ (n,t[:60]) for n,t in ms.blocchi(m29)][-8:])
