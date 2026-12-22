// Il pannello VERO montato con chat finte (C20): cosa si vede, i clic, il telefono. Rete, negozio e orologio finti.
// Questo file NON va nell'elenco «file» di `sessioni/pubblicata.json`. Uso: claude plugin test sessioni
import { describe, expect, mock, test } from 'claude-code/testing'

import { azzeraPasso } from './register'

const ORA = Date.parse('2026-12-22T11:00:00Z')
const fa = (minuti: number): string => new Date(ORA - minuti * 60_000).toISOString()
type Finta = { id: string; title: string; status_bucket: string; min: number; testo?: string }
const ORDINI = '❓ DOMANDE\n**DOMANDA B38 · Disattivare una persona: cosa succede ai suoi ordini?**\nQuando una persona lascia il lavoro, i suoi ordini restano nello storico.\n1 · **Restano col suo nome** (il mio consiglio)\n2 · **Passano a chi gestisce**\n3 · **Decido volta per volta**'
const CHAT: Finta[] = [
  { id: 'session_a', title: '🛎️ 🔴 Video r4 · ferma', status_bucket: 'SESSION_STATUS_BUCKET_FAILED', min: 12 },
  { id: 'session_b', title: '👨🏻‍🍳 🟡 Principale r31 ❓1 · persone', status_bucket: 'SESSION_STATUS_BUCKET_BLOCKED', min: 180, testo: ORDINI },
  { id: 'session_c', title: '🧩 🟡 Skill r21 ❓1 · kit', status_bucket: 'SESSION_STATUS_BUCKET_COMPLETED', min: 1500, testo: '❓ DOMANDE\n**DOMANDA B7 · Installo qui il kit nuovo?**\n1 · **Sì** (il mio consiglio)\n2 · **No**' },
  { id: 'session_d', title: '🛎️ 🟢 Main r52 · pulizie', status_bucket: 'SESSION_STATUS_BUCKET_WORKING', min: 1 },
  { id: 'session_e', title: '🧩 🟢 Casa r43 · pannello nuovo', status_bucket: 'SESSION_STATUS_BUCKET_WORKING', min: 2 },
]
const riga = (c: Finta) => ({ id: c.id, title: c.title, status_bucket: c.status_bucket, created_at: fa(c.min + 3000), updated_at: fa(c.min) })

export function mondo(on: any, chat: readonly Finta[] = CHAT, copie: string[] = []) {
  azzeraPasso()
  const orologio = mock.clock(on, { now: ORA })
  mock.store(on, Object.fromEntries(chat.map(c => ['repo:' + c.id, ''])))
  on('session.surfaces', async () => ({ value: ['desktop'] }))
  on('ui.copy', async (_: unknown, e: { text: string }) => { copie.push(e.text); return { value: undefined } })
  on('ui.open', async () => ({ value: undefined }))
  on('command.run', async () => ({ text: '' }))
  on('mcp.call', async (_: unknown, e: any) => {
    const di = (j: unknown) => ({ value: { content: [{ type: 'text', text: JSON.stringify(j) }], isError: false } })
    const a = e.args ?? e.input ?? {}
    if (e.tool === 'list_sessions') return di({ data: chat.map(riga), has_more: false })
    if (e.tool === 'list_events') {
      const c = chat.find(x => x.id === a.session_id)
      return di({ data: c?.testo ? [{ created_at: fa(c.min), assistant: { uuid: 'm-' + c.id, message: { content: [{ type: 'text', text: c.testo }] } } }] : [], has_more: false })
    }

    return { value: { content: [{ type: 'text', text: 'non c\'è' }], isError: true } }
  })

  return orologio
}
export async function apriPannello($: any, orologio: { advance: (ms: number) => Promise<void> }, surface = 'desktop') {
  await $.command.run({ command: 'sessioni', args: '' })
  await orologio.advance(400_000)

  return $.ui.mount({ plugin: 'sessioni', component: 'Pane', requestId: 'sessioni', props: {}, surface })
}

describe('il pannello montato', () => {
  test('una cosa sta in una corsia sola, coi numeri giusti', async ($, on) => {
    const ui = await apriPannello($, mondo(on))
    console.log('ALBERO ' + JSON.stringify(await ui.drawn()))
    expect(await ui.find({ type: 'Text', text: '3 cose ti aspettano' })).toBeDefined()
  })
})
