// Prova di `destinatario` (v0.13.1, 24/12): a chi va una risposta quando la scheda non dice il progetto.
// Il pannello si accende davvero (come in tools/giro-momento-pannello.py): le chat finte arrivano da list_sessions, il loro progetto da get_session.
import { describe, expect, mock, test } from 'claude-code/testing'
import { VERSIONE } from './register'
const ORA = Date.parse('2026-12-24T10:00:00Z')
const fa = (m: number) => new Date(ORA - m * 60_000).toISOString()
// Catena «Principale» in due progetti: in B il numero è più alto, quindi chi guarda solo il nome sceglie B.
const A3 = 'session_aaaaaaaa03', A5 = 'session_aaaaaaaa05', B9 = 'session_bbbbbbbb09', AX = 'session_aaaaaaaa99', IGNOTA = 'session_cccccccc01'
const CHAT = [
  { id: B9, title: '🟢 Principale 9 · nel progetto B', repo: 'https://github.com/x/Progetto-B.git', min: 1 },
  { id: A5, title: '🟢 Principale 5 · nel progetto A', repo: 'https://github.com/x/Progetto-A.git', min: 2 },
  { id: A3, title: '🟡 Principale 3 · nel progetto A', repo: 'https://github.com/x/Progetto-A.git', min: 3 },
  { id: AX, title: '🟢 Fuori catena · nel progetto A', repo: 'https://github.com/x/Progetto-A.git', min: 4 },
]
async function accendi($: any, on: any) {
  const orologio = mock.clock(on, { now: ORA })
  mock.store(on, {})
  on('session.surfaces', async () => ({ value: ['desktop'] }))
  on('command.run', async () => ({ text: '' }))
  for (const x of ['ui.open', 'ui.copy']) on(x, async () => ({ value: undefined }))
  on('mcp.call', async (_: unknown, e: any) => {
    const q = e.args ?? e.input ?? {}
    const di = (j: unknown) => ({ value: { content: [{ type: 'text', text: JSON.stringify(j) }], isError: false } })
    if (e.tool === 'list_sessions') return di({ data: CHAT.map(c => ({ id: c.id, title: c.title, status_bucket: 'SESSION_STATUS_BUCKET_WORKING', session_status: 'SESSION_STATUS_IDLE', created_at: fa(c.min + 3000), updated_at: fa(c.min) })), has_more: false })
    if (e.tool === 'list_events') return di({ data: [], has_more: false })
    const c = CHAT.find(x => x.id === q.session_id)
    if (e.tool === 'get_session' && c) return di({ id: c.id, session_context: { sources: [{ git_repository: { url: c.repo } }] } })
    return { value: { content: [{ type: 'text', text: 'non trovata' }], isError: true } }
  })
  await $.command.run({ command: 'sessioni', args: '' })
  await orologio.advance(400_000)
}
const VUOTA = { chat_id: '', chat_titolo: '', catena: '', repo: '', tutta_catena: false, nata: '' }
async function chi($: any, a: Record<string, unknown>, ultima = true): Promise<string | null> {
  const r = await $.command.run({ command: 'prova-destinatario', args: JSON.stringify({ a: { ...VUOTA, ...a }, ultima }) })
  if (!r?.text) throw new Error('il banco non ha chiamato destinatario: ' + JSON.stringify(r))
  return JSON.parse(r.text)?.id ?? null
}
const prova = (nome: string, corpo: ($: any) => Promise<void>) => test(nome, async ($: any, on: any) => { await accendi($, on); await corpo($) })

describe('destinatario ' + VERSIONE, () => {
  prova('a1 senza progetto, chat conosciuta di A: ultima della catena in A', async $ => {
    expect(await chi($, { chat_id: A3, catena: 'Principale' })).toBe(A5)
  })
  prova('a2 senza progetto, chat conosciuta di B: ultima della catena in B', async $ => {
    expect(await chi($, { chat_id: B9, catena: 'Principale' })).toBe(B9)
  })
  prova('b1 senza progetto, chat sconosciuta, con la catena: nessuno', async $ => {
    expect(await chi($, { chat_id: IGNOTA, catena: 'Principale' })).toBe(null)
  })
  prova('b2 senza progetto, chat sconosciuta, senza catena: nessuno', async $ => {
    expect(await chi($, { chat_id: IGNOTA, chat_titolo: 'Principale 9' })).toBe(null)
  })
  prova('c1 progetto scritto: come prima, ultima della catena di quel progetto', async $ => {
    expect(await chi($, { repo: 'x/Progetto-A', chat_id: A3, catena: 'Principale' })).toBe(A5)
    expect(await chi($, { repo: 'https://github.com/x/Progetto-B.git', chat_id: A3, catena: 'Principale' })).toBe(B9)
  })
  prova('c2 progetto scritto e chat sconosciuta: come prima (la catena; senza catena la chat scritta)', async $ => {
    expect(await chi($, { repo: 'x/Progetto-A', chat_id: IGNOTA, catena: 'Principale' })).toBe(A5)
    expect(await chi($, { repo: 'x/Progetto-A', chat_id: IGNOTA })).toBe(IGNOTA)
  })
  prova('d1 senza progetto e senza chat: come prima, il numero più alto della catena', async $ => {
    expect(await chi($, { catena: 'Principale' })).toBe(B9)
  })
  prova('d2 senza progetto e senza chat, solo il titolo o niente: come prima', async $ => {
    expect(await chi($, { chat_titolo: 'Fuori catena' })).toBe(AX)
    expect(await chi($, {})).toBe(null)
  })
  prova('e senza progetto, chat conosciuta senza catena o per l\'origine: la chat scritta', async $ => {
    expect(await chi($, { chat_id: AX })).toBe(AX)
    expect(await chi($, { chat_id: A3, catena: 'Principale' }, false)).toBe(A3)
  })
})
