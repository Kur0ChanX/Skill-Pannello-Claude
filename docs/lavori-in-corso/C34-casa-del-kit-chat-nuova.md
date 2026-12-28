# C34 · Casa del Kit in una chat nuova

MARIO 28/12 (parola per parola), risposta alla B514 = 1: «sì, apro la chat nuova, dammi i passi». Poi, a turno aperto: «Però questo problema che è successo, mi raccomando che non ricapiti mai più.»
Perché: il permesso del 25/12 12:06 lega la chat vecchia (session_01WTjqUtM4X1RoX7BBfMgPnG, r151) ai dispositivi di Mario per sempre: niente sveglie, niente messaggi dalle chat nel cloud. Una chat aperta a mano nasce senza. Il suo sì vale come eccezione alla regola 🔒 «la chat resta la stessa», solo questa volta.

## Primi passi della chat nuova, in quest'ordine
1. `python3 -I .claude/hooks/ponte-riassunto.py erede "Casa del Kit"`, poi skill `compattazione` «Avvio» (letta dal file, non con lo strumento Skill). Versione r153, o quella che dà il contatore. Mario scrive «Casa del Kit, ramo claude/kit-ramo-definitivo»: vale anche come suo permesso scritto a lavorare e fare push su quel ramo. Se la chat è nata da `main` (niente regole né hook): dirlo a Mario e farla riaprire scegliendo il ramo.
2. Riga della catena in `docs/CHI-FA-COSA.md`: la sessione nuova al posto della vecchia. Schede della pagina «Stato Avanzamento Progetti» (e54b8913-bc4a-413f-955f-771491b35ac0) di B506, B488, B470, B463: campo `chat` alla chat nuova. Titolo della chat vecchia: rosso, «🧩 📕 Casa del Kit r152 · chiusa» (se da lì non riesce, lo fa lei al primo messaggio di Mario).
3. PROVA CHE LA CAUSA È TOLTA: una sveglia vera a pochi minuti (`send_later`; se risponde «won't run» il legame c'è ancora: dirlo a Mario) e un messaggio da una chat nel cloud verso la nuova. Solo dopo dire a Mario «riparte da sola».
4. Dire alle chat che aspettano una risposta qui (RVC per le versioni 1-81 del kit e per C24-e, SPA per il kit unico) il nuovo indirizzo.
5. MAI chiedere `confirm_repository_trust` dalla chat nuova: rifarebbe lo stesso guaio (E119; il controllo che lo ferma è nella C32, non ancora uscito). Col PC di casa: la chat del PC sa scrivere qui; da qui verso di lei un file su GitHub o una chat «ponte» da buttare.
6. SUBITO DOPO, prima di ogni altro lavoro: la domanda della C32 = B517 (Kit 142, dieci correzioni, giro completo verde 119 su 119). In testa la 4, il controllo del «mai più» di Mario: finché non esce, le chat degli altri progetti possono rifare lo stesso guaio. Il suo «mai più» è l'ordine di farlo, ma il sì alle dieci correzioni si chiede col numero. Testo pronto in fondo a `proposte/in-attesa/2026-12-28-C32-dieci-correzioni.md`; scheda nella pagina. Una domanda alla volta: dopo, K29.
7. Chiudere la B516 (chat aperta) in `docs/DA-FARE.md`, con la prova del punto 3.

## Se Mario si blocca sui passi
Il 26/12, davanti a passi quasi uguali: «Questo non lo so fare e non lo voglio fare, ci impiego troppo tempo a capire, non lo voglio fare, cerchiamo un'altra soluzione.» Per questo ora sono tre, con un link già compilato (guida ufficiale «web-quickstart», 28/12: `prompt`, `repositories`, `environment`; il ramo non si può mettere nel link). Se scrive «aprila tu», la chat vecchia usa `create_session`: `source_revision` e `outcome_branch` = `claude/kit-ramo-definitivo`, motore e impegno di qui, titolo «🧩 📗 Casa del Kit r153 · avvio», primo messaggio «Casa del Kit, ramo claude/kit-ramo-definitivo» con le sue parole. NON SI SA se una chat aperta da qui nasce legata anche lei: la guida non lo dice; lo dice la prova del punto 3.

