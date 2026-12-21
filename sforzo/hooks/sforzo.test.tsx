import { describe, expect, mock, test } from 'claude-code/testing'

import { PROMEMORIA_VIA, filtraSkill, SKILL_USATE, SKILL_RECENTI, DIFFERITI, pesiStrumenti, testoStrumenti, CACHE, IMPRONTE, impronta, COSTI, aggiornaCosti, testoCosti, decidiPausa, quandoFermo, FERMO, FERMO_DA, FERMO_DOPO, FERMO_MARGINE, BATTITO_DA, COMPATTA_DA, MAX_BATTITI, COPIA, NON_SCEGLIE, nuovoFiltro, rigaCopiata,
  sogliaDalKit, oraRoma, serbatoioDa, righeSerbatoio, avvisoSettimana } from './register'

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
  finestra: 395000, da_fermo: true, preavvisi: [200000, 270000], quiz: 'giorno', catene: {},
})

// Le chat vecchie hanno nel contesto le righe «🧠 Sforzo» di prima del B374: Claude le può ancora copiare. Il filtro resta.
describe('il filtro delle righe copiate', () => {
  test('riconosce una riga copiata, non una frase di Claude che la cita', () => {
    expect(rigaCopiata('_🧠 Sforzo: Opus · Extra · nessun cambio_')).toBe(true)
    expect(rigaCopiata('  _🧠 Sforzo: Opus')).toBe(true)
    expect(rigaCopiata('- Riga: «🧠 Sforzo: Opus · Extra»')).toBe(false)
    expect(rigaCopiata('_nota in corsivo_')).toBe(false)
  })
  test('filtro: toglie le righe copiate anche spezzate fra più pezzi, il resto passa intero e subito', () => {
    const f = nuovoFiltro()
    const pezzi = ['Fatto.\n\n⚠️ Aspettano te: 2\n\n_', '🧠 Sfo', 'rzo: Opus · Extra · nessun cambio_\n\n_🧠 Sforzo: Opus · Extra', ' · nessun cambio_']
    let fuori = pezzi.map(x => f.testo(0, x)).join('')
    expect(f.testo(0, '') ).toBe('')
    fuori += f.svuota().map(x => x.text).join('')
    expect(fuori).toBe('Fatto.\n\n⚠️ Aspettano te: 2\n\n\n')
    expect(f.tolte()).toBe(2)
    const g = nuovoFiltro()
    expect(g.testo(0, 'Ciao Mario')).toBe('Ciao Mario') // niente attese sul testo normale
    expect(g.testo(0, ', _corsivo_ e _')).toBe(', _corsivo_ e _') // un «_» a metà riga non è un inizio di riga
    expect(g.testo(1, '_')).toBe('') // inizio di riga ambiguo: aspetta il pezzo dopo
    expect(g.testo(1, 'nota_')).toBe('_nota_')
    expect(g.svuota()).toEqual([])
    expect(g.tolte()).toBe(0)
  })
})

