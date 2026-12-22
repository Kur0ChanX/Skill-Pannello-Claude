// Prove della divisione in corsie del pannello (C20, Mario 22/12: «senza cose doppie», «in base tutto alle priorità»).
// Questo file NON va nell'elenco «file» di `sessioni/pubblicata.json`. Uso: claude plugin test sessioni
import { describe, expect, test } from 'claude-code/testing'

import { corsie, giaInCorsia, risposta, scelte, type Fonte } from './corsie'
import type { Cosa, Sessione, Tipo } from '../types'

const ORA = '2026-12-22T10:00:00.000Z'
const cosa = (sessione: string, tipo: Tipo, piu: Partial<Cosa> = {}): Cosa => ({
  id: `${sessione}-${tipo}-${piu.titolo ?? ''}`, sessione, progetto: 'Jona', chat: sessione, tipo, titolo: 'Una cosa', testo: '', quando: ORA, rif: '', msg: 'm', ...piu,
})
const chat = (id: string, piu: Partial<Sessione> = {}): Sessione => ({
  id, titolo: `Main ${id}`, creata: ORA, aggiornata: ORA, secchio: '', progetto: 'Jona', cosa: '', chiede: '', padre: '', ...piu,
})
const fonte = (piu: Partial<Fonte>): Fonte => ({ cose: [], errori: [], lavorano: [], ferme: new Set(), nome: s => s.titolo, progetto: s => s.progetto, ...piu })
const dove = (f: Fonte) => { const c = corsie(f); return { adesso: c.adesso.map(r => r.sessione), chiedono: c.chiedono.map(r => r.sessione), lavoro: c.lavoro.map(r => r.sessione) } }

describe('una chat sta in un posto solo', () => {
  test('errore, domanda e lavoro insieme: solo in Adesso', () => {
    expect(dove(fonte({ cose: [cosa('a', 'domanda')], errori: [chat('a')], lavorano: [chat('a')] }))).toEqual({ adesso: ['a'], chiedono: [], lavoro: [] })
  })
  test('domanda e lavoro insieme: solo in Ti chiedono', () => {
    expect(dove(fonte({ cose: [cosa('a', 'domanda')], lavorano: [chat('a'), chat('b')] }))).toEqual({ adesso: [], chiedono: ['a'], lavoro: ['b'] })
  })
  test('decisiva e domanda della stessa chat: tutte e due in Adesso, la decisiva prima', () => {
    const c = corsie(fonte({ cose: [cosa('a', 'domanda'), cosa('a', 'decisiva')] }))
    expect(c.adesso.map(r => r.cosa?.tipo)).toEqual(['decisiva', 'domanda'])
    expect(c.chiedono).toEqual([])
  })
  test('la stessa chat data due volte dal server: una riga sola', () => {
    expect(dove(fonte({ errori: [chat('a'), chat('a')], lavorano: [chat('b'), chat('b')] }))).toEqual({ adesso: ['a'], chiedono: [], lavoro: ['b'] })
  })
})

describe('ordine per urgenza', () => {
  test('permesso, decisiva, errore', () => {
    expect(dove(fonte({ cose: [cosa('d', 'decisiva'), cosa('p', 'permesso')], errori: [chat('e')] })).adesso).toEqual(['p', 'd', 'e'])
  })
  test('prima la chat ferma per Mario, poi la priorità della scheda, poi la più vecchia', () => {
    const cose = [
      cosa('nuova', 'domanda', { quando: '2026-12-22T09:00:00.000Z' }),
      cosa('vecchia', 'domanda', { quando: '2026-12-16T09:00:00.000Z' }),
      cosa('blocca', 'passo', { priorita: 1 }),
      cosa('ferma', 'passo', { priorita: 3 }),
    ]
    expect(dove(fonte({ cose, ferme: new Set(['ferma']) })).chiedono).toEqual(['ferma', 'blocca', 'vecchia', 'nuova'])
  })
  test('le cose della stessa chat restano vicine', () => {
    const cose = [cosa('a', 'domanda', { titolo: '1' }), cosa('b', 'domanda', { quando: '2026-12-22T09:30:00.000Z' }), cosa('a', 'domanda', { titolo: '2', quando: '2026-12-22T09:00:00.000Z' })]
    expect(dove(fonte({ cose })).chiedono).toEqual(['a', 'a', 'b'])
  })
  test('i controlli non stanno nelle corsie', () => {
    expect(dove(fonte({ cose: [cosa('a', 'controllo')], lavorano: [chat('a')] }))).toEqual({ adesso: [], chiedono: [], lavoro: ['a'] })
  })
  test('zero cose: tre corsie vuote', () => {
    expect(corsie(fonte({}))).toEqual({ adesso: [], chiedono: [], lavoro: [] })
  })
})

