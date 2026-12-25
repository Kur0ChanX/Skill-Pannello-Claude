import { expect, mock, test } from 'claude-code/testing'
import { azzeraPasso } from './register'
const PANE = { plugin: 'sessioni', component: 'Pane', requestId: 'sessioni', props: { title: 'Sessioni', isFocused: false, bodyColumns: 60, placement: 'dock', scroll: { offset: 0, bodyRows: 30 }, view: {} } } as const
const testo = (o: unknown) => ({ value: { isError: false, content: [{ type: 'text' as const, text: JSON.stringify(o) }] } })
const lascia = async () => { for (let i = 0; i < 1000; i++) await Promise.resolve() }
// 0.13.2 · Il pannello intero, con l'elenco delle chat aperto: niente sotto il 7° livello (foto di Mario 24/12: titoli
// sostituiti dall'indirizzo, 📌 dall'etichetta «Fissa»). Rossa con la 0.13.1.
test('0.13.2: elenco delle chat aperto, titolo e 📌 entro il 7° livello', async ($, on) => {
  azzeraPasso()
  const orologio = mock.clock(on, { now: Date.parse('2026-12-24T12:00:00Z') })
  on('command.register', () => ({ value: { command: 'sessioni' } }))
  on('ui.open', () => ({ value: { isPlaced: true } }))
  on('ui.toast', () => ({ value: undefined }))
  on('http.fetch', () => ({ value: { status: 404, ok: false, headers: {}, text: '' } }))
  on('session.surfaces', () => ({ value: ['desktop'] }))
  const negozio: Record<string, unknown> = {}
  on('store.get', (_: unknown, e: any) => ({ value: negozio[e?.key ?? e] }))
  on('store.set', (_: unknown, e: any) => { negozio[e?.key] = e?.value; return { value: undefined } })
  on('session.start', (_: unknown, e: any) => ({ cwd: e.cwd }))
  on('turn.complete', () => ({ text: '' }))
  on('mcp.call', (_: unknown, e: any) => e.tool === 'list_sessions' ? testo({ ccr: { data: [{ id: 'session_aaaaaaaaaa', title: 'RVC Main r187 · revisione', created_at: '2026-12-24T10:00:00Z', updated_at: '2026-12-24T11:00:00Z', status_bucket: 'SESSION_STATUS_BUCKET_IDLE', post_turn_summary: {} }], has_more: false } }) : testo({ ccr: { data: [] } }))
  on('tool.call', () => ({ result: { db_read: { found: false } }, text: 'No document.' }))
  await $.session.start({ cwd: '/', surface: 'desktop', isInteractive: true })
  await lascia(); await orologio.settle(); await lascia()
  const ui: any = await $.ui.mount({ ...PANE, surface: 'desktop' } as any)
  await ui.press({ key: 'sez-chat' }); await lascia()
  const radice = (await ui.findAll({ type: 'Box' }))[0]
  const fuori: string[] = []
  const visita = (n: any, l: number) => { if (!n || typeof n !== 'object') return; if (Array.isArray(n)) return n.forEach(x => visita(x, l)); const t = (n.children ?? []).filter((c: any) => typeof c === 'string').join(''); fuori.push(l + ' ' + n.type + ' ' + t); (n.children ?? []).forEach((c: any) => visita(c, l + 1)) }
  visita(radice, 1)
  expect(fuori.filter(x => +x.split(' ')[0] > 7)).toEqual([])
  expect(fuori.some(x => x.includes('RVC Main r187'))).toBe(true)
  expect(fuori.some(x => x.includes('📌'))).toBe(true)
})
