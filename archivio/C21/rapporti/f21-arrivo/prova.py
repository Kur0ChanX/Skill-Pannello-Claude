import importlib.util, os, random, sys, tempfile, time
R='/tmp/claude-0/s/221577547265/scratchpad/w-arrivo/copia'
s=importlib.util.spec_from_file_location('giro',R+'/tools/giro-notte.py'); g=importlib.util.module_from_spec(s); s.loader.exec_module(g)
m=g.MOMENTI['arrivo nei progetti']
quali=sys.argv[1:] or None
s2=importlib.util.spec_from_file_location('arr',R+'/tools/giro-momento-arrivo.py'); a=importlib.util.module_from_spec(s2); s2.loader.exec_module(a)
with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as t:
    (copia,amb),=g.fai_copie(R,t,1)
    for q in quali or a.CASI:
        t0=time.time()
        try: r=m(copia,amb,random.Random(1),(q,))
        except Exception as e:
            import traceback; r=['CADUTO '+traceback.format_exc()[-700:]]
        print(f'{"ok " if not r else "GUASTO"} {q} · {time.time()-t0:.1f} s', *r, sep='\n   ' if r else ' ', flush=True)
