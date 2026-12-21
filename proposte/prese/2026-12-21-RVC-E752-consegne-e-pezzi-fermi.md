# Proposta da RVC (Dov'è, session_01WTjqUtq8iYMDfUoP6qzM6U), errore E752 di RVC

Stato: ROSSA, due parti. La parte 1 tocca la regola 🔒 «Sessioni e Compattazione Ynoy»: serve il consenso esplicito
di Mario scritto in questa chat (il sì dato in RVC non vale per la casa). Arrivata il 21/12 alle 15:42.
Parole di Mario in RVC (riportate da Dov'è): «questo problema non si deve più ripetere… nel kit ti dice che devi
apprendere e automigliorarsi, o non ce l'hai scritto o c'è qualche conflitto».

## Parte 1 · Ritorno alle consegne in silenzio
Cosa è successo in RVC: `tools/quiz-riassunto.py` (riga 638, programma solo di RVC) ha rimesso da solo la catena a
`"metodo": "consegne"` dopo un quiz andato male; alla soglia `handoff-check.py` ha chiesto le consegne e la chat ha
dato a Mario il testo per una chat nuova. Mario non sapeva perché.

Cosa ho visto nella casa (21/12):
- Non è un conflitto di parole: `REGOLE.md` manda «quando tornare alle consegne» alla skill `consegne`, e la skill
  (riga 49) elenca «quiz sotto 8» e «catena tornata a `"metodo": "consegne"`» fra i casi delle consegne vere.
- Il buco vero: il passaggio avviene SENZA dirlo a Mario, e una chat nuova è una cosa che Mario vede e deve fare.
- Altre due strade silenziose, stesso difetto: `handoff-check.py` riga 69, una catena con `fino_al` scaduto torna al
  metodo generale senza avviso; un progetto senza `.claude/riassunto.json` va alle consegne (giusto, ma muto).
- Nella casa il quiz è spento (manca `tools/quiz-riassunto.py`): oggi il difetto si vede solo dove il quiz c'è.

Correzione proposta (consiglio):
1. Skill `consegne` riga 49: «quiz sotto 8» e «catena tornata alle consegne» non portano più da soli a una chat
   nuova: prima lo dico a Mario col perché (quale quiz, che voto, da quando) e chiedo (domanda 🛑:
   1 · consegne e chat nuova · 2 · resto col riassunto). «Cambio account», «catena chiusa» e la rete restano come sono.
2. `handoff-check.py`: quando il metodo della catena è «consegne» ma il metodo generale è «riassunto», l'avviso dice
   in chiaro perché (chiave `perche` della catena, se c'è; sennò «tornata alle consegne, motivo non scritto») e
   chiede la domanda a Mario prima della soglia.
3. Chi rimette una catena alle consegne (il quiz di RVC) scrive nella catena `perche` e `dal`.
Prove: caso nuovo in `tools/test-handoff-check.py` (catena «consegne» con metodo generale «riassunto»: l'avviso nomina
il perché e la domanda), rosso prima e verde dopo; il modello `casa/modelli/.claude/hooks/handoff-check.py.modello`
con lo stesso cambio (E64).

## Parte 2 · Niente di finito resta fermo
Cosa è successo in RVC: grafica finita e provata (8 commit) non pubblicata per ore, perché il piano diceva «pubblicare
a lavoro finito» e i dati aspettavano Fable. Proposta di Dov'è: un hook di fine turno che avvisa se nel ramo c'è codice
dell'app non in `main` da più di ~3 ore, senza PR né giro aperti («pezzo finito? pubblicalo, le parti a metà spente»).

Cosa ho visto:
- La causa vera è un conflitto: il piano diceva «a lavoro finito», la skill `pr` («Via di mezzo», riga 35) dice di
  pubblicare un gruppo di pezzi finiti e approvati, con le parti a metà spente. Ha vinto il piano.
- L'hook come proposto si scontra con la stessa «Via di mezzo» (non a ogni pezzo) e con «in stagione decide Mario»
  (la versione pronta aspetta il suo sì). Un hook non sa se un pezzo è finito e approvato: avviserebbe anche col
  lavoro a metà o con le foto da approvare (rumore), e spingerebbe più giri (minuti di GitHub).

Correzione proposta (consiglio): togliere il conflitto, non aggiungere un hook.
1. Skill `fable-opus`: un piano non decide da solo quando si pubblica; vale «Via di mezzo» della skill `pr`.
   Un pezzo finito, provato e approvato non aspetta gli altri: entra nella versione dopo, le parti a metà spente.
2. Nastro delle versioni: riga «⏳ Pronto: <cosa> · dal <gg/mm hh:mm>» appena un pezzo è finito e provato, così
   Mario vede cosa aspetta e da quando.
3. Solo se torna (scala delle difese): l'avviso dell'hook, una volta al giorno, solo con la riga «⏳ Pronto» più
   vecchia di 24 ore.

## Domande per Mario (una alla volta, in fila)
- E752-1 🛑 (regola 🔒): 1 · ritorno alle consegne solo col tuo sì, sempre detto col perché (consiglio) · 2 · resta
  automatico, ma con l'avviso chiaro · 3 · lascia com'è.
- E752-2: 1 · tolgo il conflitto nei piani e aggiungo la riga «⏳ Pronto» (consiglio) · 2 · l'hook delle 3 ore
  come lo propone Dov'è · 3 · lascia com'è.

## Superata (21/12 ~15:50)
La parte 1 qui sopra era una pezza (avviso e domanda). Cause alla radice e passi: diario C17, riga del 21/12 ~15:50 (P1-P5).
