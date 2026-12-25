// 0.13.2 · Foto di Mario 24/12 (PC, app desktop): caselle bianche e vuote, elenco delle chat con l'indirizzo al posto del
// titolo, 📌 diventati «Fissa». L'app sul PC disegna solo fino al 7° livello di scatole: dall'8° in giù non mostra niente
// (si vedevano «Mostra tutte (9)» al 7° e le date al 6°; i titoli all'8° no). Livello 1 = la scatola del pannello.
// Con la 0.13.1 queste prove sono rosse.
import { expect, test } from 'claude-code/testing'
import { disegna } from './disegno'

const MAX = 7
const el: any = { Box: 'Box', Text: 'Text', Button: 'Button', Link: 'Link', Svg: 'Svg' }
const azioni: any = new Proxy({}, { get: () => () => undefined })
type Nodo = { type: string; props?: any; children?: unknown[] }
// Ogni nodo col suo livello; la radice del disegno sta dentro la scatola del pannello, quindi parte da 2.
function visita(n: unknown, livello: number, fuori: { type: string; livello: number; testo: string }[]) {
  if (!n || typeof n !== 'object') return
  if (Array.isArray(n)) { for (const x of n) visita(x, livello, fuori); return }
  const x = n as Nodo
  const testo = (x.children ?? []).filter(c => typeof c === 'string').join('')
  fuori.push({ type: x.type, livello, testo })
  for (const c of x.children ?? []) visita(c, livello + 1, fuori)
}
const cosa = (id: string, titolo: string, testo = '') => ({ id, sessione: 'session_altraaaaaa', chat: 'RVC Main r187', progetto: 'RVC', titolo, testo, tipo: 'domanda', quando: '2026-12-24T10:00:00Z', link: 'https://claude.ai/code/session_altraaaaaa', rif: '' })
const riga = (c: any) => ({ chiave: c.id, sessione: c.sessione, progetto: c.progetto, chat: c.chat, cosa: c, di: null, quando: c.quando })
const lavora = { chiave: 'l1', sessione: 'session_lavoraaaaa', progetto: 'RVC', chat: 'Concierge r69', cosa: null, di: { cosa: 'Sto rifacendo la cassa' }, quando: '2026-12-24T10:00:00Z' }
const quadro = (extra: Record<string, unknown> = {}): any => ({
  corsie: { adesso: [riga(cosa('a1', 'Approva il nuovo menù'))], chiedono: [riga(cosa('c1', 'Quale colore per il bottone?', 'Quale colore?\n1 · Blu — più calmo\n2 · Rosso (consiglio)'))], lavoro: [lavora] },
  aspettano: 2, attesa: '', progetti: [{ id: 'RVC', nome: 'RVC' }], scelto: '', aperta: '', qui: '', rimanda: '', copiata: '', testi: {},
  vecchie: 3, conVecchie: false, lunga: false, caselle: { prova: 1, dopo: 0, fatte: 2, perse: 0 }, casella: '', righeCasella: [],
  tempo: () => '10 min fa', daUnGiorno: () => false, ...extra,
})
const nodi = (d: any) => { const f: { type: string; livello: number; testo: string }[] = []; visita(disegna(el, d, azioni), 2, f); return f }
const troppoGiu = (f: ReturnType<typeof nodi>) => f.filter(x => x.livello > MAX).map(x => `${x.type}@${x.livello}${x.testo ? ' «' + x.testo + '»' : ''}`)
const visibile = (f: ReturnType<typeof nodi>, s: string) => f.some(x => x.livello <= MAX && x.testo.includes(s))

test('0.13.2: nelle corsie titoli, progetto e ora stanno entro il 7° livello', () => {
  const f = nodi(quadro())
  expect(troppoGiu(f)).toEqual([])
  for (const s of ['Approva il nuovo menù', 'Quale colore per il bottone?', 'Sto rifacendo la cassa', '10 min fa', 'Concierge r69']) expect(visibile(f, s)).toBe(true)
})
test('0.13.2: una domanda aperta (scelte e tasti) sta entro il 7° livello', () => {
  const f = nodi(quadro({ aperta: 'c1', rimanda: 'c1' }))
  expect(troppoGiu(f)).toEqual([])
  for (const s of ['Blu', 'Rosso', 'Fatto', 'Più tardi', 'Domani alle 8']) expect(visibile(f, s)).toBe(true)
})
test('0.13.2: le 4 caselle in fondo e quella aperta stanno entro il 7° livello', () => {
  const f = nodi(quadro({ casella: 'fatte', righeCasella: [riga(cosa('f1', 'Domanda già fatta'))] }))
  expect(troppoGiu(f)).toEqual([])
  for (const s of ['Da provare', 'Più tardi', 'Fatte', 'Forse perse', 'Domanda già fatta']) expect(visibile(f, s)).toBe(true)
})
