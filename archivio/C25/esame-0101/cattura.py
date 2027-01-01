"""E8 · cosa arriva davvero al modello: un server finto sul computer riceve la richiesta di Claude Code e la pesa. Zero token."""
import http.server,json,os,subprocess,sys,threading,tempfile,shutil
S='/tmp/claude-0/s/765275681647/scratchpad/esame/cattura'
prese=[]
class H(http.server.BaseHTTPRequestHandler):
    def log_message(s,*a):pass
    def do_GET(s): s.send_response(404);s.end_headers()
    def do_POST(s):
        b=s.rfile.read(int(s.headers.get('content-length') or 0))
        try:j=json.loads(b)
        except Exception:j={}
        if 'messages' not in s.path or 'count_tokens' in s.path: s.send_response(404);s.end_headers();return
        prese.append(j)
        ev=[('message_start',{'type':'message_start','message':{'id':'msg_x','type':'message','role':'assistant','model':j.get('model'),'content':[],'stop_reason':None,'stop_sequence':None,'usage':{'input_tokens':1,'output_tokens':1}}}),
            ('content_block_start',{'type':'content_block_start','index':0,'content_block':{'type':'text','text':''}}),
            ('content_block_delta',{'type':'content_block_delta','index':0,'delta':{'type':'text_delta','text':'ok'}}),
            ('content_block_stop',{'type':'content_block_stop','index':0}),
            ('message_delta',{'type':'message_delta','delta':{'stop_reason':'end_turn','stop_sequence':None},'usage':{'output_tokens':1}}),('message_stop',{'type':'message_stop'})]
        if j.get('stream'):
            d=''.join(f'event: {n}\ndata: {json.dumps(x)}\n\n' for n,x in ev).encode();ct='text/event-stream'
        else:
            d=json.dumps({'id':'msg_x','type':'message','role':'assistant','model':j.get('model'),'content':[{'type':'text','text':'ok'}],'stop_reason':'end_turn','stop_sequence':None,'usage':{'input_tokens':1,'output_tokens':1}}).encode();ct='application/json'
        s.send_response(200);s.send_header('content-type',ct);s.send_header('content-length',str(len(d)));s.end_headers();s.wfile.write(d)
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),H);threading.Thread(target=srv.serve_forever,daemon=True).start()
def gira(nome,settings,extra=None):
    prese.clear();td=tempfile.mkdtemp(dir=S);p=td+'/p';os.makedirs(p+'/.claude')
    json.dump(settings,open(p+'/.claude/settings.json','w'));subprocess.run(['git','init','-q',p])
    env={'PATH':os.environ['PATH'],'HOME':td,'ANTHROPIC_BASE_URL':f'http://127.0.0.1:{srv.server_port}','ANTHROPIC_API_KEY':'finta','CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC':'1','NO_PROXY':'127.0.0.1','IS_SANDBOX':'1',**(extra or {})}
    r=subprocess.run(['claude','-p','ciao','--model','claude-opus-5-6'],cwd=p,env=env,capture_output=True,text=True,timeout=60,stdin=subprocess.DEVNULL)
    if not prese: print(nome,'NIENTE',r.stdout[-200:],r.stderr[-300:]);return
    j=max(prese,key=lambda x:len(json.dumps(x)));json.dump(j,open(f'{S}/{nome}.json','w'),ensure_ascii=False)
    t={x.get('name'):len(json.dumps(x)) for x in j.get('tools') or []}
    print(nome,'| richieste',len(prese),'| strumenti',len(t),sum(t.values()),'| sistema',len(json.dumps(j.get('system'))),'| messaggi',len(json.dumps(j.get('messages'))));shutil.rmtree(td,ignore_errors=True)
    return j
if __name__=='__main__':
    R=({'CLAUDE_CODE_REMOTE':'true','CLAUDE_CODE_ENABLE_TODO_TOOLS':'1'})
    a=gira('base',{},R)
    b=gira('senza-compiti',{'permissions':{'deny':['TaskCreate','TaskGet','TaskUpdate','TaskList']}},R)
    c=gira('senza-aiutanti-serie',{'permissions':{'deny':['Agent(web-fetch)','Agent(claude-code-guide)','Agent(statusline-setup)','Agent(Plan)','Agent(Explore)','Agent(claude)','Agent(general-purpose)']}},R)
