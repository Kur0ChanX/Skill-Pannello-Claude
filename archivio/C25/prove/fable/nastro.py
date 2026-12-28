#!/usr/bin/env python3
"""Nastro del giorno: una lettera per chiamata, | = messaggio finale, M = testo utente vero, m = testo di macchina. Solo sigle."""
import json,sys,re,collections,datetime,zoneinfo
R=sys.argv[1]
def sigla(name,inp):
    if name=='Bash':
        c=inp.get('command','')
        c2=re.sub(r"<<-?\s*'?\"?(\w+)'?\"?.*?\n\1\b",' ',c,flags=re.S)
        s=''
        if re.search(r'fine-turno\.py',c2) and not re.search(r'test-fine-turno|grep|sed -n|cat ',c2): s+='F'
        if re.search(r'tools/lavoro\.py',c2) and 'test-lavoro' not in c2: s+='L'
        if re.search(r'tools/richieste\.py',c2) and 'test-richieste' not in c2: s+='R'
        if re.search(r'tools/domanda\.py',c2): s+='D'
        if re.search(r'tools/prevolo\.py',c2): s+='V'
        if re.search(r'\bgit( -C \S+)? commit\b',c2): s+='C'
        if re.search(r'\bgit( -C \S+)? push\b',c2): s+='P'
        if re.search(r'tools/(pagina-kit|uscita-kit)\.py',c2): s+='K'
        if not s:
            if re.search(r'tools/test-|tutte-le-prove',c2): s='t'
            elif re.search(r'\bgit( -C \S+)? (status|log|fetch|rev-parse|diff|show)\b',c2) and not re.search(r'python3|sed -i|apply',c2): s='g'
            else: s='.'
        return s if len(s)==1 else '('+s+')'
    return {'mcp__claude-code-remote__set_session_title':'T','WrapUp':'W','ReadNotifications':'N','mcp__claude-code-remote__send_later':'S',
            'mcp__claude-code-remote__get_session':'G','mcp__claude-code-remote__send_message':'X','Agent':'A','ToolSearch':'s','Read':'r',
            'mcp__claude-code-remote__list_sessions':'G','SendMessage':'X','TaskStop':'k'}.get(name,'o')
out=[]; visti=set(); ev=[]
tz=zoneinfo.ZoneInfo('Europe/Rome')
def ora(ts):
    try: return datetime.datetime.fromisoformat(ts.replace('Z','+00:00')).astimezone(tz).strftime('%H:%M')
    except Exception: return '??:??'
for line in open(R,encoding='utf-8',errors='replace'):
    try: o=json.loads(line)
    except Exception: continue
    if o.get('isSidechain'): continue
    t=o.get('type')
    if t=='user':
        c=o.get('message',{}).get('content')
        txt=None
        if isinstance(c,str): txt=c
        elif isinstance(c,list):
            for b in c:
                if isinstance(b,dict) and b.get('type')=='text': txt=(txt or '')+b.get('text','')
        if txt is not None:
            s=txt.lstrip()
            mac = s.startswith(('<','[','This session is being continued','Stop hook','Caveat')) or o.get('isMeta') or o.get('isCompactSummary')
            ev.append((o.get('timestamp'),'m' if mac else 'M'))
    elif t=='assistant':
        m=o.get('message',{})
        cont=m.get('content',[]) or []
        tu=[b for b in cont if isinstance(b,dict) and b.get('type')=='tool_use']
        tx=[b for b in cont if isinstance(b,dict) and b.get('type')=='text' and b.get('text','').strip()]
        for b in tu:
            if b['id'] in visti: continue
            visti.add(b['id']); ev.append((o.get('timestamp'),sigla(b.get('name'),b.get('input',{}) or {})))
        if tx and not tu and m.get('stop_reason') in ('end_turn',None):
            ev.append((o.get('timestamp'),'|' if m.get('stop_reason')=='end_turn' else ''))
    elif t=='system' and o.get('subtype') in ('compact_boundary',):
        ev.append((o.get('timestamp'),'§'))
# stampa per ora
riga=''; h=None
for ts,s in ev:
    if not s: continue
    hh=ora(ts)[:2] if ts else h
    if hh!=h:
        if riga: print(h,riga)
        riga=''; h=hh
    riga+=s
print(h,riga)
tot=collections.Counter()
for ts,s in ev:
    for ch in s.strip('()'): tot[ch]+=1
print(dict(tot))