describe('nella chat', () => {
  let modelli: string[] = []
  let copiaSotto = false // finge una copia vecchia della mod, più vicina al motore, che scrive ancora la sua riga
  let imita = false // finge Claude che copia le righe Sforzo dei messaggi prima (E10 quater)
  let archivioMuto = false // finge una copia rimasta indietro, che non legge più l'archivio
  let archivio = new Map<string, unknown>() // $.store finto, in memoria
  const avvio = async ($: any, on: any, visti: unknown[], contesto = 1000) => {
    on('command.register', () => ({ value: { command: 'sforzo' } }))
    on('classic.Stop', () => ({}))
    on('fs.read', () => ({ value: RIASSUNTO_KIT }))
    on('session.start', (_: unknown, e: any) => ({ cwd: e.cwd }))
    on('prompt.submit', (_: unknown, e: any) => ({ text: e.text }))
    on('turn.complete', (_: unknown, e: any) => ({ text: e.answer }))
    on('tool.call', () => ({ result: {} }))
    on('session.compact', (_: unknown, e: any) => ({ messages: e.messages }))
    modelli = []
    copiaSotto = false
    imita = false
    archivioMuto = false
    archivio = new Map<string, unknown>()
    const versioni = new Map<string, number>() // come l'archivio vero: la versione cambia a ogni scrittura
    on('store.get', (_: unknown, e: any) => {
      if (archivioMuto) throw new Error('archivio non raggiungibile')

      return { value: archivio.get(e.key), version: versioni.get(e.key) ?? 0 }
    })
    on('store.set', (_: unknown, e: any) => {
      const v = versioni.get(e.key) ?? 0
      if (e.ifVersion !== undefined && e.ifVersion !== v) return { value: { isSet: false, version: v } }
      archivio.set(e.key, JSON.parse(JSON.stringify(e.value)))
      versioni.set(e.key, v + 1)

      return { value: e.ifVersion !== undefined ? { isSet: true, version: v + 1 } : undefined }
    })
    on('turn.step', async function* (_: unknown, e: any) {
      visti.push(e.effort)
      modelli.push(e.model)
      const usage = { input_tokens: contesto, output_tokens: 1, cache_read_input_tokens: 0, cache_creation_input_tokens: 0, model: 'opus' }
      if (e.messageCount === 2) yield { kind: 'tool', index: 1, id: 'x', name: 'Bash' } // un passo che chiama uno strumento
      yield { kind: 'text', index: 0, text: 'ok', ref: 1 }
      if (imita) {
        yield { kind: 'text', index: 0, text: '\n\n_🧠 Sfo', ref: 2 }
        yield { kind: 'text', index: 0, text: 'rzo: Opus · Extra · nessun cambio_\n\n_🧠 Sforzo: Opus · Extra · nessun cambio_', ref: 3 }
      }
      if (copiaSotto && e.messageCount !== 2) yield { kind: 'text', index: 0, text: '\n\n_🧠 Sforzo: Opus · Medio · nessun cambio_' }
      yield { kind: 'stop', stopReason: e.messageCount === 2 ? 'tool_use' : 'end_turn', usage }

      return { turnId: e.turnId, index: e.index, answer: 'ok', toolUses: [], stopReason: 'end_turn', usage }
    })
    await $.session.start({ cwd: '/', surface: 'mobile', isInteractive: true })
  }
  // Ritorna il testo della risposta come lo vede Mario (anche sul telefono). conStrumento = passo che chiama uno strumento.
  const passo = async ($: any, effort: string, agentId?: string, conStrumento = false, index = 0) => {
    const stream = $.turn.step({ turnId: `t${turno}`, index, model: 'opus', effort, messageCount: conStrumento ? 2 : 1, ...(agentId ? { agentId } : {}) })
    let testo = ''
    for await (const c of stream) if (c.kind === 'text') testo += c.text

    return testo
  }
  let turno = 0 // ogni messaggio un turno nuovo, col suo nome (come nel motore vero)
  const scrivo = ($: any, text: string, kind = 'bridge') => ((turno += 1), $.prompt.submit({ text, wait: false, origin: { kind } }))
  const fine = ($: any) => $.turn.complete({ turnId: `t${turno}`, reason: 'answer', answer: 'ok' } as any)
  const giro = async ($: any, testo: string) => {
    await scrivo($, testo)
    const t = await passo($, 'xhigh')
    await fine($)

    return t
  }
  const cmd = async ($: any, args: string) => JSON.stringify(await $.command.run({ command: 'sforzo', args } as any))

  test('B374: «grazie» e un lavoro: sforzo e motore com’erano, nessuna riga 🧠 Sforzo, nessuna regola nelle istruzioni', async ($, on) => {
    on('prompt.compose', () => ({ sections: [{ id: 'intro', text: 'x', scope: 'shared' }] }))
    const visti: unknown[] = []
    await avvio($, on, visti, 20_000) // chat corta: prima del B374 qui «grazie» andava su Haiku e Basso, «bug» saliva
    for (const [testo, chat] of [['c’è un bug, pensaci bene e fai un piano', 'medium'], ['grazie', 'xhigh']] as const) {
      await scrivo($, testo)
      expect(await passo($, chat, undefined, true)).toBe('ok') // passo con uno strumento
      expect(await passo($, 'max', 'agente-1')).toBe('ok') // aiutante: com'era
      expect(await passo($, chat, undefined, false, 1)).toBe('ok') // ultima risposta: niente riga
      expect((await fine($)).text).toBe('ok') // e niente nota sotto
    }
    await cmd($, 'basso') // una parola dello sforzo non fissa più niente
    await scrivo($, 'grazie', 'task-notification')
    expect(await passo($, 'xhigh')).toBe('ok')
    expect((await fine($)).text).toBe('ok')
    expect(visti).toEqual(['medium', 'max', 'medium', 'xhigh', 'max', 'xhigh', 'xhigh'])
    expect(modelli.every(m => m === 'opus')).toBe(true)
    const r = await $.prompt.compose({ model: 'opus', promptModel: 'opus', surfaces: [], tools: [], outputStyle: null, traits: [] } as any)
    expect(r.sections.map((x: { id: string }) => x.id)).toEqual(['intro'])
    expect(archivio.get('riga-del-turno')).toBeUndefined()
    expect(archivio.get('nera')).toBeUndefined()
  })

  test('/sforzo: le parole dello sforzo rimandano al selettore; senza parole lo stato; conto solo spesa, limiti e pause', async ($, on) => {
    await avvio($, on, [])
    for (const p of ['auto', 'basso', 'medio', 'alto', 'extra', 'max', 'su pensaci tu', 'giù ok', 'togli ok', 'parole', 'dimentica', 'aiutanti pieno', 'boh']) {
      expect(await cmd($, p)).toContain(NON_SCEGLIE)
    }
    expect(NON_SCEGLIE).toBe('Lo sforzo lo scegli tu dal selettore dell’app: la mod non lo cambia più (B374). Qui: /sforzo battito, fermo, strumenti o conto.')
    expect(archivio.get('parole')).toBeUndefined() // niente salvato
    expect(archivio.get('aiutanti')).toBeUndefined()
    const s = await cmd($, '')
    expect(s).toContain('selettore dell’app')
    expect(s).toContain('Pause lunghe: acceso · battito: acceso · strumenti rari dietro la ricerca: acceso')
    expect(s).not.toContain('Ragionamento')
    await cmd($, 'strumenti spento')
    expect(await cmd($, '')).toContain('strumenti rari dietro la ricerca: spento')
    const c = await cmd($, 'conto')
    expect(c).toContain('Spesa vera')
    expect(c).toContain('Pause: riassunti 0 · battiti 0')
    for (const via of ['lleggerit', 'Haiku', 'onfronto', 'Conto della mod']) expect(c).not.toContain(via)
  })

  // E10 quater (13/12, foto delle 01:45 con 5 righe): Claude copiava le righe dei messaggi prima. E10: copie vecchie della mod.
  test('righe 🧠 Sforzo copiate da Claude o scritte da una copia vecchia: tolte tutte, e il conto lo segna', async ($, on) => {
    await avvio($, on, [])
    imita = true
    expect(await giro($, 'prova questo')).toBe('ok\n\n\n')
    imita = false
    copiaSotto = true
    expect(await giro($, 'prova questo')).toBe('ok\n\n')
    expect(await cmd($, 'conto')).toContain('per imitazione e tolte dal filtro: 3')
    expect((archivio.get('conto') as any).copiate).toBe(3)
  })
  test('copia che non legge più l\'archivio o copia vecchia: sta ferma, lascia passare tutto com\'era (foto delle 01:36)', async ($, on) => {
    const visti: unknown[] = []
    await avvio($, on, visti, 20_000)
    archivio.set(COPIA, 'segno-di-una-copia-caricata-dopo')
    imita = true
    expect(await giro($, 'grazie')).toContain('🧠 Sforzo') // il filtro lo fa la copia attiva, non questa
    archivioMuto = true
    expect(await giro($, 'grazie')).toContain('🧠 Sforzo')
    expect(visti).toEqual(['xhigh', 'xhigh'])
  })
})

