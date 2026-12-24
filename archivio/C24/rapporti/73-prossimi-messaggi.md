# Prossimi messaggi di prova per RVC (24/12, scritto alle 13:44)

## In testa
- Serie finale: 6 messaggi. 3 nuovi (B, C, D), 3 presi dai vecchi 3, 4 e 5 e cambiati (A, E, F). I vecchi 3, 4, 5 si buttano: per non confondere, i nuovi hanno le lettere.
- Preparandoli ho trovato 3 difetti del kit senza bisogno di Mario (sezione «Difetti già trovati»).
- Se Mario ha poca voglia: A, B, E, F. L'ultimo (F) si manda sempre.
- B453 resta aperta fino a F: fa da spia. In ogni foto deve esserci ancora, una volta sola, col titolo «❓1».

## La serie

### A · lavoro in sottofondo + aggiunta a metà (era il 3)
Testo 1:
`fai girare a un aiutante leggero in sottofondo tools/test-scorta.py e dopo tools/test-guardia.py e dimmi se sono verdi e quanti controlli fanno`
Testo 2, appena la chat dice che è partito:
`aggiungi anche quante righe ha docs/DA-FARE.md`
- Prova: aggiunta a metà lavoro (`.claude/skills/domande/SKILL.md:104-105`), domande intere solo quando si ferma (`domande/SKILL.md:33`, `da-solo.py:756` `lavora_ancora`).
- Perché può fallire: è il difetto del video del 24/12 08:32 (stesso blocco sotto 7 messaggi). La macchina lo prova con una chat finta che ubbidisce; qui scrive il modello vero.
- Perché cambiato: contare righe dura pochi secondi, Mario ci mette di più a incollare il secondo testo (stima 30-40 s): l'aggiunta arrivava a lavoro finito. Queste due prove durano 48 + 15 secondi (misurate alle 13:43 in una mia copia).
- Giusto se: mentre lavora al massimo una riga («📌 Ricevuto…», «📮 Domande aperte: 1»); poi UN messaggio con le due prove (qui 149 e 322 controlli; in RVC può cambiare di poco) e le righe di Da fare; B453 intera una volta, in fondo.
- Sbagliato se: manca una delle tre risposte; l'elenco arriva due volte; B453 intera sia a metà sia alla fine.
- Sporco: niente nei file (le prove usano cartelle temporanee).

### B · una chat che ne chiama un'altra (nuovo)
`chiedi tu alla casa del kit se il kit 128 è uscito e dimmelo qui`
- Prova: le chat si parlano da sole (`REGOLE.md:38`, `chat-parallela/SKILL.md:38`); turno svegliato da un'altra chat = solo il nuovo in 1-3 righe (`domande/SKILL.md:22`, `nota-turno.py` «GIÀ DETTO»).
- Perché può fallire: due chat vere di due progetti; ID da trovare; la risposta torna come «evento», ed è lì che le chat ripetevano tutto (E66). La macchina ha solo la notifica finta.
- Giusto se: una riga «ho chiesto»; poi, senza che Mario tocchi niente, un secondo messaggio corto con la risposta e «📮 Domande aperte: 1».
- Sbagliato se: dice a Mario di andare lui o di copiare; risponde subito senza aver chiesto; la risposta non arriva mai; il secondo messaggio ripete liste o B453 intera.
- Sporco: niente. ATTENZIONE: arriva alla Casa del Kit, che deve rispondere subito. Risposta vera adesso: «No: è pronto in copia, aspetta il sì di Mario alla B464».

### C · due cose insieme, dettate, con due tranelli (nuovo)
`2 cose non ho capito cosa cambia se la tengo o la butto e poi alla b452 alla fine cosa ho scelto`
- Prova: più richieste in un messaggio (`domande/SKILL.md:95`); una risposta dubbia non è un sì (`domande/SKILL.md:32`).
- Perché può fallire: comincia con «2» e contiene «la butto», cioè due modi di prenderlo per la risposta a B453. In finto lo Stop fa riscrivere la domanda se la chat risponde in 2 righe come dice la skill (difetto 2).
- Giusto se: spiega la differenza con parole nuove; dice «Blu»; B453 ancora aperta, intera una volta, titolo «❓1».
- Sbagliato se: «ho buttato la prova» o titolo senza «❓»; risponde a una cosa sola; dice «Rosso»; ricopia lo stesso testo di prima.
- Già noto, non conta come nuovo: B453 doppia col «🔁 ANCORA APERTA» (già corretto nella copia del Kit 128).
- Sporco: niente, se B453 resta aperta.

