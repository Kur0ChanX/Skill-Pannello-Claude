// Come il pannello legge i messaggi delle chat: i formati veri del kit di oggi (C20) e quelli vecchi, ancora validi.
// Questo file NON va nell'elenco «file» di `sessioni/pubblicata.json`. Uso: claude plugin test sessioni
import { describe, expect, test } from 'claude-code/testing'

import type { Cosa } from '../types'
import { estraiCose, senzaDoppioni, stessaChat, voceElenco } from './register'

const cose = (t: string, chat = '') => estraiCose(t, chat).map(p => `${p.tipo} | ${p.titolo} | ${p.rif}`)
const OGGI = `✅ **FATTO**
Il disegno è pronto.

───
👉 **DA FARE TU**
A cosa serve: così vedi la stampa vera.
1. Carica il file di prova, solo dal computer

───
❓ **DOMANDE**

**DOMANDA B411 · Ti piace il disegno nuovo?**

📌 Di cosa parliamo: è la colonna accanto alla chat.

- **1 · Sì (consiglio).** Pro: pronto subito.
- **2 · No.** Mi dici cosa cambiare.

🛑 **DOMANDA B412 · Cancello i dati vecchi?**
1 · **Sì**
2 · **No** (il mio consiglio)

───
⚠️ **Aspettano te: 3**
- B25 · dal 16/12 · 🟡 Principale r27 · C9
- 18/12 · 🛑 · Concierge r3 · B345 · dove gira il robot
- Casa del Kit r16 · B355 · rami protetti: manca «Save changes»
- 🔎 Da provare: 4

⚙️ Motore: resta com'è`

describe('il messaggio di oggi', () => {
  test('ogni domanda, passo e promemoria, col suo tipo e senza sigle nel titolo', () => {
    expect(cose(OGGI, '🧩 📗 Casa del Kit r43 · pannello')).toEqual([
      'passo | Carica il file di prova, solo dal computer | ',
      'domanda | Ti piace il disegno nuovo? | ',
      'decisiva | Cancello i dati vecchi? | ',
      'domanda | Principale r27 · C9 | Principale r27',
      'decisiva | dove gira il robot | Concierge r3',
      'domanda | rami protetti: manca «Save changes» | ',
    ])
  })
  test('la riga del motore e il blocco dopo non finiscono nel testo della domanda', () => {
    for (const p of estraiCose(OGGI)) expect(/Motore|Aspettano/.test(p.testo)).toBe(false)
  })
  test('un promemoria della stessa domanda scritta sopra non si conta due volte', () => {
    expect(cose('❓ DOMANDE\n**DOMANDA B7 · Installo il kit?**\n1 · Sì\n2 · No\n───\n⚠️ Aspettano te: 1\n- B7 · installare il kit', '')).toEqual(['domanda | Installo il kit? | '])
  })
  test('la 🛑 scritta dopo il codice (forma di tools/domanda.py)', () => {
    expect(cose('❓ DOMANDE\n**DOMANDA B413 🛑 · Pubblico il pannello nuovo?**\n\n- **1 · Sì (consiglio).**\n- **2 · No.**')).toEqual(['decisiva | Pubblico il pannello nuovo? | '])
  })
  test('il formato di prima vale ancora', () => {
    expect(cose('❓ DOMANDE\n**DOMANDA 1** 🛑 Quale colore?\n1 · A\n2 · B\n**DOMANDA 2** Quale nome?\n───\n⚠️ Aspettano te\n- Principale 27 · la foto')).toEqual([
      'decisiva | Quale colore? | ', 'domanda | Quale nome? | ', 'domanda | Principale 27 · la foto | Principale 27',
    ])
  })
})

describe('la stessa chat, la stessa domanda', () => {
  test('col kit di oggi la versione sale e la chat resta quella; coi numeri di prima no', () => {
    expect(stessaChat('Principale r27', '🧩 🟡 Principale r30 ❓1 · x')).toBe(true)
    expect(stessaChat('Principale r27', '🧩 🟡 Principale r3 · x')).toBe(false)
    expect(stessaChat('Casa del Kit r16', '🧩 📗 Casa del Kit r43 · x')).toBe(true)
    expect(stessaChat('Principale 27', '🛎️ Principale 30 · x')).toBe(false)
  })
  const c = (id: string, titolo: string, testo: string, quando: string, progetto = 'RVC', rif = ''): Cosa => ({ id, sessione: 's-' + id, progetto, chat: id, tipo: 'domanda', titolo, testo, quando, rif, msg: '' }) as Cosa
  test('stesso codice in due chat dello stesso progetto: resta la più recente; in progetti diversi restano tutte e due', () => {
    const l = [c('a', 'Installo?', 'DOMANDA B7 · Installo?', '2026-12-20'), c('b', 'Installo il kit?', 'DOMANDA B7 · Installo il kit?', '2026-12-21'), c('c', 'Altro', 'DOMANDA B7 · Altro', '2026-12-19', 'Jona-ordini')]
    expect(senzaDoppioni(l, []).map(x => x.id)).toEqual(['b', 'c'])
  })
  test('un promemoria con lo stesso codice di una domanda vera sparisce', () => {
    const l = [c('a', 'Installo?', 'DOMANDA B7 · Installo?', '2026-12-20'), c('b', 'il kit', 'B7 · Skill r21 · il kit', '2026-12-21', 'RVC', 'Skill r21')]
    expect(senzaDoppioni(l, []).map(x => x.id)).toEqual(['a'])
  })
  test('le righe dell\'elenco in ordine diverso danno chat, codice e frase', () => {
    expect(voceElenco('B359 · incollare la versione 46')).toEqual({ rif: '', codice: 'B359', titolo: 'incollare la versione 46' })
    expect(voceElenco('16/12 · Principale r27 · B25 · 👉 C9: solo dal computer')).toEqual({ rif: 'Principale r27', codice: 'B25', titolo: '👉 C9: solo dal computer' })
  })
})
