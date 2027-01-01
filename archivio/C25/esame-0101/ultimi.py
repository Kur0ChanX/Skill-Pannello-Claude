"""I messaggi finali veri (testo prima di ogni Stop) con ora ed esito."""
import json
P='/root/.claude/projects/-home-user-Skill-Pannello-Claude/ebd0bd09-540c-5ff8-94b8-75704982f15f.jsonl'
testo='';out=[];n=0
for i,l in enumerate(open(P,errors='ignore')):
    try:o=json.loads(l)
    except:continue
    if o.get('type')=='assistant' and not o.get('isSidechain'):
        t=[b['text'] for b in (o.get('message') or {}).get('content') or [] if isinstance(b,dict) and b.get('type')=='text']
        if t: testo='\n'.join(t)
        elif any(b.get('type')=='tool_use' for b in (o.get('message') or {}).get('content') or [] if isinstance(b,dict)): testo=testo
    if o.get('subtype')=='stop_hook_summary':
        out.append({'i':i,'ora':o['timestamp'],'testo':testo,'errori':o.get('hookErrors') or [],'hook':len(o.get('hookInfos') or [])})
json.dump(out,open('/tmp/claude-0/s/765275681647/scratchpad/esame/ultimi.json','w'),ensure_ascii=False)
print(len(out),sum(1 for x in out if x['errori']),[len(x['testo']) for x in out][-20:])
