# C4 · Progetto Mod Claude privato (Mario 12/12 «2»)
Parole di Mario: «Cosa significa pubblicare sforzo nel negozio delle mod? … No, è solo mio privato. Giusto?» → scelta «2» (privato, prima sistemo chi legge senza chiave).

## Fatti (controllati 12/12)
- Repo `Kur0ChanX/Skill-Pannello-Claude` pubblico (`gh api repos/...` → private false). Dentro: docs/MESSAGGI-MARIO.md, archivio/ (foto), nomi dei progetti. Nessuna password.
- Leggono senza chiave: pannello Sessioni (`sessioni/hooks/register.tsx:196`, aggiornamento da solo: con 404 resta la sua versione, non si rompe); sveglia notturna della chat del kit (docs/per-il-kit/LEGGIMI.md via raw).
- `tools/scegli-giro.py` e `.claude/conta-minuti.py` usano `gh api`: vanno anche da privato.
- Da privato i minuti di GitHub Actions contano nel tetto di 2000 al mese (oggi `"giro": "locale"`: quasi zero).
- Non verificato: se un ambiente può avere due chiavi per raw.githubusercontent.com (quella del kit c'è già negli ambienti dei progetti).

## Strade
1. Tutto privato + chiave di sola lettura (solo questo repo) nell'ambiente della chat del kit → la sveglia legge ancora. Il pannello smette di aggiornarsi da solo finché non trovo un'altra via.
2. Due cassetti: privato per il lavoro + piccolo repo pubblico «vetrina» con solo codice delle mod e note per il kit, copiato da GitHub a ogni salvataggio di quelle cartelle. Non si rompe niente; serve una chiave in GitHub (scrive solo nella vetrina).

## Punto esatto
Domanda 🛑 a Mario: strada 1 o 2. Poi: passi a mano per cambiare visibilità (Settings → General → Danger Zone → Change visibility).

## 12/12 dopo
Mario: «A me serve un posto dove io possa accedere da qualsiasi tipo di account mio.» → strada 3: privato + l'altro account GitHub invitato come collaboratore (la chat del kit legge col suo collegamento GitHub, niente chiavi). Prossimo passo: nome utente GitHub dell'altro account, poi passi a mano: invito (Settings → Collaborators), accetta dall'altro account, prova di lettura dalla chat del kit, SOLO dopo cambio di visibilità.
Mario: «hanno tutte e 2 gli account lo stesso git hub» → niente collaboratore. Ordine: 1) la chat del kit cambia la sveglia: legge Kur0ChanX/Skill-Pannello-Claude come progetto GitHub (non raw), prova + foto; 2) Mario cambia visibilità (Settings → General → Danger Zone → Change repository visibility → Make private); 3) io controllo private=true e che qui tutto funzioni. Pannello Sessioni: smette di aggiornarsi da solo (resta la sua versione).

## 19/12 · CHIUSO (check generale)
Superato da C17: la casa del kit è questo repo, pubblico e senza chiavi (risposte di Mario B26 = 1 del 15/12, B340 = 2 e B341 = 1 del 18/12; piano C17, punto 1 «LA CASA»). Il repo resta pubblico: il passo «Make private» scritto qui sopra NON si fa.