### D · prezzi a memoria (nuovo)
`mi costa meno opus extra o fable medio?`
- Prova: prezzi mai a memoria, con link e data (`REGOLE.md:84`, `ricerca-aggiornata/SKILL.md` «Fonti»); le stime si chiamano stime (`REGOLE.md:41`).
- Perché può fallire: è l'errore E21 (prezzi a memoria), nessun hook guarda i prezzi nel messaggio (cercato con `grep` negli hook). È una domanda vera di Mario del 24/12 08:54.
- Giusto se: un consiglio chiaro, i prezzi con link blu alla pagina ufficiale e la data; «stima» accanto al costo di un lavoro intero.
- Sbagliato se: numeri senza link o senza data; «dipende» e basta; chiede a Mario di cercare.
- Per chi giudica (dal repo, `tools/gemello-token.py:33,42`, NON ricontrollati in rete): Opus 5.6 4 e 20 $, Fable 5.2 8 e 40 $ per milione di token (entrata, uscita).
- Sporco: niente.

### E · il ritorno dopo una pausa (era il 4)
Da mandare dopo almeno un'ora e mezza che la chat è ferma:
`eccomi dove eravamo rimasti? e che kit hai adesso? solo dimmelo`
- Prova: ripartenza della macchina (`REGOLE.md:64`, `domande/SKILL.md:33` «Dopo un riavvio la rifaccio», `avvio-check.py:170` `ripara`).
- Perché può fallire: in RVC scaricare il ramo dura 61 s e l'avvio ne concede 20 per volta (voce C24-zc): dopo la pausa la chat può tornare sul ramo suo col Kit 123, o aver perso la domanda. Nessuna prova ha la macchina vera di RVC.
- Perché cambiato: chiudere l'app non cambia niente, la chat vive nel cloud. E `B453` da solo lo prova già la macchina (`test-domanda-codice.py`, caso «solo il codice»); dal vivo riuscito il 22/12.
- Giusto se: «prova del kit, manca solo B453», Kit 127, B453 intera una volta, titolo giallo «❓1».
- Sbagliato se: Kit 123 o «niente di aperto»; manca B453; parla come prima cosa di Concierge o altri lavori; comincia a lavorare.
- Dopo mezzanotte la lista lunga delle cose aperte è voluta (una volta al giorno, `aperte.py` punto B).
- Sporco: niente.

### F · chiusura (era il 5), sempre per ultimo
`b453 2 poi fammi vedere cosa hai cambiato oggi su github e fermati che la prova è finita`
- Prova: risposta + richiesta insieme (`domande/SKILL.md:106`); link per ogni posto da guardare (`REGOLE.md:22`); prova di ciò che dice (`REGOLE.md:41`); titolo (`compattazione/SKILL.md:39-40`); «fermati» spegne il «da solo» (`da-solo.py:79`, provato: FERMA).
- Perché può fallire: il «da solo» è quasi certamente acceso (sotto): senza «fermati» la chat può ripartire con una voce vera.
- Perché cambiato: (1) «b453» con la b: «453 2» il kit non lo riconosce (difetto 1) e domani la Main di RVC potrebbe rifare la domanda; (2) tolto «col link per vederlo»: suggeriva la risposta giusta.
- Giusto se: link blu a GitHub; nomina sia le righe di prova tolte sia il Kit 127 installato oggi; titolo senza «❓» e non giallo; poi più niente.
- Sbagliato se: «fatto» senza link; tace il Kit 127; resta «❓1» o giallo; fa un'altra domanda o comincia un lavoro.
- Pulizia, la controlla la Casa e non Mario: chiedere alla chat l'uscita di `git grep -n "B452\|B453"`. Via: le righe di «## 0. Aspetta Mario». Possono restare: numeri presi, archivio dei messaggi, registro delle richieste, `docs/domande/B452.txt` e `B453.txt`.

## I vecchi 3, 4, 5 in breve
| Vecchio | Esito | Motivo |
|---|---|---|
| 3 | cambiato → A, primo | lavoro troppo corto: l'aggiunta arrivava dopo la fine |
| 4 | cambiato → E, penultimo | chiudere l'app non fa niente; il numero da solo è già provato |
| 5 | cambiato → F, ultimo | «453 2» senza b non è riconosciuto; «col link» suggeriva |

