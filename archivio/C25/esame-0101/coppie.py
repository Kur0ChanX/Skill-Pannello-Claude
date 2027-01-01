"""E9 · coppie: pezzi VERI di messaggi passati, montati in tutti i modi che il kit permette. Nessun controllo di fine turno deve fermare.
Uso: coppie.py <cartella col kit> <parte/parti>"""
import importlib.util as u,itertools,json,os,re,subprocess,sys,tempfile
V=sys.argv[1];parte,parti=map(int,sys.argv[2].split('/'))
S='/tmp/claude-0/s/765275681647/scratchpad/esame'
F="✅ FATTO\n- La pagina si apre anche senza rete: provata col telefono finto, prima restava bianca."
P="💡 PARERE\nConviene così: costa poco e si toglie in un colpo."
A="⚠️ ATTENZIONE\n- La quota gratuita è al 70 %."
Q=("❓ DOMANDE\n**DOMANDA MC601 · Il colore del pulsante**\n\n📌 **Di cosa parliamo:** il pulsante «Salva» in fondo alla pagina, quello che tocchi quando hai finito.\n\n"
   "**La domanda:** di che colore lo vuoi?\n\n1 · **verde**: si vede meglio di notte\n2 · **blu**: come gli altri\n3 · lo lascio com'è\n4 · altro, scrivilo tu\n\n💡 Consiglio la 1: è quello che si sbaglia di meno.\n\nRispondi «601 1».")
QR="❓ DOMANDE\n🔁 Te la ripropongo · **DOMANDA MC602** · il nome della pagina (dal 28/12)\n1 · «Casa»\n2 · «Inizio»\n3 · lascia così\n4 · non serve più\n💡 Consiglio la 1.\nRispondi «602 1»."
D="👉 DA FARE TU\nA cosa serve: a far partire l'avviso sul telefono.\n**MC603** · l'avviso\n1. Apri la [pagina degli avvisi](https://example.com/avvisi)\n2. Tocca **Attiva**\n\nPoi scrivi «603 fatto»."
DR="👉 DA FARE TU\nA cosa serve: a proteggere il ramo principale.\n🔁 Te la ripropongo · MC604 · creare la [regola](https://example.com/regole) (dal 25/12). Scrivi «604 fatto» o «604 non serve»."
DR2="👉 DA FARE TU\n🔁 Te la ripropongo · MC604 · creare la [regola](https://example.com/regole) (dal 25/12)\nA cosa serve: a proteggere il ramo principale."
FO="📮 Domande aperte: {n} · per leggerle scrivi «aperte»: {c}"
FIN={'':'','frase':"\n\nHai già fatto la 604 (**604 fatto**) o ti ridò i passi?",'scelta':"\n\nFaccio il pulsante verde: 1 o 2?"}
righe={'MC601':'01/01 · 📒 Casa del Kit r181 · 📮 MC601 · ❓ il colore del pulsante','MC602':'28/12 · 📒 Casa del Kit r160 · 📮 MC602 · ❓ il nome della pagina','MC603':"01/01 · 📒 Casa del Kit r181 · 📮 MC603 · 👉 attivare l'avviso",'MC604':'25/12 · 📒 Casa del Kit r150 · 📮 MC604 · 👉 creare la regola'}
B=f'{S}/coppie{parte}'
if not os.path.isdir(B): subprocess.run(['git','clone','-q','--shared',V,B],check=True);subprocess.run(['git','-C',B,'remote','set-url','--push','origin','nessuno'])
HOOK=['domande-chiare','titolo-giallo','lingua-check','promesse','notifiche-lette','cancello-fatto']
casi=[]
for dom,pas in itertools.product((None,'Q','QR','Q+QR'),(None,'D','DR','DR2')):
    for fin in FIN:
        for ordine in ('kit','pref'):
            if not dom and not pas and fin: continue
            casi.append((dom,pas,fin,ordine))
casi=[c for i,c in enumerate(casi) if i%parti==parte]
ROTTI=os.environ.get('ROTTI')
fermi={};girati=[]
for dom,pas,fin,ordine in casi:
    if fin=='frase' and not(pas or '').startswith('DR'): continue
    if fin=='scelta' and dom not in('Q','Q+QR'): continue
    bd={'Q':[Q],'QR':[QR],'Q+QR':[Q+'\n\n'+QR.split('\n',1)[1]],None:[]}[dom];bp={'D':[D],'DR':[DR],'DR2':[DR2],None:[]}[pas]
    bl=[F,P]+(bp+bd if ordine=='kit' else bd+bp)+[A]
    codici=[c for c in righe if any(c in b for b in bd+bp)]
    resto=[c for c in righe if c not in codici]
    t='**La pagina ora si apre senza rete.**\n\n'+'\n\n───\n'.join(bl)+'\n\n───\n'+FO.format(n=4,c=', '.join(resto) or 'tutte qui sopra')+FIN[fin]
    if ROTTI=='riga': righe_ora={k:v for k,v in righe.items() if k not in('MC601','MC603')}
    else: righe_ora=righe
    if ROTTI=='serve': t=t.replace('A cosa serve: a far','Serve a far')
    if ROTTI=='consiglio': t=t.replace('💡 Consiglio la 1: è quello che si sbaglia di meno.\n\n','')
    da='# Da fare\n\n## 0. Aspetta Mario\nUna riga per ogni cosa.\n'+''.join('- '+r+'\n' for r in righe_ora.values())+'\n## 1. Claude da solo\n'
    open(B+'/docs/DA-FARE.md','w').write(da);subprocess.run(['git','-C',B,'-c','user.name=x','-c','user.email=x@x','commit','-qam','x','--no-verify'],capture_output=True)
    girati.append(f'{dom}|{pas}|{fin}|{ordine}')
    with tempfile.TemporaryDirectory(dir=S) as td:
        tr=td+'/t.jsonl'
        with open(tr,'w') as f:
            for v in ({'type':'user','origin':{'kind':'human'},'timestamp':'2027-01-01T17:00:00Z','message':{'role':'user','content':'sistema la pagina'}},
                      {'type':'assistant','timestamp':'2027-01-01T17:05:00Z','message':{'role':'assistant','content':[{'type':'tool_use','id':'t1','name':'mcp__claude-code-remote__set_session_title','input':{'session_id':'session_x','title':'🧩 📒 Casa del Kit r181 ❓4 · aspetta te'}}]}},
                      {'type':'user','timestamp':'2027-01-01T17:05:01Z','message':{'role':'user','content':[{'type':'tool_result','tool_use_id':'t1','content':'ok'}]}}): f.write(json.dumps(v,ensure_ascii=False)+'\n')
        for h in HOOK:
            r=subprocess.run(['python3','-I',f'{V}/.claude/hooks/{h}.py'],input=json.dumps({'session_id':'c','transcript_path':tr,'cwd':B,'hook_event_name':'Stop','stop_hook_active':False,'last_assistant_message':t,'background_tasks':[]}),capture_output=True,text=True,cwd=B,env=dict(os.environ,CLAUDE_PROJECT_DIR=B,TMPDIR=td,HOME=td,FORMA_FERMA='1'))
            if r.returncode==2 or '"block"' in r.stdout: fermi.setdefault((h,(r.stderr or r.stdout)[:330].replace('\n',' ')),[]).append(f'{dom}|{pas}|{fin}|{ordine}')
print('girati',len(girati),'con D',sum('|D|' in g for g in girati),'con Q',sum(g.startswith('Q|') or g.startswith('Q+') for g in girati))
for (h,m),c in fermi.items(): print('*',h,len(c),c[:8],'|',m)
