# 22 · Il kit progettato da zero (seconda opinione indipendente)

Stato: PRIMA VERSIONE. La sezione 1 è scritta PRIMA di aprire `.claude/hooks/` e `.claude/settings.json` (come chiede l'incarico). Sezioni 2-3 in arrivo.

## 1. Il mio progetto, da zero (scritto alla cieca)

Idea guida: **ogni regola sta nel posto che costa meno fra quelli che la fanno rispettare davvero**. Dal meno caro al più caro:

| Strato | Cosa ci metto | Costo | Perché lì |
|---|---|---|---|
| A. `permissions.deny` | forme semplici dei comandi vietati (`git push --force`, `reset --hard`, `clean -fd`, `rm -rf`, `kill`…), `add_repo` | 0 processi, 0 token | lo applica il motore, non può rompersi |
| B. GitHub (regole del ramo + azioni) | niente push forzati e niente cancellazioni di rami lato server; giro completo obbligatorio per unire su `main`; pulizia notturna; tetti di grandezza dei testi; prove degli hook | 0 token in chat | è l'unica guardia che vale anche se il contenitore è rotto |
| C. UNA guardia `PreToolUse` (solo Bash) | comandi composti che il deny non vede; funzione pura, senza stato, **chiusa se si rompe** (nega se non legge l'ingresso), tabella di casi provati | 1 processo per comando Bash, 0 token quando lascia passare | è il solo controllo che deve bloccare |
| D. UN processo per evento (smistatore) | `SessionStart`: avvio (ramo, scorte, kit, consegne) → UN messaggio; `UserPromptSubmit`: registro delle parole di Mario, al più UNA riga; `Stop`: salva da solo (commit+push di scorta), blocca solo se non riesce; dopo gli strumenti: solo lavori muti in sottofondo | 1 processo per evento, messaggi col contagocce | l'ordine fra i controlli è scritto nel codice, non lasciato al caso; un solo avvio di Python |
| E. Mod (dentro il motore, zero token) | tutto ciò che è misura e interfaccia: contatore dei token e soglia dell'handoff (`session.measure`, `$.session.usage`), titolo e colore, «Aspettano te», sforzo, compattazione (`session.compact`) | 0 processi, 0 token | vede ogni passo senza costare; ma una mod che fallisce «viene saltata» (tipi, riga 5824-5829: *a guard fails open unless… `.catch`*) e può non essere installata → **mai l'unica guardia** |
| F. Skill | procedure lunghe (consegne, PR, domande, foto) | token solo quando serve | |
| G. Testo sempre caricato | solo ciò che nessuna macchina controlla: come parlo, occhio critico, quando mi fermo. Ogni riga dice il suo padrone: «→ skill X» o «(hook Y)» | pagato a ogni richiesta: tetto ~2.500 token | |

Regole del progetto:
1. **Sistema prima di chiedere**: lavoro non salvato → lo salva l'hook; ramo sbagliato → lo cambia l'avvio. Il modello lo viene a sapere solo se la riparazione fallisce.
2. **Un messaggio al modello è l'eccezione**: ogni controllo ha un tetto (es. 1 avviso per sessione, poi ripete solo se la cosa peggiora) e una lunghezza massima (2 righe; il «come» sta nella skill).
3. **Un blocco è l'ultima risorsa**: solo guardia (C) e `Stop` quando il salvataggio automatico fallisce; mai due blocchi di fila sullo stesso motivo (fusibile: al secondo lascia passare e scrive nel registro).
4. **Stato condiviso in un posto solo**: `~/.claude/kit-stato/<sessione>.json`, scritto da una sola libreria (scrittura atomica), fuori da git. Ogni controllo ha la sua chiave: contatori, ultimo avviso, fusibile.
5. **Ogni controllo ha un fusibile**: tempo massimo, «rotto = muto» per tutti tranne la guardia («rotta = chiusa»), e un interruttore unico per spegnerne uno senza toccare il codice.
6. **Registro dei controlli** (un file JSON): regola → padrone (deny / azione / hook / mod / skill / testo) → prova → fusibile. Una prova fallisce se un hook dei settings non ha la sua riga o la sua prova, o se una regola 🔒 non ha padrone.
7. **Bilancio**: ogni controllo scrive una riga in un registro locale (durata, byte mandati al modello, bloccato sì/no). Senza misura non si sa chi costa.

Numeri che mi aspetto dal mio progetto: ~10 controlli, 5 punti d'ingresso (uno per evento usato), 1 libreria comune, 1 file di stato, 1 mod. In una sessione tranquilla: 1 messaggio all'avvio, 0 nei turni normali, 0 blocchi.
