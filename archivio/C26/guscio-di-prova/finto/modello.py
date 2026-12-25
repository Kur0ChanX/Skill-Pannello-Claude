import http.server,json,os,sys,time
D=sys.argv[1]; F=sys.argv[2]; n=[0]
class H(http.server.BaseHTTPRequestHandler):
    protocol_version="HTTP/1.1"
    def log_message(s,*a): pass
    def manda(s,b,t="application/json",c=200):
        s.send_response(c); s.send_header("content-type",t); s.send_header("content-length",str(len(b))); s.end_headers(); s.wfile.write(b)
    def do_GET(s):
        p=os.path.join(F,os.path.basename(s.path))
        if os.path.isfile(p): s.manda(open(p,"rb").read(),"application/octet-stream")
        else: s.manda(b"{}",c=404)
    def do_POST(s):
        q=json.loads(s.rfile.read(int(s.headers.get("content-length",0))) or b"{}")
        if "messages" not in s.path or "count_tokens" in s.path: return s.manda(b'{"input_tokens":1}')
        n[0]+=1; json.dump(q,open(f"{D}/r{n[0]:03d}.json","w"),ensure_ascii=False)
        ult=q["messages"][-1]; c=ult["content"]; c=[{"type":"text","text":c}] if isinstance(c,str) else c
        ha_ris=any(x.get("type")=="tool_result" for x in c); testo=" ".join(x.get("text","") for x in c if x.get("type")=="text")
        com=None
        if not ha_ris and q.get("tools") and "FAI:" in testo: com=testo.split("FAI:")[1].split(":FINE")[0]
        bl={"type":"tool_use","id":f"toolu_{n[0]:04d}","name":"Bash","input":{}} if com else {"type":"text","text":""}
        ev=[("message_start",{"message":{"id":f"msg_{n[0]}","type":"message","role":"assistant","model":q.get("model","x"),"content":[],"stop_reason":None,"stop_sequence":None,"usage":{"input_tokens":1,"output_tokens":1}}}),
        ("content_block_start",{"index":0,"content_block":bl}),
        ("content_block_delta",{"index":0,"delta":{"type":"input_json_delta","partial_json":json.dumps({"command":com,"description":"prova"})} if com else {"type":"text_delta","text":"RISPOSTA FINTA"}}),
        ("content_block_stop",{"index":0}),("message_delta",{"delta":{"stop_reason":"tool_use" if com else "end_turn","stop_sequence":None},"usage":{"output_tokens":1}}),("message_stop",{})]
        s.manda("".join(f"event: {e}\ndata: {json.dumps({'type':e,**d})}\n\n" for e,d in ev).encode(),"text/event-stream")
http.server.ThreadingHTTPServer(("127.0.0.1",8099),H).serve_forever()
