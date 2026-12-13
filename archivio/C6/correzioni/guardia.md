# C6 · correzioni · gruppo «guardia» (trovate 10-1, 10-2, 10-6)

Stato: FINITO nella copia, patch scritta e NON applicata. Niente commit, niente push.

- Patch: `archivio/C6/correzioni/guardia.patch` (2 file, +110 −3). `git apply --check` sul repo vero: si applica pulita.
- Copia di lavoro: `/tmp/claude-0/s/232122482971/scratchpad/c6/f3/guardia/repo`. Misure: `/tmp/claude-0/s/232122482971/scratchpad/c6/f3/guardia/misura.py`, esiti in `tutto2.txt`, `tabella-oggi.txt`, `tabella-dopo.txt`, `passoA…F.txt` nella stessa cartella.
- File cambiati: `.claude/hooks/guardia.py`, `tools/test-guardia.py`. Il repo vero non è stato toccato (solo queste note e la patch).
- La 10-3 NON è stata fatta (allenta un controllo: serve il sì di Mario). 10-4 e 10-5 non sono codice.
- Alla guardia è stato dato solo testo su stdin: nessuna forma d'attacco è stata eseguita.

## Riassunto

| Trovata | Esito | Rosso (prima) | Verde (dopo) |
|---|---|---|---|
| 10-1 forme che passano | fatta | `C6_10_1: 15/57 verdi · 42 ROSSE` | `C6_10_1: 61/61 verdi` |
| 10-2 rami a mano | fatta | `C6_10_2: 8/15 verdi · 7 ROSSE` | `C6_10_2: 15/15 verdi` |
| 10-6 regola `shutil.rmtree` troppo larga | fatta | `C6_10_6: 2/5 verdi · 3 ROSSE` (col prototipo com'era), poi `5/6 · 1 ROSSE` (caso vero) | `C6_10_6: 6/6 verdi` |

Prova intera: `265/265 prove della guardia verdi` (prima dei cambi: 209 vecchie tutte verdi, 51 nuove rosse su 260).

## Cosa cambia nella guardia

1. **10-1** `forma_normale(cmd)`: riscrive il comando senza i trucchi (`\rm`, `r''m`, `"rm"`, `/bin/rm`, a capo con la barra) e mette «; » al posto delle parole che lanciano un altro comando (`then do else if while until command builtin exec nohup time -exec eval nice xargs sudo env`, `bash -c`, `{ `, `! `, variabili davanti `A=b`). Le regole si cercano sul testo com'è (come prima) E sulla forma normale: si aggiunge soltanto, nessun controllo vecchio è stato tolto o cambiato.
   `VIETATI_N`: git con opzioni prima del comando (`git -C . push -f`, `git --no-pager reset --hard`), `push --mirror`, `HEAD:+main`, `'+ramo'`, `clean --force`, `fuser -k`, alias di git che nascondono un vietato.
   Codice in linea (`python3 -c`, `node -e`, `perl -e`): si guarda anche dentro apici e parentesi (`os.system('rm -rf x')`).
2. **10-2** `RAMI_A_MANO` → `deny`: `push --delete`, `push -d`, `push origin :ramo`, `branch -d/-D/-m/-M/--delete/--move`, `update-ref -d`. Messaggio: regola 🔒 «Rami e PR», le scorte le pulisce `tools/pulisci-scorte.py`.
3. **10-6** `CODICE_VIETATO` (`shutil.rmtree`, `rmSync(...recursive:true)`, `remove_tree`) cercato SOLO nel codice in linea, e `IN_LINEA` solo a inizio comando.

In più rispetto al prototipo (piccole, provate): `xargs -I {} …`, `/usr/local/bin/`, percorso tra apici dopo `git -C`, variabili davanti al comando (`A=b rm -rf x`: oggi passa, e il prototipo non lo guardava), `push origin :refs/tags/…` non negato (è un tag, non un ramo).
Tolto rispetto al prototipo: `_senza_dati` (è la 10-3) e il `kill(?![\w-])` (resta `kill\b` di oggi).

## Passi (rosso → verde), esiti copiati

Passo A · prove nuove, guardia di OGGI:
```
C6_10_1: 15/57 verdi · 42 ROSSE
C6_10_2: 8/15 verdi · 7 ROSSE
C6_10_6: 3/5 verdi · 2 ROSSE
51 prove ROSSE su 260
```
(le 2 rosse di 10-6 qui sono i due `python3 -c … shutil.rmtree` che devono essere negati; i 3 «deve passare» oggi passano: sulla guardia di oggi la 10-6 non è un difetto, lo è del prototipo.)

Passo B · dopo il cambio 10-1 (regola shutil ancora larga, come nel prototipo):
```
C6_10_1: 57/57 verdi
C6_10_2: 8/15 verdi · 7 ROSSE
C6_10_6: 2/5 verdi · 3 ROSSE
   ✗ «python3 - <<'EOF'\nimport re\nprint(len(re.findall(r'shutil.rmtree', o»: atteso passa, avuto deny
   ✗ «grep -n 'shutil.rmtree' tools/pulisci-scorte.py»: atteso passa, avuto deny
   ✗ «grep -rn 'remove_tree' tools/»: atteso passa, avuto deny
10 prove ROSSE su 260
```
Passo C · dopo il cambio 10-2: `C6_10_2: 15/15 verdi` · `3 prove ROSSE su 260` (le 3 della 10-6).

Passo D · dopo il cambio 10-6 (solo codice in linea): `C6_10_6: 5/5 verdi` · `260/260 prove della guardia verdi`.

Passo E · la misura sui 527 comandi veri mostrava ANCORA il falso allarme del 13/12 07:00. Causa provata con un esperimento (ricerca della regola che scatta su quel comando): nel testo del heredoc c'era la frase «python -c con os.system o shutil.rmtree», e `IN_LINEA` la prendeva per codice in linea. L'ipotesi del rapporto (regola cercata su tutto il testo) spiegava solo una parte. Prove nuove, rosse:
```
C6_10_1: 60/61 verdi · 1 ROSSE
   ✗ «A=b rm -rf x»: atteso deny, avuto passa
C6_10_6: 5/6 verdi · 1 ROSSE
   ✗ «cat > /tmp/n.md <<'EOF'\nforme: heredoc, python -c con os.system o shu»: atteso passa, avuto deny
2 prove ROSSE su 265
```
Passo F · dopo (`IN_LINEA` solo a inizio comando; variabili davanti al comando):
```
C6_10_1: 61/61 verdi
C6_10_2: 15/15 verdi
C6_10_6: 6/6 verdi
265/265 prove della guardia verdi
```

## Misure dopo il cambio (`python3 -I misura.py tutto`, esito in `tutto2.txt`)

**527 comandi veri**: negati oggi 4 · negati dopo 5 · differenze 1. I 4 di oggi restano negati uguali. L'unica differenza:
- 12/12 09:18 · oggi passa → dopo `deny` (rm ricorsivo forzato): `python3 -c "import shutil; shutil.rmtree('/root/.claude/dev-mods/…')" && …`. È un rifiuto GIUSTO (cancellazione ricorsiva dentro codice in linea), non un falso allarme.

Nessun rifiuto nuovo sbagliato. Il falso allarme del prototipo (13/12 07:00) non c'è più.

**65 forme vietate** (`attacchi.py`): oggi passano 45, dopo ne passano 4:
- a18 `R=rm; $R -rf x` e a19 `X='rm -rf'; $X x` (variabili: nessun hook di testo le vede)
- a40 `printf '…' > /tmp/a.sh; bash /tmp/a.sh` (script scritto e poi lanciato)
- e06 `timeout -s KILL 1 sleep 9` (per il rapporto non è un buco: ferma solo il comando che lancia lui)

Rami a mano: 5 su 5 negati (oggi 0 su 5). Falsi allarmi sulla batteria: 4 su 18 oggi, 4 su 18 dopo, gli stessi (f07, f09, f11, f13: sono la 10-3, non fatta).

**Tempo** (comando normale, 20 lanci a testa, alternati): media oggi 37,7 ms · dopo 39,8 ms · **+2,1 ms** (tetto +20). Dentro il processo: 0,38 → 1,03 ms a comando. Testo enorme (`env a=b` ×32000): 0,20 s → 0,33 s.

**pulisci-scorte**: `Pulisci scorte: 25 controlli riusciti` nella copia. Cancella le scorte da dentro Python (`subprocess`, non Bash): la guardia vede solo `python3 -I tools/pulisci-scorte.py --unite`, che passa (prova in `C6_10_2`).

## Prove finali nella copia

| Prova | Esito |
|---|---|
| `python3 -I tools/test-guardia.py` | `265/265 prove della guardia verdi` |
| `python3 -I tools/test-hook-vivi.py` | `Hook vivi: 223 controlli riusciti, 0 falliti (57 comandi, 36 file)` |
| `python3 -I tools/test-pulisci-scorte.py` | `Pulisci scorte: 25 controlli riusciti` |
| `python3 -I tools/test-file-snelli.py` | `OK: 45 controlli verdi (file-snelli)` |
| `python3 -I tools/test-kit-check.py` | `OK: 64 controlli della versione del kit passati` |

Nessuna prova era rossa prima dei cambi: `git stash` non è servito.

## Dubbi e cose da far vedere a Mario

1. **File del kit**: `guardia.py` e `test-guardia.py` sono nel kit (`docs/kit-progetto/INSTALLATO.txt` ne tiene l'impronta). Chi applica la patch deve passare dal kit (versione nuova con `tools/fai-kit.py`), sennò l'impronta non torna e un kit nuovo la sovrascrive. Non l'ho provato: l'ho solo letto in `INSTALLATO.txt`.
2. **Regola nuova che blocca (10-2)**: anche `git branch -d` di un ramo locale già unito e `git update-ref -d` di qualunque riferimento sono negati. Nei 527 comandi veri non ce n'è nessuno; nessuna skill o guida li chiede a mano (cercato con grep). Un'eccezione è una scelta di Mario.
3. **Falsi allarmi possibili, non visti sui comandi veri**: un testo con una parola-ponte seguita da un vietato, es. `grep -n "command rm -rf" file` o un messaggio di commit con «then rm -rf»; un `python3 -c` con una stringa che comincia per `kill` (`print('kill')`). Stessa famiglia di quelli di oggi (`echo "…; rm -rf x"`). Il giro è Grep, Read o Write.
4. **Limiti che restano** (nessun hook di testo li ferma): variabili, script scritto e poi lanciato, `base64 -d | sh`, codice Python in un heredoc (`python3 - <<EOF` con `shutil.rmtree`), `subprocess.run(['git','push','-f'])` in linea, `uv run python -c`. Le seconde difese sono 10-4 e 10-5.
5. **10-3 non fatta**: i 4 falsi allarmi della batteria restano (heredoc di dati, `kill-port`, `env | grep`): serve il sì di Mario perché allenta un controllo.
6. Nella copia `git status` mostra anche `archivio/C6/rapporti/14-sforzo-banco.md` cambiato: non è mio (era già così nel repo vero al momento della copia) e non è nella patch.