// C8 (Mario 13/12 «la compattazione può migliorare???»): in cloud il riassunto da fermo del motore non gira (manuale
// «idleCompaction», solo sul proprio PC): la mod lo rifà con «/compact» prima che la memoria veloce (1 ora) scada.
describe('C8 riassunto da fermo', () => {
  test('la scelta: battito sotto COMPATTA_DA, riassunto vicino alla soglia del motore, mai a vuoto', () => {
    const base = { contesto: 150_000, ora: 56 * 60_000, nuovo: false, spento: false, battitoNo: false, ttl: '1h' as const, scade: 60 * 60_000, battiti: 0, motore: false }
    expect(decidiPausa(base)).toEqual({ fai: 'battito' })
    expect(decidiPausa({ ...base, contesto: COMPATTA_DA })).toEqual({ fai: 'riassumi' })
    expect(decidiPausa({ ...base, battiti: MAX_BATTITI })).toEqual({ fai: 'niente', esito: 'lunga' })
    expect(decidiPausa({ ...base, battiti: MAX_BATTITI, contesto: FERMO_DA })).toEqual({ fai: 'riassumi' })
    expect(decidiPausa({ ...base, battitoNo: true })).toEqual({ fai: 'niente', esito: 'fredda' })
    expect(decidiPausa({ ...base, battitoNo: true, contesto: FERMO_DA })).toEqual({ fai: 'riassumi' })
    expect(decidiPausa({ ...base, ora: 30 * 60_000 })).toEqual({ fai: 'aspetta', tra: 26 * 60_000 })
    expect(decidiPausa({ ...base, ora: 61 * 60_000 })).toEqual({ fai: 'niente', esito: 'scaduta' })
    expect(decidiPausa({ ...base, contesto: BATTITO_DA - 1 })).toEqual({ fai: 'niente', esito: 'piccola' })
    expect(decidiPausa({ ...base, nuovo: true })).toEqual({ fai: 'niente', esito: 'nuovo' })
    expect(decidiPausa({ ...base, spento: true })).toEqual({ fai: 'niente', esito: 'spento' })
    expect(decidiPausa({ ...base, ttl: '5m' })).toEqual({ fai: 'niente', esito: 'breve' })
    // 13/12 22:31: il motore ha già un riassunto pronto (precompute): lo mette lui solo se la memoria scade davvero
    expect(decidiPausa({ ...base, motore: true })).toEqual({ fai: 'niente', esito: 'motore' })
    expect(decidiPausa({ ...base, motore: true, contesto: COMPATTA_DA })).toEqual({ fai: 'niente', esito: 'motore' })
  })
  test('quando: poco prima della scadenza vera; 5 minuti mai; senza dato i minuti fissi', () => {
    expect(quandoFermo({ ttl: '1h', expiresAt: 1_000 + 3_600_000 }, 1_000)).toBe(3_600_000 - FERMO_MARGINE)
    expect(quandoFermo({ ttl: '5m', expiresAt: 1_000 + 300_000 }, 1_000)).toBe(null)
    expect(quandoFermo(undefined, 1_000)).toBe(FERMO_DOPO)
    expect(quandoFermo({ ttl: '1h', expiresAt: 1_000 + 3 * 60_000 }, 1_000)).toBe(null) // memoria quasi persa: niente riassunto a sorpresa
  })
  const prepara = (on: any, contesto: number) => {
    const fatti: string[] = []
    const archivio = new Map<string, unknown>()
    on('store.get', (_: unknown, e: any) => ({ value: archivio.get(e.key), version: 0 }))
    on('store.set', (_: unknown, e: any) => { archivio.set(e.key, JSON.parse(JSON.stringify(e.value))); return { value: undefined } })
    on('command.register', () => ({ value: { command: 'sforzo' } }))
    on('command.run', { command: 'compact' }, () => { fatti.push('compact'); return { text: 'ok' } })
    on('session.compact', (_: unknown, e: any) => ({ messages: e.messages }))
    on('fs.read', () => ({ value: '{}' }))
    on('session.start', (_: unknown, e: any) => ({ cwd: e.cwd }))
    on('prompt.submit', (_: unknown, e: any) => ({ text: e.text }))
    on('turn.complete', (_: unknown, e: any) => ({ text: e.answer }))
    on('classic.Stop', () => ({}))
    on('turn.step', async function* (_: unknown, e: any) {
      const usage = { input_tokens: contesto, output_tokens: 1, cache_read_input_tokens: 0, cache_creation_input_tokens: 0, model: 'opus' }
      yield { kind: 'text', index: 0, text: 'ok', ref: 1 }
      yield { kind: 'stop', stopReason: 'end_turn', usage }
      return { turnId: e.turnId, index: e.index, answer: 'ok', toolUses: [], stopReason: 'end_turn', usage }
    })
    return { fatti, archivio }
  }
  let t = 0
  const turno = async ($: any, text: string) => {
    t += 1
    await $.prompt.submit({ text, wait: false, origin: { kind: 'bridge' } })
    for await (const _ of $.turn.step({ turnId: `f${t}`, index: 0, model: 'opus', effort: 'xhigh', messageCount: 1 })) { /* niente */ }
    await $.turn.complete({ turnId: `f${t}`, reason: 'answer', answer: 'ok' } as any)
  }
  test('chat vicina alla soglia e pausa lunga: «/compact» una volta, poco prima dell\'ora e non prima', async ($, on) => {
    const clock = mock.clock(on, { now: 1_000_000 })
    const { fatti, archivio } = prepara(on, 250_000)
    await $.session.start({ cwd: '/tmp/x' } as any)
    await turno($, 'fai il lavoro lungo')
    await clock.advance(55 * 60_000)
    expect(fatti).toEqual([])
    await clock.advance(2 * 60_000)
    expect(fatti).toEqual(['compact'])
    expect((archivio.get(FERMO) as any)?.n).toBe(1)
    await clock.advance(3 * 3_600_000)
    expect(fatti).toEqual(['compact']) // una volta sola
  })
  test('con la scadenza vera: riassunto poco prima, e se la memoria si rinnova aspetta la nuova', async ($, on) => {
    const clock = mock.clock(on, { now: 1_000_000 })
    const { fatti } = prepara(on, 250_000)
    let scade = 1_000_000 + 3_600_000
    on('session.usage', () => ({ value: { startedAt: 0, context: {} as any, rateLimits: [], cost: { usd: 1 }, promptCache: { isWarm: true, ttl: '1h', expiresAt: scade } } }))
    await $.session.start({ cwd: '/tmp/x' } as any)
    await turno($, 'fai il lavoro lungo')
    await clock.advance(55 * 60_000)
    expect(fatti).toEqual([]) // coi minuti fissi sarebbe già partito (50)
    await clock.advance(2 * 60_000)
    expect(fatti).toEqual(['compact'])
    scade = clock.now() + 3_600_000
    await turno($, 'altro lavoro')
    scade += 30 * 60_000 // un aiutante ha riletto la memoria: scade 30 minuti dopo
    await clock.advance(57 * 60_000)
    expect(fatti).toEqual(['compact']) // non ancora: la memoria è viva più a lungo
    await clock.advance(30 * 60_000)
    expect(fatti).toEqual(['compact', 'compact'])
  })
  test('riassunto preparato dal motore (precompute, 13/12 22:31): niente doppione, la chat non risulta vuota', async ($, on) => {
    const clock = mock.clock(on, { now: 1_000_000 })
    const { fatti, archivio } = prepara(on, 260_000)
    await $.session.start({ cwd: '/tmp/x' } as any)
    await turno($, 'fai il lavoro lungo')
    await clock.advance(54 * 60_000)
    await $.session.compact({ trigger: 'precompute', messages: [{ role: 'user', text: 'tutto', toolUses: [] }] } as any)
    await clock.advance(3 * 60_000)
    expect(fatti).toEqual([]) // il motore lo mette al ritorno, e solo se la memoria è scaduta
    expect((archivio.get(FERMO) as any)?.ultimo).toBe('motore') // prima era «piccola»: la mod credeva la chat già riassunta
  })
  test('un messaggio prima del tempo ferma il timer; chat piccola: mai', async ($, on) => {
    const clock = mock.clock(on, { now: 1_000_000 })
    const { fatti } = prepara(on, 250_000)
    await $.session.start({ cwd: '/tmp/x' } as any)
    await turno($, 'fai il lavoro lungo')
    await clock.advance(30 * 60_000)
    await $.prompt.submit({ text: 'eccomi', wait: false, origin: { kind: 'bridge' } })
    await clock.advance(60 * 60_000)
    expect(fatti).toEqual([])
  })
  test('chat piccola: niente', async ($, on) => {
    const clock = mock.clock(on, { now: 1_000_000 })
    const { fatti } = prepara(on, BATTITO_DA - 1)
    await $.session.start({ cwd: '/tmp/x' } as any)
    await turno($, 'fai il lavoro lungo')
    await clock.advance(3 * 3_600_000)
    expect(fatti).toEqual([])
  })
  test('riassunto vero nella pausa: la chat riparte corta, niente secondo «/compact»', async ($, on) => {
    const clock = mock.clock(on, { now: 1_000_000 })
    const { fatti, archivio } = prepara(on, 250_000)
    await $.session.start({ cwd: '/tmp/x' } as any)
    await turno($, 'fai il lavoro lungo')
    await clock.advance(30 * 60_000)
    await $.session.compact({ trigger: 'auto', messages: [{ role: 'user', text: 'riassunto', toolUses: [] }] } as any)
    await clock.advance(30 * 60_000)
    expect(fatti).toEqual([])
    expect((archivio.get(FERMO) as any)?.ultimo).toBe('piccola')
  })
  const battiti = (on: any, letti: number) => {
    const forks: string[] = []
    on('model.fork', (_: unknown, e: any) => {
      forks.push(e.prompt)
      return { value: { isAnswered: true, text: 'ok', usage: { input_tokens: 20, output_tokens: 2, cache_read_input_tokens: letti, cache_creation_input_tokens: 0 } } }
    })
    return forks
  }
  test('battito: la memoria resta viva ogni ora, senza riassunto; un messaggio lo ferma', async ($, on) => {
    const clock = mock.clock(on, { now: 1_000_000 })
    const { fatti, archivio } = prepara(on, 150_000)
    const forks = battiti(on, 149_000)
    on('session.usage', () => ({ value: { startedAt: 0, context: {} as any, rateLimits: [], cost: { usd: 1 }, promptCache: { isWarm: true, ttl: '1h', expiresAt: 1_000_000 + 3_600_000 } } }))
    await $.session.start({ cwd: '/tmp/x' } as any)
    await turno($, 'fai il lavoro lungo')
    await clock.advance(55 * 60_000)
    expect(forks.length).toBe(0)
    await clock.advance(2 * 60_000)
    expect(forks.length).toBe(1)
    await clock.advance(56 * 60_000) // l'ora conta dal battito, non dal dato vecchio del motore
    expect(forks.length).toBe(2)
    expect(fatti).toEqual([])
    expect((archivio.get(FERMO) as any)?.battiti).toBe(2)
    expect((archivio.get(FERMO) as any)?.uscita).toBe(4) // token scritti dai battiti (pensiero compreso): la prova del costo
    await $.prompt.submit({ text: 'eccomi', wait: false, origin: { kind: 'bridge' } })
    await clock.advance(3 * 3_600_000)
    expect(forks.length).toBe(2)
  })
  test('mod ricaricata a chat ferma (session.start): il battito si arma lo stesso', async ($, on) => {
    const clock = mock.clock(on, { now: 1_000_000 })
    prepara(on, 150_000)
    const forks = battiti(on, 149_000)
    await $.session.start({ cwd: '/tmp/x' } as any)
    await turno($, 'fai il lavoro lungo')
    await $.prompt.submit({ text: 'eccomi', wait: false, origin: { kind: 'bridge' } }) // timer spento
    await $.session.start({ cwd: '/tmp/x' } as any) // ricarica: nessuna fine turno la arma
    await clock.advance(57 * 60_000)
    expect(forks.length).toBe(1)
  })
  test('battito che non legge la memoria: si ferma e lo segna (mai pagare a vuoto due volte)', async ($, on) => {
    const clock = mock.clock(on, { now: 1_000_000 })
    const { fatti, archivio } = prepara(on, 150_000)
    const forks = battiti(on, 0)
    await $.session.start({ cwd: '/tmp/x' } as any)
    await turno($, 'fai il lavoro lungo')
    await clock.advance(5 * 3_600_000)
    expect(forks.length).toBe(1)
    expect(fatti).toEqual([])
    expect(archivio.get('battito-freddo')).toBe(1)
    archivio.set('battito-freddo', 2)
    expect(JSON.stringify(await $.command.run({ command: 'sforzo', args: 'battito' } as any))).toContain('spento')
    expect(JSON.stringify(await $.command.run({ command: 'sforzo', args: 'battito acceso' } as any))).toContain('acceso')
    expect(archivio.get('battito-freddo')).toBe(0)
  })
  test('/sforzo fermo spento lo ferma, acceso lo riaccende', async ($, on) => {
    const clock = mock.clock(on, { now: 1_000_000 })
    const { fatti, archivio } = prepara(on, 250_000)
    await $.session.start({ cwd: '/tmp/x' } as any)
    expect(JSON.stringify(await $.command.run({ command: 'sforzo', args: 'fermo spento' } as any))).toContain('spento')
    await turno($, 'fai il lavoro lungo')
    await clock.advance(2 * FERMO_DOPO)
    expect(fatti).toEqual([])
    expect(JSON.stringify(await $.command.run({ command: 'sforzo', args: 'fermo acceso' } as any))).toContain('acceso')
    expect(archivio.get('fermo-spento')).toBe(false)
  })
})