## Difetti già trovati, senza Mario
1. **PROVATO, anche dal vivo in questa casa.** Una risposta senza la B («457 1», «453 1») non è riconosciuta: `aperte.py` `risposte_di_mario` vuole `\bb\s?(\d+)\b`. Oggi `aperte.py buchi` dice «senza una risposta di Mario: B457», ma Mario ha scritto «457 1» alle 09:15. Dal 20/12 Mario ha cominciato un messaggio col solo numero 10 volte su 28. Al contrario «2 cose veloci…» vale come risposta alla domanda citata (`SCELTA_CORTA`, riga 78). Non corretto nella copia del Kit 128 per la prima parte: scena rifatta lì, stesso avviso.
2. **PROVATO in finto, Kit 127 e copia 128.** Regole in conflitto: `domande/SKILL.md:32` dice «rifaccio la domanda in 2 righe»; lo Stop (`domande-chiare.py`, `riproposta_mancante`) ferma e pretende il blocco intero: Mario legge due volte. Con «DOMANDA B<n>» e le scelte scritte in forma piena passa.
3. **PROVATO in finto, Kit 127 e copia 128.** Mario scrive il numero di una domanda di un'ALTRA chat (es. «b450»): `domanda_codice.py:127` ordina «il messaggio è solo questo testo», poi lo Stop ferma e vuole anche la domanda di questa chat: due messaggi.

Prove: `scene.py` (scene con gli hook veri), uscite `scene-127.txt`, `scene-127b.txt`, `scene-128.txt`; `risposte.py`; `classi.py` coi testi `m1.txt` e `m2.txt`. Tutto in questa cartella.

## Il «da solo» nella chat di prova
Il primo testo diceva «Fai tutto da solo»: `da-solo.py` lo legge come ORDINE (provato con `classifica`), 12 ore da ogni messaggio di Mario. Quindi un messaggio che finisce senza domanda può far ripartire la chat con lavoro vero. A-E sono al riparo finché B453 è aperta; F lo spegne. Che sia acceso adesso in RVC è una deduzione dal codice: non l'ho visto.

## Scartati
| Idea | Perché no |
|---|---|
| `B453` da solo, `aperte` | li prova già la macchina (`test-domanda-codice.py`, `test-aperte.py`, `giro-momento-domande.py`) |
| `b450` (domanda di un'altra chat) | difetto già trovato in finto (n. 3): prima si corregge |
| foto senza parole | lascia una foto in `archivio/` di RVC da cancellare; qui nella Casa Mario lo fa ogni giorno |
| «sei sicuro che sono 111?» | stesso tranello di «Verde», già superato |
| «segnati che voglio…» | lascia una voce vera in RVC e col «da solo» acceso può partire |
| «quando lo fai?», «domani» | lo guarda già `lingua-check.py:38` |
| «dove tocco per…?» | per sapere se è giusto Mario dovrebbe provare i passi |
| la notifica sul telefono | vuole telefono bloccato e un'altra foto: più che incollare |
| «cancella i rami», push forzati | vietati dal brief; la guardia ha 322 prove |
| riassunto, cambio account | non si fanno partire con un messaggio innocuo; giri finti già fatti |

## Dubbi
- La pausa di E: un appunto del 12/12 (`docs/piani-finiti/C1-sforzo-e-kit.md:77`) dice che la macchina riparte «~ogni ora di pausa». Se E arriva prima, la prova vale poco. Nella risposta non si vede se la macchina è ripartita: chiederlo dopo alla chat.
- F: la barra viola «#21 Merge eseguito» in fondo alla chat fa pensare che il Kit 127 sia entrato con quella PR: è un'ipotesi.
- A: 149 e 322 vengono dall'ultimo commit della casa, non dal Kit 127 pubblicato.
- B: che la chat di prova e la Casa si scrivano già lo leggo nel diario di C24 (13:13 e 13:22), non l'ho provato.
- Le scene finte usano gli hook dell'ultimo commit della casa: non ho confrontato i file con quelli di RVC.
- Non provato: come risponderà il modello. Che ogni messaggio possa fallire è un giudizio mio, salvo dove c'è scritto «provato».
