# Guide giuste

Guide passo passo per Mario coi nomi esatti dei pulsanti, controllati sul sito (con la data); foto in `archivio/`. Guida sbagliata: si corregge qui, prima di rifarla si legge qui (skill `domande`).

## GitHub · regola che protegge i rami («ruleset») · controllata il 13/12/2026
Fonte: guida ufficiale di GitHub (https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/creating-rulesets-for-a-repository e, stessa cartella, `available-rules-for-rulesets`). Da una chat non si può creare: la scrittura è rifiutata (403 del ponte verso GitHub); la crea il proprietario dal sito.
1. Pagina delle regole del repo: `https://github.com/<proprietario>/<repo>/settings/rules` (a mano: **Settings** → barra di sinistra, sotto «Code, planning, and automation», **Rulesets**).
2. **New ruleset** → **New branch ruleset**.
3. «Ruleset name»: il nome. Lo stato parte da **Disabled**: va messo **Active**.
4. «Bypass list»: vuota (la regola vale per tutti).
5. «Target branches» › «Branch targeting criteria» → **Add target** (nome visto nella foto di Mario del 13/12, `archivio/C6/mario-2026-12-13-0855-github-regola.jpg`; la guida scrive «Add a target»): il ramo principale e, se serve, un nome scritto intero. I nomi delle due voci del menu NON sono nella guida («Include default branch» e «Include by pattern» a memoria): da confermare con una foto di Mario.
6. Sezione «Rules» (la guida la chiama «Branch protections»). Prima viene «Branch lifecycle» con «Restrict creations» e «Restrict updates»: da lasciare VUOTE («Restrict updates» fermerebbe ogni salvataggio sul ramo). Più sotto: **Restrict deletions** e **Block force pushes** sono già spuntate di serie.
7. **Create**: con lo stato «Active» vale subito.
Controllo da una chat (lettura, permessa): `gh api repos/<proprietario>/<repo>/rulesets` e `gh api repos/<proprietario>/<repo>/rules/branches/<ramo>`.
Provata il 13/12/2026: Mario l'ha creata dal telefono in 6 minuti con questi passi (foto in `archivio/C6/mario-2026-12-13-08*-github-regola*.jpg`); la lettura da una chat l'ha confermata.
