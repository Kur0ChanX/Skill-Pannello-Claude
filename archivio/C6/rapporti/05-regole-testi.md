# 05 · Testi sempre caricati (regole, skill, errori): doppioni, conflitti, parole che costano

Stesura finale · 13/12. Solo studio: nessun file del repo toccato, tranne questo.

**Come rifare le misure.** `S=/tmp/claude-0/s/232122482971/scratchpad/c6/05-regole-testi; cd /home/user/Skill-Pannello-Claude`. Poi `python3 -I $S/pesi.py .` (pesi), `python3 -I $S/doppioni.py . 0.6` (doppioni, esito in `$S/doppioni-060.txt`), `python3 -I $S/cambi.py .` (risparmio di ogni cambio), `python3 -I $S/reg_skill_uso.py <registro>` (skill entrate nel contesto; registro fermo: `c6/13-memoria-da-zero/registro-foto.jsonl`, 4335 righe, una chat di 22 ore). Token = caratteri / 2,1 (la stima del kit, `kit-check.py:28`; sul registro la prosa italiana dà 2,05: `reg_rapporto.py`, 12 coppie). `pesi.py` stampa ancora /3,5: i suoi token vanno moltiplicati per 1,67.

**In una riga.** L'ipotesi è smontata: accorciare `REGOLE.md` fa risparmiare centesimi (tutti i cambi sicuri = 208 token, 2,6%, circa 0,02 $ a chat). Il guadagno vero è togliere un conflitto nella sezione 🔒 delle consegne, 3 rimandi a cose che non esistono e un tetto che sale da solo.

## 1. Misure

