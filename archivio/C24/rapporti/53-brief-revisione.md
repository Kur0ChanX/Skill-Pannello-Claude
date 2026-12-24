# C24 · Revisione avversaria del pacchetto che sta per entrare nel kit: brief · 24/12 09:39

Sei un revisore (motore Opus · impegno Extra, chiesto da Mario 24/12 09:37). Il tuo lavoro è trovare dove il pacchetto si rompe, non confermarlo. «Non ho trovato niente» è una risposta buona solo se dici cosa hai provato a rompere.

- Copia tua: `git clone /tmp/claude-0/s/221577547265/scratchpad/pacchetto /tmp/claude-0/s/221577547265/scratchpad/f20-revisione/copia`. Il repo vero si legge soltanto. NON correggi: porti il difetto con la prova.
- Tetto RIGIDO: 45 chiamate di strumenti. Alla 38 ti fermi e consegni, dicendo cosa non hai guardato.

## Cosa c'è nel pacchetto
`git diff 6bff96f6 pacchetto` (hook, strumenti, skill e prove del kit che arriva in tutti i progetti). Un commit per gruppo: `eca9d8e4` cinque correzioni insieme (le loro carte: `proposte/in-attesa/2026-12-2*-{C24-avanzo-kit,C24-ora-futura-giro-copie,C21-pr,C24-avviso-tenuto}.md`) · da `eca9d8e4` a `64a2958e` le domande dette intere solo quando la chat si ferma (`2026-12-24-C24-fermata.md`) e la scena «due computer» · `b4356171` un difetto del progetto non ferma il kit (rapporto: `archivio/C24/rapporti/51-prove-ospite-rapporto.md` nel repo vero).

## Le tre domande
1. **Il codice nuovo sbaglia da qualche parte?** Per ogni file di `.claude/hooks/` e `tools/` cambiato (non le prove): in quale stato vero, mai provato, dà il risultato sbagliato? Pensa a: chat appena riassunta, chat aperta da un altro account, registro assente o enorme, macchina carica, dopo mezzanotte, due chat sullo stesso ramo, modo «da solo» spento, progetto senza `docs/DA-FARE.md`. Un hook che sbaglia in silenzio è peggio di uno che si rompe.
2. **Le correzioni si pestano i piedi fra loro?** Due pezzi che cambiano lo stesso file o si passano un dato (`da-solo.py`, `domande-chiare.py`, `nota-turno.py`, `fine-turno.py`, `kit-aggiorna.py`, `installa-kit.py`): insieme fanno quello che ognuno promette?
3. **Una domanda vera di Mario può perdersi?** È la cosa che pesa di più. Mario, 23/12: «quando si ferma solo quando mi deve fare una domanda importante, allora si ferma e mi lascia la domanda in fondo». Cerca un percorso in cui la chat si ferma e la domanda NON esce intera, o in cui esce intera e poi non torna mai più anche se Mario non ha risposto.

## Come
- Ogni difetto va PROVATO: un comando o una scena corta che lo fa vedere, con l'uscita. Senza prova è un «sospetto», in una lista a parte.
- Già noto, non da ripetere: i sei punti di «Dove il disegno non regge» del rapporto 51; il cambio di senso di `docs/misure/riti.json` (C24-o); l'ipotesi C21-f è chiusa.
- Niente gusti, niente stile, niente «si potrebbe»: solo cose che fanno sbagliare chi usa la chat o annullano il kit.

## Vincoli
- Mai sul repo vero: né comandi di git che scrivono, né hook lanciati lì. Mai rete vera, niente push, niente messaggi ad altre chat, niente altri aiutanti.
- MAI un giro completo (`tutte-le-prove.py`, `giro-notte.py`). Prove al massimo due insieme: la macchina ha 4 processori e ci lavoriamo in tre.
- `docs/kit-progetto/VERSIONE`, `MANIFESTO.json`, `IMPRONTE.txt`, `casa/pulito-eccezioni.txt`, `.claude/hooks/guardia.py` non si toccano.
- I comandi vietati (`docs/kit-progetto/REGOLE.md` «Divieti»: forzature di git, cancellazioni ricorsive, processi fermati a mano) non si usano né si ottengono per un'altra strada (nemmeno `shutil.rmtree` fuori dalle cartelle temporanee delle prove). Un controllo ti ferma: lo scrivi e vai avanti col resto.
- Repo pubblico: niente nomi di persone, indirizzi, telefoni, chiavi. Ore nei file mai a stima: `date`.

## Consegna, in `/tmp/claude-0/s/221577547265/scratchpad/f20-revisione/`
`rapporto.md`, scritto dall'inizio e aggiornato a ogni scoperta. Risposta finale corta: difetti provati dal più grave (file e riga, in quale stato, cosa succede, comando che lo mostra), poi i sospetti, poi cosa hai provato a rompere senza riuscirci, poi cosa non hai guardato.
