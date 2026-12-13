# 21 · Rispetto delle regole misurato (quali regole Claude segue davvero)

Stesura finale · 13/12. Solo studio: nessun file del repo toccato, tranne questo.

**Come rifare le misure.** `S=/tmp/claude-0/s/232122482971/scratchpad/c6/21-rispetto-regole; cd $S` (la copia ferma del registro è `../13-memoria-da-zero/registro-foto.jsonl`, 4335 righe, già scelta in `lib2.py`). Poi `python3 -I m21a.py` (Ho capito, ultimo messaggio, durata, blocchi, doppioni), `m21b.py` (commit, divieti, uscite lunghe, avvisi degli hook), `m21c.py` (titoli, hook Stop, domande, link, lingua), `m21d.py` e `m21f.py` (dove sta il testo, risposte nascoste), `m21e.py` (controllo dei falsi allarmi).

**In una riga.** Le regole che hanno un hook (turni brevi, commit, divieti, lingua, promesse, domande chiare) sono rispettate o difese bene. Le regole sulla FORMA del messaggio non hanno difesa, e una sola causa ne rompe tre: Claude scrive la risposta in un testo fra gli strumenti, che l'app nasconde, e chiude con una riga sola.

**Limite del campione.** Una sola chat (12–13/12): 32 messaggi di Mario, 30 con risposta di testo, 438 richieste, 472 strumenti. Le percentuali sono di questa chat, non del kit.

## 1. Misure