// C8 passo 2 (Mario 13/12 «vai avanti col conto vero dei token»): la spesa vera la dà il motore ($.session.usage: cost.usd
// come /cost, rateLimits come la barra dell'utilizzo). La mod la conta per turno e per giorno.
describe('C8 conto vero', () => {
  const L = [{ kind: 'five_hour', percentUsed: 12, source: 'x' }, { kind: 'seven_day', percentUsed: 46, resetsAt: '2026-12-15T13:00:00Z', source: 'x' }]
  test('per giorno: somma, il più caro, dopo una pausa; giorno nuovo riparte', () => {
    let c = aggiornaCosti(undefined, { giorno: '2026-12-13', usd: 0.5, ora: '20:01', pausa: false, limiti: L })
    c = aggiornaCosti(c, { giorno: '2026-12-13', usd: 2.25, ora: '21:30', pausa: true, limiti: L })
    expect(c.n).toBe(2)
    expect(Math.round(c.usd * 100)).toBe(275)
    expect(c.max).toEqual({ usd: 2.25, ora: '21:30' })
    expect(c.pause).toEqual({ n: 1, usd: 2.25 })
    const t = testoCosti(c)
    expect(t).toContain('2,75 $')
    expect(t).toContain('2 turni')
    expect(t).toContain('2,25 $ alle 21:30')
    expect(t).toContain('settimana 46%')
    expect(t).toContain('5 ore 12%')
    c = aggiornaCosti(c, { giorno: '2026-12-14', usd: 0.1, ora: '08:00', pausa: false, limiti: [] })
    expect(c.n).toBe(1)
    expect(Math.round((c.ieri?.usd ?? 0) * 100)).toBe(275)
  })
  test('nessun dato: dice che manca, mai un numero inventato', () => {
    expect(testoCosti(undefined)).toContain('ancora nessun turno')
  })
  test('nella chat: un turno costa la differenza di /cost; riavvio (spesa che scende) conta da zero', async ($, on) => {
    const archivio = new Map<string, unknown>()
    let usd = 1.0
    on('store.get', (_: unknown, e: any) => ({ value: archivio.get(e.key), version: 0 }))
    on('store.set', (_: unknown, e: any) => { archivio.set(e.key, JSON.parse(JSON.stringify(e.value))); return { value: undefined } })
    on('session.usage', () => ({ value: { startedAt: 0, context: {} as any, rateLimits: L, cost: { usd } } }))
    on('command.register', () => ({ value: { command: 'sforzo' } }))
    on('fs.read', () => ({ value: '{}' }))
    on('session.start', (_: unknown, e: any) => ({ cwd: e.cwd }))
    on('prompt.submit', (_: unknown, e: any) => ({ text: e.text }))
    on('turn.complete', (_: unknown, e: any) => ({ text: e.answer }))
    on('classic.Stop', () => ({}))
    await $.session.start({ cwd: '/tmp/x' } as any)
    await $.prompt.submit({ text: 'fai il lavoro', wait: false, origin: { kind: 'bridge' } })
    usd = 1.75
    await $.turn.complete({ turnId: 'c1', reason: 'answer', answer: 'ok' } as any)
    expect(Math.round((archivio.get(COSTI) as any).usd * 100)).toBe(75)
    await $.prompt.submit({ text: 'altro', wait: false, origin: { kind: 'bridge' } })
    usd = 0.25 // contenitore ripartito: la spesa della sessione riparte da zero
    await $.turn.complete({ turnId: 'c2', reason: 'answer', answer: 'ok' } as any)
    expect(Math.round((archivio.get(COSTI) as any).usd * 100)).toBe(100)
    expect(JSON.stringify(await $.command.run({ command: 'sforzo', args: 'conto' } as any))).toContain('1,00 $')
  })
  test('C8 3b: la causa ufficiale della memoria persa si salva, una volta per causa nuova', async ($, on) => {
    const archivio = new Map<string, unknown>()
    let cause: any
    on('store.get', (_: unknown, e: any) => ({ value: archivio.get(e.key), version: 0 }))
    on('store.set', (_: unknown, e: any) => { archivio.set(e.key, JSON.parse(JSON.stringify(e.value))); return { value: undefined } })
    on('session.usage', () => ({ value: { startedAt: 0, context: {} as any, rateLimits: [], cost: { usd: 1 }, promptCache: { isWarm: true, ttl: '1h', recacheTokens: 90_000, ...(cause ? { lastMissCauses: cause } : {}) } } }))
    on('command.register', () => ({ value: { command: 'sforzo' } }))
    on('fs.read', () => ({ value: '{}' }))
    on('session.start', (_: unknown, e: any) => ({ cwd: e.cwd }))
    on('prompt.submit', (_: unknown, e: any) => ({ text: e.text }))
    on('turn.complete', (_: unknown, e: any) => ({ text: e.answer }))
    on('classic.Stop', () => ({}))
    await $.session.start({ cwd: '/tmp/x' } as any)
    const giro = async (id: string) => {
      await $.prompt.submit({ text: 'lavoro', wait: false, origin: { kind: 'bridge' } })
      await $.turn.complete({ turnId: id, reason: 'answer', answer: 'ok' } as any)
    }
    await giro('m1')
    expect(archivio.get(CACHE)).toBe(undefined) // nessuna rottura: niente da salvare
    cause = ['tools_changed']
    await giro('m2')
    await giro('m3') // stessa causa: non si ripete
    expect((archivio.get(CACHE) as any[]).map((x) => x.cause)).toEqual([['tools_changed']])
    cause = ['ttl_expired_1h']
    await giro('m4')
    expect((archivio.get(CACHE) as any[]).length).toBe(2)
  })
})

