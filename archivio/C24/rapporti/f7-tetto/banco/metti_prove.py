import sys
for r in sys.argv[1:]:
    f=f'/tmp/claude-0/s/221577547265/scratchpad/f7-tetto/{r}/tools/test-ponte-riassunto.py';s=open(f).read()
    n=open('/tmp/claude-0/s/221577547265/scratchpad/f7-tetto/banco/prove_f7.txt').read()
    if '# C24 F7: niente in un hook' in s: s=s[:s.index('# C24 F7: niente in un hook')]+s[s.index('shutil.rmtree(o)\nshutil.rmtree(c.parent)'):]
    s=s.replace('shutil.rmtree(o)\nshutil.rmtree(c.parent)',n+'shutil.rmtree(o)\nshutil.rmtree(c.parent)');open(f,'w').write(s)
