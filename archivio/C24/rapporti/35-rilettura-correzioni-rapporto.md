# C24 · Rilettura avversaria delle 4 correzioni per il kit dopo (analista Opus, 187 mila token) · 24/12 02:35-02:52

Brief: `33-brief-rilettura-correzioni.md`. NON ancora rifatto da me. I suoi banchi: `/tmp/claude-0/s/221577547265/scratchpad/f11-rilettura-correzioni/` (`p1.py` commit, `p2` push, `p3` blocchi a torto, `p4` e `p9` tempi; `python3 -I <file>`).

**Conclusione: `chiavi-al-commit` così non è pronta. Le altre tre possono entrare, con ritocchi 🟡.** Oggi la guardia non controlla affatto le chiavi: i 🔴 A-C sono chiavi che *continuano* a passare. I 🟠 1-3 invece sono blocchi nuovi.
«Provato» = lanciato in repo finti con una chiave finta. G = `.claude/hooks/guardia.py`, S = `scorta.py`, righe dopo tutte le patch.

## 🔴 Una chiave passa (provato: comando lanciato, chiave ritrovata)
- **A · Al push non si guarda la storia, G:387.** Il confronto è fra inizio e fine. Chiave nel commit 2, tolta nel commit 3, `git push`: passa e la chiave è nella storia del server. È il rimedio più spontaneo dopo un blocco.
- **B · Si legge il file sul disco, non quello che parte, S:389 e S:408.** Chiave già in un commit o nell'indice, poi file pulito o cancellato dal disco: passano commit e push.
- **C · `git add` e commit nello stesso comando, G:377-381.** Passano:
  - `git add -f .env` con `.env` ignorato (G:380, `--exclude-standard`);
  - `cd k && git add .env`, `git -C k add .env`, shell già in `k` (percorsi letti dalla radice);
  - `git add a.txt \` a capo `.env`; `"$F"`, `{a.txt,.env}`, un ciclo `for`; un nome con `&`;
  - `git commit -m x a.txt`; `git commit -m "uno; due" -a`; `git stage`; file creato nello stesso comando.
  - Con add, commit e push in tre comandi separati, i 3 casi provati (`-f`, `cd`, a capo) si fermano al commit.
- **D · `git -c user.name="A B" commit` spegne il controllo, G:325.** Passa anche una chiave già pronta. G:325 inoltre riscrive la `GIT` di G:164: oggi senza danno visto, ma va cambiato nome. Togliere la seconda non basta (provato).

## 🟠 Bloccano a torto o si rompono in casi rari (provati)
1. **Worktree: blocco senza uscita, G:403.** Lì non c'è memoria. Con 260 file da 2,9 MB, tre «riprova» lasciano sempre 237-238 file, e il messaggio «riparte da dove si è fermato» è falso.
2. **Clone corto: push fermo per sempre, G:387.** Se non c'è un antenato comune (dopo `fetch --depth=1`) `git diff` fallisce a ogni prova. Lo stesso push senza guardia riesce.
3. **Git lento oltre 8 s:** ferma sempre (8,1 s, due volte su due), e «riprova» non avanza.
4. **La memoria si azzera, S:421.** Un `git commit` in mezzo la riscrive vuota: da 1 file mancante a 238. 100 foto da 2 MB chiedono 5 rifiuti.
5. **Fermati a torto:**
   - `git add -u` o `git add -n .` con un `.env` mai aggiunto;
   - `echo .env >> .gitignore && git add -A` (il rimedio del messaggio) e `git reset .env && git commit`;
   - un `.env` del progetto ferma il commit in un ALTRO repo, mentre la chiave dell'altro repo passa;
   - `.pem` già su GitHub: cartella rinominata, chiusura di un merge di main, commit + primo push insieme.
6. **Tetto dell'hook:** `cat-file` e `show` hanno 30 s l'uno, fuori dagli 8. Con git lento la risposta arriva a 22,1 s, oltre i 20 dell'hook. Che poi blocchi (`onFailure`) solo letto.
7. **`sys.exit(0)` dentro `scorta.py`:** la guardia esce muta e `git add .env` passa.

## 🟡 Dopo
- **Memoria e chiavi:** la chiave non passa al secondo tentativo. Passa solo con stesso peso e stessa ora rimessi apposta (provato). Oltre 3 MB si guarda solo il nome (provato, scelta già scritta).
- **ora-futura:75:** l'anno è ignorato, quindi «24/12/2025 00:20» alle 23:40 del 23/12 avvisa a torto (nuovo). Anche «24/12 00:00 parte il giro», senza parola che scusa, ora avvisa. Già di prima: falso avviso nell'ora doppia di ottobre e con le date ISO di ieri.
- **C21-pr:** restano fuori `gh pr merge`, `gh api graphql` e `--input -` (quest'ultimo voluto).
- **giro-copie, `giro-momento-salvataggio.py:28`:** un `commit -a` con soli file nuovi («nothing added to commit…») non è scusato e farebbe cadere il giro. Frase provata, caso nel giro non visto.

## Cosa non coprono le prove
Nessun caso per A, B, C, D e 🟠 1, 2, 4, 5. Codice rotto apposta e prove ancora **verdi** se:
- `test-scorta-chiavi`: via `-m` da `git add` (file già tracciato con chiave), via `[gone]`, via `realpath`, o `TEMPO_GIT` a 60;
- `test-guardia` (C21-pr): `--input file.json` non si legge mai, `head=a:v1` non si taglia, `DELETE`/`POST` su `contents` non si guardano, le barre dentro le virgolette non contano.

## I quattro punti da decidere (consiglio suo)
1. **`scorta.py` rotto ferma tutto: tenerlo.** Meno grave di quanto scritto: il commit che lo ripara **passa** (provato), perché conta il file già riparato sul disco. Passa anche `git checkout -- scorta.py`. Aggiungere al messaggio «ripara `scorta.py`» e chiudere il 🟠7.
2. **Plugin senza `scorta.py`: lasciare così.** È la seconda guardia. Contro: scoperto un progetto senza la guardia sua. Va scritto nel foglio.
3. **Primo push senza upstream: da correggere prima di uscire.** 🔴 provato. Un progetto nuovo (`git init && git add -A && git commit`, poi push) manda `.env` su GitHub senza un avviso. Guardare i commit di `HEAD --not --remotes`: chiude anche A. Contro: un repo mai mandato si legge tutto, serve la memoria.
4. **Nome non UTF-8: correggerlo ora.** Raro, ma provato che passa. In G:368 `surrogateescape`, come già in S.

**Consiglio di fondo (ipotesi sua, non provata):** leggere i contenuti da git (indice e commit in partenza), non il testo del comando. Un hook git `pre-commit`/`pre-push` coprirebbe C, D e anche i commit fatti dai programmi. In alternativa: per C fermare add + commit nello stesso comando quando il percorso non si sa leggere.

## A posto (provato)
- **Ordine:** 10 patch su 10 entrano sulla punta `a2f3ba35`, nell'ordine del rapporto 30; le due guardie sono uguali.
- **`0606b692`:** nessuno scontro, `tutte-le-prove.py` entra. Da sola la quarta patch si ferma su `giro-momento-lavoro.py:112`, perché vuole prima `ora-futura`. `chiavi-al-commit` vuole prima `C24-scorta-chiavi`.
- **Verdi, una alla volta:** test-guardia 308, scorta-chiavi 104, ora-futura, tutte-le-prove 92, nastro 18, giro-notte 28, giro-salvataggio 19, giro-lavoro 33.
- **Passano bene:** spazi e virgolette, file tolto, uscite mandate altrove, fuori da un repo, worktree piccolo, HEAD staccato. Tempo normale 0,1-0,2 s.
- **giro-copie:** senza la correzione `test-giro-notte` è rossa. Il riordino è spento solo nelle copie e nell'ambiente delle prove (letto).
- **ora-futura:** 31/12, fine mese e notte dell'ora legale giusti; il momento del giro regge con 3 orologi finti.

**Dove il rapporto 30 non combacia:** `scorta.py` rotto non ferma il commit che lo ripara; «riprova va avanti» non vale nei worktree né dopo un altro comando git.

## Non controllato
Giro completo, guardia dal vivo in una chat, `onFailure`, Windows/Mac, la misura del rumore sui 1300 commit, le 5 corse del riordino, `test-giro-pr`, `test-prove-nel-finto` e la prova «regola GH rotta».
