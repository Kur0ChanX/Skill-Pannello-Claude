# C9 · 15 · Esecuzione delle 7 correzioni (aiutante, 14/12/2026 15:45)

Fatte tutte e 7 nei file del repo, **senza commit**. Ogni punto ha una prova rossa prima e verde dopo (uscite in
`/tmp/claude-0/s/232122482971/scratchpad/c9/p<N>-rosso.txt` e `p<N>-verde.txt`). Hook lanciati solo con entrata (finta o `< /dev/null`).

## 1 · `core.quotepath=off` → decodifica sicura
- File: 10 hook, non 9: `avvio-check:98`, `cancello-fatto:180,236`, `file-nuovi:43`, `file-vecchi:34`, `foto-check:86`, `kit-push:25`, `ora-futura:85` (mancava nell'elenco), `piano:222`, `ponte-riassunto:64`, `scorta:305` → `errors='replace'`. Nuova prova `tools/test-quotepath.py`.
- Scelta `replace` (non `surrogateescape`): è già quella di `foto-chieste` e `per-il-kit`. Con `surrogateescape`, un nome strano stampato con `ensure_ascii=False` farebbe un nuovo errore. Prezzo: quel nome non torna uguale a git (es. `avvio-check:729`: data «0» per quel file). È raro e non fa danni.
- ROSSO: 12 fallite (11 chiamate senza `errors=`; `file-nuovi` dal vivo tace col file `\xe9-latin1.txt`). VERDE: 17 ok.
- Prove degli hook toccati: tutte verdi (avvio-check, cancello-fatto 60, file-nuovi 73, file-vecchi 76, foto-check, kit-push 9, ora-futura, piano 339, ponte-riassunto, scorta 127, scorta-indice, scorta-registro, hook-vivi 233).

## 2 · Guardia fuori tempo: `"onFailure": "block"` → AGGIUNTA (chiave provata)
- Prove: binario `/opt/claude-code/bin/claude` 2.1.346, 28 righe con `onFailure`, tra cui «onFailure is "block", so this failure counts as a block». Guida `code.claude.com/docs/en/hooks`, letta il 14/12/2026:
  - campo dei command hook, valori `"continue"`/`"block"`, dalla v2.1.295;
  - «Timeout» conta come fallimento;
  - «On PreToolUse, a timed-out command … hook doesn't block … To block the call when the hook times out, set onFailure: "block"».
- Il campo va nella voce del comando (accanto a `timeout`), non nel matcher. File: `.claude/settings.json:276`.
- Prova: `tools/test-guardia.py` (+1 controllo su settings.json). ROSSO: 1 su 266. VERDE: 266/266.
- Dubbio, non toccato: anche `workflow-mario.py` (settings.json:199) ha la riserva `|| echo deny` senza `onFailure`. Fuori tempo passa anche lui.

## 3 · Scorta da unire dopo il riassunto
- File: `.claude/hooks/ponte-riassunto.py`, nuova `scorta_da_unire()` + 4 righe in `parte_a` (fase «dopo», parte A, fra le parti fisse).
  - Ricostruisce il nome come `scorta.nome_scorta`, ma SENZA ls-remote: `.git/scorta-sessione` + `.git/scorta-ruolo` + ramo.
  - Legge solo `refs/remotes/origin/<nome>` (o `refs/<nome>` se il push non è riuscito).
  - Giudica con `lavoro_della_scorta`; la scadenza è sotto i 15 s, così non scava (niente fetch). Mai merge dentro l'hook.
  - Stampa: «SCORTA DA UNIRE: git merge --no-edit <rif> (…prima un commit del lavoro in corso…)».
- Guasto trovato e corretto, provato sul repo vero: la scorta copia anche i file NON salvati della chat (`git add -A`, `scorta.py:773`).
  - Così il primo codice avvisava a ogni riassunto con l'albero sporco: qui segnalava 16 file, tutti miei a metà lavoro.
  - Ora avvisa solo per un messaggio di Mario che il ramo non ha (`messaggi_nuovi`), o per un file cambiato nella scorta che qui è ancora uguale al ramo.
  - Sul repo vero: muto, 0,06 s.
- Prova `tools/test-ponte-riassunto.py`, +7 controlli.
  - ROSSO col nuovo test e l'hook di prima (`PONTE_HOOK=<copia di HEAD>`): 3 errori.
  - VERDE: ERRORI 0.

## 4 · P4 «le mie sveglie non fermano il turno»
- File: `.claude/hooks/notifiche-lette.py`.
  - Aggiunta `solo_sveglie()` dal prototipo: una notifica fatta solo di «scheduled trigger (…): N» non conta.
  - Testo dell'avviso senza «o sveglia».
- Prova `tools/test-notifiche-lette.py`, +4 casi: sola sveglia (testo vero del registro), sveglia + altra chat, altra chat non letta e poi sveglia, formato nuovo.
  - ROSSO: «solo una mia sveglia → passa» fallita. VERDE: 13 controlli.
- Rigioco sul registro vero: 5 blocchi «Notifica non letta». L'hook di prima ne rifà 4, quello nuovo 0.

## 5 · REGOLE:35 «cose irreversibili»
- File: `docs/kit-progetto/REGOLE.md:35`, «…cose rischiose sui dati veri, cose irreversibili; il resto…». Sono le parole di PREFERENZE:11.
- Peso: 14.995 caratteri ≈ 7.140 token su 7.160. Margine ora ~20 token.
- Prova: `tools/test-kit-check.py` (+1: «Chiedo solo» porta le 🛑 decisive delle Preferenze). ROSSO: manca «cose irreversibili». VERDE: 180 ok.
- `python3 -I .claude/hooks/kit-check.py < /dev/null`: uscita 0, **0 «ATTENZIONE kit»**.
  - Esce però «ATTENZIONE guardia dell'ambiente (C569)»: manca `~/.claude/guardia-sempre.sh`. È dell'ambiente, non del mio cambio.

## 6 · `tools/per-il-kit.py`
- Coppie programma ↔ prova: `tools/x.py` e `.claude/hooks/x.py` ↔ `tools/test-x.py`, solo fra i file nuovi rimasti fuori.
- Istruzione: `git apply --3way`. Patch con `--full-index`: senza indici interi `--3way` ripiega sull'applicazione diretta (visto nella prova rossa).
- Sul repo vero: `tools/test-gemello-token.py` ora DENTRO. Altre coppie mancanti: nessuna.
  - Fuori restano `tools/test-pubblicata.py` (solo di questo progetto, giusto), i copioni dei workflow e `.claude/riassunti/Principale.json`.
- Prova `tools/test-per-il-kit.py`, +3 controlli e 1 caso `--3way`: kit ritoccato → `git apply` rifiuta, `--3way` entra.
  - ROSSO: 23 ok, 4 errori. VERDE: 27 ok, 0.

## 7 · Analista senza CLAUDE.md
- File: `.claude/agents/analista.md`, riscritto a mano (la patch non si applicava più).
- Contenuto:
  - `omitClaudeMd: true`;
  - le 3 righe del 09: REGOLE a pezzi se il brief è sulle regole, italiano semplice, mai a memoria con fonte e data;
  - in più: prova o non è successo, stime, ipotesi, prezzo solo con fonte, ore da `TZ=Europe/Rome date`, mai `rm -rf` e simili, nomi coperti (il repo è pubblico).
- Chiave `omitClaudeMd` presente nel binario.
- Prova `tools/test-aiutanti.py` (+4: intestazione e regole di cercatore e analista). ROSSO: manca `omitClaudeMd`. VERDE: 15 ok. `test-skill-intestazioni`: ERRORI 0.

## Da sapere per il commit
- `tools/test-quotepath.py` è nuovo, in `tools/`, e non ha un programma in coppia: `per-il-kit` lo lascerebbe fuori, finché `docs/per-il-kit/LEGGIMI.md` non lo cita.
- `docs/per-il-kit/TUTTO-dal-kit-76.patch` è da rifare dopo il commit (`python3 -I tools/per-il-kit.py`): cambiano indici e file.
- 8 file toccati sono del kit (avviso dell'hook): vanno anche nella nota per la chat del kit.
- Non provato dal vivo: `onFailure` con una guardia davvero lenta; il ponte in un riassunto vero.

## Giro finale
23 prove, tutte rc=0 (uscite in `/tmp/claude-0/s/232122482971/scratchpad/c9/finale/`): quotepath, guardia, ponte-riassunto, notifiche-lette, kit-check, per-il-kit, aiutanti, skill-intestazioni, hook-vivi 233, avvio-check, cancello-fatto, file-nuovi, file-vecchi, foto-check, kit-push, ora-futura, piano, scorta, scorta-indice, scorta-registro, estrai-kit, file-snelli, promesse.

`git status --short` (22 righe; M = cambiato, ?? = nuovo):
- `M .claude/agents/analista.md`, `M .claude/hooks/avvio-check.py`, `M .claude/hooks/cancello-fatto.py`, `M .claude/hooks/file-nuovi.py`, `M .claude/hooks/file-vecchi.py`, `M .claude/hooks/foto-check.py`, `M .claude/hooks/kit-push.py`, `M .claude/hooks/notifiche-lette.py`, `M .claude/hooks/ora-futura.py`, `M .claude/hooks/piano.py`, `M .claude/hooks/ponte-riassunto.py`
- `M .claude/hooks/scorta.py`, `M .claude/settings.json`, `M docs/kit-progetto/REGOLE.md`, `M tools/per-il-kit.py`, `M tools/test-aiutanti.py`, `M tools/test-guardia.py`, `M tools/test-kit-check.py`, `M tools/test-notifiche-lette.py`, `M tools/test-per-il-kit.py`, `M tools/test-ponte-riassunto.py`, `?? tools/test-quotepath.py`
`git diff --stat`: 21 files changed, 223 insertions(+), 20 deletions(-) (senza il file nuovo `tools/test-quotepath.py`, 102 righe).