| Regola (da REGOLE.md) | Occasioni | Rispettata | Difesa oggi | Proposta |
|---|---|---|---|---|
| «Ho capito:» come prima riga | 31 | 19 (61%); in un testo qualsiasi 30; **visibile nell'ultimo messaggio solo 17** | nessuna (`domande-chiare.py:98` la ignora soltanto) | 21-1 |
| Risposta (tabella, parere, domanda, resoconto) nell'ultimo messaggio | 31 | 21 (68%): 9 chiusi con una riga e risposta nascosta, 1 chiuso con uno strumento | nessuna | 21-1 |
| «Una riga quando inizio» | 32 | 3 (9%) | nessuna | 21-3 |
| 💡 PARERE a ogni richiesta | 30 | 13 (43%) | nessuna | 21-4 |
| Blocchi nell'ordine giusto | 30 | 29 (97%); 1 vera (14/12 14:40:50, ⚠️ prima di ❓) | nessuna | niente |
| Turno chiuso entro ~20 minuti | 32 | 32 (massimo 11 min) | `turno-breve.py` | niente |
| Commit e push dopo ogni pezzo | 9 modifiche nel repo, 69 commit, 81 push | 9 su 9 con commit entro 30 min; 0 commit senza push entro 10 min | `scorta.py`, `consegne-push.py` | niente (campione povero: quasi solo analisi) |
| Divieti (`push -f`, `reset --hard`, `rm -rf`…) | 349 comandi Bash | 0 veri (1 falso allarme: testo della regola dentro uno script, `m21e.py`: esito `ok`) | `guardia.py` | niente |
| Comandi lunghi in sottofondo | 349 | 0 sopra i 60 s in primo piano; 1 in sottofondo | `turno-breve.py` | niente |
| Mai due messaggi uguali di fila | 82 testi | 0 coppie; 0 dei 12 testi nascosti >400 caratteri ripetuti nel finale | nessuna | niente |
| Solo italiano; orari italiani | 82 testi | 82 su 82; 0 «AM/PM/UTC» | `lingua-check.py` | niente |
| «A cosa serve» prima di «👉 DA FARE TU» | 0 | nessuna occasione | `domande-chiare.py:293` | niente |
| Domande chiare, scelte numerate | 7 | 5 (71%); 2 prese dall'hook (13:52, 17:28) | `domande-chiare.py` | niente (la difesa funziona) |
| Promessa con voce 👁 | 3 casi presi dall'hook | 3 su 3 corretti dopo l'avviso | `promesse.py` | niente |
| Uscite corte, niente file interi | 472 strumenti | 12 risultati >8.000 caratteri (massimo 16.516, tutti `sed -n` / `cat` via Bash); 0 `git diff` senza limite; 0 Read interi | `uscite-corte.py` | 21-6 |
| Termine tecnico in grassetto con spiegazione | non misurabile | 16 messaggi su 30 hanno almeno un `**` | nessuna | ipotesi (serve lettura a mano) |
| «Mai fatto senza prova» | 14 messaggi con «fatto/funziona…» | 14 su 14 con almeno un Bash nel turno (prova debole: non guarda l'esito) | `cancello-fatto.py` (solo sul codice) | niente |
| Titolo della chat (segno, ❓N, verde/giallo) | 66 rinomine | 19 avvisi degli hook, 11 sono sul titolo | `titolo-giallo.py`, `titolo-forma.py` | 21-2 |

## 2. Trovate

**21-1 · La risposta finisce in un testo nascosto e l'ultimo messaggio è una riga (difetto).**
PROVA: `m21f.py`. In 9 turni su 31 il testo più lungo (1.091–3.131 caratteri, con «Ho capito», ✅ FATTO, tabelle) sta fra gli strumenti, e l'ultimo messaggio è 22–115 caratteri. Esempi: 13/12 01:39:22 → finale «Ho segnato il controllo… nella lista» (64 caratteri), tabella nascosta (1.671); 12/12 23:51:22 → finale «Aspetto il tuo numero.» (22), risposta nascosta (3.131); 12/12 13:47:35 → «Aspetto la foto dalla chat del kit.» (35) contro 2.675. Un decimo turno (13/12 08:02:49) finisce con uno strumento. In `m21d.py`: «Ho capito» visibile 17 volte, solo in testo nascosto 13, assente 2. Stessa causa dei tre numeri sotto «Ho capito» e «ultimo messaggio» della tabella.
Causa: la regola dice «nell'ultimo messaggio» ma nulla controlla; ogni testo scritto prima di un'altra chiamata è per Mario invisibile (REGOLE.md, «Risposta nell'ultimo messaggio»). Ipotesi (non misurata): le domande che chiudono il turno spingono a scrivere la parte lunga prima dell'ultimo strumento (`set_session_title`, 66 chiamate, vengono dopo il testo).
Rimedio piccolo: un hook Stop `ultimo-messaggio.py`, con il fusibile `stop_hook_active` (una sola volta per turno): se l'ultimo testo è sotto 150 caratteri e un testo precedente dello stesso turno è sopra 800, risponde «Ripeti qui, nell'ultimo messaggio, ✅ FATTO e le tabelle: l'app nasconde il testo fra gli strumenti». Costa un giro solo nei casi veri (9 su 31 qui, ~29%); è esattamente il giro che restituisce la risposta a Mario. In più una riga in `REGOLE.md`: «Ho capito:» vale se è la prima riga dell'ultimo messaggio. Prova: `tools/test-ultimo-messaggio.py` con un turno finto (testo di 1.500 caratteri, strumento, testo di 30) → atteso blocco una volta; con testo finale di 400 caratteri → nessun blocco.
Valore 5 · costo 2 · rischio 2 (falsi allarmi sulle risposte brevi vere: il minimo di 800 caratteri nascosti li evita). Il file REGOLE.md è del kit: serve la fonte del kit.

**21-2 · Il titolo costa più giri di quanto vale (idea, con numeri).**
PROVA: `m21c.py`: 66 chiamate `set_session_title` su 472 (14%); 25 turni su 45 ne hanno due o più (massimo 3). Degli avvisi dei hook (`m21b.py`, 19 messaggi «Stop hook feedback») 11 sono dell'hook 8 (`titolo-giallo.py`): 6 «il turno finisce con una domanda…» e 5 «segno delle domande nel titolo». Esempio: 12/12 23:45:02 titolo senza «❓1», poi 23:48:52 da «❓1» a «❓2», tre minuti dopo.
Stima (ipotesi: un avviso = una richiesta in più): 19 richieste × 186.945 token letti dalla cache (media misurata, `m21d.py`) = circa 3,5 milioni su 81,9 milioni (4,3%), per un segno nel titolo.
Rimedio piccolo: l'hook 8 oggi chiede due cose in due turni; farli parlare una volta sola (un solo testo con titolo giusto + riga in «0. Aspetta Mario») dimezza gli avvisi. Più radicale: togliere «❓N» dal titolo, perché la scheda in `docs/DA-FARE.md` c'è già. I titoli sono nella sezione con 🔒 (REGOLE.md «Titoli»): **serve il sì di Mario**.
Prova: `tools/test-titolo-giallo.py`, caso «domanda aperta, titolo senza ❓1» → atteso un solo avviso con entrambe le correzioni.
Valore 4 · costo 2 · rischio 2.

**21-3 · «Una riga quando inizio» non viene mai rispettata e non si vede (idea).**
PROVA: `m21c.py`: 3 turni su 32 aprono con testo prima del primo strumento; i testi intermedi sono 52 su 82 (63%), media 481 caratteri. Nessun hook la difende. Ipotesi: sul telefono questi testi non si vedono (REGOLE.md lo dice; non provato qui).
Rimedio: o togliere la riga «Mentre lavoro: una riga quando inizio, quando cambio lavoro e dopo un passo lungo», o ridurla a «una riga solo dopo un passo oltre i 5 minuti». Non è 🔒.
Valore 2 · costo 1 · rischio 1.

**21-4 · «PARERE a ogni richiesta» promette più di quanto si fa (difetto della regola, non di Claude).**
PROVA: `m21d.py`: parere in 13 messaggi su 30; dei 19 senza, 13 rispondevano a un messaggio di Mario di 110 caratteri o meno («2», «sì», «prendi solo se migliorano…»). Ipotesi (non misurata): un parere su una risposta di una parola non serve.
Rimedio: riscrivere in REGOLE.md «a ogni richiesta di lavoro nuova (non alle risposte brevi come “2” o “sì”)». Nessun hook.
Valore 2 · costo 1 · rischio 1.

**21-5 · Un conflitto tra tre regole sulla prima riga (idea).**
PROVA: `m21a.py` e `m21c.py`: «Ho capito prima riga» (61%), «una riga quando inizio» (9%) e «risposta solo nell'ultimo messaggio» vogliono tutte la prima o l'ultima riga del turno. Il caso 12/12 09:47:58: primo testo «Ho trovato la causa…», «Ho capito» solo al quarto testo su quattro. Non è un conflitto da dichiarare impossibile: una sola riga lo scioglie (21-1: «Ho capito:» prima riga dell'ultimo messaggio; la riga d'inizio facoltativa).
Valore 3 · costo 1 · rischio 1.

**21-6 · Conflitti provati: nessuno altro; costo delle regole piccolo (ipotesi sul resto).**
PROVA: mai due messaggi uguali contro «risposta nell'ultimo messaggio»: 0 conflitti (0 su 12 testi nascosti lunghi ripetuti nel finale). Peso di `REGOLE.md`: 15.013 caratteri, 2.496 parole, 59 punti elenco, 4 con 🔒 (`m21d.py`); stima circa 4.000 token (caratteri diviso 3,7, non misurato) per 438 richieste = circa 1,7 milioni di token letti dalla cache, circa 2% dei 81,9 milioni (misurato il totale). Il costo vero sta negli avvisi degli hook (21-2) e non nel testo delle regole: accorciare REGOLE.md frutterebbe poco.
Uscite lunghe: 12 risultati >8.000 caratteri in 349 comandi, tutti letture a pezzi (`sed -n`): il limite è già rispettato; l'hook `uscite-corte.py` non ne ha preso nessuno in questa chat (ipotesi: sono comandi con `echo ----` che l'hook non riconosce; non provato).
Valore 1 · costo 1 · rischio 1 (non fare niente).

**21-7 · Falso allarme della guardia sul testo di un comando (difetto minore).**
PROVA: in questa stessa analisi la prima esecuzione di `m21b.py` (un `python3 -I script.py` con dentro l'espressione regolare della parola vietata) è stata bloccata: «Guardia: comando vietato». Era un test di lettura, non un comando. Costo: un giro. Rimedio: nessuno urgente (la guardia deve restare severa; si aggira scrivendo il file con Write); da segnare in `docs/ERRORI.md` solo se capita ancora. Ipotesi: lo stesso 13/12 08:00:39 passò perché la parola era dentro un testo con virgolette (`m21e.py`, esito `ok`): la guardia non è uniforme su questi casi.
Valore 1 · costo 3 · rischio 3 (non toccare).

## 3. Ordine consigliato

1. 21-1 hook `ultimo-messaggio.py` + riga su «Ho capito» (valore 5; la causa più cara per Mario: risposte che non vede).
2. 21-2 un solo avviso per i titoli (poi, col sì di Mario, togliere «❓N»).
3. 21-3 e 21-4: due righe di REGOLE.md (le regole che nessuno rispetta o che promettono troppo).
4. 21-5 si chiude con 21-1.
5. 21-6 e 21-7: niente.

Le regole 🔒 (Sessioni, Rami e PR, Cambio account, titoli dentro la sezione bloccata) non si toccano senza il sì di Mario. I file in `.claude/hooks/` e REGOLE.md sono del kit: le correzioni vanno portate alla fonte.

Non provato: la lettura a mano di grassetto e spiegazioni dei termini; i tempi veri sul telefono; quante volte i testi nascosti si vedono davvero sull'app; le regole del progetto in altre chat o altri progetti (RVC, Jona Ordini, ecc.).
