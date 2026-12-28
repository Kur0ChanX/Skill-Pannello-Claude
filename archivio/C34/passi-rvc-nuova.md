# Passi per riaprire RVC Main in una chat nuova (28/12; Mario: «519 1»)

**FERMI, mai dati a Mario.** 28/12 12:31, riferito dal Postino con le parole di Mario: «ma perde lucidità? se perde anche solo in aggiunta il 0.5 % non mi sta' bene». Zero perdita non si può garantire: RVC Main resta la stessa chat. Si riprendono solo se lo dice lui. Al loro posto: un testo solo da incollare in RVC Main, `archivio/C34/testo-rvc-main.txt` (B506).

A cosa serve: RVC Main torna a ricevere messaggi, risposte e sveglie. Guida del link: code.claude.com/docs/en/web-quickstart («Pre-fill sessions», letta il 28/12): `prompt`, `repositories`, `environment` (nome o id). Il ramo non si può mettere nel link: sta nella prima riga del testo.

## 1 · Nella chat vecchia, adesso
https://claude.ai/code/session_01WTjqUugijeHTF361XcZ6rG
```
Passi in una chat nuova, così torni a ricevere messaggi e sveglie. Prima però:
1. Finisci il lavoro che hai in mano, senza iniziarne altri, e salva tutto su GitHub.
2. Scrivi nel file del lavoro anche le mie risposte: B490 = 1, ma la copia parte alle 4 di notte. B491 = 1, avviso su Telegram. B494 = 1, copia tutto, ogni notte alle 4 in stagione e ogni domenica a hotel chiuso. I testi interi sono nelle schede della pagina «Stato Avanzamento Progetti».
3. Quando è tutto su GitHub scrivimi «RVC salvato» col numero del commit, poi fermati.
```

## 2 · Quando la vecchia scrive «RVC salvato»
https://claude.ai/code?prompt=RVC%20Main%2C%20ramo%20claude%2Frvc-ramo-definitivo%0A%0ASei%20la%20chat%20nuova%20di%20RVC%20Main.%20La%20vecchia%20%28session_01WTjqUugijeHTF361XcZ6rG%29%20non%20riceve%20pi%C3%B9%20messaggi%20n%C3%A9%20sveglie.%20Riparti%20dal%20file%20del%20lavoro%20su%20GitHub%2C%20poi%20fai%20queste%20cose%20in%20ordine%3A%0A%0A1.%20Rimetti%20la%20sveglia%20delle%2007%3A13%2C%20legata%20a%20te%20e%20con%20lo%20stesso%20testo%20di%20trig_01H7azBtLg6Q4ioTP14Xbc1A.%20Poi%20spegni%20quella%20vecchia.%0A2.%20Pagina%20%C2%ABStato%20Avanzamento%20Progetti%C2%BB%3A%20metti%20il%20tuo%20chat.id%20nelle%20schede%20RVC%20che%20portano%20la%20chat%20vecchia%2C%20sia%20quelle%20aperte%20sia%20B490%2C%20B491%20e%20B494%2C%20che%20hanno%20gi%C3%A0%20la%20mia%20risposta.%0A3.%20Prova%20vera%3A%20mettiti%20una%20sveglia%20fra%205%20minuti%20e%20scrivi%20%C2%ABRVC%20nuova%20pronta%C2%BB%20a%20Casa%20del%20Kit%20%28session_01WTjqUxA9Z1yqgvFDZo6wYt%29.%20Lei%20ti%20risponde.%20Dimmi%20che%20%C3%A8%20tutto%20a%20posto%20solo%20quando%20sono%20arrivate%20la%20sveglia%20e%20la%20sua%20risposta.%0A4.%20Titolo%20rosso%20%C2%ABchiusa%C2%BB%20alla%20chat%20vecchia.%0A%0ANon%20chiedermi%20mai%20il%20permesso%20confirm_repository_trust%3A%20rifarebbe%20lo%20stesso%20blocco.&repositories=RVC-Operation-by-YNOY-CORP/RVC&environment=env_01XAN7jjPicGskXoYJYrNX7e
```
RVC Main, ramo claude/rvc-ramo-definitivo

Sei la chat nuova di RVC Main. La vecchia (session_01WTjqUugijeHTF361XcZ6rG) non riceve più messaggi né sveglie. Riparti dal file del lavoro su GitHub, poi fai queste cose in ordine:

1. Rimetti la sveglia delle 07:13, legata a te e con lo stesso testo di trig_01H7azBtLg6Q4ioTP14Xbc1A. Poi spegni quella vecchia.
2. Pagina «Stato Avanzamento Progetti»: metti il tuo chat.id nelle schede RVC che portano la chat vecchia, sia quelle aperte sia B490, B491 e B494, che hanno già la mia risposta.
3. Prova vera: mettiti una sveglia fra 5 minuti e scrivi «RVC nuova pronta» a Casa del Kit (session_01WTjqUxA9Z1yqgvFDZo6wYt). Lei ti risponde. Dimmi che è tutto a posto solo quando sono arrivate la sveglia e la sua risposta.
4. Titolo rosso «chiusa» alla chat vecchia.

Non chiedermi mai il permesso confirm_repository_trust: rifarebbe lo stesso blocco.
```

## 3 · Nella chat nuova, quando ha finito (è la B506 di Casa del Kit)
```
487 1, e accendi il kit unico quando te lo dice Casa del Kit
```

## Cosa fa Casa del Kit
- Arriva «RVC nuova pronta»: prima `get_session` della vecchia (`unpushed_work` falso, ferma), poi risponde alla nuova con un messaggio vero, che è la prova.
- Poi `get_trigger` della sveglia nuova (accesa, legata alla nuova) e di quella vecchia (spenta); le schede con `db_query` (nessuna con l'id vecchio).
- Se qualcosa manca, lo dice alla nuova. A prove arrivate chiude B521 e la voce C34.
- Poi la B506: messaggio pronto in `archivio/C29/messaggio-rvc-dopo-il-kit.txt`.
- La sveglia delle 07:13 fallita diceva solo di leggere i difetti dei giri della notte: quelli del 27 e 28/12 li legge la chat nuova al primo giro.
- Nei testi per RVC mai «519 1»: quel numero è di Casa del Kit, e RVC ha una numerazione sua (la sua B506 è un'altra domanda).
