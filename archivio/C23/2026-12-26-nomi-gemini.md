# C23 · I nomi nuovi dei motori Gemini · letto il 26/12/2026

La regola di oggi (skill `ricerca-aggiornata`, riga «Gemini nei progetti», Mario 21/12) dice «solo il livello Flash, mai Pro né Lite». Nella famiglia Gemini 4 Google non usa più quei nomi.

| Livello della regola | Motore di oggi | Pensiero | Prezzo entrata / uscita, 1 milione di token | Quota gratuita |
|---|---|---|---|---|
| Pro (mai) | Gemini Carbon `gemini-4-carbon`, Gemini Neon `gemini-4-neon` | da `low`; di serie `medium` e `high` | $4 / $20 · $3 / $15 | no |
| Flash (sì) | Gemini Helium `gemini-helium` | `minimal`, `low`, … ; di serie `high` | $1,50 / $7,50 | sì |
| Flash, di prima | Gemini Hydrogen `gemini-4-hydrogen`, `gemini-3.8-flash` | da `low`; di serie `high` e `medium` | $1,50 / $7,50 · $0,75 / $3,75 fino al 31/12/2026, poi $1,50 / $7,50 | sì |
| Lite (mai per foto, audio, traduzioni) | `gemini-3.5-flash-lite` | `minimal` di serie | $0,30 / $2,50 | sì |

Google consiglia Helium a chi usa `gemini-4-hydrogen`, `gemini-3.8-flash`, `gemini-3.6-flash`, `gemini-3-flash-preview`.

## Cosa può far male a un'app
1. Dal 01/12/2026 chi chiama `gemini-2.5-flash` riceve `gemini-3.5-flash-lite` senza errore: un'app ferma a quel nome lavora già col Lite, che la regola vieta per foto, audio e traduzioni. `gemini-2.5-pro` va a `gemini-3.8-flash`.
2. Il pensiero di serie di Helium e Hydrogen è `high`: se l'app non lo scrive, pensa al massimo (la regola vuole basso).
3. Quota gratuita misurata da una fonte NON ufficiale il 19/12/2026: 20 richieste al giorno per motore (Helium, Hydrogen, 3.8 Flash), 500 per i Lite. Google non pubblica il numero: si legge in AI Studio, pagina «Rate limit».

## Fonti (lette il 26/12/2026)
- https://aistudio.google.com/docs/models · https://aistudio.google.com/docs/choosing-a-model · https://aistudio.google.com/docs/models/gemini-helium · https://aistudio.google.com/docs/thinking · https://aistudio.google.com/docs/pricing
- https://ai.google.dev/gemini-api/docs/changelog (1 dicembre 2026)
- non ufficiale: https://tadadakcode.com/posts/gemini-api-free-tier-limits (19/12/2026)

NON verificato: quale nome usano oggi le app di Mario (i loro progetti da qui non si leggono).
