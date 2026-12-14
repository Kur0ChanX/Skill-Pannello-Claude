import json,sys
from datetime import datetime,timedelta
F="/root/.claude/projects/-home-user-Skill-Pannello-Claude/65300bd8-ec0a-5656-80c6-f50dc6138a2e.jsonl"
def P(ts): return datetime.fromisoformat(ts.replace('Z','+00:00'))+timedelta(hours=1)
a,b,largo=sys.argv[1],sys.argv[2],int(sys.argv[3]) if len(sys.argv)>3 else 500
A=datetime.fromisoformat(a+"+00:00"); B=datetime.fromisoformat(b+"+00:00")
for l in open(F,encoding='utf-8',errors='replace'):
    try: d=json.loads(l)
    except Exception: continue
    ts=d.get('timestamp')
    if not ts: continue
    t=P(ts)
    if not (A<=t<=B): continue
    m=d.get('message') or {}
    c=m.get('content')
    chi=d.get('type')
    if isinstance(c,str):
        print(t.strftime('%d/%m %H:%M'),chi,'TXT',c[:largo].replace('\n',' ')); continue
    for x in c or []:
        if x.get('type')=='text':
            print(t.strftime('%d/%m %H:%M'),chi,'TXT',x['text'][:largo].replace('\n',' '))
        elif x.get('type')=='tool_use' and x.get('name') in ('PushNotification','mcp__claude-code-remote__send_later','SendUserFile'):
            print(t.strftime('%d/%m %H:%M'),chi,'TOOL',x['name'],json.dumps(x.get('input'),ensure_ascii=False)[:300])
