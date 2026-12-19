# C19 T4 · S5 (pacco) e F38 (domande arretrate) · rapporto

Base: `c0d42a2`. Due patch indipendenti, ognuna si applica da sola con `git apply` (provato su due copie pulite).
Copia con le due patch: `timeout 280 python3 -I tools/tutte-le-prove.py` → ultima riga:
`72 prove · 72 verdi · 0 rosse · 86 s (4 alla volta)` (prima 71: la nuova è `test-pacco.py`).
Rosse prima del codice: `rossa-prima.txt` (S5: 1 rossa, manca lo strumento · F38: 10 controlli nuovi rossi in
`test-avvio-check.py`, 1 in `test-domanda.py`).

## S5 · `tools/pacco.py` (`s5-pacco.patch`: `tools/pacco.py`, `tools/test-pacco.py`)

Archivio tar (date, proprietari e permessi fissi: stesso pacco per gli stessi file) → gzip → base64 → pezzi.
Pezzo = `PACCO <nome> <n>/<tot> sha256=<del corpo del pezzo> intero=<dell'archivio>` + righe di 76 caratteri.
Ogni pezzo sta entro `--pezzo` caratteri, intestazione e a capo compresi. Prima di scrivere, `fai` riapre i suoi pezzi
con lo stesso controllo di chi riceve.

Alfabeto: base64 standard (A-Z a-z 0-9 `+` `/` `=`), più spazio (solo nell'intestazione) e a capo. Nessuno è `& < > " '`:
niente diventa `&…;` (la prova controlla `html.escape(pezzo) == pezzo` su ogni pezzo). Per questo non serve base32.

```
$ python3 -I tools/pacco.py fai docs --uscita ../pezzi --pezzo 3000
PACCO docs: 2 file, 3 pezzi (al massimo 3000 caratteri) in ../pezzi · intero=bb68d651…cd4c3
Manda ogni pezzo-NN.txt così com'è, uno per messaggio; chi riceve: python3 -I tools/pacco.py apri <cartella> --in <cartella>
uscita: 0
$ head -2 ../pezzi/pezzo-01.txt
PACCO docs 1/3 sha256=c573acd1…7f33 intero=bb68d651…cd4c3
H4sIAAAAAAAC/+0723IbyXV6xlf0jhJrZgkMAZLLtSGCjixLjqoikZHkVGohGGwCDbClmen
$ python3 -I tools/pacco.py apri ../pezzi --in ../arrivati
e02339a613b1647f825129c1ad4c825d3a84b2e503fff05a981b0b4584e7e9c9  docs/nota con spazi 🧩.md
e6381094f90ee4bd055e35328e55c895e1de502d892236f601886a856935836b  docs/pacco.py
2 file scritti in /tmp/…/esempio/arrivati
uscita: 0
$ python3 -I tools/pacco.py apri ../manca --in ../arrivati2      (senza il pezzo 2)
pacco.py: manca il pezzo 2 di 3
uscita: 1                                                         (../arrivati2 non creata)
```
(le sha256 stampate sono uguali a `sha256sum` dei file di partenza: e02339a6…, e6381094….)

**Casi della prova** (`tools/test-pacco.py`, 76 controlli, 0,7 s, solo cartelle temporanee):
- `fai`: più pezzi numerati da 01, intestazione, sha256 del pezzo, entro N caratteri, solo l'alfabeto sicuro, niente
  `&…;`, una sola impronta dell'intero, `indice.txt`. Rifiuta: cartella con pezzi vecchi, `--pezzo` sotto 300, file fuori
  dalla cartella di lavoro.
- `apri`: copie «a mano» (a capo e spazi in più, rientri, CRLF), ordine sparso, nomi dei file diversi; tutti i pezzi in un
  solo file; cartella di `fai` con `indice.txt`. File uguali byte per byte: binario, vuoto, nome con spazi ed emoji,
  sottocartella. Una riga con la sha256 per file.
- Rifiuti (una riga, uscita 1, niente scritto): pezzo mancante (dice il 3), doppio (il 2), un carattere cambiato (il 4),
  troncato (il 5), intestazione rovinata (dice il file), di un altro pacco (il 2), cartella senza pezzi.
- File già lì: rifiuta e non tocca niente; con `--sovrascrivi` scrive.
- Pacchi cattivi fatti a mano, con impronte giuste: `../fuori.txt`, percorso assoluto, collegamento → rifiutati, niente
  scritto fuori da `--in`.

## F38 · domande arretrate per importanza (`f38-arretrate.patch`)

File: `.claude/hooks/avvio-check.py`, `tools/domanda.py`, `tools/test-avvio-check.py`, `tools/test-domanda.py`.

- **Segno**: `❗` fra i segni della riga, dopo la data e dopo `🛑` se c'è:
  `- 05/12 · ❗ · 🟨 Dov'è 8 · 📮 B7 · ❓ …`. Senza segno = normale. Va bene anche `❗️` (con il selettore emoji).
- **Ordine di `--aspettano`**: prima la mia catena (come oggi); in ognuna `🛑`, poi `❗`, poi le altre; a parità la più
  vecchia. Le righe mostrano `- ❗ …` come già `- 🛑 …`. Il conto in fondo: `(1 decisive 🛑, 2 importanti ❗)`.
- **Una volta al giorno**: il primo `--aspettano` o il primo avvio di un giorno nuovo (ora italiana) mette in testa
  `📣 Da ripetere oggi a Mario (se vale ancora: intera, una sola): …` con la riga NON di oggi più importante di tutte le
  catene (🛑, poi ❗, poi la più vecchia). Stato in `.git/aspettano-ripetuta.json`. Nello stesso giorno non torna. Se non
  c'è niente da dire, il giorno non si segna. Senza `.git/`: niente riga. La riga 📣 non contiene `🛑` (scrive
  «decisiva»): così `titolo-giallo.py` non la scambia per una domanda decisiva del messaggio (sta sopra il blocco).
