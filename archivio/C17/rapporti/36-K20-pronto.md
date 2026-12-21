# K20 pronto per Mario · aiutante analista (impegno max), 21/12/2026 18:52-18:54 · sola lettura, 14 chiamate
P = docs/lavori-in-corso/C17-casa-del-kit.md

1) COSA FA K20: un solo messaggio, uguale per tutti, alla chat di ogni progetto. La chat controlla rete e limiti, scarica 3 file dalla casa (con l'impronta sha256) e prova l'installazione a vuoto. Poi chiede UN sì a Mario e accende l'hook `kit-aggiorna.py`. Da lì ogni kit nuovo si installa da solo. P:308.

2) DA COSA DIPENDE (PROVATO)
- Fatti: K13 [x] (P:283); D2 chiusa, «proviamo tutti», 5 progetti insieme, senza pilota (P:690); K18 fatto (Diario P:771; casella P:306 era ancora [ ]: corretta il 21/12).
- Il testo del messaggio non esiste: `archivio/C17/primo-messaggio.md` manca.
- Il testo di K20 e K21 è ancora quello vecchio («progetto scelto», «uno alla volta»: P:308-309). Va portato dentro la D2 (P:690): (a) niente fila in K21; (b) i minuti si misurano su tutti i progetti; (c) PRIMA del messaggio, prova dal vivo su un progetto finto di «come si torna indietro per tutti»; (d) se la rete manca, si ferma solo quel progetto.
- La prova (c) non risulta fatta (cercato solo con grep: dubbio).
- K20 è 💎 (Fable): testo e verdetto finale li fa lui (P:308, P:461).
- Tre proposte della lettura a freddo da accogliere o no (archivio/C19/rapporti/R4b-lettura-a-freddo-del-piano.md:128, 139, 143): un hook nuovo vuole il sì di Mario in ogni progetto; quali giri di GitHub parte un push su `tools/` o `.claude/`; nell'altro account il messaggio lo incolla Mario.
- DUBBIO: «pubblica ovunque» vale a trasloco FINITO (P:693); K23 e K32 aperti (P:313, 314), ma il «dipende da» di K20 nomina solo K13, K18 e D2.

3) COSA PUÒ FARE SOLO MARIO (P:308 punti 1, 4, 5; P:309; P:135)
(a) sì al testo di K20, una volta; (b) nei progetti dell'altro account incollare lui il messaggio; (c) in ogni progetto «sì» e conferma della finestra del permesso (la chat scrive 2 righe in `.claude/settings.json`); (d) se la rete è chiusa: permettere la lettura della casa nelle impostazioni di rete dell'ambiente (nell'altro account mai provato, P:139); (e) separare i progetti che dividono minuti o account (P:309); (f) più avanti cancellare la chiave vecchia «Kit RVC lettura», dopo averla tolta dagli ambienti (P:310).

4) QUANTO COSTA A OGNI PROGETTO (P:85, P:137)
- Minuti di GitHub attesi ZERO (l'hook gira nella chat). IPOTESI: il push della chat col commit del kit può far partire le prove del progetto (minuti del cliente, R4b:139): da guardare al punto (0) del messaggio.
- Token: ~100 a kit (STIMA del piano, P:137); il primo giro costa di più (file «da unire»). Non misurato.
- Prove del kit al massimo 5 minuti nel contenitore; rete al massimo 12 letture al giorno. I token di Claude sono dell'account, non del progetto (P:133).

5) VIA PIÙ CORTA: un messaggio «niente consegne» a ogni chat aperta
- PRO: subito, non scrive in `.claude/`, niente finestre del permesso.
- PROVATO: dal Kit 83 le REGOLE dicono già «mai passaggi di consegne» (commit 84e6f04 del 19/12).
- Non sappiamo quale kit ha ogni progetto (O7, P:415): la Guida era al Kit 65.
- CONTRO: resta solo nella memoria della chat (IPOTESI: dopo un riassunto tornano a valere i file vecchi); nei progetti di cibo «consegne» = recapiti → scrivere «passaggio a una chat nuova»; «aggiorna il kit» a mano = scrivere in `.claude/` con molte finestre per Mario.
- VIETATO: mandarlo a RVC prima di K30 (errore già successo il 21/12, P:809).

6) CONSIGLIO (IPOTESI di metodo): due tempi. SUBITO un messaggio breve, approvato da Mario, alle 5 chat aperte (non RVC): «niente passaggio a una chat nuova; lo stato sta nel file del lavoro; dimmi il numero del tuo kit» (chiude anche O7). POI K20 vero: Fable scrive `primo-messaggio.md` con (a)-(d), prova del «torna indietro» sul progetto finto, messaggio a tutti e 5.
