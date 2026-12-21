---
name: ricerca-aggiornata
description: "Usala prima di rispondere a memoria su cose che cambiano (prodotti, hardware, versioni, prezzi, limiti, servizi, notizie): Context7, Parallel Search, WebSearch, fonti con data."
---

# Ricerca aggiornata

Mai a memoria su cose che cambiano: la memoria di Claude ha una data, i servizi no.

## Quale strumento
1. **Manuali di librerie, framework, SDK, CLI** → Context7 (MCP `context7`): prima `resolve-library-id`, poi `query-docs`. Risponde «Monthly quota exceeded» (senza chiave la quota del mese finisce: 14/12): niente secondo tentativo, Parallel Search sul sito ufficiale della documentazione, e lo dico.
2. **Tutto il resto** (hardware, prodotti, prezzi, limiti, servizi, notizie, confronti) → Parallel Search: il connettore dell'account («Parallel_Search», strumenti `mcp__<codice>__web_search` e `…__web_fetch`, da caricare con ToolSearch «parallel web_search»). Se manca: WebSearch e una riga a Mario («aggiungi il connettore Parallel: `docs/kit-progetto/CAMBIO-ACCOUNT.md` passo 2»).
   - `web_search`: un `objective` preciso e 2-3 `search_queries` corte nella stessa chiamata; più obiettivi indipendenti = più chiamate insieme. Gli estratti di solito bastano.
   - `web_fetch`: solo per parole esatte o una pagina intera; più indirizzi con lo stesso obiettivo in una chiamata; `full_content` solo se serve davvero (costa molti token).
   - Lo stesso `session_id` (un codice a caso, es. un UUID) per tutte le chiamate della conversazione: serve ai limiti gratuiti.
3. **Parallel non risponde o limite raggiunto** → raggruppo le domande e riprovo una volta; poi WebSearch (`mode` «standard»; «extended» solo se il risultato è scarso o vecchio).
4. **Ricerca lunga con un aiutante** (Mario 20/12): `analista` col `model` e l'`effort` della chat (di norma Opus o Fable al massimo), oppure `fork`; mai `cercatore` né Sonnet o Haiku: lo ferma l'hook `aiutanti.py`.

## Fonti
- Prima le fonti ufficiali (documentazione, blog o pagina prezzi del servizio), con la data della pagina. Due fonti in disaccordo: lo dico.
- Nella ricerca il mese e l'anno di oggi (es. «limiti gratuiti Firestore novembre 2026») e le uscite recenti (modelli nuovi, ultime versioni): un risultato vecchio non basta.
- A Mario: il link da aprire intero e cliccabile (mai in un riquadro di codice; un link da copiare sì, in un riquadro), la data dei dati e cosa dice in una riga. Quello che è stima lo chiamo stima.

## Privacy
- Le domande escono verso un servizio esterno: mai nomi di ospiti, colleghi o clienti, chiavi, password, indirizzi interni o dati veri del progetto. Domande generiche («limiti gratuiti Firestore 2026»), mai dati.

## Costo e rischio
- Context7: gratis con una quota al mese; finita, risponde «Monthly quota exceeded» fino al mese dopo (una chiave gratuita alza la quota: si salva solo col modulo sicuro, mai nel repo). Parallel Search senza chiave: gratis, con limiti di uso più bassi; una chiave (account Parallel) serve solo per limiti alti e non va mai nel repo.