- **Avvio**: fase nuova «da ripetere» (`ripeti_avvio()`), stessa riga più il rimando: «Prima controlla che valga ancora
  (skill `domande` «Domande scadute»): vale → rifalla in chat, intera, una sola, con la scelta «non serve più»; superata
  → toglila. Oggi non torna più.»
- **`tools/domanda.py`**: nuova opzione `--importante` (scrive `❗ · ` dopo la data); una riga rifatta che aveva già `❗` lo
  tiene (come `🛑`). Senza questo, rifare una domanda vecchia le toglieva il segno.
- Fuori programma, piccolo: il titolo corto di `--aspettano` toglie il `❓` iniziale delle righe di `domanda.py`
  (`B7 · ❓ Colori…` → `B7 · Colori…`).

```
$ AVVIO_OGGI=2026-12-20 python3 -I .claude/hooks/avvio-check.py --aspettano Principale     (progetto finto, git init)
📣 Da ripetere oggi a Mario (se vale ancora: intera, una sola): Dov'è 8 · B7 · Avviso quando un pacco resta fermo (dal 05/12, importante)
⚠️ Aspettano te: 3
- Principale 20 · B5 · Colori del menu chiari o scuri
- Principale 27 · B9 · Nome del tasto nuovo
- ❗ Dov'è 8 · B7 · Avviso quando un pacco resta fermo
$ (stesso comando, stesso giorno)
⚠️ Aspettano te: 3
- Principale 20 · B5 · Colori del menu chiari o scuri
- Principale 27 · B9 · Nome del tasto nuovo
- ❗ Dov'è 8 · B7 · Avviso quando un pacco resta fermo
```

