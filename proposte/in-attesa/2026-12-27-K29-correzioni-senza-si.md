# Quali correzioni del kit possono uscire senza chiedere il sì a Mario (C17, passo K29)
Dalla casa del kit, 27/12/2026. Mario 22/12 00:35: «completiamo il kit». È una PROPOSTA: finché Mario non risponde vale la regola di oggi (ogni cambio a un file del kit vuole il suo sì).

## I numeri (letti il 27/12)
- **88 sì diversi in 10 giorni** (18-27/12), 28 nel solo 22/12: `proposte/approvate/`, 174 file.
- **Sulle correzioni di un guasto Mario ha sempre scelto il consiglio**: B366, B446, B452, B459, B465, B486, B510, B512 → 1. Le sole tre risposte diverse dal consiglio che si trovano (B471, B476, B487) sono su limiti, una prova dal vivo e il motore: gusti e soldi, non guasti. Limite del conto: 25 risposte scritte col numero su 101 domande col testo salvato; le altre («sì», «fai uscire») qui non sono contate.
- **Quanto aspetta una correzione pronta**: sulle ultime cinque domande del kit nella pagina da 1 a 13 ore (B502 7,2 · B508 2,2 · B509 2,2 · B510 13 · B512 1,2).
- Che cosa vuol dire: su un guasto il sì non trova errori (li trovano le prove), fa solo aspettare. Su gusti, regole e soldi invece cambia il risultato: lì resta.

## La proposta
Esce da sola, e Mario la legge dopo in una riga, SOLO una correzione che ha tutte queste cose:
1. tocca uno strumento (`tools/`) o un controllo (`.claude/hooks/`) che c'è già, più la sua prova;
2. la prova è **rossa sul codice di prima e verde su quello nuovo**, e lo guarda il robot, non la chat;
3. giro completo verde sull'ultimo commit;
4. al massimo 40 righe di codice cambiate, prove escluse;
5. al massimo una uscita così al giorno: le altre aspettano il giorno dopo, tutte insieme;
6. si toglie in un colpo: `git revert` e numero nuovo, già provato nella casa.

Col sì di Mario come oggi, sempre: `REGOLE.md`, skill, aiutanti, Preferenze, permessi e `settings.json`, la guardia, i siti permessi, i robot di `.github/`, il programma che decide verde e rosso, un controllo nuovo o tolto, un messaggio che Mario legge e che cambia forma, tutto ciò che costa soldi o limiti. Nel dubbio: si chiede.

## Rischio e difesa
- Col kit unico un kit nuovo arriva subito in ogni progetto: una correzione sbagliata anche. Difesa: la riserva nel progetto (provata il 27/12 alle 19:24 con un kit rotto) e il ritorno in un colpo.
- Il robot deve saper dire «rossa prima, verde dopo» da solo: oggi non lo fa. È il lavoro da scrivere, con la sua prova, prima di accendere.
- **Da quando**: dopo una settimana di kit unico acceso in almeno due progetti senza guasti. Prima si resta come oggi.

- **Aggiornamento del 02/01: la settimana senza guasti NON c'è stata.** Il Kit 146 ha fermato la copia notturna dei messaggi (E128, 29/12); il 147 in RVC ha dato 3 prove rosse e file nuovi non salvati (E132, 29/12). Tutti e due erano usciti col sì di Mario e con le prove verdi qui: il sì non li ha visti, ma nemmeno le prove. Il conto riparte dal Kit 149 (31/12): prima data utile il 07/01, con la misura di quel giorno. Un guasto in un progetto prima di allora: riparte ancora.
- Da quei due guasti una condizione in più, la 7: **provata anche SOPRA un progetto già passato al kit unico**, non solo nella casa e nel progetto finto nuovo. Pronta dal 02/01: `tools/prova-salto.py`, nel Kit 150.

## Le strade, per la domanda a Mario
1. (consiglio) Come scritto qui: guasti piccoli e provati da soli, il resto col sì. 👍 Meno domande e correzioni più veloci. 👎 Le leggi dopo, non prima.
2. Come oggi: ogni cambio col sì. 👍 Decidi tutto tu. 👎 Circa 9 sì al giorno, e le correzioni aspettano te.
3. Una domanda sola al giorno, la sera, con tutte le correzioni pronte. 👍 Una risposta al giorno. 👎 Un guasto può restare fino a sera.
