# C8 · Risparmio di token senza perdere lucidità (13/12/2026)

## Parole di Mario
- 13/12 19:2x (risposta a B10): «2 devi migliorarla parecchio per farmi risparmiare token senza perdere pensiero o ragionamento o luccidità , la compattazione può migliorare???»
- Vincolo: niente meno ragionamento sul lavoro vero. Si toglie solo lo spreco.

## Dove vanno i token (misure di C6, una chat, 13/12)
| Voce | Quanto | Fonte |
|---|---|---|
| Pause oltre l'ora a chat piena: memoria riscritta tutta | ~1/5 della spesa (4 volte, 10,4 $ in 22 ore) | 19-1 |
| Fine turno respinti dagli hook | ~12% | voce 2 (A e B fatte 13/12) |
| Strumento Artifact sempre caricato, quasi mai usato | 17k token, 23% del contesto iniziale, riletto a ogni passo | 18-5 |
| Dopo il riassunto, memoria veloce persa 2 volte su 4 | 2,1 $ in 22 ore | 19-5 |
| Livello di ragionamento (Sforzo di oggi) | al massimo 4% | 12-1 |

## Scoperta (manuale, code.claude.com/docs/en/settings-reference «idleCompaction», letto 13/12)
- Il riassunto da fermo gira solo nel terminale, in VS Code e nell'app desktop sul proprio PC. **Nelle sessioni in cloud no.** Per questo `"da_fermo": true` di `.claude/riassunto.json` non ha mai salvato una pausa (19-1). Errore E17.
- Una mod può lanciare un comando con la barra: `$.command.run({ command: "compact" })` («queued and run once the session is idle») e ha i timer (`$.clock.after`). Tipi: skill plugin-authoring, `types/claude-code.d.ts` righe 4384-4408 e 4963-5000.

## Piano (Opus basta: le misure ci sono già; Fable non serve)
1. **Riassunto da fermo fatto dalla mod Sforzo** (0.9.0): a fine turno, chat ≥ 200k → timer di ~55 minuti; se nel frattempo non arriva un messaggio e la memoria è ancora viva (meno di 58 minuti dall'ultima richiesta), lancia «/compact». Messaggio nuovo → timer cancellato. Prima la prova rossa nel banco, poi la prova dal vivo (il contenitore resta sveglio un'ora?).
2. **Conto vero in `/sforzo conto`**: costo per messaggio in unità (letti × 0,1 + scritti × 2 + uscita × 5, 12-1) e risparmio dei riassunti da fermo. Serve anche a C7.
3. **Memoria veloce dopo il riassunto** (19-5): prova con gli stessi strumenti caricati dall'avvio.
4. **Artifact sempre caricato** (18-5): cercare un modo di caricarlo solo quando serve, senza bloccare la pagina «Da fare».
5. **Fine turno respinti**: conto del 14-15/12 contro i 35 del 13/12 (già in programma).

## Punto esatto
- 13/12 19:41: passo 1 fatto, Sforzo 0.9.0: chat ≥ 200k a fine turno → dopo 50 minuti senza messaggi «/compact» (solo copia attiva, memoria di 1 ora ancora viva, mai con memoria da 5 minuti); `/sforzo fermo` (stato), `fermo spento|acceso`. Prova rossa (import), poi 57/57, tsc 0, validate ok. Copia viva aggiornata: si accende a fine turno.
- 13/12 19:55: Mario «vai avanti col conto vero dei token» → passo 2 fatto, Sforzo 0.9.1: spesa vera dal motore (`$.session.usage()`: `cost.usd` come /cost, `rateLimits` 5 ore e settimana), per turno e per giorno; `/sforzo conto` dice oggi, media, turno più caro, turni dopo una pausa oltre l'ora, giorno prima, limiti, riassunti da fermo. Prova rossa, poi 60/60, tsc 0, validate ok. Copia viva aggiornata. Nota: `$.session.usage()` dà anche i limiti dell'account → voce 5 del resoconto quasi gratis.
- Prossimo: prova dal vivo (prima pausa oltre 50 minuti con chat ≥ 200k: nel registro un «/compact» da plugin e `/sforzo fermo` con fatti 1; se il contenitore dorme e il timer arriva tardi, esito «scaduta»). Poi passo 2 (conto vero).
