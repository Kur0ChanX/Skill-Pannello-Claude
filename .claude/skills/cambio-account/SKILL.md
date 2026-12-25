---
name: cambio-account
description: "Usala quando Mario scrive «cambio account» o il limite settimanale sta per finire: tutto su GitHub, e la chat riparte nell'altro account dal file del lavoro, senza testi da copiare. Regola bloccata 🔒."
---

# 🔒 Cambio account e salvataggio

Regola bloccata: non la cambio, ammorbidisco o tolgo senza il consenso esplicito di Mario.
Mario ha più account Claude; il lavoro vive su GitHub, mai solo nel contenitore. Niente testi da copiare: la chat nell'altro account riparte dal file del lavoro (skill `compattazione`, «Chat nuova nella stessa catena»).

## Quando
- Mario scrive «cambio account», oppure il limite settimanale sta per finire.
- L'avviso `get_session` → `rate_limit_info.status` = `allowed_warning` NON è una percentuale (visto già al 51%): da solo non fa partire il cambio. La percentuale vera è in **Utilizzo**, e la leggo anch'io nel **cerchietto in alto delle sue foto e dei suoi video** (il numero accanto al titolo della chat, uguale in tutte le chat; può ballare di 1): a ogni foto lo guardo. Da 80: una riga in «⚠️ ATTENZIONE» col numero, l'ora della foto e quando riparte (`get_session`, `seven_day`), una volta sola. Da 90: anche la scelta, finire qui o cambiare account; decide Mario, e intanto salvo dopo ogni pezzo.
- Il limite riparte fra poche ore: resto qui, niente cambio (Mario 21/12: «non passo nessun account perché alle 7 di stasera ho ancora l'8%»). Se avanza tanto e sta per ripartire, lo dico e propongo il lavoro pesante già in lista (Mario 13/12 e 21/12).

## Passi
1. Tutto su GitHub: commit e push fino a `git rev-parse HEAD` = `origin/<ramo>`; nel file del lavoro `docs/lavori-in-corso/<C>.md` il punto esatto e il prossimo passo (`tools/lavoro.py punto`) e le parole di Mario non ancora scritte. Anche un solo controllo falso: mi fermo e scrivo a Mario.
2. La chat nuova NON la apro io: nascerebbe nell'account senza token.
3. Titolo di questa chat col segno «chiusa» della sua catena: `<icona> <segno chiusa> <Nome> r<N> · <cosa ha fatto>` (es. «<icona> 🔴 <SIGLA> Main r27 · cambio account»; skill `compattazione` «Titoli»). Le righe di «## 0. Aspetta Mario» in `docs/DA-FARE.md` restano.
4. A Mario, nell'ultimo messaggio, i passi: aprire https://claude.ai/code con l'altro account, sul repo esatto del `CLAUDE.md` (dove il kit non sta su `main`, anche il ramo di lavoro del `CLAUDE.md`, es. `claude/kit-ramo-definitivo`), e scrivere solo il nome della chat (es. «Casa del Kit»): riparte da sola dal punto esatto. Una riga per ogni chat da riprendere.
5. Una riga a Mario: i suoi passi una tantum (Preferenze nel profilo, Parallel nella chat) sono in `docs/kit-progetto/CAMBIO-ACCOUNT.md`. Quale account per quale servizio: rubrica `docs/ACCOUNT.md` (mai password); passi a mano coi pulsanti esatti: la `docs/GUIDA-<servizio>.md` che c'è, sennò `docs/GUIDE-GIUSTE.md` (skill `domande`).
- Un solo account attivo per progetto alla volta; tutti i progetti passano insieme. Le versioni continuano: la chat nuova prende «r<N>» + 1.

## Salvataggio automatico
- Il salvataggio continuo lo fa l'hook `.claude/hooks/scorta.py` (zero token): l'ultimo messaggio di Mario in `docs/ULTIMO-MESSAGGIO.md` e gli ultimi 40 in `docs/MESSAGGI-MARIO.md` (chat parallela: `docs/ULTIMO-MESSAGGIO-PARALLELA.md` e `docs/MESSAGGI-MARIO-PARALLELA.md`, C291) e il lavoro nel ramo `scorta-<ruolo>-<AAAAMMGG>-<id sessione>/<ramo>`, una scorta per sessione (C352). Non fa partire le prove (prova `python3 -I tools/test-scorta.py`).
- Il lavoro finito è già su GitHub (push dopo ogni pezzo, `REGOLE.md`): la scorta copre solo quello a metà. Alla soglia vale la Compattazione Ynoy: la chat si riassume e continua.

## Token finiti di colpo
- Mario apre la chat nell'altro account e scrive il nome della chat, come al passo 4.
- La chat nuova fa la «Chat nuova nella stessa catena» della skill `compattazione`: prima `python3 -I .claude/hooks/ponte-riassunto.py erede <catena>` (segnala anche le scorte con lavoro non unito), poi l'avvio. Scorta della chat di prima → `git diff --stat HEAD <scorta>`, `git merge` normale della scorta di quella catena (mai quella di un'altra chat), push; legge il suo `docs/ULTIMO-MESSAGGIO….md`: un messaggio di Mario mai arrivato in chat lo dice e lo esegue.
