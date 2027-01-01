"""E8b · il promemoria dei compiti arriva ancora se gli strumenti sono vietati? 25 giri finti di Bash."""
import json,sys,subprocess,os,tempfile
import cattura as c
N=25
def post(s):
    b=s.rfile.read(int(s.headers.get('content-length') or 0));j=json.loads(b or b'{}')
    if 'messages' not in s.path or 'count_tokens' in s.path: s.send_response(404);s.end_headers();return
    c.prese.append(j);n=len(c.prese);ultimo=n>N or not any(t.get('name')=='Bash' for t in j.get('tools') or [])
    blocco={'type':'text','text':''} if ultimo else {'type':'tool_use','id':f'toolu_{n:03}','name':'Bash','input':{}}
    delta={'type':'text_delta','text':'ok'} if ultimo else {'type':'input_json_delta','partial_json':json.dumps({'command':f'echo {n}','description':'prova'})}
    ev=[('message_start',{'type':'message_start','message':{'id':f'msg_{n}','type':'message','role':'assistant','model':j.get('model'),'content':[],'stop_reason':None,'stop_sequence':None,'usage':{'input_tokens':1,'output_tokens':1}}}),('content_block_start',{'type':'content_block_start','index':0,'content_block':blocco}),('content_block_delta',{'type':'content_block_delta','index':0,'delta':delta}),('content_block_stop',{'type':'content_block_stop','index':0}),('message_delta',{'type':'message_delta','delta':{'stop_reason':'end_turn' if ultimo else 'tool_use','stop_sequence':None},'usage':{'output_tokens':1}}),('message_stop',{'type':'message_stop'})]
    d=''.join(f'event: {a}\ndata: {json.dumps(x)}\n\n' for a,x in ev).encode()
    s.send_response(200);s.send_header('content-type','text/event-stream');s.send_header('content-length',str(len(d)));s.end_headers();s.wfile.write(d)
c.H.do_POST=post
R={'CLAUDE_CODE_REMOTE':'true','CLAUDE_CODE_ENABLE_TODO_TOOLS':'1'}
T=['TaskCreate','TaskGet','TaskUpdate','TaskList']
for nome,s in(('giri-base',{'permissions':{'allow':['Bash(echo *)']}}),('giri-senza',{'permissions':{'allow':['Bash(echo *)'],'deny':T}})):
    j=c.gira(nome,s,R);m=json.dumps(j['messages'],ensure_ascii=False) if j else ''
    print(nome,'promemoria dei compiti:',m.count("task tools haven't been used"),'| risultati',m.count('tool_result'))