// C8 passo 3: dopo il riassunto la memoria veloce si perde 3 volte su 8 (registro 12-13/12), con gli stessi strumenti
// caricati nei casi buoni e cattivi: la causa ipotizzata (19-5) è smentita. Spia: l'impronta del prompt di sistema e
// degli strumenti, salvata solo quando cambia, così il prossimo riassunto rotto dice COSA è cambiato.
describe('C8 spia del prompt', () => {
  test('impronta: stessa entrata = stessa impronta, una sezione cambiata si vede', () => {
    const a = impronta('opus', ['Bash', 'Read'], [{ id: 'base', text: 'ciao', scope: 'shared' }])
    expect(impronta('opus', ['Bash', 'Read'], [{ id: 'base', text: 'ciao', scope: 'shared' }])).toEqual(a)
    const b = impronta('opus', ['Bash', 'Read'], [{ id: 'base', text: 'ciao!', scope: 'shared' }])
    expect(b.strumenti).toBe(a.strumenti)
    expect(b.sezioni[0]?.[2]).not.toBe(a.sezioni[0]?.[2])
    expect(impronta('opus', ['Read', 'Bash'], []).strumenti).not.toBe(a.strumenti) // anche l'ordine conta
  })
  test('nella chat: salva solo i cambi, al massimo 12', async ($, on) => {
    const archivio = new Map<string, unknown>()
    let testo = 'uno'
    on('store.get', (_: unknown, e: any) => ({ value: archivio.get(e.key), version: 0 }))
    on('store.set', (_: unknown, e: any) => { archivio.set(e.key, JSON.parse(JSON.stringify(e.value))); return { value: undefined } })
    on('command.register', () => ({ value: { command: 'sforzo' } }))
    on('fs.read', () => ({ value: '{}' }))
    on('session.start', (_: unknown, e: any) => ({ cwd: e.cwd }))
    on('prompt.compose', () => ({ sections: [{ id: 'base', text: testo, scope: 'shared' }] }))
    await $.session.start({ cwd: '/tmp/x' } as any)
    const comp = () => $.prompt.compose({ model: 'opus', promptModel: 'opus', surfaces: [], tools: ['Bash'], outputStyle: null, traits: [] } as any)
    await comp()
    await comp()
    expect((archivio.get(IMPRONTE) as any[]).length).toBe(1)
    testo = 'due'
    await comp()
    expect((archivio.get(IMPRONTE) as any[]).length).toBe(2)
    for (let i = 0; i < 20; i++) { testo = `t${i}`; await comp() }
    expect((archivio.get(IMPRONTE) as any[]).length).toBe(12)
  })
})