| Cosa | Numero | Prova |
|---|---|---|
| `REGOLE.md` | 15.013 caratteri = 7.149 token, tetto 7.160 (margine 11) | `pesi.py`, `kit-check.py:27` |
| `CLAUDE.md` | 1.981 car = 943 token, tetto 1.000 | idem |
| `PREFERENZE-CHAT.txt` (v43, presente in 8 istantanee del prompt di sistema) | 2.506 car = 1.193 token, tetto 2.520 car | `reg_istruzioni.py`, `nuova-regola/SKILL.md:35` |
| `docs/ERRORI.md` (letto all'avvio) | 6.787 car = 3.232 token; 35 voci, 21 ereditate da RVC | `grep -c` |
| 12 skill del kit: corpi | 124.887 car = 59.470 token; `domande` da sola 27.670 car = 13.176 token (1,8 volte `REGOLE.md`) | `pesi.py` |
| Elenco skill: 11 solo col nome (3-5 token l'una), `unione-pr` con la descrizione intera (194 car) | 1 su 12 fuori da `skillOverrides` | `pesi.py`, `settings.json:481` |
| Rimandi «skill» dentro `REGOLE.md` | `domande` 11, `consegne` 6, `chat-parallela` 5, `unione-pr` 0 | `grep -o` |
| Skill entrate nel contesto in 22 ore | 12 volte = 20.338 token (3 con lo strumento Skill, 9 a pezzi con Bash); `domande` 3 volte = 10.912 | `reg_skill_uso.py` |
| Costo di `REGOLE.md` in quella chat | 7.149 × 435 richieste × 0,20 $/M = 0,62 $ su 46,69 $ (1,3%); più le riscritture: 6 × 7.149 × 8 $/M = 0,34 $ | `reg_uso.py`, `spreco-token.py:147` |
| Frasi di `REGOLE.md` con un doppione altrove (somiglianza ≥ 0,6) | 50 su 143, in 35 righe | `doppioni.py` |
| Codici dentro `REGOLE.md` (C469, E255…) | 9 codici, 11 volte; 0 spiegati in `docs/ERRORI.md` | `grep -o`, `grep -cw` |
| Comandi «rapido / piano / spiegami / ferma / procediamo / cambio account» usati da Mario | 0 turni su 34; blocco `👉 DA FARE TU` 0 su 33 | `reg_rispetto.py` |
| Errori nati da un conflitto fra regole | 1 su 35 (E7: il controllo 📮 ha fermato 13 volte) | `docs/ERRORI.md:39` |

## 2. Trovate

### 05-1 · difetto · La sezione 🔒 delle consegne dice il contrario di hook e impostazioni
- **PROVA.** `REGOLE.md:62-63`: «handoff con chiusura della sessione e consegne… (350k token per tutte le catene… o dopo una compressione automatica), SUBITO». `.claude/riassunto.json` (Kit 76, Mario 11/12): «la chat si riassume da sola a ~300k e continua, senza consegne». `handoff-check.py:206`: «RIASSUNTO FATTO: NIENTE consegne», detto 4 volte nel registro (`reg_hook.py`); `:324`: «SOGLIA 350k… NIENTE consegne». Stessa soglia vecchia in `consegne/SKILL.md:8`.
- **Causa.** Il Kit 76 ha cambiato metodo nel file di impostazioni e nell'hook, non nel testo sempre caricato. Ipotesi (non misurata): a ogni riassunto il modello spende ragionamento a decidere chi ha ragione.
- **Rimedio (allinea il testo a quanto Mario ha deciso l'11/12; sezione 🔒: serve il sì di Mario).** `:63` → «**Quando**: lo dice l'hook `handoff-check.py` (metodo e soglie in `.claude/riassunto.json`; oggi: riassunto a ~300k e si continua, consegne solo se il riassunto non parte o la memoria cala). All'avviso di consegne: finisco il pezzetto in corso, poi SUBITO le consegne, prima di ogni lavoro nuovo; …». Circa +60 caratteri: qui si paga per la chiarezza.
- **Valore 5 · costo 1 · rischio 2.**

### 05-2 · ipotesi smontata · Spostare regole nelle skill non fa risparmiare: costa di più
- **PROVA.** Tabella sopra: tutta `REGOLE.md` costa 0,62 $ di lettura in 22 ore (1,3%). Spostare 300 token in una skill fa risparmiare 300 × 435 × 0,20 $/M = 0,03 $ a chat. Un solo caricamento in più di `domande` (13.176 token) costa, stima: 0,11 $ di scrittura + 0,26 $ di letture per 100 richieste = 0,37 $, cioè 14 volte il risparmio.
- **Causa.** Con la memoria a 0,20 $/M il testo fisso costa poco; i corpi delle skill sono grossi e restano nel contesto fino al riassunto.
- **Rimedio.** Una frase in `nuova-regola/SKILL.md` («Due livelli», riga 37): «si sposta in una skill per chiarezza, non per i token; una regola usata in quasi ogni turno resta in `REGOLE.md`».
- **Valore 4 · costo 1 · rischio 1.**

### 05-3 · difetto · Il tetto di `REGOLE.md` segue il testo invece di frenarlo
- **PROVA.** `kit-check.py:27`: 12 valori in un mese (11 rialzi), da 6.100 (12/11) a 7.160 (+17%); oggi 7.149 su 7.160. `nuova-regola/SKILL.md:35` dice ancora «~6.740 token» (4 rialzi indietro). Preferenze: 2.506 caratteri su 2.520.
- **Causa.** `nuova-regola:35` permette di alzare il tetto quando una regola non ci sta: ogni regola nuova lo alza.
- **Rimedio.** In `nuova-regola:35` togliere il numero («il tetto è `TETTI` in `kit-check.py`») e aggiungere: «prima di alzarlo tolgo un doppione di pari peso (elenco: `python3 -I doppioni.py`)». I cambi A-F qui sotto danno 127 token di scorta.
- **Valore 3 · costo 1 · rischio 1.**

### 05-4 · difetto · `CLAUDE.md` manda a 3 cose che in questo repo non esistono
- **PROVA.** `CLAUDE.md:6`: «regole per zona in `.claude/rules/`… prima le leggo» → `git ls-files .claude/rules | wc -l` = 0; «`GUIDA-*.md`» → nessun file (c'è solo `docs/GUIDE-GIUSTE.md`). `CLAUDE.md:3`: «`tools/fai-kit.py`» → il file non c'è (sta nel repo fonte del kit).
- **Causa.** Testa di `CLAUDE.md` copiata dal progetto fonte. Ipotesi: nessun controllo guarda se i percorsi citati esistono.
- **Rimedio.** Cambio G (−57 token) e in `:3` «lo controlla l'hook `kit-check.py`». Difesa: `kit-check.py` avvisa se un percorso fra apici in `CLAUDE.md` non esiste.
- **Valore 3 · costo 1 · rischio 1.**

### 05-5 · difetto · Doppioni dentro `REGOLE.md` stessa (cambi A, B, C, F)
- **PROVA.** «Controllo falso all'handoff → mi fermo» in `:54` e `:64`; «la guardia blocca → rifaccio nel modo giusto» in `:54` e `:57`; «come la usa una persona vera» in `:30` e `:42`; «A cosa serve» in `:18` e `:23`; chi decide in `:30`, `:31`, `:35`. Risparmio misurato con `cambi.py`: 83 token.
- **Causa.** Regole aggiunte una alla volta in sezioni diverse. **Rimedio.** Tabella al punto 3.
- **Valore 3 · costo 1 · rischio 2** (una regola detta una volta sola va riletta da Mario).

### 05-6 · idea · I codici (C469, E255…) non dicono niente al modello
- **PROVA.** 11 volte in `REGOLE.md`; nessuno è in `docs/ERRORI.md`; E314 è spiegato in 1 solo file, E393 in 2. **Causa.** Sono numeri di lavori di RVC, utili a chi cerca la storia, non a chi obbedisce.
- **Rimedio.** Cambi D (−19 token) ed E (−25, nei 🔒: sì di Mario). La storia resta nelle skill, dove i codici ci sono già.
- **Valore 2 · costo 1 · rischio 1.**

### 05-7 · difetto · `docs/ERRORI.md` ripete regole già sempre caricate
- **PROVA.** `doppioni-060.txt`: `ERRORI.md:8` = `REGOLE.md:8` (100%), `:18` = `REGOLE.md:41` (67%, stessa frase). 178 caratteri = 85 token a ogni avvio. La `:14` invece dice di più di `REGOLE.md:80` (`list_sessions`, `list_events`): quella resta.
- **Rimedio.** Righe 8 e 18 → «tolte: restano in `REGOLE.md:8` e `:41`», la riga intera in `docs/ERRORI-STORIA.md`.
- **Valore 2 · costo 1 · rischio 1.**

### 05-8 · idea · `unione-pr` è l'unica skill con la descrizione sempre caricata e senza rimando
- **PROVA.** Non è in `skillOverrides` (`settings.json:481`); 0 rimandi in `REGOLE.md` e `CLAUDE.md`, 1 in `pr/SKILL.md`. **Rimedio.** Aggiungerla a `skillOverrides` come «name-only» (−92 token): ci si arriva dalla skill `pr`.
- **Valore 2 · costo 1 · rischio 2** (se la skill `pr` non viene letta, i passi dell'unione non si trovano).

### 05-9 · idea · Tre righe 🔒 con ordini doppi o eccezioni a catena (solo forma, sì di Mario)
- **PROVA (lettura, non misurato l'effetto).** `:63` «SUBITO, finito il pezzetto in corso» (due tempi nella stessa frase: sistemato dal testo di 05-1). `:69` (389 car): divieto + eccezione con 2 condizioni + una terza («e quelle di oltre 30 giorni»). `:71` (332 car): «dove dice `tools/scegli-giro.py` (sennò GitHub; in locale solo a minuti finiti)»: lo script decide già.
- **Rimedio.** `:69` → «…mai a mano. Le `scorta-*` le cancella solo `pulisci-scorte.py --unite` (ogni notte su GitHub; quali: in testa allo script)». `:71` → tolta la parentesi «(sennò GitHub; in locale solo a minuti finiti)»: resta in `tools/scegli-giro.py` (−23 token).
- **Valore 2 · costo 2 · rischio 3** (sono regole bloccate: una parola sbagliata le ammorbidisce).

## 3. Elenco dei cambi (frase di adesso → frase nuova), risparmio da `cambi.py`

| Cambio | Adesso → dopo | Token |
|---|---|---|
| A · `:54`, `:57` | `:54` tolto «; all'handoff un controllo è falso; la guardia blocca e non so rifare nel modo giusto (mai aggirarla)»: il primo resta in `:64`; `:57` diventa «se blocca, rifaccio nel modo giusto; se non so come, mi fermo: mai aggirarla.» | −29 |
| B · `:30`, `:42` | `:30` tolta «Finita una funzione, la provo come la usa una persona vera (…)»; `:42` → «Fatto davvero = provato come lo usa una persona vera (azione → risultato, anche sul telefono dell'altro), prove verdi…» | −29 |
| C · `:18` | tolto «(«A cosa serve», poi passi numerati)»: resta in `:23` e nella skill `domande` «Passi a mano» | −18 |
| D · `:21`, `:23`, `:36` | tolti «(C572)», «(Mario 04/12)», «E255, E393;», «(E314)»: restano nelle skill `domande` e `foto` | −19 |
| E · `:62`, `:63`, `:66`, `:69`, `:71` 🔒 | tolti «C474,», «C469 C1,», «(B48, C544)», «(C450)», «C469 C2;», «(C469 C3)». **Serve il sì di Mario.** | −25 |
| F · `:30`, `:31` | → `:30` «Proposte grandi: le chiedo.»; `:31` «Scelte tecniche (la strada più sicura e stabile) e correzioni ovvie: le faccio io e le dico, mai «decido io e basta»: perché, alternative, buchi di logica, idee.» | −7 |
| G · `CLAUDE.md:6` | tolta «regole per zona in `.claude/rules/` (con `paths:`): se lavoro in una zona solo con Bash, prima le leggo.»; «(`GUIDA-*.md` o `GUIDE-GIUSTE.md`)» → «(`GUIDE-GIUSTE.md`)» | −57 |
| H · `CLAUDE.md:5` | «Titoli `<segno> 🧩 <Nome> <numero> · <cosa fa>` (es. …; REGOLE.md «Titoli»)» → «Titoli: icona 🧩 (es. «🟢 🧩 Principale 12 · scegli fornitore»; catene in `docs/CHI-FA-COSA.md`)»: la forma resta in `REGOLE.md:66` | −24 |
| Totale A-H | 436 caratteri su 16.994 (2,6%) | −208 |

**Cosa NON toccare.** (1) `PREFERENZE-CHAT.txt`: ripete 8 righe di `REGOLE.md` (`:12`, `:15`, `:21`, `:26`, `:27`, `:35`, `:47`, più i comandi `:11`), ma vive nell'account e serve nelle chat senza kit; e `REGOLE.md` deve reggersi da sola al cambio account. Il doppione costa circa 0,10 $ a chat. (2) I comandi «rapido / piano / spiegami / ferma» (`:11`, 79 token): 0 usi su 34 turni, ma è una chat sola e costano poco. (3) Gli 11 rimandi alla skill `domande`: con l'elenco «solo nome» sono l'unico indice che dice quando aprirla. (4) Divieti (`:57`) e sezioni 🔒 nel contenuto: gli hook le difendono già, il testo resta come ultima rete.

## 4. Ordine consigliato
1. 05-1 conflitto consegne / riassunto (sì di Mario).
2. 05-4 rimandi morti di `CLAUDE.md` (cambi G, H).
3. 05-3 tetto, con 05-2 (due frasi in `nuova-regola`); poi 05-5 doppioni interni (cambi A, B, C, F), 05-7 e 05-8.
4. 05-6 e 05-9 insieme, in una sola domanda a Mario sui 🔒 (cambio E e le due righe).

`REGOLE.md`, `PREFERENZE-CHAT.txt`, skill e hook sono file del kit: ogni cambio va proposto alla fonte (una patch in `docs/per-il-kit/`), sennò il prossimo aggiornamento lo cancella.
Non provato: l'effetto di 05-1 sul comportamento (solo testi a confronto); i numeri veri di `/context` (nel registro non c'è un'uscita leggibile); se le Preferenze si caricano anche sull'altro account; i doppioni fra una skill e l'altra; più di una chat (tutte le misure d'uso vengono da 22 ore di una sola catena).
