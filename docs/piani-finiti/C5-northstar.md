# C5 · Skill Northstar dell'amico (12/12)
Mario: «un amico peogrammatore mi ha detto di guardare le sue skill che se mi servono di usarle eccole https://github.com/Memnoc/northstar» · «fammi sapere cosa ne pensi».
- Letto solo il README (ramo main, 23,8 KB): 26 skill per lavoro di squadra (intake, adr, to-spec, to-tickets, implement, crosscheck, harden, debug, terse, mentori fullstack/Rust/C…), installazione con install.sh in ~/.claude/skills. File delle skill NON letti.
- Parere: fatte bene, ma quasi tutte doppioni del kit (domande, nuova-funzione, fable-opus, pr) → regole in conflitto e token a ogni chat. Idee buone: debug (niente ipotesi senza una prova che può andare rossa), crosscheck (la revisione legge la specifica, non solo il codice), harden (ogni storia d'uso provata sul sistema montato). Domanda a Mario: 1 idee nel kit · 2 prova di 2 skill · 3 niente.
- C4: Mario «non ha token l'altro account» → letto come: la chat del kit non ha accesso a GitHub. Rimedio: collegare GitHub sull'altro account (claude.ai/connect-github).

## 12/12 23:51
- Mario: «insegnante non mi serve dimmi se le altre 2 nello specifico sono scritte meglio anche se doppioni magari le sue funzionano meglio poi guarda cosa mi rispondi alla fine».
- Letto come: confronto riga per riga delle skill buone (debug, crosscheck, harden) con le nostre regole; se le sue sono migliori si prendono.

## 13/12 00:26
- Mario: «solo se migliorano senza consumare troppi token» → scelta di conseguenza: al kit la skill debug (costo: una riga per chat) + 2 righe (pr, nuova-funzione); niente aiutanti. Scritto come punto 6 in `docs/per-il-kit/LEGGIMI.md`, la chat del kit lo legge alla sua sveglia di stanotte (programmata alle 01:37).
- Punto esatto: fatto e salvato. Prossimo passo: al risveglio guardare se il kit l'ha applicato (risposta nella casella o versione del kit nuova).

## 19/12 · CHIUSO (check generale)
Fatto: la skill `debug` presa da Northstar è nel kit (`.claude/skills/debug/SKILL.md`). Niente altro da fare.