// C8 B (18-5): strumenti pesanti e quasi mai usati (Artifact ~17k token) dietro ToolSearch: non si rileggono a ogni
// passo; quando servono, un passo in più («select:Artifact»). /sforzo strumenti spento li rimette (dal riassunto dopo).
describe('C8 strumenti differiti', () => {
  test('Artifact e gli altri vanno dietro la ricerca, Bash no; spento = com\'erano', async ($, on) => {
    const archivio = new Map<string, unknown>()
    on('store.get', (_: unknown, e: any) => ({ value: archivio.get(e.key), version: 0 }))
    on('store.set', (_: unknown, e: any) => { archivio.set(e.key, JSON.parse(JSON.stringify(e.value))); return { value: undefined } })
    on('command.register', () => ({ value: { command: 'sforzo' } }))
    on('fs.read', () => ({ value: '{}' }))
    on('session.start', (_: unknown, e: any) => ({ cwd: e.cwd }))
    on('tool.describe', (_: unknown, e: any) => ({ description: e.description }))
    await $.session.start({ cwd: '/tmp/x' } as any)
    const d = (tool: string) => ($.tool as any).describe({ tool, description: 'x', provider: { kind: 'core' } })
    expect(DIFFERITI).toContain('Artifact')
    expect((await d('Artifact')).isDeferred).toBe(true)
    expect((await d('Bash')).isDeferred).toBe(undefined)
    expect(JSON.stringify(await $.command.run({ command: 'sforzo', args: 'strumenti spento' } as any))).toContain('spento')
    expect((await d('Artifact')).isDeferred).toBe(undefined)
  })
  test('misura: i più pesanti in testa, «dietro» segnato nel testo', () => {
    const m = pesiStrumenti(new Map([['Bash', 9000], ['Artifact', 25000], ['Read', 3000]]), new Set(['Artifact']))
    expect(m.pesi[0]).toEqual(['Artifact', 25000])
    expect(m.dietro).toEqual(['Artifact'])
    const t = testoStrumenti(false, m)
    expect(t).toContain('acceso')
    expect(t).toContain('Artifact 25k (dietro)')
    expect(t).toContain('Bash 9k ·')
  })
})

