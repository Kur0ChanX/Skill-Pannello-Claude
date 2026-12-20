# 19 · K13 prove dal vivo (d), (e), (f)
Claude Code 2.1.353 (`claude --version`). Lanci con `claude -p … --model haiku`. Progetti finti e copioni in /tmp/claude-0/s/221577547265/scratchpad/dal-vivo/ (d.sh, d.txt, serv.py, serv2.py, pub83.py).

## (d) Stop con "async": true e sleep 30: NO (l'hook non ritarda, ma NON sopravvive)
Riga: `sleep 30; date +%s > "$CLAUDE_PROJECT_DIR/.git/fine-hook"`, async true, timeout 600.
- lancio 1: 1797759566 -> 1797759570 = 4 s. `--continue` (due): ...570 -> ...574 = 4 s. Il secondo torna PRIMA della fine dell'hook (30 s): SÌ, nessun ritardo.
- `.git/fine-hook` dopo 70 s di attesa (fino a 1797759644): NON compare. L'hook in sottofondo muore con `claude -p`.
- Controprova senza async: lancio 1797759644 -> 1797759679 = 35 s; fine-hook scritto alle 1797759679.
- Nota: `-p` esce subito; in una chat interattiva che resta aperta non provato.

## (e) commit locale dell'hook con file della chat modificati: SÌ (lanciato a mano)
Poiché l'async muore in `claude -p`, ho lanciato a mano: `CLAUDE_PROJECT_DIR=$PWD python3 -I .claude/hooks/kit-aggiorna.py --lavora --fonte http://127.0.0.1:<porta>/nuovo --tetti attesa=2` (2-3 s, uscita 0).
Prima: `git status --porcelain` = `M  altro.txt` (in stage), ` M mio.txt`, `?? nt.txt` (nuovo).
Dopo (Kit 83): `git log --stat -1`: f0366ee, 3 file (a.txt, INSTALLATO.txt, VERSIONE); status = `M  altro.txt`, ` M mio.txt`, `?? nt.txt` (uguale); contenuto mio.txt "mio 3", altro.txt "altro 3", ancora in stage.
stato.json: {"aspetta": null, "controllo": 1797759744.94, "detti": ["fatto:83:d7f80ab8"], "riprove": 0}.
Prima prova (Kit 82, aa48673): stessi 3 file, mio.txt non toccato; lì però avevo commesso io altro.txt per errore, vale la seconda.

## (f) la riga in da-dire.txt arriva al modello: SÌ
da-dire.txt: "KIT 83 installato da solo dall'hook (1 file, prove del kit verdi; commit locale f0366ee: ...). A Mario una riga in «✅ FATTO»."
`claude -p "Se nel contesto c'è una riga che inizia con KIT ripetila ... sennò NIENTE" --model haiku` (UserPromptSubmit, timeout 5): risposta = la riga intera parola per parola (1797759752 -> 755). da-dire.txt dopo: sparito. stato.json resta.
Non fatta la sequenza "uno" poi `--continue`: il primo lancio avrebbe consumato la riga; qui un solo lancio sul prompt con la domanda.

## Fatti non provati
- Hook async + file da-dire creato dentro la stessa `claude -p`: non provato (l'hook muore).
- Chat interattiva lunga: non provato.

## In una riga
(d) async non ritarda ma muore all'uscita di `claude -p`; (e) SÌ, (f) SÌ (lanciando il lavoro a mano); in `-p` serve staccare il lavoro (start_new_session).

## Riprova con l'hook che si stacca (20/12)
Progetti finti nuovi (p-kit2, p-kit3) con l'hook nuovo e le due righe richieste (`--tetti attesa=5 2>/dev/null || true`, async, timeout 600). Prima: ` M mio.txt`, `M  altro.txt`.
- (d) SÌ: `claude -p "rispondi solo: uno"` 1797759937 -> 938 = 1 s, uscita pulita. Lavoro finito DOPO l'uscita: da-dire.txt trovato 10 s dopo l'uscita (guardando ogni 5 s). Il figlio staccato sopravvive.
- (e) SÌ: `git log --stat -2`: 7471ce5 "Kit 83 installato dall'hook" con 3 file (a.txt, INSTALLATO.txt, VERSIONE) sopra "hook". `git status --porcelain` = `M  altro.txt`, ` M mio.txt` (come prima).
- stato.json: {"aspetta": null, "controllo": 1797759938.58, "detti": ["fatto:83:d7f80ab8"], "riprove": 0}. In `.git/kit-aggiorna/` restano solo da-dire.txt e stato.json: `in-corso` e `lucchetto` NON restano.
- (f) SÌ: nuovo lancio senza --continue -> risposta "KIT 83 installato da solo dall'hook (1 file, prove del kit verdi; commit locale 7471ce5: ...)" parola per parola; da-dire.txt sparito (resta solo stato.json).
- Controprova `--attaccato` (p-kit3): lancio 1 s, dopo 60 s `git log --oneline -2` = "hook", "inizio" (nessun commit), nessuna cartella `.git/kit-aggiorna`: il lavoro MUORE con `claude -p`. in-corso/lucchetto: non esistono.
