# G2-5 · Autopsia delle fermate (15/12 20:45 → 22/12 20:45 UTC)
In una riga: 113 fine turno respinti (155 voci di controllo) e 94 strumenti negati = 249; fine-turno.py era stato lanciato prima in 21 voci su 155 (10 delle quali «piattaforma»); la pagella dà nomi sbagliati ai controlli per le fermate prima del 21/12.

## Attenzione: nomi della pagella
`tools/registro.py:446-475` dà il nome dal numero «[command hook N]» usando la lista di OGGI di `.claude/settings.json`. Il 21/12 15:45 UTC (commit 24f0a91) consegne-push.py è uscito dalla lista: i numeri di prima sono slittati. 120 etichette su 155 cambiano. Qui il nome viene dal testo del motivo.
Pagella -> vero: «nastro-check 25» = titolo-giallo (nastro-check: 0 fermate) · «giri-fermi 18» = notifiche-lette 15 + giri-fermi 3 · «domande-chiare 20» = domande-chiare 18 + giri-fermi 2.

## (a) Fermate per controllo (testi: «…» = citazione tolta, N = numero, H = codice)
| controllo | sett. | 22/12 | 3 motivi più frequenti (conto) |
|---|---|---|---|
| piattaforma | 35 | 14 | 20 «uncommitted changes, commit and push» · 13 «N unpushed commit(s) on claude/kit-ramo-definitivo» · 2 «untracked files» |
| titolo-giallo.py | 33 | 1 | 18 «Segno delle domande nel titolo… cose che aspettano Mario» · 6 «Il turno finisce con una domanda o un passo a mano…» · 4 «Segno delle domande… risposte che Mario deve dare» |
| domande-chiare.py | 27 | 9 | 15 «Cose rimaste indietro (CN…)» · 4 «Scheda della pagina mancante» · 3 «Domanda a Mario poco chiara» |
| notifiche-lette.py | 20 | 0 | 20 «Notifica non letta (in coda…): chiama ReadNotifica…» (un solo motivo) |
| promesse.py | 15 | 0 | 13 «Promessa a Mario senza voce in docs/DA-FARE.md… Nella sua voce…» · 1+1 varianti della stessa |
| da-solo.py | 14 | 8 | 12 «Modo da solo acceso… manca la sveglia per ripartire» · 1 «senza la riga…» · 1 «la domanda va PER ULTIMA» |
| giri-fermi.py | 5 | 0 | 3 «GIRI FERMI… pubblica-kit.yml · giro (push, commit)» · 2 «… push del commit: non ancora…» |
| foto-chieste.py | 4 | 2 | 4 «Foto o video in archivio/ non mandati a Mario…» (uno dei 4 può venire da nota-turno.py, stessa frase) |
| consegne-push.py (tolto il 21/12) | 2 | 0 | 2 «Consegne non su GitHub… fuori dal commit» |
| totale voci | 155 | 34 | in 113 fermate (22/12: 27); controlli per fermata: 1 in 84, 2 in 19, 3 in 7, 4 in 3 |
| strumento Bash negato | 49 | 15 | vedi riquadro |
| strumento guardia | 18 | 7 | vedi riquadro |
| altri strumenti negati | 27 | 11 | set_session_title 11 (22/12: 4) · Agent 7 (0) · Read 6 (5) · SendUserFile 2 (2) · request_credential 1 (0) |

File o cartelle «non salvati» nelle 35 fermate piattaforma: non trovato. Il testo del motivo è fisso e non nomina file.

## (b) Comando `python3 … fine-turno.py` nello stesso turno, prima della fermata
| controllo | sì | no | sì prima della 1a fermata del turno |
|---|---|---|---|
| piattaforma | 10 | 25 | 9 |
| domande-chiare | 5 | 22 | 5 |
| da-solo | 4 | 10 | 3 |
| titolo-giallo | 1 | 32 | 1 |
| foto-chieste | 1 | 3 | 1 |
| notifiche-lette | 0 | 20 | 0 |
| promesse | 0 | 15 | 0 |
| giri-fermi | 0 | 5 | 0 |
| consegne-push | 0 | 2 | 0 |
| totale | 21 | 134 | 19 |

`tools/fine-turno.py` esiste dal 21/12 21:05 UTC (commit 9dfb09c): prima non si poteva lanciare.
Solo 22/12: piattaforma 10/4 · domande-chiare 5/4 · da-solo 4/4 · foto-chieste 1/1 · titolo-giallo 1/0 (totale 21 sì / 13 no). Quindi i 21 «sì» della settimana sono tutti del 22/12.
## (c) Catene
| misura | settimana | 22/12 |
|---|---|---|
| fermate di fila SENZA un fine turno riuscito in mezzo: turni con 2+ / catena più lunga | 0 / 1 | 0 / 1 |
| turni (da messaggio vero a messaggio vero) con almeno 1 fermata | 54 | 17 |
| turni con 2+ fermate, anche con fine turno riusciti in mezzo | 23 | 7 |
| fermate per turno (turni) | 1:31 · 2:12 · 3:7 · 4:1 · 7:1 · 12:1 · 14:1 | 1:10 · 2:5 · 3:1 · 4:1 |

Coppie che si susseguono di più nello stesso turno (tra fermate successive, con o senza fine turno riuscito in mezzo):
| coppia (settimana) | conto |
|---|---|
| piattaforma -> piattaforma | 14 |
| notifiche-lette -> notifiche-lette | 8 |
| titolo-giallo -> titolo-giallo | 7 |
| domande-chiare -> titolo-giallo | 6 |
| piattaforma -> titolo-giallo (a pari merito: domande-chiare -> piattaforma, 6) | 6 |

22/12: piattaforma->piattaforma 6 · domande-chiare->piattaforma 3 · domande-chiare->da-solo 2.

## Bash negato: motivi (49 nella settimana; per famiglia sono 5 più 4 singoli, non 8)
| motivo | conto |
|---|---|
| «File nuovo in docs/… c'è già un file che fa questo lavoro?» (18 di questi: docs/domande/BN.txt) | 21 |
| «Copia vecchia: la copia in scratchpad è al commit H, il progetto a H» | 19 |
| «Il passo di Fable in CN-casa-del-kit.md: togli la spunta…» | 5 |
| «Cambio importante senza il file del sì» (MANIFESTO.json, domande-chiare.py, test-controlli-rotti.py) | 3 |
| «Il sigillo lo mette solo Fable» | 1 |

«guardia» (18, riga a parte nella pagella): 7 list_sessions senza limit · 4 rm ricorsivo forzato · 2 stamperebbe le variabili · 2 lettore Pocket a mano · 1 prove e commit insieme · 1 ramo cancellato/rinominato · 1 script e commit con merge a metà.
Fuori dai 249: 8 Bash negati dal controllo di auto mode (7 «Undermining…», 1 «User Deny Rule»).

## Come ho contato
Script `e.py` e `f.py` in questa cartella: importano `tools/registro.py` (cc.righe, fine_turno_respinti, utente_vero) sul registro 02fc46b3; nessun sottocomando che scrive. Controllo = dal testo del motivo; «lanciato» = comando Bash con python + fine-turno.py (solo citato senza eseguirlo: stessi numeri); non controlla l'esito del comando.Non guardato: registri di altre chat e degli aiutanti; quante fermate erano giuste o rumore; costi; se fine-turno.py esisteva nei primi giorni della finestra; contenuto del lavoro dopo ogni fermata.
