# un GIRO = una risposta del modello (message.id): rilegge tutta la chat. Quanti giri sono di sole carte del kit, e di che tipo
import json,os,re,collections,sys
f=sys.argv[1] if len(sys.argv)>1 else os.path.expanduser('~/.claude/projects/-home-user-Skill-Pannello-Claude/ebd0bd09-540c-5ff8-94b8-75704982f15f.jsonl')
REG=re.compile(r"python3 -I \S*(?:tools/(?:lavoro|richieste|domanda|fine-turno|prevolo|da-solo|riproponi|registro|titolo|test-file-snelli|giro-notte)|\.claude/hooks/(?:avvio-check|titolo-giallo))\.py[^\n]*")
CARTE=re.compile(r"docs/(?:DA-FARE|DA-FARE-FATTE|richieste|domande|lavori-in-corso|CHI-FA-COSA|ERRORI|diario|misure)|proposte/|scorta-archivio|messaggi-mario|riassunti/")
def tipo(b):
    n=b['name'].split('__')[-1]
    if n in('set_session_title',):return 'titolo'
    if n in('send_later','list_triggers','delete_trigger','get_trigger'):return 'sveglia'
    if n in('ReadNotifications','get_session','list_sessions','ToolSearch','WrapUp','TaskCreate','TaskUpdate'):return 'piattaforma'
    if n!='Bash':return 'lavoro'
    s=b['input'].get('command','')
    r=re.sub(r"<<-?\s*'?(\w+)'?.*?\n\1(?=\n|$)",'',s,flags=re.S) if REG.search(s) else s
    if re.fullmatch(r'\s*(cd [^;&\n]*[;&\n]+\s*)?git (push|fetch)[^\n]*\s*',s):return 'push'
    righe=[x for x in re.split(r'[;\n]|&&',r) if x.strip()]
    def carta(x):
        x=x.strip()
        return bool(REG.search(x) or CARTE.search(x) or re.match(r'(cd|echo|S=|O=|for|do|done|IFS|git (add|commit|log|status|rev-parse|diff --stat)|Prove:|Co-Auth|Claude-Session|tail|head)',x))
    if not REG.search(s) and not CARTE.search(s):return 'lavoro'
    n=sum(1 for x in righe if not carta(x))
    return 'carte' if n<=max(1,len(righe)*.2) else 'lavoro'
v=set();G=collections.OrderedDict();U={}
for l in open(f,errors='replace'):
    try:d=json.loads(l)
    except ValueError:continue
    if d.get('type')!='assistant' or d.get('uuid') in v or d.get('isSidechain'):continue
    v.add(d.get('uuid'));m=d['message'];i=m.get('id')
    G.setdefault(i,set());U[i]=m.get('usage') or {}
    for b in m.get('content') or []:
        if isinstance(b,dict) and b.get('type')=='tool_use':G[i].add(tipo(b))
C=collections.Counter();R=collections.Counter();O=collections.Counter()
for i,t in G.items():
    k='solo testo' if not t else 'lavoro' if 'lavoro' in t else 'carte' if 'carte' in t else '+'.join(sorted(t))
    C[k]+=1;R[k]+=U[i].get('cache_read_input_tokens',0);O[k]+=U[i].get('output_tokens',0)
n=sum(C.values());r=sum(R.values()) or 1;o=sum(O.values()) or 1
print('giri',n)
for k,x in C.most_common():print(f'{k:34} {x:5} {100*x/n:4.0f}% giri  {100*R[k]/r:4.0f}% riletti  {100*O[k]/o:4.0f}% scritti')