// C8 (13/12, registro): dopo ogni riassunto il motore rimette il testo intero delle skill usate in TUTTA la chat
// (workflow-authoring 6 volte, ~5k token riletti a ogni passo, usata una volta sola). Restano solo le recenti.
describe('C8 skill rimesse dopo il riassunto', () => {
  const testo = [
    'The following skills were invoked EARLIER in this session.',
    '',
    '### Skill: domande',
    'Path: projectSettings:domande',
    '',
    'CORPO-DOMANDE',
    '',
    '',
    '---',
    '',
    '### Skill: workflow-authoring',
    'Path: bundled:workflow-authoring',
    '',
    'CORPO-WORKFLOW',
  ].join('\n')
  const ora = 10 * 3_600_000
  test('vecchia fuori (con una riga che la nomina), recente e sconosciuta dentro, testo strano intatto', () => {
    const t = filtraSkill(testo, { domande: ora - 3_600_000, 'workflow-authoring': ora - SKILL_RECENTI - 1 }, ora)
    expect(t).toContain('CORPO-DOMANDE')
    expect(t).not.toContain('CORPO-WORKFLOW')
    expect(t).toContain('workflow-authoring')
    expect(filtraSkill(testo, {}, ora)).toBe(testo)
    expect(filtraSkill('altro testo', { x: 0 }, ora)).toBe('altro testo')
  })
  test('nella chat: la skill chiamata si segna; al riassunto la vecchia sparisce', async ($, on) => {
    const clock = mock.clock(on, { now: ora })
    const archivio = new Map<string, unknown>()
    on('store.get', (_: unknown, e: any) => ({ value: archivio.get(e.key), version: 0 }))
    on('store.set', (_: unknown, e: any) => { archivio.set(e.key, JSON.parse(JSON.stringify(e.value))); return { value: undefined } })
    on('command.register', () => ({ value: { command: 'sforzo' } }))
    on('fs.read', () => ({ value: '{}' }))
    on('session.start', (_: unknown, e: any) => ({ cwd: e.cwd }))
    on('tool.call', () => ({ result: 'ok' }))
    on('prompt.attachment', (_: unknown, e: any) => ({ text: e.text }))
    await $.session.start({ cwd: '/tmp/x' } as any)
    await $.tool.call({ tool: 'Skill', skill: 'workflow-authoring' } as any)
    await clock.advance(SKILL_RECENTI + 60_000)
    await $.tool.call({ tool: 'Skill', skill: 'domande' } as any)
    expect(Object.keys((archivio.get(SKILL_USATE) ?? {}) as object).sort()).toEqual(['domande', 'workflow-authoring'])
    const r: any = await $.prompt.attachment({ type: 'invoked_skills', text: testo, origin: { kind: 'engine' } } as any)
    expect(r.text).toContain('CORPO-DOMANDE')
    expect(r.text).not.toContain('CORPO-WORKFLOW')
  })
})

// C8 (registro 12-13/12): 124 promemoria «task tools» in 2 giorni, ognuno resta nella chat fino al riassunto. Il kit non
// usa i task: il promemoria va via (stesso interruttore di /sforzo strumenti).
describe('C8 promemoria dei task', () => {
  test('via il promemoria dei task; spento = resta', async ($, on) => {
    const archivio = new Map<string, unknown>()
    on('store.get', (_: unknown, e: any) => ({ value: archivio.get(e.key), version: 0 }))
    on('store.set', (_: unknown, e: any) => { archivio.set(e.key, JSON.parse(JSON.stringify(e.value))); return { value: undefined } })
    on('command.register', () => ({ value: { command: 'sforzo' } }))
    on('fs.read', () => ({ value: '{}' }))
    on('session.start', (_: unknown, e: any) => ({ cwd: e.cwd }))
    on('prompt.attachment', (_: unknown, e: any) => ({ text: e.text }))
    await $.session.start({ cwd: '/tmp/x' } as any)
    expect(PROMEMORIA_VIA).toContain('task_reminder')
    const p = () => $.prompt.attachment({ type: 'task_reminder', text: 'The task tools haven\'t been used recently.', origin: { kind: 'engine' } } as any) as Promise<any>
    expect((await p()).text).toBe(null)
    archivio.set('strumenti-spento', true)
    expect((await p()).text).toContain('task tools')
  })
})

