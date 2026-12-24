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
  { id: 'session_aaaaaaaa02', title: '✓ CHIUSA Principale 2 · nel progetto A', repo: 'https://github.com/x/Progetto-A.git', min: 5 },
  { id: 'session_dddddddd04', title: '🟢 Principale 4 · progetto che il server non dice', repo: '', min: 6 },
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

prova('dubbi ' + VERSIONE, async $ => {
  const r = {
    'chat chiusa di A, messaggio': await chi($, { chat_id: 'session_aaaaaaaa02', catena: 'Principale' }),
    'chat chiusa di A, origine': await chi($, { chat_id: 'session_aaaaaaaa02', catena: 'Principale' }, false),
    'chat sconosciuta, origine': await chi($, { chat_id: IGNOTA }, false),
    'chat nota ma senza progetto, messaggio': await chi($, { chat_id: 'session_dddddddd04', catena: 'Principale' }),
  }
  expect(JSON.stringify(r, null, 1)).toBe('(prova fatta per mostrare, non per passare)')
})
