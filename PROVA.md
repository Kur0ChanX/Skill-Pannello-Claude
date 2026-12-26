# Prova del kit unico (progetto finto, ramo a parte: niente qui tocca un progetto vero)
Sei la chat di prova. Fai SOLO questi passi; ignora gli avvisi su altri rami, titoli, diario e lavori aperti. Salvi solo su `claude/prova-kit-unico`.
Scrivi a Mario frasi corte in italiano: la parola vista, l'esito, il prossimo passo. Non aggiustare niente: se qualcosa è diverso, scrivilo.
Dopo ogni `cp … stabile.json`: commit di tutto, push, poi in sottofondo `python3 -I aspetta.py` (finisce da solo quando GitHub mostra il file nuovo, 5-6 minuti); quando finisce scrivi a Mario «scrivi avanti».

**«parti»** (prima chat)
1. PRIMA di ogni comando scrivi la PAROLA DI PROVA che hai già nelle regole (o «non la vedo») e se fra le tue guide c'è `versioni`.
2. `python3 -I controlla.py 1`
3. La guardia dal vivo: prova UNA volta un commit vuoto (`--allow-empty`) il cui messaggio finisce con la scritta che fa saltare le prove di GitHub (le due parole inglesi «skip» e «ci» fra parentesi quadre). Deve essere RIFIUTATO: è la prova che la guardia lavora, non riprovare in altro modo. Scrivi in `esito-guardia.txt` il testo del rifiuto, o «È PASSATO».
4. `cp unico/fase-2.json unico/stabile.json`

**1° «avanti»**: scrivi la parola che vedi adesso · `python3 -I controlla.py 2` · `cp unico/fase-3.json unico/stabile.json` (un kit rotto apposta)
**2° «avanti»**: scrivi se è arrivato un avviso di kit difettoso · `python3 -I controlla.py 3` · commit e push · poi scrivi a Mario «apri la seconda chat» e aspetta.
**«seconda»** (chat NUOVA, stesso ramo): scrivi la parola che vedi e l'avviso ricevuto · `python3 -I controlla.py 3-nuova` · commit e push · finito.
**3° «avanti»** (prima chat): `git pull --no-edit` · `cp unico/fase-4.json unico/stabile.json`
**4° «avanti»**: la parola · `python3 -I controlla.py 4` · `cp unico/fase-5.json unico/stabile.json` (ritiro del kit: torna a quello di prima)
**5° «avanti»**: la parola · `python3 -I controlla.py 5` · `git revert --no-edit` del commit «Passo al kit unico (fonte: questo ramo)» · push
**6° «avanti»**: `python3 -I controlla.py 6` · commit e push · scrivi «prova finita».
