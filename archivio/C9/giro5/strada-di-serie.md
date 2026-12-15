# Strada «Solo di serie» · 15/12/2026
Lente: usare solo funzioni già pronte di Claude Code e GitHub; codice su misura solo dove non c'è niente (e lo dico). Pagine ufficiali lette il 15/12/2026 (indirizzi accanto). «DUBBIO» = non verificato.

## 1. L'idea in 5 righe
1. Il lavoro vive nei **Projects** di Claude Code (una chat «coordinatrice» che apre un filo per ogni compito, ognuno una sessione cloud corta col suo ramo e la sua richiesta di unione, PR). Niente chat lunga per progetto.
2. Lo stato che conta sta su **GitHub** (codice, PR, issue = elenco dei lavori e delle decisioni), l'unico posto che vedono tutti e due gli account.
3. Le regole comuni stanno in **un plugin privato** (pacchetto di skill) in un repo GitHub, acceso su entrambi gli account con «Sync automatically»; le regole di un'app nel suo `CLAUDE.md` corto e in `.claude/rules` con `paths:`.
4. «Fatto» lo decide **GitHub**, non Claude: prove obbligatorie sul ramo protetto, auto-fix che ripara le prove rosse, unione automatica solo col verde.
5. Zero hook fatti in casa: le guardie sono modalità auto, protezione dei rami, segreti di rete fuori dalla macchina, e `claude plugin eval` per tenere solo le regole che servono.

## 2. Architettura
**Dove vive lo stato**
| cosa | dove (di serie) | fonte |
|---|---|---|
| codice, lavori a metà | ramo `claude/…` spinto spesso (la sandbox di un filo può ripartire da zero: «ask Claude to commit and push work in progress») | code.claude.com/docs/en/claude-projects.md (Limitations) |
| decisioni, preferenze, trappole | memoria del Project (`MEMORY.md`, letta da ogni filo) + issue GitHub con etichetta `decisione` (vista dai 2 account) | claude-projects.md (Give a project standing context) |
| richieste e domande aperte | issue GitHub; pannello «Waiting on you» del Project | claude-projects.md (Overview) |
| regole comuni | plugin privato su GitHub, «Sync automatically» | claude.com/docs/plugins/overview; code.claude.com/docs/en/plugins/install.md |
| regole di un'app | `CLAUDE.md` (sotto 200 righe) + `.claude/rules/*.md` con `paths:` | code.claude.com/docs/en/memory.md |
| chiavi | «network secrets» dell'ambiente: la chiave resta fuori dalla macchina, la aggiunge il proxy | code.claude.com/docs/en/cloud-environments.md |

