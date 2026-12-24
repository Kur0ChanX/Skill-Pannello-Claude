# C24 F7 · Il ponte al tetto dei 30 secondi: rapporto dell'esecutore (Opus) · 24/12

Brief: `23-brief-ponte-tetto.md`. Consegna copiata in `f7-tetto/` qui accanto (`tetto.patch`, `ponte-tutto-2.patch`, `banco/`, `rigioca.txt`, `t-rosso.txt`). Quello che ho riletto e rifatto IO sta nel diario di `docs/lavori-in-corso/C24-fable-dalla-radice.md`, non qui.

## In testa
- I «15-20 secondi mancanti» non esistono. Il banco di prima misurava codice già corretto: `MEMORIA` (C24 M2) sta in `ponte-tutto`, non in `555bf4d9`. L'hook di oggi legge registro e storia per intero 12 volte. `prima` non fa fetch né `porta` e non legge gli aiutanti.
- `ms` nel diario è più basso del vero di 2,5-3 s: si calcola prima dell'ultima lettura. Diario 26,4 = orologio 28,9 s. I 26,6 visti erano quindi circa 29 (stima).
- L'ipotesi su RVC è confermata nel banco, non sui dati di RVC.
- (a), (b) e (c) fatte; `.claude/settings.json` non toccato. Giro completo NON finito: fermato dopo l'avviso sul disco, senza un esito.

## 1 · Dove vanno i secondi di `prima` (221 MB + 200 di storia, carico 6-9)
| sezione | oggi | `ponte-tutto` senza stato | con stato |
|---|---|---|---|
| letture per `indice` (3) | 7,2 | 0,07 | <0,02 |
| `dal_registro` (2) | 5,3 | 0,03 | <0,02 |
| diario (2) | 4,8 | 0,05 | <0,02 |
| sospesi · fine turno · numero | 2,6 · 2,5 · 1,3 | 0,02 l'una | <0,02 |
| `ultimo_confine` (la prima lettura) | 1,2 | 2,9 | <0,02 |
| calcoli, storia, scrittura | circa 2 | circa 2 | circa 0,2 |
| hook intero, orologio | 28,9-32,0 (due volte su quattro fermato a 30) | 5,4 | 0,2-0,5 |
- Con `ponte-tutto` e stato valido `prima` dura 0,2-0,5 s. Senza stato 5,4 s, e 22,1 s a ×3: li tiene la prima lettura intera.
- Un `git fetch` vero dura 0,36-0,39 s (3 lanci); lo fa solo `dopo`.

## 2 · Il guasto rifatto, codice di oggi, `timeout 30`
- ×2 (442 MB): tutte e tre le fasi fermate a 30 s, 0 caratteri in chat, nessuna riga di fase.
- Il caso delle 00:34:49Z, registro vero tagliato a quel confine (221,4 MB), `dopo` e `dopo2` insieme, carico 10-12: 2 giri su 2, tutte e tre fermate a 30 s, niente in chat, nessuna riga di fase. Nel secondo giro è rimasto solo il «confine», come in RVC. Combacia col `timedOut` a 30.016 e 30.024 ms del registro.
- Perché è muto: uscita e riga si scrivono per ultime. Si perdono anche le ISTRUZIONI del riassunto. Senza il pronto, `dopo` e `dopo2` rileggono tutto.
- Codice nuovo, stesso caso, 2 giri: `prima` 0,3-0,5 s, `dopo` e `dopo2` 0,45-0,65 s, le tre righe ci sono sempre.

## 3 · La difesa (`ponte-riassunto.py`, salvo dove detto)
- (a) `costruisci` `:466`, lancio staccato `:434`: lucchetto, `nice 10`, scrive `ponte-stato.json` nella cartella della chat. Lo lanciano `prima`, `dopo`, `dopo2` e l'avvio (`avvio-check.py:757`, `:1377`, dopo l'allineamento del ramo). Rifà lui anche la storia da capo.
- (b) `coda` `:518`: dalla fine, tre confini. Riga «STATO IN COSTRUZIONE» `:774` in `dopo` e `dopo2`; niente «Voci B nuove» false. Se il diario non si attacca, numero «?» e nessun titolo «r».
- (c) `Tagliato` `:65`, `tetto_hook` `:69`, margine 4 s: chiude con quello che ha, riga con `tagliato`, e fa rifare lo stato. Eccezione: `dopo` e `dopo2` di una chat «chiusa» (E503) non scrivono la riga, come prima.
- Scelte dell'esecutore da approvare: fino a 60 MB (registro + storia) l'hook legge ancora tutto, costo limitato; se il costruttore finisce durante il riassunto, `dopo` torna già intero; lucchetto su `stato.json` (`cerca-chat.py:299`).

## 4 · Prove
- Uguaglianza con `ponte-tutto`, 72 confini × 7 lanci: 504 su 504. Un primo giro dava differenze: era il banco (riga «Da ripetere oggi» e file con la stessa data); fissati quei due punti, rifatto da capo.
- `test-ponte-riassunto.py`: su `ponte-tutto` ERRORI: 12, ora 0. `test-avvio-check.py`: ERRORI: 1, ora 0. `test-cerca-chat.py`: 0. Coprono anche costruttore fermato a metà e due insieme.
- `ponte-tutto-2.patch` in un clone nuovo dà lo stesso albero; entra anche su `01b7c0fc`.

| codice nuovo | `prima` | `dopo` | `dopo2` | costruttore |
|---|---|---|---|---|
| ×1 senza stato, carico 9 | 0,3 s | 0,3 | 0,6 | 4,6 s, 484 MB |
| ×2 senza stato, carico 9 | 0,3 | 0,4 | 0,7 | 10,4 s, 945 MB |
| ×3 senza stato, carico 4-6 | 0,2-0,35 | 0,2-0,4 | 0,25-0,4 | 10-15 s, 1.408 MB |
| ×3 senza stato, +4 processi | 1,2 | 1,2 | 1,3 | circa 19 s |
| ×3 giro dopo, con stato | 0,1-0,2 | 0,1-0,5 | 0,2-0,9 | non parte |

NON provato: macchina quieta (carico mai sotto 4); l'hook in un riassunto vero; il registro di RVC; se il motore, fermando un hook, ferma anche il processo staccato; le altre prove che nominano i file toccati.
Rischi aperti: la memoria del costruttore cresce con la chat (1,4 GB a ×3), fuori dall'hook. Se il kit arriva in una chat già aperta, il primo riassunto esce con la riga di (b). `avvio-check.py` `riassunti()` legge ancora tutto il registro a ogni riavvio (tetto 90 s): non toccato.
Pulizia dell'esecutore: registri gonfiati e copie grandi cancellati, 5,2 GB liberi; può restare qualche `tmp*` sua in `/tmp`. `banco/caso.py` rifà le 00:34 ma vuole di nuovo le copie grandi: prima `prepara.py`.
