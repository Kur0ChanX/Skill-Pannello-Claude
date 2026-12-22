// L'elenco scritto per il telefono (C20). Uso: claude plugin test sessioni
import { describe, expect, test } from 'claude-code/testing'

import { gruppi, pulisci, rispondi, type Voce } from './elenco'

const v = (progetto: string, icona: string, titolo: string, x: Partial<Voce> = {}): Voce =>
  ({ progetto, icona, tipo: 'domanda', titolo, testo: titolo, chat: 'Main', link: 'https://claude.ai/code/session_x', qui: false, quando: '2026-12-22T10:00:00Z', ...x })
const B38 = '❓ **DOMANDA B38 · Disattivare una persona: cosa succede ai suoi ordini?**\n📌 Di cosa parliamo: quando una persona lascia il lavoro.\n1 · **Restano col suo nome** (il mio consiglio)\n2 · **Passano a chi gestisce**'
const TANTE = [1, 2, 3, 4, 5, 6, 7].map(n => v('RVC', '🛎️', `Domanda numero ${n}, quella di prova?`, { quando: `2026-12-2${n % 3}T10:00:00Z` }))
const LISTA: Voce[] = [
  ...TANTE,
  v('Jona', '👨🏻‍🍳', 'B38 · Disattivare una persona: cosa succede ai suoi ordini?', { testo: B38 }),
  v('Mod Claude', '🧩', 'metto nel kit queste tre correzioni?', { qui: true }),
  v('Strumenti', '🧰', 'Approva il permesso che ti chiede: apri la chat.', { tipo: 'permesso' }),
]

describe('la pagina iniziale', () => {
  test('un blocco per progetto con la sua icona, le urgenze prima, poi il progetto di questa chat', () => {
    const t = rispondi(LISTA, [], '', 'Mod Claude')
    const titoli = t.split('\n').filter(r => r.startsWith('### '))
    expect(titoli).toEqual(['### 🧰 STRUMENTI', '### 🧩 MOD CLAUDE', '### 🛎️ RVC', '### 👨🏻‍🍳 JONA'])
    expect(t).toContain('- 🔴 [Approva il permesso')
  })
  test('al massimo 3 righe per progetto, poi il comando per vederle tutte', () => {
    const t = rispondi(LISTA, [], '')
    expect(t.split('\n').filter(r => r.includes('Domanda numero')).length).toBe(3)
    expect(t).toContain('- … altre 4: scrivi `/sessioni rvc`')
  })
  test('la domanda di questa chat non ha un link che non porta da nessuna parte (E77)', () => {
    const riga = rispondi(LISTA, [], '').split('\n').find(r => r.includes('tre correzioni'))!
    expect(riga).toBe('- ❓ Metto nel kit queste tre correzioni? *(è in questa chat)*')
  })
  test('righe corte: mai oltre 70 caratteri di testo, tagliate a parola', () => {
    const t = rispondi([v('RVC', '🛎️', 'Una frase molto lunga che continua ancora e ancora senza mai finire, come quelle viste da Mario')], [], '')
    const testo = /\[([^\]]+)\]/u.exec(t)![1]!
    expect(testo.length <= 71).toBe(true)
    expect(testo.endsWith('…')).toBe(true)
  })
  test('niente da fare: lo dice, e dice chi lavora', () => {
    expect(rispondi([], [{ progetto: 'RVC', icona: '🛎️' }, { progetto: 'RVC', icona: '🛎️' }], '')).toBe('✅ **Niente ti aspetta.**\n\n---\n\n🟢 Al lavoro: 🛎️ RVC (2)')
  })
})

describe('un progetto solo', () => {
  test('solo le sue domande, intere, con le scelte e il consiglio', () => {
    const t = rispondi(LISTA, [], 'jona')
    expect(t).toContain('### 👨🏻‍🍳 JONA · 1')
    expect(t).toContain('❓ **B38 · Disattivare una persona: cosa succede ai suoi ordini?**')
    expect(t).toContain('quando una persona lascia il lavoro.')
    expect(t).toContain('- **1** · Restano col suo nome ← consiglio')
    expect(t).toContain('👉 [Apri «Main»](https://claude.ai/code/session_x) e scrivi `B38: 1`')
    expect(t).not.toContain('RVC')
  })
  test('5 per pagina, col comando per la pagina dopo; una pagina che non c\'è dà l\'ultima', () => {
    const una = rispondi(LISTA, [], 'rvc')
    expect(una).toContain('· 7 · pagina 1 di 2')
    expect(una.split('Domanda numero').length - 1).toBe(5)
    expect(una).toContain('Pagina dopo: `/sessioni rvc 2`')
    expect(rispondi(LISTA, [], 'RVC 2').split('Domanda numero').length - 1).toBe(2)
    expect(rispondi(LISTA, [], 'rvc 9')).toContain('pagina 2 di 2')
  })
  test('nome a metà, con lo spazio, sbagliato, o di un progetto senza domande', () => {
    expect(rispondi(LISTA, [], 'mod claude')).toContain('### 🧩 MOD CLAUDE')
    expect(rispondi(LISTA, [], 'claude')).toContain('### 🧩 MOD CLAUDE')
    expect(rispondi(LISTA, [], 'pizza')).toContain('Non conosco «pizza»')
    expect(rispondi(LISTA, [], 'pizza')).toContain('`/sessioni jona`')
    expect(rispondi(LISTA, [], 'pronti', '', 'sessioni', ['Pronti in Tavola'])).toContain('Pronti in Tavola: niente ti aspetta')
  })
})

test('il titolo si pulisce: codice a parte, niente indirizzi, maiuscola', () => {
  expect(pulisci('B40: rispondi «1» per il sì')).toEqual({ codice: 'B40', frase: 'Rispondi «1» per il sì' })
  expect(pulisci('te la ripropongo: metto nel kit?').frase).toBe('Metto nel kit?')
  expect(gruppi([]).length).toBe(0)
})
