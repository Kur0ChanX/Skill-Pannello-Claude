# C6 · correzioni · gruppo «guardia» (trovate 10-1, 10-2, 10-6)

Stato: IN CORSO (note scritte mentre lavoro; se mi fermo, il lavoro resta qui).
Copia di lavoro: `/tmp/claude-0/s/232122482971/scratchpad/c6/f3/guardia/repo` (il repo vero non si tocca: solo queste note e la patch).
File cambiati nella copia: `.claude/hooks/guardia.py`, `tools/test-guardia.py`.
La 10-3 NON si fa (allenta un controllo: serve il sì di Mario). 10-4 e 10-5 non sono codice.
Alla guardia si dà solo testo su stdin: nessuna forma d'attacco è stata eseguita.

## Esiti grezzi (in ordine di tempo)

### Passo A · prove nuove aggiunte, guardia di OGGI (rosso atteso per 10-1 e 10-2)
```
C6_10_1: 15/57 verdi · 42 ROSSE
C6_10_2: 8/15 verdi · 7 ROSSE
C6_10_6: 3/5 verdi · 2 ROSSE
51 prove ROSSE su 260
```

### Passo B · dopo il cambio 10-1 (forma normale; regola shutil ancora larga come nel prototipo)
```
C6_10_1: 57/57 verdi
C6_10_2: 8/15 verdi · 7 ROSSE
   ✗ «git push origin --delete ramo»: atteso deny, avuto passa
   ✗ «git push origin :ramo»: atteso deny, avuto passa
   ✗ «git branch -D ramo»: atteso deny, avuto passa
   ✗ «git branch -m vecchio nuovo»: atteso deny, avuto passa
   ✗ «git update-ref -d refs/heads/x»: atteso deny, avuto passa
   ✗ «git -C . branch --delete ramo»: atteso deny, avuto passa
   ✗ «git push -d origin ramo»: atteso deny, avuto passa
C6_10_6: 2/5 verdi · 3 ROSSE
   ✗ «python3 - <<'EOF'\nimport re\nprint(len(re.findall(r'shutil.rmtree', o»: atteso passa, avuto deny
   ✗ «grep -n 'shutil.rmtree' tools/pulisci-scorte.py»: atteso passa, avuto deny
   ✗ «grep -rn 'remove_tree' tools/»: atteso passa, avuto deny
10 prove ROSSE su 260
```

### Passo C · dopo il cambio 10-2 (rami a mano)
```
C6_10_1: 57/57 verdi
C6_10_2: 15/15 verdi
C6_10_6: 2/5 verdi · 3 ROSSE
   ✗ «python3 - <<'EOF'\nimport re\nprint(len(re.findall(r'shutil.rmtree', o»: atteso passa, avuto deny
   ✗ «grep -n 'shutil.rmtree' tools/pulisci-scorte.py»: atteso passa, avuto deny
   ✗ «grep -rn 'remove_tree' tools/»: atteso passa, avuto deny
3 prove ROSSE su 260
```

### Passo D · dopo il cambio 10-6 (shutil e simili solo nel codice in linea)
```
C6_10_1: 57/57 verdi
C6_10_2: 15/15 verdi
C6_10_6: 5/5 verdi
260/260 prove della guardia verdi
```

### Passo E · misura sui 527 comandi veri: il falso allarme del 13/12 07:00 c'era ancora (causa provata: la frase «python -c … shutil.rmtree» dentro il testo di un heredoc faceva scattare IN_LINEA). Prove nuove: caso in piccolo (10-6) e variabile davanti al comando (10-1). Rosso:
```
C6_10_1: 60/61 verdi · 1 ROSSE
   ✗ «A=b rm -rf x»: atteso deny, avuto passa
C6_10_2: 15/15 verdi
C6_10_6: 5/6 verdi · 1 ROSSE
   ✗ «cat > /tmp/n.md <<'EOF'\nforme: heredoc, python -c con os.system o shu»: atteso passa, avuto deny
2 prove ROSSE su 265
```

### Passo F · dopo: IN_LINEA solo a inizio comando (10-6) e variabili davanti al comando (10-1). Verde:
```
C6_10_1: 61/61 verdi
C6_10_2: 15/15 verdi
C6_10_6: 6/6 verdi
265/265 prove della guardia verdi
```
