# Ship your first Managed Agent («Il tuo primo Managed Agent»)
Claude · 37:08 · https://youtu.be/19HDQ9HppOA · letto il 21/12/2026 con trascrizione pubblica (ulisten.ai), senza immagini

## In breve
Workshop ufficiale di Anthropic, tenuto da Isabella Hee (squadra Applied AI) a Code with Claude London.
Spiega Claude Managed Agents: il servizio in cui Anthropic fa girare l'agente al posto tuo (ciclo dell'agente,
contenitori, crescita, registri). Poi costruisce dal vivo un agente che indaga un guasto su un servizio online.
È per chi costruisce agenti con le API di Claude. Il messaggio: tu pensi a compito, strumenti e contesto;
il resto lo gestisce Anthropic.

## Capitoli
| Minuto | Capitolo | In una riga |
|---|---|---|
| [00:00](https://youtu.be/19HDQ9HppOA?t=0) | Intro | Musica |
| [00:19](https://youtu.be/19HDQ9HppOA?t=19) | Obiettivi | Teoria, poi workshop con il portatile, poi «oltre le basi» |
| [01:49](https://youtu.be/19HDQ9HppOA?t=109) | Perché i Managed Agents | Messages API (2023) → Agent SDK → servizio gestito |
| [03:51](https://youtu.be/19HDQ9HppOA?t=231) | Cosa ti danno | Harness, sandbox, osservabilità, strumenti, infrastruttura |
| [04:21](https://youtu.be/19HDQ9HppOA?t=261) | L'harness cambia col modello | L'esempio della «context anxiety» |
| [05:52](https://youtu.be/19HDQ9HppOA?t=352) | I tre mattoni | Agente (cervello), Ambiente (mani), Sessione |
| [07:22](https://youtu.be/19HDQ9HppOA?t=442) | Cervello separato dalle mani | Più sicurezza e risposte più veloci |
| [09:23](https://youtu.be/19HDQ9HppOA?t=563) | Preparazione | Clonare il repository, chiave API, app Streamlit |
| [10:54](https://youtu.be/19HDQ9HppOA?t=654) | Lo scenario | Un agente che risponde ai guasti alle 3 di notte |
| [11:54](https://youtu.be/19HDQ9HppOA?t=714) | Definire l'agente | Modello, prompt di sistema, strumenti |
| [13:55](https://youtu.be/19HDQ9HppOA?t=835) | Definire l'ambiente | Rete, MCP tunnels, computer tuoi |
| [15:26](https://youtu.be/19HDQ9HppOA?t=926) | Dare i file | Log e metriche caricati con la Files API |
| [16:27](https://youtu.be/19HDQ9HppOA?t=987) | Sessione ed eventi | La sessione unisce agente e ambiente e parla a eventi |
| [18:00](https://youtu.be/19HDQ9HppOA?t=1080) | Strumenti locali | Collegare gli strumenti e cancellare le sessioni |
| [20:04](https://youtu.be/19HDQ9HppOA?t=1204) | Prova dal vivo | L'agente indaga; idea della skill «runbook» |
| [24:17](https://youtu.be/19HDQ9HppOA?t=1457) | Risultati e oltre le basi | Causa trovata, stati, webhook, subagenti, memoria, outcomes, vault |

## Idee chiave
- [05:52](https://youtu.be/19HDQ9HppOA?t=352) **Tre mattoni.** Agente = il cervello (modello, prompt di sistema, strumenti, server MCP, skill). Ambiente = le mani (il contenitore dove agisce). Sessione = unisce i due e manda gli eventi all'utente.
- [05:52](https://youtu.be/19HDQ9HppOA?t=352) **Il ciclo gira sui server di Anthropic.** Chiudi il portatile o ricarichi la pagina e la sessione resta: niente database o server da gestire.
- [07:22](https://youtu.be/19HDQ9HppOA?t=442) **Cervello separato dalle mani.** Le credenziali non stanno dove gira il codice (più sicurezza). E non serve accendere un contenitore per ogni sessione: oltre il 90% in meno di attesa per la prima parola.
- [16:27](https://youtu.be/19HDQ9HppOA?t=987) **Si parla a eventi, non a domanda-risposta.** Messaggio, chiamata a uno strumento, risposta: ogni evento si registra e si mostra subito. Così si vede il lavoro mentre avviene e si riprende da dove si era.
- [04:21](https://youtu.be/19HDQ9HppOA?t=261) **L'harness va aggiornato col modello.** Con Sonnet 4.5 avevano aggiunto correzioni perché chiudeva il lavoro troppo presto («context anxiety»). Con Opus 4.5 il difetto è sparito e quelle correzioni sono diventate inutili.
- [15:26](https://youtu.be/19HDQ9HppOA?t=926) **Il contesto è il lavoro vero.** Più dati utili dai all'agente (file, log), più è potente. È lì che gli sviluppatori passano la maggior parte del tempo.
- [18:00](https://youtu.be/19HDQ9HppOA?t=1080) **Strumenti locali.** L'agente decide sul cloud, ma lo strumento gira sul tuo computer o server: lo colleghi tu.
- [18:00](https://youtu.be/19HDQ9HppOA?t=1080) **Cancellare le sessioni** è una misura di sicurezza: una sessione cancellata sparisce anche dai registri.
- [20:04](https://youtu.be/19HDQ9HppOA?t=1204) **Dai all'agente gli stessi materiali di una persona**: per esempio una skill «runbook» con le procedure scritte dopo i guasti passati.
- [24:17](https://youtu.be/19HDQ9HppOA?t=1457) **Stati della sessione**: inattiva, in corso, riprogrammata (se deve riprovare), terminata (se fallisce). Un webhook, cioè un avviso da fuori, può far ripartire una sessione.
- [24:17](https://youtu.be/19HDQ9HppOA?t=1457) **Oltre le basi**: subagenti con contesto proprio, memoria con «dreaming» (Claude rilegge la sua memoria e decide cosa tenere), outcomes (una griglia del risultato voluto), vault (credenziali cifrate per utente e sessione).
- [24:17](https://youtu.be/19HDQ9HppOA?t=1457) **La persona come supervisore**: dandogli Claude Code, l'agente potrebbe anche correggere il codice e aprire una pull request.

## Solo sullo schermo
Lettura senza immagini: slide e codice non visti.
Nel parlato si nominano cose che erano solo a schermo: l'indirizzo del repository del workshop ([09:23](https://youtu.be/19HDQ9HppOA?t=563)),
i file `agent.py` e la versione completa affiancati ([11:54](https://youtu.be/19HDQ9HppOA?t=714)), la pagina Streamlit della demo e la console di osservabilità.

## Numeri, prezzi, versioni e date
- [01:49](https://youtu.be/19HDQ9HppOA?t=109) Messages API uscita nel 2023 con il primo Claude.
- [04:21](https://youtu.be/19HDQ9HppOA?t=261) «Da 10 a 15 volte più veloci» ad arrivare in produzione: numero di Anthropic, senza dettagli (da verificare).
- [04:21](https://youtu.be/19HDQ9HppOA?t=261) Context anxiety in Sonnet 4.5, sparita con Opus 4.5.
- [07:22](https://youtu.be/19HDQ9HppOA?t=442) Oltre il 90% in meno di tempo alla prima parola (TTFT al P95).
- [11:54](https://youtu.be/19HDQ9HppOA?t=714) Modello della demo: Claude Opus 4.7 (oggi ci sono modelli più nuovi: da verificare quale usare).
- [13:55](https://youtu.be/19HDQ9HppOA?t=835) «Porta i tuoi contenitori e i tuoi computer» annunciato a Code with Claude London il giorno prima del workshop; MCP tunnels appena usciti (stato attuale da verificare).
- Prezzi: il video non ne parla.

## Passi pratici
1. [09:23](https://youtu.be/19HDQ9HppOA?t=563) Clona il repository del workshop (indirizzo solo a schermo), entra nella cartella «ship your first managed agent», crea l'ambiente Python, installa i requisiti, copia il file `.env` e mettici la chiave API di Anthropic, poi `streamlit run app.py`.
2. [11:54](https://youtu.be/19HDQ9HppOA?t=714) Agente: modello, prompt di sistema semplice («sei un agente SRE che indaga i guasti»), strumenti (metriche, rilasci recenti, differenze del codice, log).
3. [13:55](https://youtu.be/19HDQ9HppOA?t=835) Ambiente: cloud di Anthropic, rete aperta. La rete è una lista di siti permessi: si può restringere.
4. [15:26](https://youtu.be/19HDQ9HppOA?t=926) File: carica log e metriche con la Files API.
5. [16:27](https://youtu.be/19HDQ9HppOA?t=987) Sessione: agente + ambiente + file; attiva la trasmissione degli eventi.
6. [18:00](https://youtu.be/19HDQ9HppOA?t=1080) Collega gli strumenti locali e il pulsante per cancellare le sessioni.
7. [18:00](https://youtu.be/19HDQ9HppOA?t=1080) Prova: nuova sessione, «Debug my incident». Risultato a [24:17](https://youtu.be/19HDQ9HppOA?t=1457): connessioni al database esaurite per un commit recente, con azioni consigliate.

## Parole difficili
- Agente: un programma in cui l'IA decide da sola i passi e usa strumenti. Esempio: legge i log, chiede le metriche, trova la causa.
- Harness: il codice attorno al modello che fa girare il ciclo, gestisce memoria e contesto. Esempio: Claude Code è un harness.
- Ciclo dell'agente: pensa → usa uno strumento → guarda il risultato → ripete.
- Contesto: quanto testo il modello tiene a mente in una volta. Compattazione: riassumere la parte vecchia per fare spazio.
- Caching: riusare un lavoro già fatto per risparmiare tempo e soldi.
- Sandbox: un recinto isolato dove l'agente esegue comandi senza toccare il resto.
- Server MCP: un adattatore standard che dà all'IA accesso a un servizio. Esempio: GitHub.
- Skill: istruzioni e file che l'agente carica quando servono.
- TTFT e P95: quanto si aspetta la prima parola della risposta; P95 = il valore sotto cui sta il 95% dei casi.
- Evento: un fatto registrato nella sessione (messaggio, chiamata a strumento, risposta).
- Webhook: un avviso automatico che un servizio manda a un altro quando succede qualcosa.
- SRE: chi tiene in piedi i servizi online. Runbook: la procedura scritta per un tipo di guasto.
- Pull request: proposta di modifica al codice, da approvare prima di unirla.

## Nomi, strumenti e link citati
- Claude Managed Agents: il prodotto del video, [00:19](https://youtu.be/19HDQ9HppOA?t=19).
- Messages API, Agent SDK, Claude Code: le tappe prima dei Managed Agents, [01:49](https://youtu.be/19HDQ9HppOA?t=109).
- Code with Claude London: l'evento, [13:55](https://youtu.be/19HDQ9HppOA?t=835). MCP tunnels: server MCP in una rete privata, stesso minuto.
- Files API: per dare file all'agente, [15:26](https://youtu.be/19HDQ9HppOA?t=926).
- Streamlit: libreria Python per la pagina della demo, [09:23](https://youtu.be/19HDQ9HppOA?t=563).
- Datadog: esempio di sistema vero da cui prendere le metriche, [20:04](https://youtu.be/19HDQ9HppOA?t=1204).
- Dreaming: presentato in un'altra sessione dello stesso evento, [01:49](https://youtu.be/19HDQ9HppOA?t=109).
- Console agent builder: costruire e osservare agenti dalla console, [24:17](https://youtu.be/19HDQ9HppOA?t=1457).

## Dubbi e punti deboli
- Senza immagini: codice del workshop e indirizzo del repository non visti. Con Gemini si possono leggere.
- La trascrizione ha un tempo solo per capitolo, e l'ultimo capitolo va da 24:17 alla fine: i minuti dopo 24:17 sono approssimativi.
- La trascrizione si ferma a metà frase: la fine del video (forse domande del pubblico) manca.
- «10-15 volte più veloci» e «-90%» sono numeri di Anthropic senza spiegazione di come li ha misurati.
- La demo usa dati finti salvati in file JSON, non un sistema vero.
- Workshop di presentazione di un prodotto: niente costi, limiti o svantaggi.

## Domande per ripassare
1. Quali sono i tre mattoni? Agente, Ambiente, Sessione. [05:52](https://youtu.be/19HDQ9HppOA?t=352)
2. Perché separare cervello e mani? Credenziali più al sicuro e risposte più veloci. [07:22](https://youtu.be/19HDQ9HppOA?t=442)
3. In cosa «parla» una sessione? In eventi, non in domanda-risposta. [16:27](https://youtu.be/19HDQ9HppOA?t=987)
4. Cosa insegna la storia della context anxiety? Le correzioni fatte per un modello possono diventare inutili col modello dopo. [04:21](https://youtu.be/19HDQ9HppOA?t=261)
5. Cosa fa il dreaming? Claude rilegge la sua memoria e decide cosa tenere. [24:17](https://youtu.be/19HDQ9HppOA?t=1457)
