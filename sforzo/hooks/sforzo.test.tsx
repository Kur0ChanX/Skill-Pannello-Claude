import { describe, expect, test } from 'claude-code/testing'

import { decidi, proteggi, rigaSotto, scegli, tocca_consegne, zonaDalKit } from './register'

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

// Il .claude/riassunto.json del Kit 76, com'è nel pacchetto.
const RIASSUNTO_KIT = JSON.stringify({
  metodo: 'riassunto', finestra: 395000, da_fermo: true, preavvisi: [200000, 270000], quiz: 'giorno', rete: 'consegne', catene: {},
})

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
    expect(scegli('massima cura attenzione e ragionamento e genialità').livello).toBe('xhigh')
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
  test('consegne: mai abbassare', () => {
    expect(scegli('rapido: passa le consegne').livello).toBe(null)
    expect(scegli('ciao, apri la sessione nuova').livello).toBe(null)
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

describe('la riga sotto la risposta', () => {
  const base = { da: 'xhigh' as const, a: 'xhigh' as const, motivo: '', protetta: '', poi: '', fisso: false }
  test('nomi come nel selettore dell’app', () => {
    expect(rigaSotto({ ...base, a: 'low', motivo: 'solo un saluto o un grazie' })).toBe('🧠 Sforzo: Basso invece di Extra · solo un saluto o un grazie')
    expect(rigaSotto({ ...base, protetta: 'chat vicina al riassunto' })).toBe('🧠 Sforzo: resta Extra · chat vicina al riassunto')
    expect(rigaSotto({ ...base, a: 'high', fisso: true })).toBe('🧠 Sforzo: Alto invece di Extra (fisso da te)')
    expect(rigaSotto({ ...base, motivo: 'nessun segnale: livello della chat' })).toBe('')
  })
})

describe('col kit', () => {
  test('zona dei preavvisi letta dal riassunto.json del kit', () => {
    expect(zonaDalKit(RIASSUNTO_KIT)).toBe(270000)
    expect(zonaDalKit(JSON.stringify({ preavvisi: [200000, 250000] }))).toBe(250000)
    expect(zonaDalKit(null)).toBe(270000)
    expect(zonaDalKit('non è json')).toBe(270000)
    expect(zonaDalKit(JSON.stringify({ preavvisi: [5] }))).toBe(270000)
  })
  test('le difese tolgono solo gli abbassamenti', () => {
    const p = { contesto: 0, zona: 270000, dopoRiassunto: false }
    expect(proteggi(scegli('grazie'), p).livello).toBe('low')
    expect(proteggi(scegli('grazie'), { ...p, contesto: 280000 }).livello).toBe(null)
    expect(proteggi(scegli('grazie'), { ...p, dopoRiassunto: true }).livello).toBe(null)
    expect(proteggi(scegli('c’è un bug'), { ...p, contesto: 280000 }).livello).toBe('high') // alzare resta
  })
  test('riconosce le consegne nelle chiamate', () => {
    expect(tocca_consegne('Skill', { skill: 'consegne' })).toBe(true)
    expect(tocca_consegne('Bash', { command: 'python3 -I tools/consegne.py fatti --id x' })).toBe(true)
    expect(tocca_consegne('Read', { file_path: '/home/user/X/.claude/skills/consegne/SKILL.md' })).toBe(true)
    expect(tocca_consegne('mcp__claude-code-remote__create_session', {})).toBe(true)
    expect(tocca_consegne('Bash', { command: 'git status' })).toBe(false)
  })
})

describe('nella chat', () => {
  const avvio = async ($: any, on: any, visti: unknown[], contesto = 1000, stopBlocca = false) => {
    on('command.register', () => ({ value: { command: 'sforzo' } }))
    on('classic.Stop', () => (stopBlocca ? { block: 'cancello-fatto: manca la prova' } : {}))
    on('fs.read', () => ({ value: RIASSUNTO_KIT }))
    on('session.start', (_: unknown, e: any) => ({ cwd: e.cwd }))
    on('prompt.submit', (_: unknown, e: any) => ({ text: e.text }))
    on('turn.complete', (_: unknown, e: any) => ({ text: e.answer }))
    on('tool.call', () => ({ result: {} }))
    on('session.compact', (_: unknown, e: any) => ({ messages: e.messages }))
    on('turn.step', async function* (_: unknown, e: any) {
      visti.push(e.effort)
      const usage = { input_tokens: contesto, output_tokens: 1, cache_read_input_tokens: 0, cache_creation_input_tokens: 0, model: 'opus' }
      if (e.messageCount === 2) yield { kind: 'tool', index: 1, id: 'x', name: 'Bash' } // un passo che chiama uno strumento
      // I pezzi «engine» (apertura e chiusura del blocco) li manda solo il motore vero: qui non si possono finti.
      // Che la riga entri prima della chiusura lo prova la chat dal vivo (registro della chat, 12/12).
      yield { kind: 'text', index: 0, text: 'ok' }
      yield { kind: 'stop', stopReason: e.messageCount === 2 ? 'tool_use' : 'end_turn', usage }

      return { turnId: e.turnId, index: e.index, answer: 'ok', toolUses: [], stopReason: 'end_turn', usage }
    })
    await $.session.start({ cwd: '/', surface: 'mobile', isInteractive: true })
  }
  // Ritorna il testo della risposta come lo vede Mario (anche sul telefono). conStrumento = passo che chiama uno strumento.
  const passo = async ($: any, effort: string, agentId?: string, conStrumento = false) => {
    const stream = $.turn.step({ turnId: 't', index: 0, model: 'opus', effort, messageCount: conStrumento ? 2 : 1, ...(agentId ? { agentId } : {}) })
    let testo = ''
    for await (const c of stream) if (c.kind === 'text') testo += c.text

    return testo
  }
  const scrivo = ($: any, text: string, kind = 'bridge') => $.prompt.submit({ text, wait: false, origin: { kind } })
  const fine = ($: any) => $.turn.complete({ turnId: 't', reason: 'answer', answer: 'ok' } as any)

  test('«grazie» va su basso; sotto-agenti e avvisi automatici restano com’erano', async ($, on) => {
    const visti: unknown[] = []
    await avvio($, on, visti)
    await scrivo($, 'grazie')
    expect(await passo($, 'xhigh', undefined, true)).toBe('ok') // passo con uno strumento: niente riga
    expect(await passo($, 'xhigh', 'agente-1')).toBe('ok') // sotto-agente: niente riga
    // ultima risposta: la riga dentro il testo (il telefono la vede), una volta sola, e niente nota doppia
    expect(await passo($, 'xhigh')).toBe('ok\n\n_🧠 Sforzo: Basso invece di Extra · solo un saluto o un grazie_')
    expect(await passo($, 'xhigh')).toBe('ok')
    expect((await fine($)).text).toBe('ok')
    await scrivo($, 'grazie', 'task-notification')
    expect(await passo($, 'xhigh')).toBe('ok') // avviso automatico: nessuna riga
    expect((await fine($)).text).toBe('ok')
    expect(visti).toEqual(['low', 'xhigh', 'low', 'low', 'xhigh'])
  })

  test('turno finito senza testo: la riga resta come nota sotto', async ($, on) => {
    const visti: unknown[] = []
    await avvio($, on, visti)
    await scrivo($, 'grazie')
    await passo($, 'xhigh', undefined, true)
    expect((await fine($)).text).toBe('🧠 Sforzo: Basso invece di Extra · solo un saluto o un grazie')
  })

  test('un controllo del kit che blocca la fine: la correzione va al livello della chat', async ($, on) => {
    const visti: unknown[] = []
    await avvio($, on, visti, 1000, true)
    await scrivo($, 'grazie')
    await passo($, 'xhigh')
    await $.classic.Stop({ stop_hook_active: false } as any)
    await passo($, 'xhigh')
    expect(visti).toEqual(['low', 'xhigh'])
    expect((await fine($)).text).toBe('ok') // la riga era già nella prima risposta
  })

  test('consegne iniziate nel turno: da lì livello della chat', async ($, on) => {
    const visti: unknown[] = []
    await avvio($, on, visti)
    await scrivo($, 'grazie')
    await passo($, 'xhigh')
    await $.tool.call({ tool: 'Skill', skill: 'consegne' } as any)
    await passo($, 'xhigh')
    expect(visti).toEqual(['low', 'xhigh'])
  })

  test('dopo il riassunto (Compattazione Ynoy) il primo messaggio riparte a livello pieno, poi torna normale', async ($, on) => {
    const visti: unknown[] = []
    await avvio($, on, visti)
    await $.session.compact({ trigger: 'auto', messages: [{ role: 'user', text: 'riassunto', toolUses: [] }] } as any)
    await scrivo($, 'ok grazie')
    await passo($, 'xhigh')
    await fine($)
    await scrivo($, 'grazie')
    await passo($, 'xhigh')
    expect(visti).toEqual(['xhigh', 'low'])
  })

  test('chat nella zona dei preavvisi del kit (270k): niente abbassamenti', async ($, on) => {
    const visti: unknown[] = []
    await avvio($, on, visti, 280_000)
    await scrivo($, 'ciao')
    await passo($, 'xhigh') // il primo passo misura la chat: 280k
    await fine($)
    await scrivo($, 'grazie')
    expect(await passo($, 'xhigh')).toBe('ok\n\n_🧠 Sforzo: resta Extra · chat vicina al riassunto_')
    expect(visti).toEqual(['low', 'xhigh'])
  })

  test('Claude sa che la riga la scrive solo la mod', async ($, on) => {
    on('prompt.compose', () => ({ sections: [{ id: 'intro', text: 'x', scope: 'shared' }] }))
    const r = await $.prompt.compose({ model: 'opus', promptModel: 'opus', surfaces: [], tools: [], outputStyle: null, traits: [] } as any)
    expect(r.sections.at(-1)).toMatchObject({ id: 'sforzo:riga', scope: 'session' })
    expect(r.sections.at(-1)?.text).toContain('non scriverle mai')
  })

  test('/sforzo alto fissa il livello, e la riga lo mostra sul telefono', async ($, on) => {
    const visti: unknown[] = []
    await avvio($, on, visti)
    const r = await $.command.run({ command: 'sforzo', args: 'alto' } as any)
    expect(JSON.stringify(r)).toContain('fisso su «Alto»')
    await scrivo($, 'grazie')
    await passo($, 'xhigh')
    expect(visti).toEqual(['high'])

    const ui = await $.ui.mount({ ...BAND, surface: 'mobile' } as any)
    expect((await ui.find({ type: 'Text', text: /Ragionamento fisso: Alto/ }))?.text).toContain('Alto')
    await ui.unmount()
  })
})
