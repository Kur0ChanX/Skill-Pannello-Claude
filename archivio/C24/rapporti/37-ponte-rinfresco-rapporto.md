# C24-f · Rapporto dell'esecutore Opus «Ponte: il rinfresco» (F12, brief 36) · tornato il 24/12

Patch e dati: `f12-rinfresco/` qui accanto (`ponte-tutto-4.patch` da `555bf4d9`, `rinfresco.patch` da `cebe92df`, `t-rosso.txt`, `t-rosso-extra.txt`, `stato.md`). Quando è arrivato NON era ancora riletto né rimisurato da me.

**Chiusi e provati (detto da lui):** R1-R6, R8 e i tre extra (difetto 7, limite del diario a mano, riga doppia).
**NON fatto apposta: R7.** Il segnale `.prima-in-corso` resta: ha trovato un caso che R2-R3 non coprono (sotto).
**Caso vero n. 78 rifatto:** registro vero copiato fino al confine in un progetto finto (`prima` al byte 223.302.889, poi 304.100 byte di lavoro). Codice F10: «b451 1» non è l'ultima richiesta e non è in «ARRIVATO». Codice nuovo: è in tutti e due, tratto 01:34→02:04; `dopo` 0,12 s, `dopo2` 0,13 s.

## Prove (rosso sul codice F10: `t-rosso.txt`, 28 rosse; dopo: 0)
| prova | rosso di prima | verde dopo |
|---|---|---|
| T1 copia del n. 78 | ultima = «richiesta B», «ARRIVATO» vuoto, niente `rinfrescato` | ultima e «ARRIVATO» = «b451 1», testata e indice `da → fino`, riga «PREPARATO PRIMA», diario giusto |
| T2 | aiutante ancora in sospeso, indice con 1 chiamata | non più in sospeso, mio ultimo messaggio giusto, 3 chiamate |
| T3 invariante | diversi utente, fine, indice, sospesi… | uguali |
| T4 niente lavoro | rossa solo perché manca `letto` | pronto com'è |
| T5 ricalcolo rotto | nessuna riga | «FERMO ALLE», `fermo`, guasto nel log |
| R5 ponte corto | «richiesta B» | la più nuova |
| T6 senza `letto`, oltre il file, a metà riga | pronto vecchio | ricalcolato |
| T7 a mano (con e senza stato; lavoro solo dopo il confine) | «richiesta B»; il tratto nuovo entrava in «ARRIVATO» | fino al confine, niente del tratto nuovo |
| T8 pesante | pronto vecchio | usa lo stato; con la sola coda resta «solo coda» |
| Difetto 7 | «`prima` non era partito» | niente ripiego |
| A mano, diario occupato 8 s | aspettava 8,1 s | con limite di prova a 1 s esce in 1,1 s; limite vero 5 s |
| Sveglia subito dopo la scrittura | 2 righe | 1 riga |

**Che mordono (`prove/muta-*.txt` nella sua cartella):** tolto il rinfresco → rosse T1, T2, T3 (20 in tutto); tolto il filtro di R2 → rossa T4 (5 in tutto). Rosse anche togliendo segnale, taglio al confine, conto sui byte, cura del difetto 7.

**Giri finali, uscita 0:** `test-ponte-riassunto` 94 s, `test-cerca-chat` 1 s, `test-avvio-check` 129 s: ERRORI: 0. Verdi anche nome-main, registro, giro-account, giro-arrivi, giro-momenti, giro-titoli.

## Tempi (tratto finto da 9,6 MB, 6 corse)
| | senza rinfresco | col rinfresco |
|---|---|---|
| `dopo` | 0,12-0,14 s | 0,77-1,11 s |
| `dopo2` | 0,12-0,13 s | 0,78-1,13 s |

Costa da 0,64 a 1,01 s in più. Il tetto è 30 s.

## Dove il disegno non ha retto
1. **R7.** `prima` riesce, il riassunto non si conclude, la chat va avanti, il secondo `prima` viene tagliato. Senza segnale l'ultima richiesta è giusta, ma `a` resta quella del primo `prima`: lo stato scritto dalla parte A si ferma troppo presto (provato, `prove/segnale-serve.txt`); la riga «PREPARATO PRIMA» darebbe l'ora sbagliata e «ARRIVATO» elencherebbe messaggi che il riassunto ha già (letto). Col segnale D1a resta com'era: ripiego, `pronto: false`. Una prova nuova tiene fermo `a`. Consiglia di tenerlo. Resta scoperto, come in F10, il secondo `prima` che non parte per niente (letto).
2. **R2.** Il testo del riassunto è una riga `user`: contato come lavoro faceva ricalcolare a vuoto. Escluso.
3. **R4, ore e byte.** Un messaggio in coda porta l'ora in cui è stato scritto, anche di prima di `a`: con «ora > a» spariva. «ARRIVATO» conta i byte da `letto`; le ore solo se `letto` non si sa.
4. **R3.** A `dal_registro` passa `fino` e non `None`, così l'indice porta l'ora giusta. T3 dice che i dati sono gli stessi.
5. **R4, `fino`** è l'ultima riga di lavoro, non l'ultima riga qualsiasi. La riga «PREPARATO PRIMA» esce solo se `fino > a`.
6. In «ARRIVATO» il messaggio che sta già in testa è tagliato a 300 caratteri.

**Prove vecchie cambiate (4):** B1 caso 1 (testo spia della stessa lunghezza), B2 (aggiunto `letto`), 03-4 con la foto e D1 «buono» (adesso l'ultima richiesta è quella arrivata dopo `prima`).

## NON provato (da lui)
- L'hook dentro un riassunto vero del motore. Il n. 78 è una ripetizione: byte di `prima` stimato dalle ore, `a` messa a mano.
- Gli altri 39 riassunti `precomputed` veri; il giro completo.
- Il taglio per tempo a metà del rinfresco (letto: esce il ponte corto con l'ultima richiesta dagli ultimi 200 kB; se lì non c'è, la riga MANCA, mai quella vecchia).
- `--a-mano` aspetta ancora senza limite il lucchetto di `stato.json` (letto).
- Avanzi nella sua cartella, 840 MB: `muta-*/`, `rossa/`, `verifica/`, `tmp/`.
