# 23-K9 Giro su macchina pulita (20/12, ramo claude/kit-ramo-definitivo, commit 1859d8a)
Ambiente pulito = env -i, HOME vuota, GIT_CONFIG_GLOBAL/SYSTEM=/dev/null. Uscite complete in
/tmp/claude-0/s/221577547265/scratchpad/pulita/giro-a.txt, giro-b.txt, giro-c.txt.

## In una riga
(a) 79 prove, 77 verdi, 2 rosse (test-guardia, test-kit-guardia); (b) 68 prove, 66 verdi, 2 rosse
(test-guardia, test-hook-vivi); (c) uguale ad (a): stesse 2 rosse, nessuna differenza.

## (a) Copia pulita
Riga finale: "79 prove · 77 verdi · 2 rosse · 102 s (4 alla volta)", uscita 1.
ROSSA test-guardia.py (rilanciata da sola, ultime righe):
  ✗ mcp__claude-code-remote__add_repo {'owner': 'Kur0ChanX', 'repo': 'Skill-Pannello-Claude'}: atteso passa, avuto ask
  1 prove ROSSE su 266
  FATTO: la guardia ricava il repo da `git remote get-url origin` (.claude/hooks/guardia.py:131-139).
  In questa copia origin = /home/user/Skill-Pannello-Claude (percorso locale, non GitHub), quindi
  il repo letto e' "user/skill-pannello-claude", non "kur0chanx/...": chiede conferma (ask).
ROSSA test-kit-guardia.py (rilanciata da sola):
  FALLITA: tutti i casi della guardia, contro quella del kit: stesse risposte · 1 prove ROSSE su 266 · guardia del kit, dal lanciatore
  FATTO: e' la stessa prova di sopra, rilanciata dal lanciatore (stesso caso add_repo). Non so altro.

## (b) Progetto finto (cartella finto, git init, solo file del kit)
Riga finale: "68 prove · 66 verdi · 2 rosse · 85 s", uscita 1.
ROSSA test-guardia.py, "6 prove ROSSE su 266", ultime righe:
  ✗ add_repo {'owner': 'esempio-estraneo', 'repo': 'altro-repo', 'access': 'push'}: atteso deny, avuto passa
  ✗ ... 'access': 'PUSH': atteso deny, avuto passa
  ✗ ... 'access': 'write': atteso deny, avuto passa
  ✗ ... {'owner': 'esempio-estraneo', 'repo': 'altro-repo'}: atteso ask, avuto passa
  FATTO: il progetto finto non ha `origin`, quindi repo_di_questo_progetto() torna "" e la guardia
  lascia passare (guardia.py:131-139). Le 6 righe rosse sono tutte add_repo (le 2 prime non
  mostrate qui sopra stanno in giro-b.txt righe 2-5 e simili).
ROSSA test-hook-vivi.py (rilanciata da sola):
  FALLITA: kit-aggiorna.py: non è collegato in settings.json né importato da un hook collegato (non gira mai)
  Hook vivi: 243 controlli riusciti, 1 falliti (61 comandi, 39 file)
  FATTO: l'errore dice che kit-aggiorna.py non e' collegato in settings.json nel progetto finto.
  Perche' (file mancante o settings diverso) non so.
Nel progetto finto le prove sono 68 contro 79: 11 prove in meno (non ho verificato quali).
test-kit-guardia.py: non e' rossa in (b) (la prova non c'e' o non e' nel giro; non verificato).

## (c) Con le variabili di GitHub
Riga finale: "79 prove · 77 verdi · 2 rosse · 100 s", uscita 1. Stesse rosse di (a): test-guardia.py e
test-kit-guardia.py. Differenze da (a): nessuna. (origin resta il percorso locale.)

## Cosa non ho provato
- Clone con origin su GitHub vero (come actions/checkout): la copia usa origin locale, quindi
  non so se le 2 rosse di (a)/(c) restano con origin = github.com/Kur0ChanX/...
- Elenco delle 11 prove assenti nel progetto finto.
- Rilancio da solo di test-guardia nel progetto finto con l'elenco completo delle 6 righe.
- Nessun giro ripetuto: non so se ci sono prove instabili.
