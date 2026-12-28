# Kit 144: meno lavoro di servizio, tre domande chiare (C25-c)

Chiesto da Mario il 28/12 alle 14:08 («deve sempre automigliorarsi senza conflitti o problemi stando attento a token») e alle 14:10 («aggiungerei 3 domande … sempre con le risposte 1 2 3 4»). Provato in una copia, non nel ramo. Pezzi: `archivio/C25/kit-144.patch`.

## Cosa cambia
1. **Fino a tre domande per messaggio, ognuna con 1, 2, 3 e 4.** Intere le nuove, le altre in una riga con le scelte; sotto c'è scritto come si risponde («521 1»). Toglie il conflitto fra REGOLE («una sola») e Preferenze v51 («al massimo 3»).
2. **Giro corto delle prove**, solo nella Casa del Kit, quando dall'ultimo giro intero verde sono cambiate solo le carte del lavoro: 6 prove (quelle che le aprono, misurate) invece di 119. Un programma cambiato, un giro rosso, un altro progetto o il robot di GitHub vogliono sempre il giro intero.
3. **Conto del lavoro di servizio** nella pagella: quante chiamate su 100 servono solo a tenere in ordine. È una stima per eccesso: il 28/12 erano 43.
4. **`aggiorna` rinfresca anche il guscio** (segnalato da RVC, `2026-12-28-C26-guscio-e-riserva-vecchi.md`).

## Scartato, col perché
- Un comando solo che salva tutto: un commit dentro uno script salta i controlli che guardano i comandi. Raggrupparli in una chiamata fa già lo stesso.
- Avviso «riserva vecchia»: sarebbe un controllo in più.

## Aspetta la scelta di Mario
La sigla del progetto al posto della «B» («CASA 521»). Non è costruita: progetto nella riga del 28/12 di `docs/lavori-in-corso/C25-kit-che-si-esamina.md`.

## Prove
Giro intero nella copia (28/12, 14:44-15:00): 117 verdi e 2 rosse su 119. Le due rosse sono corrette e riprovate: `test-testi-veri` verde; `test-pagina-kit` resta con un solo punto, «online c'è questa pagina», che diventa verde pubblicandola dopo il sì. Dopo il sì: patch, pagina rifatta e pubblicata, giro intero sul ramo, uscita.

Regole e programmi del kit: vuole il sì di Mario.
