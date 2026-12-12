import { describe, expect, test } from 'claude-code/testing'

import { decidi, scegli } from './register'

const BAND = {
  plugin: 'sforzo',
  component: 'AbovePrompt',
  props: {
    hasSurvey: false,
    isCollapsed: false,
    isWorking: false,
    maxRows: 10,
    bodyColumns: 40,
    scroll: { offset: 0, bodyRows: 9 },
    view: {},
  },
} as const

describe('le regole', () => {
  test('messaggi semplici: meno ragionamento', () => {
    expect(scegli('grazie!').livello).toBe('low')
    expect(scegli('Ciao').livello).toBe('low')
    expect(scegli('rapido: che versione è?').livello).toBe('low')
    expect(scegli('quanto costa?').livello).toBe('medium')
  })
  test('lavori difficili: più ragionamento', () => {
    expect(scegli('c’è un bug nel login').livello).toBe('high')
    expect(scegli('Spiegami perché non funziona, fai un piano').livello).toBe('xhigh')
    expect(scegli('pensaci bene prima di rispondere').livello).toBe('xhigh')
    expect(scegli('rapido: c’è un errore').livello).toBe('medium')
  })
  test('nessun segnale: resta il livello della chat', () => {
    expect(scegli('prova questo', true).livello).toBe(null)
    expect(scegli('prova questo').livello).toBe(null)
    expect(scegli('2').livello).toBe(null)
    expect(scegli('sì').livello).toBe(null)
    expect(scegli('ok vai').livello).toBe(null)
    expect(scegli('pianoforte nuovo').livello).toBe(null)
  })
  test('tetto e minimo rispetto alla chat', () => {
    expect(decidi('auto', scegli('grazie'), 'xhigh')).toBe('low')
    expect(decidi('auto', scegli('quanto costa?'), 'low')).toBe(undefined) // mai alzare per una domanda breve
    expect(decidi('auto', scegli('c’è un bug'), 'xhigh')).toBe(undefined) // mai abbassare un lavoro difficile
    expect(decidi('auto', scegli('c’è un bug'), 'medium')).toBe('high')
    expect(decidi('high', null, 'xhigh')).toBe('high')
    expect(decidi('auto', null, 'xhigh')).toBe(undefined)
  })
})

describe('nella chat', () => {
  const avvio = async ($: any, on: any, visti: unknown[]) => {
    on('command.register', () => ({ value: { command: 'sforzo' } }))
    on('session.start', (_: unknown, e: any) => ({ cwd: e.cwd }))
    on('prompt.submit', (_: unknown, e: any) => ({ text: e.text }))
    on('turn.complete', () => ({ text: '' }))
    on('turn.step', async function* (_: unknown, e: any) {
      visti.push(e.effort)

      return { turnId: e.turnId, index: e.index, answer: 'ok', toolUses: [], stopReason: 'end_turn', usage: null }
    })
    await $.session.start({ cwd: '/', surface: 'mobile', isInteractive: true })
  }
  const passo = async ($: any, effort: string, agentId?: string) => {
    const stream = $.turn.step({ turnId: 't', index: 0, model: 'opus', effort, messageCount: 1, ...(agentId ? { agentId } : {}) })
    for await (const _ of stream) {
      // niente pezzi
    }
  }

  test('«grazie» va su basso, poi il turno dopo un avviso resta com’è', async ($, on) => {
    const visti: unknown[] = []
    await avvio($, on, visti)
    await $.prompt.submit({ text: 'grazie', wait: false, origin: { kind: 'bridge' } })
    await passo($, 'xhigh')
    await passo($, 'xhigh', 'agente-1') // sotto-agente: non si tocca
    await $.turn.complete({ turnId: 't', reason: 'answer' } as any)
    await $.prompt.submit({ text: 'grazie', wait: false, origin: { kind: 'task-notification' } })
    await passo($, 'xhigh')
    expect(visti).toEqual(['low', 'xhigh', 'xhigh'])
  })

  test('/sforzo alto fissa il livello, e la riga lo mostra sul telefono', async ($, on) => {
    const visti: unknown[] = []
    await avvio($, on, visti)
    const r = await $.command.run({ command: 'sforzo', args: 'alto' } as any)
    expect(JSON.stringify(r)).toContain('fisso su «alto»')
    await $.prompt.submit({ text: 'grazie', wait: false, origin: { kind: 'bridge' } })
    await passo($, 'xhigh')
    expect(visti).toEqual(['high'])

    const ui = await $.ui.mount({ ...BAND, surface: 'mobile' } as any)
    expect((await ui.find({ type: 'Text', text: /Ragionamento fisso: alto/ }))?.text).toContain('alto')
    await ui.press({ key: 'sforzo-auto' } as any)
    const ui2 = await $.ui.mount({ ...BAND, surface: 'mobile' } as any)
    expect((await ui2.find({ type: 'Text', text: /Auto/ }))?.text).toContain('Auto')
    await ui.unmount()
    await ui2.unmount()
  })
})
