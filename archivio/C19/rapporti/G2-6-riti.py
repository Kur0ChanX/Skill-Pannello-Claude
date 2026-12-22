import json,re,collections,datetime
reg='/root/.claude/projects/-home-user-Skill-Pannello-Claude/02fc46b3-d9ee-535e-ac95-a2d970cd35ac.jsonl'
RITO_MCP=('set_session_title','send_later','list_triggers','delete_trigger','get_trigger','get_session')
RITO_BASH=re.compile(r'fine-turno\.py|richieste\.py|punto\.py|lavoro\.py|registro\.py porta|domanda\.py|numero-scheda\.py|titolo\.py|riproponi\.py|ponte-riassunto\.py|attendi-kit')
SALVA=re.compile(r'git (commit|push|add)')
def giorno(ts):
    try: return (datetime.datetime.fromisoformat(ts.replace('Z','+00:00'))+datetime.timedelta(hours=1)).strftime('%d/%m')
    except Exception: return None
passi={}  # id -> (giorno, [classi])
nomi=collections.Counter(); turni=collections.Counter()
with open(reg,encoding='utf-8',errors='replace') as f:
    for l in f:
        if '"type":"assistant"' not in l and '"type":"user"' not in l: continue
        try: r=json.loads(l)
        except Exception: continue
        if r.get('isSidechain'): continue
        g=giorno(r.get('timestamp') or '')
        if g not in ('21/12','22/12'): continue
        if r.get('type')=='user':
            c=(r.get('message') or {}).get('content')
            if isinstance(c,str) or (isinstance(c,list) and any(isinstance(b,dict) and b.get('type')=='text' for b in c) and not any(isinstance(b,dict) and b.get('type')=='tool_result' for b in c)): turni[g]+=1
            continue
        m=r.get('message') or {}; i=m.get('id')
        if not i or m.get('model')=='<synthetic>': continue
        p=passi.setdefault(i,(g,[]))
        for b in m.get('content') or []:
            if isinstance(b,dict) and b.get('type')=='tool_use':
                n=b.get('name',''); c=str((b.get('input') or {}).get('command',''))
                if g=='22/12': nomi[n.split('__')[-1]]+=1
                if any(n.endswith(x) for x in RITO_MCP) or n=='ReadNotifications': p[1].append('rito')
                elif n=='Bash' and RITO_BASH.search(c): p[1].append('rito' if not re.search(r'tutte-le-prove|test-', c) else 'lavoro')
                elif n=='Bash' and SALVA.search(c) and len(c)<700 and not re.search(r'python3|sed -i|cp ', c): p[1].append('salva')
                else: p[1].append('lavoro')
for g in ('21/12','22/12'):
    t=[c for gg,c in passi.values() if gg==g]
    solo_rito=sum(1 for c in t if c and all(x=='rito' for x in c)); solo_salva=sum(1 for c in t if c and all(x in('salva','rito') for x in c) and 'salva' in c)
    misto=sum(1 for c in t if 'rito' in c and 'lavoro' in c); senza=sum(1 for c in t if not c)
    print(g,'· passi',len(t),'· solo riti',solo_rito,'· solo salvataggio (anche con riti)',solo_salva,'· riti dentro un passo di lavoro',misto,'· solo testo',senza,'· messaggi in ingresso',turni[g])
print('22/12 strumenti:',nomi.most_common(14))