**Chi fa cosa**
- *Funzioni di serie*: Project (smista, apre fili in parallelo, riprende da solo quando il limite si azzera); compiti programmati (inneschi a orario, evento GitHub su PR/issue/release, chiamata API `/fire` con testo) (code.claude.com/docs/en/routines.md); auto-fix delle PR (prove rosse e commenti) (code.claude.com/docs/en/claude-code-on-the-web.md); unione automatica e protezione dei rami di GitHub (docs.github.com, «Automatically merging a pull request»).
- *Aiutanti* (sotto-agenti): solo 2, dichiarati nel plugin: «cercatore» (Sonnet, sola lettura) e «verificatore» (lancia prove e app, `memory: project`) (code.claude.com/docs/en/sub-agents.md).
- *Chat*: la coordinatrice parla con Mario; i fili lavorano e scrivono il riassunto nella PR.
- *Codice su misura (nient'altro esiste)*: le prove dell'app (unità + una prova end-to-end, cioè che apre l'app vera nel browser) in GitHub Actions; i casi `evals/` del plugin; il collegamento «allarme → `/fire`». Fine.

**Come le regole arrivano a 7 progetti e 2 account**: un solo repo `plugin-mario` (marketplace privato). Su claude.ai/customize/plugins di A e di B: «Add marketplace» + «Sync automatically». Ogni sessione nuova lo carica. Le istruzioni del Project (max 16.000 caratteri) restano di 10 righe: «segui la skill `modo-di-lavorare`».
**Telefono**: app Claude, scheda Code → Projects (disponibili su mobile, claude-projects.md, Limitations). Dettare nella chat del Project. Approvare l'aspetto su GitHub mobile (review «Approve» sulla PR con foto). Domande = filo in «Waiting on you» o commento su issue con @menzione. DUBBIO: notifiche push dei fili cloud sul telefono: la pagina le promette solo per l'app desktop e per Remote Control (code.claude.com/docs/en/mobile.md); quindi uso le notifiche di GitHub mobile.
**2 account, contraddico l'abitudine**: A lavora; un filo fermo al limite «waits and continues on its own when the limit resets» (claude-projects.md, Usage). B solo per l'urgenza: i Projects non si condividono («A project belongs to one user»).

## 3. I 10 scenari
| # | cosa succede, passo per passo |
|---|---|
| S1 | Mario detta tutto nella chat del Project. La coordinatrice divide: 5 fili nuovi o passa il pezzo al filo già attivo su quella zona («passes it to the thread already working in that area»). Il lavoro in corso non si ferma. Istruzione fissa: «parti senza chiedermi conferma». Ogni filo apre la sua PR in bozza. |
| S2 | Limite di A finito: il filo aspetta e riparte da solo all'azzeramento (impostazione di serie). Se è urgente: Mario apre il Project di B, incolla il link della issue; il filo di B clona il ramo `claude/…` già spinto e continua. Niente passaggio di consegne scritto a mano: il riassunto è nella PR. |
| S3 | Il filo apre la PR con foto/video prima-dopo e (DUBBIO, dipende dall'hosting) un'anteprima viva; etichetta `aspetto`; unione automatica accesa. Mario dorme: gli altri fili vanno avanti. Al mattino tocca «Approve» su GitHub mobile: GitHub unisce da solo col verde. |
| S4 | L'allarme dell'hosting chiama `/fire` del compito «guasto» col testo dell'errore. Parte una sessione nuova: legge i log, scrive una prova che riproduce il guasto, apre PR con la correzione e una issue. Unione da sola solo se la regola pre-approvata «revert dell'ultimo rilascio» basta; altrimenti aspetta Mario. DUBBIO: che l'allarme sappia mandare l'intestazione col token. |
| S5 | Si cambia un file nel repo `plugin-mario` (PR + eval). Unita: i 2 account la ricevono da soli («Sync automatically»); vale dalla sessione nuova. Se è di una sola app: `.claude/rules/x.md` con `paths:`. |
| S6 | Ogni regola ha un caso in `evals/`. `claude plugin eval` gira CON e SENZA plugin e dà Δ (differenza). Δ ≤ 0 o costo alto: PR che la toglie; il revert si propaga come in S5. |
| S7 | Non può succedere in silenzio: senza prove verdi la PR non si unisce (ramo protetto, «Require status checks»). Se l'errore sfugge: la sentinella notturna (compito a orario) apre l'app vera, trova il guasto, apre issue; regola: ogni correzione porta la sua prova end-to-end nuova. |
| S8 | Prima di chiedere, il filo cerca: memoria del Project + `gh search issues label:decisione` su tutti i repo. Trovata: applica e cita il link. Le decisioni le scrive la coordinatrice come issue chiusa, una riga. |
| S9 | Si cambia il modello dei fili in Project settings > General. Si rigira `claude plugin eval`: le regole che il modello nuovo non richiede più (Δ ≈ 0) si tolgono. |
| S10 | Raro per costruzione: un filo = un compito. Se capita: il riassunto automatico tiene `CLAUDE.md` e le skill usate (code.claude.com/docs/en/context-window.md); il lavoro è già spinto e la decisione è nella memoria del Project. Lavoro delicato: la coordinatrice apre un filo nuovo dal ramo invece di continuare quello pieno. |

## 4. Costi e risparmi (tutto stima, conti da `numeri.md` e `misura-base.md`)
- Riassunti: 11 in ~19 ore (14/12 13:16 → 15/12 08:08) × 1,2-1,7 $ = **13-19 $ ogni ~19 ore** (stima). Fili corti → quasi zero.
- Lettura della cache = 57,1% della spesa della chat; ingresso medio 211.701 token a passo. Se i fili stanno sui ~100-150k (stima): lettura −30/−50% → **−17/−29% della chat** (0,571 × 0,3…0,5).
- Riti e blocchi degli hook: 9,0% (14,83 $) solo rito, tetto 20,4% (33,49 $) dopo i blocchi, su 3 giorni → spariscono senza hook (stima; i due si sovrappongono).
- Fable «max» su passi meccanici: 24,36 $ (14% della chat) → modello dei fili fissato in Project settings.
- Costo nuovo: ogni filo riparte da ~60k di piattaforma; a listino ~0,38 $ a partenza (generico Opus, numeri §6). 20 fili al giorno ≈ **7,6 $/giorno** (stima). Più i token della coordinatrice (non misurati: DUBBIO).
- Totale stimato: chat principale **−25/−45%** (le voci si sovrappongono, per questo non le sommo).
- Attenzione: «vai avanti» = 24% dei messaggi → ~0 con «parti senza chiedere» + modalità auto (stima). Domande inutili 54% (42-64%): le 4 categorie ammesse scritte nelle istruzioni.
- Manutenzione: 40 hook + 12 skill (130.339 caratteri) → 1 plugin con ~4 skill corte + eval.

## 5. Cosa la farebbe fallire, e la prova più piccola
| rischio | prova entro 1 ora |
|---|---|
| **Projects non attivi** sui piani personali («rolling out gradually … join the waitlist», claude-projects.md) | aprire claude.ai/code in A e in B e cercare «Projects». 2 minuti. Se manca: stessa strada con sessioni cloud singole + compiti programmati su issue (perde la coordinatrice). |
| I fili dei Projects **non eseguono gli hook del repo** né i permessi del repo (claude-projects.md, tabella) | non è un rischio per questa strada (zero hook), lo è per chi ne dipende. |
| Hook e skill del **plugin d'account** non arrivano nel cloud (NON DOC. in fatti-piattaforma) | repo privato con un plugin: 1 skill + 1 hook SessionStart che scrive `/tmp/prova-hook`. Accenderlo su A, aprire una sessione cloud nuova: `ls /tmp/prova-hook` e `claude plugin list` (deve dire `@synced`). |
| **Unione automatica e protezione su repo privati** richiedono GitHub Pro (docs.github.com «Automatically merging a pull request»: solo repo pubblici col piano Free) | leggere il piano GitHub attuale; prezzo da verificare sul sito, non lo scrivo. |
| La modalità auto lascia passare un'azione distruttiva | in un repo di prova: chiedere a un filo un push forzato su `main` protetto; atteso: GitHub rifiuta. |
| Gli eval costano troppo | `claude plugin eval . --runs 1 --ablation none` su 2 casi nel contenitore: leggere la colonna COST. |

## 6. Tre idee fuori dagli schemi
1. **Issue come microfono**: Mario detta una issue su GitHub mobile; il compito programmato con innesco «Issue opened» la prende, lavora e risponde nella issue. Non serve aprire Claude, e funziona uguale da A e da B (un solo account tiene l'innesco acceso, per non lavorare due volte).
2. **Regole a scadenza**: ogni regola nasce con il suo eval; un compito mensile rigira tutti gli eval e apre da solo una PR che **cancella** le regole con Δ ≤ 0. Il sistema dimagrisce da solo invece di crescere.
3. **Lezione nella PR**: ogni PR finisce con «3 parole nuove» spiegate semplici e un link alla riga cambiata; una volta a settimana un compito programmato raccoglie le parole in una issue «cosa hai imparato». Mario impara dal lavoro vero, senza chiederlo in chat.
