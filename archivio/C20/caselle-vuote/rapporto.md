# Caselle vuote nel pannello Sessioni sul PC · diagnosi (24/12/2026, 18:50–19:07)

## In breve
- **Causa: IPOTESI, forte ma non provata sull'app.** L'app per computer non dipinge gli elementi dall'8° livello di annidamento in giù (una scatola dentro l'altra, contando la prima come 1).
- **Provato:** il pannello e il motore sono sani; le scritte si perdono quando l'app dipinge.
- **L'ipotesi «pezzi schiacciati» (flexGrow, overflow) non torna con la foto**, ma la patch toglie anche quella.
- La stessa cosa vale (previsione) per i titoli dentro «Cerca fra N chat»: patch a parte.

## Provato e ipotesi, separati
- **Provato qui:** albero intero nel pannello; motore che manda 14 livelli su 14; nessuna proprietà separa vuoti e visibili, il livello sì; con la patch niente oltre il 7° livello e prove verdi.
- **Solo ipotesi:** che l'app tagli dall'8° livello; il livello esatto; perché i riquadri nella foto sono «pillole»; che la patch basti sull'app vera; che «Cerca» abbia lo stesso guasto.

## Misure rifatte dopo il disco pieno (19:04–19:06)
- Il disco è stato a 0 fra le 18:59 e le 19:05. Tutto rifatto in `bis/` con spazio libero: alberi, setaccio, disegni, motore, prove del ramo, tipi. Stessi risultati; gli alberi cambiano solo negli identificativi dei tasti.
- Le patch, applicate a una copia pulita del pubblicato, danno gli stessi file provati. Unica foto tronca: `accanto-aperta.png`, rifatta. Nessun profilo di Chromium mio rimasto.
- Foto da guardare: `bis/tre.jpg` (taglio sul pubblicato · pubblicato intero · corretto col taglio).

## Prove
1. **L'albero è intero.** Scena come la foto (9, 28, 4), codice di origin/main (a3551a1e), `claude plugin test`: titoli, frecce, numeri e icone ci sono tutti (`uscita-orig.txt`).
2. **Il motore non taglia.** `finta-app.py` chiede il disegno come fa l'app (`ui_render`, `surface: desktop`), zero messaggi a Claude: mod di prova con 14 livelli, arrivano tutti e 14 (`risposta-prof.json`, programma 2.1.358).
3. **Setaccio** (`setaccio.py`, 115 pezzi: 94 vuoti, 21 visibili secondo la foto): nessuna proprietà sta in tutti i vuoti e in nessun visibile. Li separa solo il livello.

| Pezzo | Livello delle scritte e icone | Nella foto |
|---|---|---|
| titolo, bottoni progetti, fascia, «Cerca», piede | 3–6 | si vedono |
| «Mostra tutte», «Altre 119» | 7 | si vedono |
| titolo, chat, ora e freccia di ogni riga | 8–10 | vuoti |
| nome, numero e icona dei 4 riquadri | 8–9 | vuoti |
| fondo bianco della riga / fondo grigio del riquadro | 5 / 7 | si vedono |

| Proprietà | Righe | Riquadri | Pezzi visibili che ce l'hanno |
|---|---|---|---|
| `flexGrow`/`flexShrink` in orizzontale | sì | sì | la parte destra della corsia |
| `flexGrow` in verticale | sì | no | nessuno |
| `overflow="hidden"` | sopra (corsia) | dentro il tasto | la fascia, «Mostra tutte» |
| `wrap="truncate-end"` | in parte | il nome sì, il numero no | nessuno |
| `maxLines`, `Link` dentro `Text` | solo il titolo | no | nessuno |
| `gap={0.06}` | sopra | no | «Mostra tutte» |
| `width="50%"` | no | sì | nessuno |
| `flexShrink={0}` | in parte | no | la fascia |
| `size="heading"` | no | solo il numero | nessuno |
| `Svg` con `alt` vuoto | no | sì | i quadratini dei progetti (la foto non li nomina) |

4. **Disegno del taglio** (`taglio.cjs`, Chromium): taglio al 7° livello → righe bianche vuote con linee grigie sottili, «Mostra tutte» visibile, 4 strisce grigie vuote (`vista-foto-7-0.png`).
5. **Disegno dello «schiacciato»** (`matrice.cjs`, 48 traduzioni possibili per 3 scene): nessuna dà la foto. Quando `flexGrow` parte da zero le corsie si schiacciano, ma restano pezzi di scritte e i riquadri restano pieni (`vista-foto-40-1.png`).

## Cosa non torna del tutto
- Col taglio, linee sottili uscirebbero anche nella corsia verde: chi vede la foto dice di no.
- Nel mio disegno i riquadri sono alti 2 px, nella foto sono «pillole»: forse l'app dà ai tasti un'altezza minima (ipotesi).
- Il limite ufficiale è 32 livelli (code.claude.com/docs/en/plugins/mods/reference, letta il 24/12/2026). Un taglio più basso sul PC non l'ho trovato scritto da nessuna parte.

## Esperimento più piccolo sul PC (un clic, col pannello di adesso)
Premere «Cerca fra 1284 chat». Se l'ipotesi è giusta si vedono date e filtri, ma non i titoli né 📌 (al posto del titolo può uscire l'indirizzo). Se i titoli si vedono, l'ipotesi è sbagliata. Per il numero esatto: la mod `prof/`, una scala di scritte «livello N».

## Correzione
- `caselle-vuote.patch` (solo `disegno.tsx`): scatole in più tolte, tutto entro il 7° livello; via `flexGrow` in verticale e `overflow` dentro i tasti.
- `cerca.patch` (`register.tsx`): toglie una scatola in «Cerca».
- `prove.patch` (`disegno.test.tsx`): la prova nuova e 4 attese aggiornate, perché la freccia «↗» ora è nello stesso pezzo del titolo.
- Differenze d'aspetto: «↗» scura invece che grigia; icona dei riquadri con 4 angoli tondi (si nota solo se il numero non è 0); riquadri 2 px più alti; pochi px nella riga aperta. Con Tab i riquadri vanno per colonna.

## Verifiche della correzione (sulla copia)
- Ramo di lavoro: 56 prove verdi prima; con le tre patch 57 su 57 verdi.
- La prova nuova è rossa sul disegno pubblicato, verde dopo.
- Con le sole `caselle-vuote` e `prove` resta rossa per «Cerca»: le tre patch vanno insieme.
- `tsc` esito 0, `claude plugin validate` passato con avvisi (non li ho confrontati con quelli di prima).
- Traduzioni col pannello che scorre: rotte 18 su 72 prima, 0 su 72 dopo. Col pannello ad altezza fissa e tutto ritagliato: rotte 24 su 72 anche dopo; non somigliano alla foto.
- **Mai provata sull'app vera.**

## La prova che mancava
`sessioni/hooks/disegno.test.tsx`, «niente oltre il 7° livello»: monta il pannello, conta i livelli di `ui.drawn()` da chiuso, con riga, rinvio, casella e «Cerca» aperti; deve uscire nessun pezzo oltre il 7°. Limite: il banco non dipinge mai come l'app (nei tipi: «never a surface's paint»), quindi serve anche una foto dall'app vera prima di pubblicare un disegno nuovo.
