# Cosa del kit funziona nella casa e negli altri progetti no, in silenzio (28/12/2026)

**Fermare il Kit 144? NO.** Non ho trovato niente nato col 144 che lo debba fermare. Un difetto vero (il n. 1), vecchio, con una
correzione di due righe provata in copia. Gli altri sono piccoli.

Come: copie di bef8200c. QUI = la casa. LÀ = progetto finto con le copie del kit. UNICO = progetto finto col contenitore unico, fatto col
pacco 144 costruito qui. Stesso ingresso, uscite a confronto. Dopo bef8200c hook, strumenti e casa/ non sono cambiati (visto a 51ac5d07).
## 1 · Il cancello del «fatto» è spento dove le prove non hanno un nome noto (PROVATO)
Cos'è: l'hook che ferma «✅ FATTO, funziona» se il codice è cambiato dopo l'ultima prova.

| Caso (codice cambiato, «FATTO … funziona», nessuna prova lanciata) | Uscita |
|---|---|
| QUI | 2, ferma: «è cambiato dopo l'ultima prova riuscita» |
| LÀ e UNICO, nessuna prova nota (UNICO anche con `.claude/zone-codice.txt`) | 0, muto |
| UNICO, con `"prove": ["node gioco/test/*.js"]` scritto in `.claude/progetto.json` | **0, muto lo stesso** |
| UNICO, cartella `tests/` in radice, oppure zone + una prova accanto al codice | 2, ferma |

- Causa: `ha_prove` (`.claude/hooks/cancello-fatto.py:114`) non guarda la voce `"prove"`, che pure serve a dire «queste sono le mie prove».
  Quell'esempio è preso dal messaggio dell'hook stesso (riga 318), che però in quel progetto non esce mai.
- Voluto a metà: «progetto senza prove note: silenzio» è scritto (riga 13). Il caso con la voce scritta no: lì il progetto le ha dichiarate.
- Chi se ne accorge: nessuno. In casa è già successo (E106, muto dal 25/12 alle 03:15, trovato solo da un giro intero).
- Anche: nessun testo che viaggia dice di creare `zone-codice.txt` (cercato in REGOLE, skill, PRIMO-MESSAGGIO, modelli: zero righe).
- Correzione: in testa a `ha_prove`, `if prove_mie(): return True`. Provata in copia: voce e nessuna prova → 2; prova lanciata → 0;
  solo README → 0; «non provato» → 0; senza voce → 0 come oggi. `test-cancello-fatto.py`: 103 controlli verdi.
- Danno possibile: senza zone conta ogni file fuori da docs/, .claude/, .md e .txt. Provato: ferma anche per il solo `.gitignore`.
  Tocca solo chi ha scritto la voce, e lo stesso succede già oggi a chi ha `tests/`.
- DUBBIO: quanti progetti veri sono in questo caso non lo so (non leggo altri repo). Da chiedere a ogni progetto: ha `"prove"`? ha `test/`?
## 2 · File di servizio di Python salvati su GitHub (PROVATO, solo nei progetti senza contenitore unico)
- QUI `pulizia-kit.py` non ne nomina. LÀ li propone a Mario come «ORFANO .claude/hooks/__pycache__/…pyc»; `fine-turno.py` dice «lavoro non
  salvato: 16 file», molti sono questi; ne finiscono anche nella scorta (qui su un GitHub finto, locale). UNICO: niente, li copre `casa/guscio/attiva.py:243`.
- Causa: la riga `__pycache__/` in `.gitignore` la chiede solo un passo a mano (`docs/kit-progetto/PRIMO-MESSAGGIO.md:52`).
- Chi se ne accorge: la chat, con un avviso falso. Correzione: nessuna nel kit; passare al contenitore unico lo toglie. Danno: nessuno.
## 3 · In un albero di lavoro a parte (git worktree) la lettera torna «B» (PROVATO, raro)
- Stesso progetto con lettera nell'elenco, `numero-scheda.py --guarda`: cartella normale «BD522»; worktree «B522». QUI non si vede: la
  lettera della casa è scritta in progetto.json. Non del tutto muto: un avviso arriva alla chat, non a Mario.
- Causa: `nome_del_repo` (`.claude/hooks/titoli.py:130`) apre `.git/config`, ma nel worktree `.git` è un file.
- Correzione: se `.git` è un file, seguire la sua riga `gitdir:` (4 righe). Provata in copia: nome giusto; le 5 prove dei titoli e del
  numero verdi. Danno: un sottomodulo git prenderebbe la lettera del progetto che lo contiene (dedotto, non provato).
- Consiglio: può aspettare. Le chat di Mario lavorano in copie normali; non so se qualcuna usa worktree.
## 4 · Progetto nuovo, non ancora nell'elenco delle lettere (PROVATO, non muto)
- LÀ la prima domanda è «B1», poi «B2»: può essere uguale a quella di un altro progetto. La chat riceve l'avviso di chiedere la
  lettera; Mario no. Correzione: nessuna, basta aggiungere l'impronta all'elenco quando nasce un progetto.
## Al contrario: cose della casa che là pesano
- «GIRO DEL PASSATO, manca: carte e app» esce anche in un progetto appena nato, che non ha passato (`avvio-check.py:1031`). Una riga a ogni
  avvio finché non si fa. È voluto «una volta per progetto»; piccolo spreco, non un difetto.
- Le skill `nuova-regola` (punti 3) e `chat-parallela` (righe 71-74) nominano file che là non esistono. Sono segnate «solo nella casa»: a posto.
## Guardato senza trovare differenze dannose
- Lettere del 144: le 10 impronte corrispondono a nomi veri, nessuna doppia. UNICO: domanda vecchia B520 → BD520, la nuova BD521, e
  scrivere «B520» ritrova ancora la domanda.
- Tabella degli hook nei tre posti: manca là solo ciò che è voluto (sentinella e aggiornamento del kit). Divieti: là uno in più, sulle pagine, col sì di Mario (B494).
- Avvio e dopo il riassunto (ponte, parti A e B); scorta, piano, titolo giallo, nota turno, spreco token, da solo, lingua, notifiche, giri
  fermi, domande chiare, nastro, promesse, foto chieste; strumenti richieste, controlli rotti, cerca regola, aperte, domanda.
- Accesi solo in casa perché in prova: riga delle prove, titolo automatico, avviso meccanica e telefono. Voluto.
- NON provati: `scegli-giro.py` (là vuole GitHub: si ferma con un errore chiaro), `kit-check` e gli altri hook di rete, `novita-claude.py`,
  e i conti di `registro.py`, `gemello-token.py` e `prevolo.py` (li ho lanciati senza i dati giusti: hanno stampato solo l'uso o un errore).
## Miei errori
- Il progetto finto nasce con un indirizzo GitHub inventato: un mio `git push` di prova ha tentato GitHub ed è stato respinto (403). Niente è
  partito. Un avvio ha anche letto in rete la versione pubblica del kit. Poi ho messo indirizzi locali e tolto gli hook di rete.
- Un primo giro sul cancello dava 0 dappertutto, casa compresa: riusavo lo stesso nome di chat. Rifatto; qui c'è solo il secondo.
