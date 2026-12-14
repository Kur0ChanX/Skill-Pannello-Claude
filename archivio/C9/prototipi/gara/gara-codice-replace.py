# Gara: N lanci insieme di spreco-token.py tool (copia), ognuno con un comando diverso.
# Stato giusto alla fine: N voci in «chiamate». Se meno, scritture perse (open('w') senza os.replace).
import json, os, subprocess, sys, concurrent.futures as cf
X = os.path.dirname(os.path.abspath(__file__)); P = os.path.join(X, 'progetto'); H = os.path.join(X, 'codice-replace', 'spreco-token.py')
N = int(sys.argv[1]); PAR = int(sys.argv[2])
st = os.path.join(P, '.git', 'spreco-prova.json')
if os.path.exists(st): open(st, 'w').write('{}')
env = dict(os.environ, CLAUDE_PROJECT_DIR=P, SPRECO_NO_GIT='1')
def uno(i):
    d = {'session_id': 'prova', 'agent_id': 'a%d' % (i % 6), 'tool_name': 'Bash', 'tool_input': {'command': 'echo %d' % i}, 'tool_response': {'stdout': 'x'}, 'tool_use_id': 'toolu_%d' % i}
    return subprocess.run([sys.executable, '-I', H, 'tool'], input=json.dumps(d), text=True, capture_output=True, env=env, timeout=30).returncode
with cf.ThreadPoolExecutor(PAR) as ex: rc = list(ex.map(uno, range(N)))
try: v = len(json.load(open(st))['chiamate'])
except Exception as e: v = 'FILE ROTTO: %r' % e
print('lanci %d, insieme %d, voci salvate %s, perse %s, uscite non zero %d' % (N, PAR, v, (N - v) if isinstance(v, int) else '?', sum(1 for r in rc if r)))
