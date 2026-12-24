import importlib.util, re, sys
V, F = sys.argv[1:3]; sys.dont_write_bytecode = True
s = importlib.util.spec_from_file_location('ds', V + '/.claude/hooks/da-solo.py'); m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
t = open(F, encoding='utf-8').read()
for x in re.findall(r'```\n(.*?)\n```', t, re.S): print(m.classifica(x)[0], '|', x[:80])
print('righe', t.count('\n'))