**Casi della prova** (nuovi): ordine 🛑/❗/altre nella mia catena e nelle altre; `❗️`; conto delle ❗ nascoste; senza `.git`
niente 📣; primo giro del giorno → 📣 con la 🛑 più vecchia e senza «🛑»; secondo giro → niente; stato in `.git/`; giorno
nuovo dopo la risposta alla 🛑 → la ❗ più vecchia (anche di un'altra catena); solo righe di oggi e controlli 🔎 → niente
e giorno libero; avvio (`ripeti_avvio`) col rimando e una volta sola, condiviso con `--aspettano`; `domanda.py
--importante` e rifatta che tiene `❗`. Una riga di una prova vecchia cambiata: l'elenco dei passi «non controllati»
dell'avvio lento ha «da ripetere». Verdi anche: `test-titolo.py`, `test-titolo-giallo.py`, `test-titolo-forma.py`,
`test-numero-scheda.py`, `test-domanda.py`.

### Righe proposte per la skill `domande` (non scritte nel file)
- In «## 0. Aspetta Mario», dopo la forma della riga: «**Importante per l'app**: `❗ · ` dopo la data (dopo `🛑 · ` se
  c'è), per le domande che cambiano di più l'app per chi la usa; senza segno = normale. Con `tools/domanda.py
  --importante`; mai su un controllo 🔎. Lo decido io, rileggendo la lista quando la scremo.»
- In «⚠️ Aspettano te»: «Ordine: la mia catena, poi le altre; in ognuna 🛑, poi ❗, poi le più vecchie.»
- In «Domande scadute»: «**Una al giorno (F38, Mario 19/12)**: quando l'avvio o `--aspettano` stampa `📣 Da ripetere oggi
  a Mario`, controllo che valga ancora (sopra); vale → la rifaccio in chat, intera, UNA, con foto e la scelta «non serve
  più»; superata → la tolgo. La riga 📣 non va nel messaggio a Mario: la domanda sì.»

## DUBBI
1. **Più contenitori, più ripetizioni**: lo stato «già detto oggi» è nel `.git/` del contenitore. Chat in contenitori
   diversi rifanno ciascuna la stessa domanda una volta al giorno. Se succede spesso: stato su GitHub o solo la chat
   principale.
2. **Chi scrive il ❗**: nessuna riga oggi ce l'ha. Finché la chat non lo mette, l'ordine resta 🛑 poi la più vecchia.
   Proposta: alla prossima scrematura settimanale la chat segna le importanti.
3. **❗ prima di 🔎**: `- 05/12 · ❗ · 🔎 …` non sarebbe più un controllo (la regola `CONTROLLO` è uguale in tre file, E158,
   e non l'ho toccata). Per questo la riga proposta dice «mai su un controllo».
4. **Date senza anno**: «più vecchia» confronta gg/mm come prima. A gennaio una riga di dicembre sembra più nuova. Già
   così prima di F38.
5. **Avvio un po' più lungo**: `ripeti_avvio()` rilegge la lista; dove c'è `tools/atlante/bacheca.mjs` lancia `node` una
   volta in più (al massimo 10 s).
6. **Catena sconosciuta** (non nella tabella di `CHI-FA-COSA.md`): la riga esce storta (` · B7 · 05/12 · ❗ · 🟨 Dov'è 8…`).
   Era già così prima di F38. Visto solo nel mio esempio senza tabella.
7. **Pacco severo**: testo prima di `PACCO …` nello stesso file (es. «Ecco il pezzo:») → rifiutato, dice il file. Va tolto a
   mano. L'ho scelto apposta: meglio fermarsi che indovinare.
8. **Doppio identico**: due copie uguali dello stesso pezzo → rifiuto (come chiesto), anche se innocuo.
9. **Pacco**: cartelle vuote e permessi (es. eseguibile) non viaggiano. I percorsi sono relativi alla cartella da cui si
   lancia `fai`.
10. **Tetto di send_message**: non l'ho misurato. Il predefinito `--pezzo 30000` viene dal piano. Se il tetto è più basso,
    basta un numero più piccolo.
