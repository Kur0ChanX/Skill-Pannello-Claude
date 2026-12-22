# Proposta da RVC (chat NZXT r27, collaudo di Fable H2 del codice del riassunto, 21/12; testo intero in RVC: docs/lavori-in-corso/C575-chat-senza-consegne.md, commit dca1f8f5c0)
Stato: ROSSA (hook del kit): serve il sì di Mario in questa chat. I punti 1 e 4 (tools/quiz-riassunto.py) NON sono del kit: li corregge RVC. Il punto 3 nomina handoff-check.py, tolto col Kit 87: lo stesso testo oggi sta in soglia-riassunto.py (T_P2).

1. .claude/hooks/ponte-riassunto.py, `main`, ramo `chiusa_da` (E503): una chat che la tabella «## Catene» dà per chiusa, dopo il riassunto non riceve niente del ponte, neanche le ultime parole dell'utente. Se la tabella sbaglia, la chat viva perde ponte e quiz. Proposta: alla chat «chiusa» almeno la parte A senza titolo, contatore e quiz (la riga «ULTIMA RICHIESTA VERA»).
2. .claude/hooks/soglia-riassunto.py, T_P2: «fra circa 30k token la chat si riassume da sola» a 270k è vero solo se il riassunto scatta a 300k; get_session della NZXT (21/12 19:10) dà autocompact_state.threshold 345000 con finestra 395000. Proposta: «fra 30 e 75k token» (o la soglia letta, se si può leggere).
Prova da fare prima: rossa→verde in tools/test-ponte-riassunto.py e tools/test-soglia-riassunto.py.

PRONTA (22/12): patch accanto (`.patch`). Punto 1: la chat «chiusa» riceve anche l'ultima richiesta dell'utente e il comando per il ponte intero, senza quiz né contatore. Punto 2: «fra 30 e 75k token» (la soglia vera l'hook non la può leggere). `tools/test-ponte-riassunto.py` e `tools/test-soglia-riassunto.py`: rosse prima, verdi dopo.