describe('B374 Serbatoio', () => {
  test('calcoli: soglia dal kit, ora italiana, righe, memoria scaduta, niente dati = niente righe', () => {
    expect(sogliaDalKit(RIASSUNTO_KIT)).toBe(300_000)
    expect(sogliaDalKit(null)).toBe(300_000)
    expect(oraRoma('2026-12-28T08:00:00Z', true)).toBe('lun 9:00')
    expect(oraRoma('2026-07-06T08:05:00Z')).toBe('10:05')
    expect(oraRoma('non è una data')).toBe('')
    const ora = Date.parse('2026-12-21T18:00:00Z')
    const s = serbatoioDa({ context: { tokens: 180_000 }, rateLimits: [{ kind: 'seven_day', percentUsed: 85, resetsAt: '2026-12-28T08:00:00Z' }, { kind: 'five_hour', percentUsed: 40 }], promptCache: { isWarm: true, expiresAt: ora + 5 * 60_000 } }, 300_000)
    const r = righeSerbatoio(s, ora)
    expect(r[0]).toEqual({ testo: '⛽ Settimana 85% (riparte lun 9:00) · 5 ore 40%', spia: 'giallo' })
    expect(r[1]).toEqual({ testo: '💬 Chat 180k su 300k, poi si riassume · 🧊 memoria pronta fino alle 19:05: rispondere prima costa meno', spia: 'ok' })
    expect(righeSerbatoio(s, ora + 6 * 60_000)[1].testo).toContain('memoria scaduta')
    expect(righeSerbatoio(serbatoioDa({}, 300_000), ora)).toEqual([])
    expect(righeSerbatoio(serbatoioDa({ rateLimits: [{ kind: 'seven_day', percentUsed: 96 }] }, 300_000), ora)).toEqual([{ testo: '⛽ Settimana 96%', spia: 'rosso' }])
  })
  test('avviso della settimana: una volta per gradino, di nuovo dopo la ripartenza', () => {
    const R = '2026-12-28T08:00:00Z'
    const a = avvisoSettimana(undefined, { p: 85, reset: R })
    expect(a).toEqual({ testo: '⛽ Settimana al 85%: riparte lun 9:00', stato: { reset: R, gradino: 80 } })
    expect(avvisoSettimana(a!.stato, { p: 88, reset: R })).toBe(null)
    expect(avvisoSettimana(a!.stato, { p: 91, reset: R })?.stato.gradino).toBe(90)
    expect(avvisoSettimana({ reset: R, gradino: 95 }, { p: 82, reset: '2027-01-04T08:00:00Z' })?.stato.gradino).toBe(80)
    expect(avvisoSettimana(undefined, { p: 50, reset: R })).toBe(null)
    expect(avvisoSettimana(undefined, undefined)).toBe(null)
  })
  test('nella chat: la misura del motore disegna la banda sul telefono', async ($, on) => {
    on('session.measure', (_: unknown, e: any) => ({ changed: e.changed }))
    on('clock.now', () => ({ value: Date.parse('2026-12-21T18:00:00Z') }))
    on('clock.after', () => ({ value: { cancel() {} } }))
    const avvisi: string[] = []
    on('ui.toast', (_: unknown, e: any) => (avvisi.push(String(e.text ?? e.message ?? JSON.stringify(e))), { value: undefined }))
    on('command.register', () => ({ value: { command: 'sforzo' } }))
    on('fs.read', () => ({ value: RIASSUNTO_KIT }))
    on('session.start', (_: unknown, e: any) => ({ cwd: e.cwd }))
    const archivio = new Map<string, unknown>()
    on('store.get', (_: unknown, e: any) => ({ value: archivio.get(e.key), version: 0 }))
    on('store.set', (_: unknown, e: any) => (archivio.set(e.key, e.value), { value: { isSet: true, version: 1 } }))
    await $.session.start({ cwd: '/progetto', source: 'startup' } as any)
    const vuota = await $.ui.mount({ ...BAND, surface: 'mobile' } as any)
    expect(await vuota.find({ type: 'Text', text: /Settimana/ })).toBeFalsy()
    await vuota.unmount()
    await $.session.measure({ context: { tokens: 120_000, window: 1_000_000 }, rateLimits: [{ kind: 'seven_day', percentUsed: 91, resetsAt: '2026-12-28T08:00:00Z' }], changed: ['context', 'rateLimits'] } as any)
    const ui = await $.ui.mount({ ...BAND, surface: 'mobile' } as any)
    expect((await ui.find({ type: 'Text', text: /Settimana 91%/ }))?.text).toBe('⛽ Settimana 91% (riparte lun 9:00)')
    expect((await ui.find({ type: 'Text', text: /Chat 120k su 300k/ }))?.text).toBe('💬 Chat 120k su 300k, poi si riassume')
    await ui.unmount()
    expect(archivio.get('serbatoio-avvisi')).toEqual({ reset: '2026-12-28T08:00:00Z', gradino: 90 })
    expect(avvisi.length).toBe(1)
    expect(avvisi[0]).toContain('Settimana al 91%: riparte lun 9:00')
  })
})