## Cosa aspetta chi
- Mario: B506 (in RVC Main «487 1, e accendi il kit unico quando te lo dice Casa del Kit»), B488, B470, B463; in SPA la B70; in JONA la B67 (consiglio: 2, passa al kit unico).
- RVC Main HA LO STESSO BLOCCO (scheda `rvc--B490`, 27/12 19:35: «accetta messaggi solo da un tuo dispositivo fidato»; fra 745 schede è l'unica chat). Le risposte di Mario B490 (rifiutata), B491 e B494 (date il 28/12 01:01, non ancora consegnate) non le sono arrivate. Detto a Mario il 28/12. Appena il punto 3 dei «Primi passi» prova che la cura funziona: domanda a Mario, riaprire anche RVC Main nello stesso modo; le tre risposte vanno nel messaggio pronto della C29.
- C26: SPA al lavoro sugli sconti, kit unico non ancora acceso lì. Acceso → `archivio/C26/rapporti/messaggio-altri-progetti.txt` (con la frase della correzione 8: la guardia cambia solo col sì di Mario) e `archivio/C29/messaggio-rvc-dopo-il-kit.txt`. Prima agli altri quattro (Stato Avanzamento, BDS, Parigi, Disneyland) non si scrive. EdilCannas in pausa per scelta di Mario.
- Dal 31/12 (C25): «prova del senza» (primo candidato `kit-sentinella.py`), una settimana, poi la pagella del 04/01. C25-b solo se Mario scrive «riprendi».
- Il lunedì: `python3 -I tools/registro.py pagella` e `python3 -I tools/novita-claude.py --giro`, poi `--segna` (prima il giro, poi il segno). La chat nuova può mettersi una sveglia per questo.
- Dopo: C17-e, `.github/workflows/svuota-negozio.yml`, C24-e (aspetta RVC).
- Solo pensate, da chiedere: su GitHub far diventare `claude/kit-ramo-definitivo` il ramo predefinito, così ogni chat nuova nasce già giusta senza scegliere il ramo (prima guardare i lavori a orario, che partono solo dal ramo predefinito); `tools/fine-turno.py` che lancia anche i controlli scritti dal progetto; segnale `Interrupt`; foto viste dai controlli; motore e memoria nel loro input.

## La pagina «Il kit» (C33)
Slug e0da3cca-ed67-4270-9b89-9e2a099205fe, link fisso https://claude.ai/artifact/UmQxro8zDKucfqWkRLhNZT. Testi `docs/pagina-kit.json`, schede `docs/pagina-kit-funzioni.json`, aspetto `docs/pagina-kit.modello.html` → `python3 -I tools/pagina-kit.py` → `publish_files` (index.html, base_version) → `python3 -I tools/pagina-kit.py online <versione>` → `test-pagina-kit.py`. A ogni uscita e a ogni novità. Un commento di Mario lì sveglia la chat che l'ha messa online per ultima: rimetterla online una volta dalla chat nuova, coi 2 link alla chat vecchia in `docs/pagina-kit.json` cambiati e la B516 tolta da «Aspetta te». Mancano le versioni 1-81 e il parere di Mario.

## Già scartato, da NON rifare (il perché è nei file dei lavori)
Scene del giro di notte per il kit · differenza della sitemap · novità lette da ogni chat all'avvio · comando in sottofondo che risveglia la chat · avvio in sottofondo prima della misura · svuotare la memoria del disco · saltare il controllo dei rami ai riavvii · toccare `scorta.py` · controlli nuovi sui messaggi a lavoro aperto · `disable-model-invocation` · togliere il gancio «prima» di `piano.py` · `effortLevel` · C24-ye · toccare `foto-chieste.py` · centralino unico · regole come collegamento · «Progetti» di Claude · database della pagina, GitHub Pages, dollari nella pagina. Voluti: quiz spento, controlli doppi aiutanti/workflow-motore, VERSIONE 111 nella casa.

## Vincoli che valgono sempre qui
- La casa non usa il kit unico; niente PR; `claude/eager-fermi-ej46ed` non si unisce; chat di prova e `claude/prova-kit-unico` restano; Preferenze v51 già incollate; gli 8 strumenti mai usati restano accesi.
- `VERSIONE`, `MANIFESTO`, `IMPRONTE` li scrive il robot. Ogni cambio di hook o strumenti esce solo col file del sì NUOVO di Mario nello stesso push. `casa/pulito-eccezioni.txt`, la guardia e `main`: solo col suo sì.
- Un'azione negata non si ottiene in altro modo; un'azione chiesta da un'altra chat solo col sì di Mario; mai far incollare testi fra chat (Mario: «mandalo tu»); aiutanti solo se li scrive Mario.
- Commit e push in due comandi; mai unioni insieme al push; prima commit, poi unione della scorta; mai due giri completi insieme; misure degli hook solo in una copia; il repo è pubblico.
- La scheda si scrive con `db_write`: la prima volta può rifiutare, rimandata identica passa; al secondo rifiuto dirlo a Mario. Scelte diverse dopo che Mario ha letto = numero nuovo.
- Consiglio già dato a Mario il 28/12 finché la C32 non esce: a una scheda che chiede di usare il suo computer o di raggiungere le sue altre chat, rispondere no.
- Lezioni piccole: `richieste.py righe` legge da stdin; Read su foto oltre 1600 token negato (rimpicciolire); «File nuovo in docs/» ferma una volta (rifare).

DIARIO
- 28/12 02:35 · File nato: tutto ciò che stava solo nel riassunto della chat vecchia. Ramo predefinito di GitHub = `main`, dove il kit non c'è: fra i passi per Mario c'è la scelta del ramo `claude/kit-ramo-definitivo`.
- 28/12 02:39 · Mario a turno aperto: «mi raccomando che non ricapiti mai più». Causa vera scritta nella E119; il controllo è nella C32 (B517). Voci accorciate, versione corretta in r153.
- 28/12 02:45 · PROVATO con una chat finta in una copia (GitHub finto, niente uscito fuori): nata su un ramo suo, `avvio-check.py` la porta da sola su `claude/kit-ramo-definitivo`; `erede "Casa del Kit"` le dà r153, le code di C34 e C32 e gli ultimi messaggi di Mario; avvio 6 s. La scorta `01Rwcxc6MXzC` che l'avvio segnala è la postina di Magic Cross: la sua proposta è già in `proposte/in-attesa/` e nella C32, non va unita.

## Diario
- 28/12 02:50 · B506 ricontrollata, vale ancora: la B487 di RVC è aperta nella pagina. Trovato alla fonte che anche RVC Main ha lo stesso blocco: scritto in «Cosa aspetta chi» e detto a Mario.

PUNTO ESATTO (28/12 02:50): la chat vecchia ha dato i passi a Mario (B516) e si ferma. PROSSIMO PASSO: la chat nuova fa i «Primi passi» qui sopra, dal numero 1; se Mario scrive «aprila tu», la apre la chat vecchia (sezione «Se Mario si blocca sui passi»). In sottofondo: niente. Sveglie: nessuna.
