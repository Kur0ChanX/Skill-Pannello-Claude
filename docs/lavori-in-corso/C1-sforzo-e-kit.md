# C1 · Mod Sforzo + kit Ynoy (12/12/2026)

## Già deciso
- Mod «Sforzo» v0.2.0 in `sforzo/` (copia viva in `~/.claude/dev-mods/<sessione>/sforzo/`): regole a parole, zero token; abbassa solo con segnali chiari, alza per lavori difficili, nessun segnale = livello della chat; mai «massimo» da sola; sotto-agenti mai toccati.
- Col kit (provato dal vivo in `scratchpad/prova-kit`): gli hook vedono sempre il livello della chat; il riassunto (Compattazione Ynoy) non passa dalla mod; dopo un Stop bloccato la correzione va a livello pieno. Difese: zona dal 2° preavviso di `.claude/riassunto.json` (270k), primo messaggio dopo il riassunto, consegne (parole, skill, `consegne.py`, `create_session`), Stop bloccato. 14 test verdi (`claude plugin test sforzo`).
- Errore mio corretto: «massima cura … genialità» non alzava; ora parole in più e test fisso.
- Kit 76 installato col sì di Mario; nome **Mod Claude 🧩**; ramo unico `claude/laughing-dirac-w3iiea`; negozio = `main` (il pannello Sessioni si aggiorna da `main`).

## Punto esatto e prossimo passo
1. Finire il kit: `python3 -I tools/estrai-kit.py <parti> --scrivi` (registra INSTALLATO.txt), 51 prove verdi, commit e push, riga di conferma a Mario.
2. Mario: foto della riga dopo «grazie».
3. Poi chiedere «1 · Unisci tutto su main · 2 · Aspetto» (su `main` andrebbero kit + Sforzo in prova + README).