describe('risposte col clic', () => {
  const testo = 'DOMANDA B412 · Quale disegno?\n\n- **1 · Disegno B, a corsie (consiglio).** Pro: schematico.\n- **2 · Disegno A.** Pro: colori.\n3 · Nessuno dei due\nAltro testo 5 · no'
  test('numero, testo corto e consiglio', () => {
    expect(scelte(testo)).toEqual([
      { n: 1, testo: 'Disegno B, a corsie', consiglio: true, nota: 'Pro: schematico.' },
      { n: 2, testo: 'Disegno A', consiglio: false, nota: 'Pro: colori.' },
      { n: 3, testo: 'Nessuno dei due', consiglio: false, nota: '' },
    ])
  })
  test('una scelta sola, o numeri con un buco: nessun tasto', () => {
    expect(scelte('1 · Sì')).toEqual([])
    expect(scelte('1 · Sì\n3 · No')).toEqual([])
  })
  test('due domande nello stesso testo: nessun tasto (non si saprebbe a quale risponde)', () => {
    expect(scelte('1 · Sì\n2 · No\n1 · Rosso\n2 · Blu')).toEqual([])
  })
  test('la risposta copiata dice a quale domanda', () => {
    expect(risposta(cosa('a', 'domanda', { titolo: 'DOMANDA B412 · Quale disegno?' }), 1)).toBe('B412: 1')
    expect(risposta(cosa('a', 'domanda', { titolo: 'Quale disegno?', testo }), 2)).toBe('B412: 2')
    expect(risposta(cosa('a', 'domanda', { titolo: 'Vanno bene le foto?' }), 2)).toBe('«Vanno bene le foto?»: 2')
  })
})

describe('la domanda di questa chat non si vede due volte', () => {
  const c = corsie(fonte({ cose: [cosa('a', 'domanda', { titolo: 'DOMANDA B412 · Quale disegno?' }), cosa('b', 'domanda', { titolo: 'Vanno bene le foto?' })] }))
  test('stesso codice, o stesso titolo: già in corsia', () => {
    expect(giaInCorsia('DOMANDA B412 · Quale disegno preferisci?\n1 · A', c)).toBe(true)
    expect(giaInCorsia('**Vanno bene le foto?** Guardale.', c)).toBe(true)
  })
  test('una domanda nuova: si mostra', () => {
    expect(giaInCorsia('DOMANDA B413 · Altra cosa?', c)).toBe(false)
  })
})

describe('le scelte scritte nei due modi', () => {
  const attese = ['Restano col suo nome', 'Passano a chi gestisce']
  test('grassetto dopo il numero', () => {
    const s = scelte('1 · **Restano col suo nome** (il mio consiglio): come oggi.\n2 · **Passano a chi gestisce**: si vedono lì.')
    expect(s.map(x => x.testo)).toEqual(attese)
    expect(s.map(x => x.consiglio)).toEqual([true, false])
  })
  test('grassetto che prende anche il numero, o nessun grassetto', () => {
    expect(scelte('**1 · Restano col suo nome** (consiglio)\n**2 · Passano a chi gestisce**').map(x => x.testo)).toEqual(attese)
    expect(scelte('1 · Restano col suo nome (consiglio)\n2 · Passano a chi gestisce.').map(x => x.testo)).toEqual(attese)
  })
})
