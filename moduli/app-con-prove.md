# Modulo «app con prove» (Kit Ynoy)

**Quando serve:** il progetto ha codice (app web, server) e prove automatiche. Se il progetto è solo documenti o script piccoli, non si installa.

## 1. CLAUDE.md
Nel `CLAUDE.md` del progetto tieni la sezione «App con prove» e riempila (indirizzo dell'anteprima, dispositivi delle prove). Le regole delle PR e dei minuti sono nella skill `pr` del kit.
- Repo pubblico, o senza prove su GitHub Actions: togli dalla sezione la frase dei minuti.

## 2. Diario snello (kit 21.1, RVC #261): le lezioni delle prove vanno in `.claude/rules/prove.md`
Il diario `docs/ERRORI.md` si legge a ogni avvio: lì restano solo i principi (sessioni, token, domande, sicurezza). Le lezioni per SCRIVERE, LANCIARE e leggere le prove vanno in `.claude/rules/prove.md` (sotto), quelle del codice in `.claude/rules/codice.md`; nel diario una riga dice dove sono. L'hook `regole-prove.py` (nel kit) ferma UNA volta il primo giro di prove della sessione finché `prove.md` non è stato letto: le prove lanciate solo con Bash non caricano la regola da sole. Diario già lungo (oltre ~20 KB): sposta lì le righe di prove e codice, con gli stessi numeri «E..». In RVC: diario da 35 a 19 KB.
Sezione da mettere in fondo a `.claude/rules/prove.md`:
```
## Lanciare e leggere le prove
- **RVC E18** Pacchetti nuovi: `npm ci` pulito in locale prima del push.
- **RVC E20** Mai `prove … | grep … && git commit`: prima l'esito delle prove, poi il commit a parte.
- **RVC E22** Prova che fallisce «a volte» = difetto da trovare (`--repeat-each`, processore rallentato). Mai solo rilanciare.
- **RVC E39** Uscite delle prove in un file, mai in `head`.
- **RVC E41** «Verde» solo col giro completo FINITO, dove dice `tools/scegli-giro.py`.
- **RVC E53** Dopo il lavoro di più aiutanti: giro completo delle prove prima di «fatto».
- **RVC E54** Script di modifica: `replace(vecchio, () => nuovo)`, poi `git diff`.
- **RVC E56** Build prima delle prove nel browser, se no si prova l'app vecchia.
- **RVC E62** Per aspettare un comando: primo piano o un file di fine, mai `pgrep -f` col testo del comando.
```

## 3. Regole a richiesta (`.claude/rules/`, si caricano solo quando si apre un file di quella zona)
Si rifanno per QUESTO progetto, mai copiate da un altro progetto: i blocchi qui sotto sono solo la forma (zone, `paths:` e lezioni dalle cartelle e dagli errori del progetto). Una regola che serve sempre NON va qui: va in `CLAUDE.md` o nel diario.

`.claude/rules/prove.md`:
```
---
paths:
  - "tests/**"
  - "playwright.config.js"
  - ".github/workflows/**"
---
# Regola a richiesta: scrivere le prove
Si carica da sola quando apro con Read, Edit o Write un file delle prove. Qui anche le lezioni per LANCIARE e leggere le prove (sezione in fondo): se le lancio solo con Bash, l'hook `regole-prove.py` mi ferma al primo giro della sessione finché non ho letto questo file.

## Dispositivi
- Viste: PC (`Desktop Chrome`), Mac (`Desktop Safari`), tablet Android (`Galaxy Tab S4`), telefono Android (`Pixel 7`), iPhone (`iPhone 15`), iPad (`iPad (gen 7)`).
- Nel contenitore le 3 viste Chromium; su GitHub le viste Apple solo nel giro del lunedì e una volta quando la PR è pronta da unire.
- Limite onesto: l'emulazione non trova i limiti di memoria veri di iPhone/iPad; lì codice prudente e ultima prova sul telefono di Mario.

## Lezioni (per scriverle)
- **RVC E38** Scorrimento: tolleranza 2 px, mai il pixel esatto.
- **RVC E52** Prove con orologio fisso (`page.clock.setFixedTime`): mai dipendere dall'ora.
```

`.claude/rules/codice.md`:
```
---
paths:
  - "app/**"
  - "package.json"
---
# Regola a richiesta: codice dell'app
Si carica da sola quando apro con Read, Edit o Write un file del codice.

## Lezioni
- **RVC E13** Errori di salvataggio: codice a schermo, nuovo tentativo da solo, tasto «Riprova».
- **RVC E15** Fotocamera e galleria: campo file trasparente sopra il pulsante, mai un clic simulato.
- (Solo con Firestore) **RVC E45** Mai `mergeFields` con `increment`. **RVC E46** Regole: un solo controllo per cambio (limite 1000 espressioni). **RVC E47** Letture dal server solo per documenti confermati.

## Fatti utili
(qui i fatti tecnici del progetto: comandi, link della prova, versioni; NON nel diario)
```

## 4. Aiutanti del progetto
- `.claude/conta-minuti.py` arriva già col kit.
- `collaudatore` e `fotografo` non sono nel kit: se c'è codice da provare o da fotografare li scrive il progetto in `.claude/agents/`, coi suoi comandi e le sue pagine. Mai aprire un altro repo per copiarli.
