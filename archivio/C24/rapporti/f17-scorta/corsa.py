# corsa vera: due scorta.py insieme, N volte, progetti finti. uso: corsa.py <scorta.py> <giri> <distacco s>
import json, os, subprocess, sys, tempfile, time
H, N, D = sys.argv[1], int(sys.argv[2]), float(sys.argv[3])
os.environ.pop("CLAUDE_CODE_REMOTE_SESSION_ID", None)
def g(c, *a): return subprocess.run(["git", *a], cwd=c, capture_output=True, text=True).stdout.strip()
segni = rami = gemelli = 0
with tempfile.TemporaryDirectory(dir=os.path.dirname(os.path.abspath(__file__))) as t:
    for i in range(N):
        o, r = f"{t}/o{i}.git", f"{t}/r{i}"
        g(t, "init", "-q", "--bare", o); g(t, "clone", "-q", o, r)
        for k, v in (("user.name", "P"), ("user.email", "p@example.com"), ("commit.gpgsign", "false")): g(r, "config", k, v)
        g(r, "checkout", "-q", "-b", "claude/prova-1"); open(f"{r}/a", "w").write("1"); g(r, "add", "-A"); g(r, "commit", "-qm", "1")
        g(r, "push", "-q", "-u", "origin", "claude/prova-1"); open(f"{r}/a", "w").write("2")
        env = dict(os.environ, CLAUDE_PROJECT_DIR=r, JONA_SCORTA_NOPUSH="0"); ps = []
        for j in range(2):
            if j: time.sleep(D)
            p = subprocess.Popen([sys.executable, H, "stop"], cwd=r, stdin=subprocess.PIPE, text=True, env=env)
            p.stdin.write(json.dumps({"session_id": "session_01PROVAPROVA99"})); p.stdin.close(); ps.append(p)
        for p in ps: p.wait()
        time.sleep(4)
        segni += os.path.exists(f"{r}/.git/scorta-ferma")
        rami += "-ferma-" in g(r, "ls-remote", "origin")
        tutti = [x.split()[0] for x in g(r, "cat-file", "--batch-all-objects", "--batch-check").splitlines() if " commit " in x]
        gemelli += len(tutti) > 2
print(f"distacco {D}s: {N} giri · segno ferma {segni} · rami -ferma- {rami} · due o più commit di scorta {gemelli}")
