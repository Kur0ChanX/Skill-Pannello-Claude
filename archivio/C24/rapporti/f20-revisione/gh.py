import importlib.util, os, sys
Q = os.path.dirname(os.path.abspath(__file__)); os.environ["CLAUDE_PROJECT_DIR"] = Q + "/copia"
s = importlib.util.spec_from_file_location("gu", Q + "/copia/.claude/hooks/guardia.py"); m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
fuori = []
class Fine(Exception): pass
def esito(a, b=""): fuori.append((a, b[:70])); raise Fine
m.esito = esito; m.corpo_della_pr = lambda i: ""; m.ramo_della_pr = lambda i: i.get("head") or "ramo"; m.ultimo_commit_del_ramo = lambda i, r: "x [skip ci]"
G = "gh " + "api "; R = "repos/o/r/"
for cosa, c in (("rinomina, ramo senza barra", G + "-X POST " + R + "branches/prova/rename -f new_name=b"),
  ("rinomina, ramo claude/…", G + "-X POST " + R + "branches/claude/prova/rename -f new_name=b"),
  ("rinomina, %2F", G + "-X POST " + R + "branches/claude%2Fprova/rename -f new_name=b"),
  ("cancella ramo", G + "-X DELETE " + R + "git/refs/heads/claude/prova"),
  ("cancella ramo, percorso in variabile", "P=" + R + "git/refs/heads/x; " + G + "-X DELETE $P"),
  ("unione giusta", G + "-X PUT " + R + "pulls/5/merge -f merge_method=squash -f commit_title=T -f commit_message='cosa cambia'"),
  ("unione senza messaggio", G + "-X PUT " + R + "pulls/5/merge -f merge_method=squash"),
  ("unione, messaggio da file @", G + "-X PUT " + R + "pulls/5/merge -F commit_message=@msg.txt"),
  ("PR in bozza", G + R + "pulls -f title=T -f head=ramo -f base=main -F draft=true"),
  ("PR pronta su ramo con salta", G + R + "pulls -f title=T -f head=ramo -f base=main"),
  ("solo lettura", G + "'" + R + "pulls?state=open' --jq '.[].number'"),
  ("graphql pronta", G + "graphql -f query='mutation { markPullRequestReadyForReview(input:{pullRequestId:\"x\"}) { clientMutationId } }'"),
  ("testo in un documento", "cat >> nota.md <<'E'\n" + G + "-X DELETE " + R + "git/refs/heads/x\nE"),
  ("cerca nel codice", "grep -n '" + G + "-X DELETE' docs/x.md")):
    fuori.clear()
    try: m.controlla_gh(c)
    except Fine: pass
    print(f"{cosa:42} →", fuori[0] if fuori else "passa")
