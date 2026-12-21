import { describe, expect, mock, test } from 'claude-code/testing'

import { PROMEMORIA_VIA, filtraSkill, SKILL_USATE, SKILL_RECENTI, DIFFERITI, pesiStrumenti, testoStrumenti, CACHE, IMPRONTE, impronta, COSTI, aggiornaCosti, testoCosti, decidiPausa, quandoFermo, FERMO, FERMO_DA, FERMO_DOPO, FERMO_MARGINE, BATTITO_DA, COMPATTA_DA, MAX_BATTITI, classeEsito, decidi, firmaErrore, testoPassi, HAIKU_FINO, PER_PASSO, PROVA_PER_PASSO, PROVA_SCELTA, livelloPasso, COPIA, INIZIO_RIGA, motoreDa, nuovoFiltro, RIGA, proteggi, rigaCopiata, rigaSotto,
  testoConto, scegli, stimaRisparmio, tocca_chat_nuova, zonaDalKit, sogliaDalKit, oraRoma, serbatoioDa, righeSerbatoio, avvisoSettimana } from './register'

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

describe('le regole', () => {
  test('messaggi semplici: meno ragionamento', () => {
    expect(scegli('grazie!').livello).toBe('low')
    expect(scegli('Ciao').livello).toBe('low')
    expect(scegli('rapido: che versione è?').livello).toBe('low')
    expect(scegli('quanto costa?').livello).toBe('medium')
    // C6 14-1: una domanda breve che chiede un lavoro non si abbassa (2 sbagli su 53 messaggi veri)
    expect(scegli('si può migliorare questa skill?').livello).toBe(null)
    expect(scegli('se è meglio prendi tutto automode e miglioralo no?').livello).toBe(null)
    expect(scegli('hai altro da finire?').livello).toBe('medium')
    expect(scegli('ok cosa ci manca?').livello).toBe('medium')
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
  test('chat nuova: mai abbassare', () => {
    expect(scegli('rapido: cambio account').livello).toBe(null)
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
    expect(rigaSotto({ ...base, motivo: 'nessun segnale: livello della chat' })).toBe('🧠 Sforzo: Extra · nessun cambio')
    expect(rigaSotto({ ...base, motore: { da: 'claude-opus-5-5', a: 'claude-opus-5-5', poi: false } })).toBe('🧠 Sforzo: Opus · Extra · nessun cambio')
  })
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

describe('parole delicate (idea da Reddit, 12/12)', () => {
  test('una domanda breve con una parola delicata non si abbassa', () => {
    expect(scegli('posso cancellare il ramo?').livello).toBe(null)
    expect(scegli('posso cancellare il ramo?').motivo).toBe('parola delicata «cancellare»')
    expect(scegli('che ore sono?').livello).toBe('medium')
    expect(scegli('grazie').livello).toBe('low')
  })
})

describe('prova di confronto (12/12)', () => {
  test('il conto dà la cifra solo con abbastanza messaggi', () => {
    const c = { dal: '12/12/2026', alleggeriti: 5, haiku: 0, cent: 0, misura: { bassi: { n: 5, uscita: 1000, letti: 0 }, pieni: { n: 5, uscita: 3000, letti: 0 } } }
    expect(testoConto(c)).toContain('circa 4,0 centesimi di dollaro risparmiati')
    expect(testoConto({ ...c, misura: { ...c.misura, pieni: { n: 2, uscita: 800, letti: 0 } } })).toContain('ora 5 alleggeriti e 2 pieni')
    // alleggeriti che rileggono di più (rifanno lavoro): lo dice, niente risparmio finto
    expect(testoConto({ ...c, misura: { ...c.misura, bassi: { n: 5, uscita: 1000, letti: 5_000_000 } } })).toContain('la mod va rivista')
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
  test('riconosce una chat nuova nelle chiamate', () => {
    expect(tocca_chat_nuova('Skill', { skill: 'cambio-account' })).toBe(true)
    expect(tocca_chat_nuova('mcp__claude-code-remote__create_session', {})).toBe(true)
    expect(tocca_chat_nuova('Skill', { skill: 'compattazione' })).toBe(false)
    expect(tocca_chat_nuova('Bash', { command: 'python3 -I .claude/hooks/ponte-riassunto.py erede "Casa del Kit"' })).toBe(true)
    expect(tocca_chat_nuova('Bash', { command: 'python3 -I .claude/hooks/ponte-riassunto.py dopo' })).toBe(false)
    expect(tocca_chat_nuova('Bash', { command: 'git status' })).toBe(false)
  })
})

describe('migliorie 12/12 (Mario: «4 tutte e tre»)', () => {
  const mie = (x: Partial<{ su: string[]; giu: string[]; imparate: string[] }>) => ({ su: [], giu: [], imparate: [], ...x })
  test('Haiku solo per i saluti, «ok» da solo no', () => {
    expect(scegli('grazie').motore).toBe('haiku')
    expect(scegli('ok grazie!').motore).toBe('haiku')
    expect(scegli('ok').livello).toBe(null)
    expect(scegli('quanto costa?').motore).toBeUndefined()
  })
  test('parole tue e messaggi imparati', () => {
    expect(scegli('pensaci tu', false, mie({ su: ['pensaci tu'] }))).toMatchObject({ livello: 'xhigh', correzione: true })
    expect(scegli('Ok!', false, mie({ giu: ['ok'] }))).toMatchObject({ livello: 'low', verso: 'giu' })
    expect(scegli('Ok!', false, mie({ giu: ['ok'] })).motore).toBeUndefined()
    expect(scegli('ok procedi', false, mie({ giu: ['ok'] })).livello).toBe(null)
    expect(scegli('grazie!', false, mie({ imparate: ['grazie'] })).livello).toBe(null)
    expect(scegli('c’è un bug', false, mie({ imparate: ['c e un bug'] })).livello).toBe('high') // alzare resta
  })
  test('motore: chat corta, primo passo, modo automatico', () => {
    const s = scegli('grazie')
    const p = { modo: 'auto' as const, contesto: 30_000, primoPasso: true, modello: 'claude-opus-5-5' }
    expect(motoreDa(s, p)).toBe('haiku')
    expect(motoreDa(s, { ...p, contesto: HAIKU_FINO })).toBeUndefined()
    expect(motoreDa(s, { ...p, contesto: 0 })).toBeUndefined() // misura che manca: niente Haiku
    expect(motoreDa(s, { ...p, primoPasso: false })).toBeUndefined()
    expect(motoreDa(s, { ...p, modo: 'high' })).toBeUndefined()
    expect(motoreDa(scegli('ok'), p)).toBeUndefined()
  })
  test('riga col motore e stima del risparmio', () => {
    const base = { da: 'xhigh' as const, a: 'low' as const, motivo: 'solo un saluto o un grazie', protetta: '', poi: '', fisso: false }
    expect(rigaSotto({ ...base, motore: { da: 'claude-opus-5-5', a: 'haiku', poi: true } }))
      .toBe('🧠 Sforzo: Haiku invece di Opus · solo un saluto o un grazie · poi Opus')
    expect(rigaSotto({ ...base, a: 'xhigh', nota: 'imparato: «grazie» non lo alleggerisco più' }))
      .toBe('🧠 Sforzo: imparato: «grazie» non lo alleggerisco più')
    const c = stimaRisparmio({ input_tokens: 10, output_tokens: 300, cache_read_input_tokens: 0, cache_creation_input_tokens: 30_000 })
    expect(c > 0.55 && c < 0.62).toBe(true) // ~0,59 centesimi: senza dettaglio la scrittura conta a 1 ora (in cloud lo è sempre)
    const cinque = stimaRisparmio({ input_tokens: 10, output_tokens: 300, cache_read_input_tokens: 0, cache_creation_input_tokens: 30_000, ephemeral_5m_input_tokens: 30_000 })
    expect(cinque > 0.7 && cinque < 0.9).toBe(true) // ~0,81: memoria da 5 minuti, costa meno
    const ora = stimaRisparmio({ input_tokens: 10, output_tokens: 300, cache_read_input_tokens: 0, cache_creation_input_tokens: 30_000, ephemeral_1h_input_tokens: 30_000 })
    expect(Math.abs(ora - c) < 1e-9).toBe(true)
  })
})

describe('Sforzo per passo (13/12)', () => {
  test('esito: errore solo con un segno vero, le prove verdi sono routine', () => {
    expect(classeEsito({ result: { stdout: 'PUSH_OK' } })).toBe('routine')
    expect(classeEsito({ result: ' 36 pass\n 0 fail' })).toBe('routine')
    expect(classeEsito({ result: ' 35 pass\n 1 fail' })).toBe('errore')
    expect(classeEsito({ result: 'Traceback (most recent call last)' })).toBe('errore')
    expect(classeEsito({ result: 'Exit code 2' })).toBe('errore')
    expect(classeEsito({ deny: 'bloccato dalla guardia' })).toBe('errore')
    expect(classeEsito({ result: 'ok', isError: true })).toBe('errore')
    expect(classeEsito(undefined)).toBe('routine')
  })
  test('firma: lo stesso errore ripetuto ha la stessa firma, anche con numeri diversi', () => {
    expect(firmaErrore({ result: 'Exit code 1\nfatal: rifiutato alle 10:31' })).toBe(firmaErrore({ result: 'Exit code 1\nfatal: rifiutato alle 10:42' }))
    expect(firmaErrore({ result: 'PUSH_OK' })).toBe(null)
    expect(testoPassi(6, 9, 'high', false)).toBe('6 passi su 9 ad Alto')
    expect(testoPassi(2, 5, 'medium', true)).toBe('2 passi su 5 a Medio · poi pieno (memoria)')
    expect(testoPassi(0, 5, 'high', false)).toBe('')
  })
  test('livello: routine un gradino sotto ma mai sotto Alto, errore pieno, inizio come il messaggio', () => {
    const c = { chat: 'xhigh' as const, base: 'xhigh' as const, pieno: false }
    expect(livelloPasso({ ...c, classe: 'inizio' })).toBe('xhigh')
    expect(livelloPasso({ ...c, classe: 'routine' })).toBe('high')
    expect(livelloPasso({ ...c, classe: 'errore' })).toBe('xhigh')
    expect(livelloPasso({ ...c, classe: 'controllo' })).toBe('xhigh')
    expect(livelloPasso({ ...c, classe: 'routine', pieno: true })).toBe('xhigh')
    expect(livelloPasso({ ...c, chat: 'high', base: 'high', classe: 'routine' })).toBe('high') // mai sotto Alto
    expect(livelloPasso({ ...c, base: 'low', classe: 'routine' })).toBe('low') // «grazie»: resta com'era
    expect(livelloPasso({ ...c, base: 'low', classe: 'errore' })).toBe('xhigh') // un errore riporta al pieno
    expect(livelloPasso({ ...c, chat: 'max', base: 'max', classe: 'routine' })).toBe('xhigh')
  })
})

describe('nella chat', () => {
  let modelli: string[] = []
  let rompiHaiku = false
  let copiaSotto = false
  let esito: unknown = { result: {} } // quello che risponde lo strumento finto
  let imita = false // finge Claude che copia le righe Sforzo dei messaggi prima (E10 quater)
  let archivioMuto = false // finge una copia rimasta indietro, che non legge più l'archivio
  let archivio = new Map<string, unknown>() // $.store finto, in memoria // finge un'altra copia della mod più vicina al motore, che scrive già la sua riga
  // perPasso = true riaccende il per passo nella mod sotto prova (spento dalla 0.8.1, C6 04-1): la chiave nell'archivio è l'unico filo.
  const avvio = async ($: any, on: any, visti: unknown[], contesto = 1000, stopBlocca = false, perPasso = PER_PASSO, scelta = true) => {
    on('command.register', () => ({ value: { command: 'sforzo' } }))
    on('classic.Stop', () => (stopBlocca ? { block: 'cancello-fatto: manca la prova' } : {}))
    on('fs.read', () => ({ value: RIASSUNTO_KIT }))
    on('session.start', (_: unknown, e: any) => ({ cwd: e.cwd }))
    on('prompt.submit', (_: unknown, e: any) => ({ text: e.text }))
    on('turn.complete', (_: unknown, e: any) => ({ text: e.answer }))
    on('tool.call', () => esito)
    on('session.compact', (_: unknown, e: any) => ({ messages: e.messages }))
    modelli = []
    rompiHaiku = false
    copiaSotto = false
    imita = false
    esito = { result: {} }
    archivioMuto = false
    archivio = new Map<string, unknown>()
    if (perPasso) archivio.set(PROVA_PER_PASSO, true)
    if (scelta) archivio.set(PROVA_SCELTA, true) // B374: le prove della scelta la riaccendono; la chat vera no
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
      if (rompiHaiku && e.model === 'haiku') throw new Error('modello non disponibile')
      visti.push(e.effort)
      modelli.push(e.model)
      const usage = { input_tokens: contesto, output_tokens: 1, cache_read_input_tokens: 0, cache_creation_input_tokens: 0, model: 'opus' }
      if (e.messageCount === 2) yield { kind: 'tool', index: 1, id: 'x', name: 'Bash' } // un passo che chiama uno strumento
      // I pezzi «engine» (apertura e chiusura del blocco) li manda solo il motore vero: qui non si possono finti.
      // Che la riga entri prima della chiusura lo prova la chat dal vivo (registro della chat, 12/12).
      yield { kind: 'text', index: 0, text: 'ok', ref: 1 }
      if (imita) {
        yield { kind: 'text', index: 0, text: '\n\n_🧠 Sfo', ref: 2 }
        yield { kind: 'text', index: 0, text: 'rzo: Opus · Extra · nessun cambio_\n\n_🧠 Sforzo: Opus · Extra · nessun cambio_', ref: 3 }
      }
      if (copiaSotto && e.messageCount !== 2) yield { kind: 'text', index: 0, text: `${INIZIO_RIGA}Opus · Medio · nessun cambio_` }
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

  test('«grazie» va su basso; avvisi automatici com’erano; sotto-agenti un gradino sotto la chat (C6 04-4), senza riga', async ($, on) => {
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
    expect(visti).toEqual(['low', 'high', 'low', 'low', 'xhigh']) // il 2° è l'aiutante: Extra come la chat → Alto (dalla 0.8.2)
  })

  test('B374: scelta spenta come nella chat vera: «grazie» resta al livello della chat, niente Haiku, niente riga, aiutanti com’erano', async ($, on) => {
    const visti: unknown[] = []
    await avvio($, on, visti, 1000, false, PER_PASSO, false)
    await scrivo($, 'grazie')
    expect(await passo($, 'xhigh', undefined, true)).toBe('ok')
    expect(await passo($, 'xhigh', 'agente-1')).toBe('ok')
    expect(await passo($, 'xhigh')).toBe('ok')
    expect((await fine($)).text).toBe('ok')
    await scrivo($, '/sforzo basso')
    await scrivo($, 'fai la funzione nuova')
    expect(await passo($, 'xhigh')).toBe('ok')
    expect((await fine($)).text).toBe('ok')
    expect(visti).toEqual(['xhigh', 'xhigh', 'xhigh', 'xhigh'])
    expect(modelli.every(m => !String(m).includes('haiku'))).toBe(true)
  })

  test('turno finito senza testo: la riga resta come nota sotto', async ($, on) => {
    const visti: unknown[] = []
    await avvio($, on, visti)
    await scrivo($, 'grazie')
    await passo($, 'xhigh', undefined, true)
    expect((await fine($)).text).toBe('🧠 Sforzo: Basso invece di Extra · solo un saluto o un grazie')
  })

  test('messaggio arrivato a metà lavoro: mai abbassare, una riga sola (guasto 12/12)', async ($, on) => {
    const visti: unknown[] = []
    await avvio($, on, visti)
    await scrivo($, 'scrivi la funzione nuova e prova tutto')
    await passo($, 'xhigh', undefined, true)
    await scrivo($, 'se è meglio prendi tutto automode no?')
    await passo($, 'xhigh', undefined, true)
    expect(visti.at(-1)).toBe('xhigh')
    const r = await passo($, 'xhigh')
    expect(r.match(/🧠 Sforzo/g)?.length).toBe(1)
    expect(r).not.toContain('Medio')
    await fine($)
  })

  test('«perfetto grazie» dopo una mia domanda è un via: livello della chat', async ($, on) => {
    const visti: unknown[] = []
    await avvio($, on, visti)
    await scrivo($, 'prepara il piano')
    await passo($, 'xhigh')
    await $.turn.complete({ turnId: 't', reason: 'answer', answer: 'Piano pronto. Rispondi col numero.' } as any)
    await scrivo($, 'perfetto grazie')
    expect(await passo($, 'xhigh')).toContain('resta Extra · rispondi alla mia domanda')
    expect(visti.at(-1)).toBe('xhigh')
    await fine($) // risposta senza domanda: il prossimo «grazie» torna un saluto
    await scrivo($, 'grazie')
    expect(await passo($, 'xhigh')).toContain('solo un saluto o un grazie')
  })

  test('messaggio alleggerito che diventa un lavoro lungo: torna al livello della chat', async ($, on) => {
    const visti: unknown[] = []
    await avvio($, on, visti, 200_000)
    await scrivo($, 'grazie')
    await passo($, 'xhigh', undefined, true)
    expect(visti.at(-1)).toBe('low')
    for await (const _ of $.turn.step({ turnId: 't', index: 10, model: 'opus', effort: 'xhigh', messageCount: 2 })) { /* passo lungo */ }
    expect(visti.at(-1)).toBe('xhigh') // non più Basso: ora è un lavoro vero, torna il livello della chat (per passo spento, C6 04-1)
    await fine($)
  })

  test('«rifai» dopo un alleggerito: alza, impara e il costo va sugli alleggeriti', async ($, on) => {
    const visti: unknown[] = []
    await avvio($, on, visti, 200_000)
    await scrivo($, 'grazie')
    await passo($, 'xhigh')
    await fine($)
    await scrivo($, 'rifai')
    expect(await passo($, 'xhigh')).toContain('imparato')
    await fine($)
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

  test('chat nuova aperta nel turno: da lì livello della chat', async ($, on) => {
    const visti: unknown[] = []
    await avvio($, on, visti)
    await scrivo($, 'grazie')
    await passo($, 'xhigh')
    await $.tool.call({ tool: 'Skill', skill: 'cambio-account' } as any)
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

  test('Claude sa che la riga la scrive solo la mod (scelta accesa dalle prove)', async ($, on) => {
    on('prompt.compose', () => ({ sections: [{ id: 'intro', text: 'x', scope: 'shared' }] }))
    await avvio($, on, [])
    const r = await $.prompt.compose({ model: 'opus', promptModel: 'opus', surfaces: [], tools: [], outputStyle: null, traits: [] } as any)
    expect(r.sections.at(-1)).toMatchObject({ id: 'sforzo:riga', scope: 'session' })
    expect(r.sections.at(-1)?.text).toContain('non scriverle mai')
  })

  test('B374: scelta spenta come nella chat vera → niente regola della riga nelle istruzioni', async ($, on) => {
    on('prompt.compose', () => ({ sections: [{ id: 'intro', text: 'x', scope: 'shared' }] }))
    await avvio($, on, [], 1000, false, PER_PASSO, false)
    const r = await $.prompt.compose({ model: 'opus', promptModel: 'opus', surfaces: [], tools: [], outputStyle: null, traits: [] } as any)
    expect(r.sections.some((x: { id: string }) => x.id === 'sforzo:riga')).toBe(false)
  })

  test('/sforzo alto fissa il livello (scelta accesa dalle prove)', async ($, on) => {
    const visti: unknown[] = []
    await avvio($, on, visti)
    const r = await $.command.run({ command: 'sforzo', args: 'alto' } as any)
    expect(JSON.stringify(r)).toContain('fisso su «Alto»')
    await scrivo($, 'grazie')
    await passo($, 'xhigh')
    expect(visti).toEqual(['high'])

  })
  const giro = async ($: any, testo: string) => {
    await scrivo($, testo)
    const t = await passo($, 'xhigh')
    await fine($)

    return t
  }

  test('chat corta: «grazie» va su Haiku, poi impara da «pensaci bene», e il conto lo conta', async ($, on) => {
    const visti: unknown[] = []
    await avvio($, on, visti, 20_000)
    await giro($, 'prova questo') // prima misura della chat
    expect(await giro($, 'grazie')).toBe('ok\n\n_🧠 Sforzo: Haiku invece di Opus · solo un saluto o un grazie_')
    expect(modelli).toEqual(['opus', 'haiku'])
    expect(await giro($, 'pensaci bene')).toContain('imparato: «grazie» non lo alleggerisco più')
    expect(await giro($, 'grazie')).toBe('ok\n\n_🧠 Sforzo: resta Extra · mi avevi corretto su questo messaggio: livello della chat_')
    expect(modelli.at(-1)).toBe('opus')
    const conto = JSON.stringify(await $.command.run({ command: 'sforzo', args: 'conto' } as any))
    expect(conto).toContain('Messaggi alleggeriti: 1')
    expect(conto).toContain('Risposte con Haiku: 1')
    await $.command.run({ command: 'sforzo', args: 'dimentica' } as any)
    await giro($, 'grazie')
    expect(modelli.at(-1)).toBe('haiku')
  })
  test('chat lunga: niente Haiku, solo ragionamento più basso', async ($, on) => {
    const visti: unknown[] = []
    await avvio($, on, visti, 100_000)
    await giro($, 'prova questo')
    expect(await giro($, 'grazie')).toBe('ok\n\n_🧠 Sforzo: Basso invece di Extra · solo un saluto o un grazie_')
    expect(modelli).toEqual(['opus', 'opus'])
  })
  test('Haiku che non risponde: la stessa richiesta riparte col motore della chat', async ($, on) => {
    const visti: unknown[] = []
    await avvio($, on, visti, 20_000)
    await giro($, 'prova questo')
    rompiHaiku = true
    expect(await giro($, 'grazie')).toBe('ok\n\n_🧠 Sforzo: Basso invece di Extra · solo un saluto o un grazie_')
    expect(modelli).toEqual(['opus', 'opus'])
  })
  test('/sforzo su, giu, togli, parole', async ($, on) => {
    const visti: unknown[] = []
    await avvio($, on, visti, 100_000)
    const cmd = async (args: string) => JSON.stringify(await $.command.run({ command: 'sforzo', args } as any))
    expect(await cmd('su Pensaci tu!')).toContain('«pensaci tu»')
    expect(await cmd('giù ok')).toContain('«ok»')
    expect(await cmd('parole')).toContain('«pensaci tu»')
    await giro($, 'prova questo')
    await giro($, 'pensaci tu')
    expect(visti.at(-1)).toBe('xhigh')
    expect(await giro($, 'ok')).toContain('Basso invece di Extra · «ok» (parola tua)')
    expect(await cmd('togli ok')).toContain('Tolta')
    // tolta la parola: niente cambio, ma la riga c'è lo stesso (Mario 12/12, scelta 1)
    expect(await giro($, 'ok')).toBe('ok\n\n_🧠 Sforzo: Opus · Extra · nessun cambio_')
    expect(await cmd('alto')).toContain('fisso su «Alto»') // i livelli funzionano come prima
  })

  // E10 (12/12): la mod girava in 2-3 copie insieme e ognuna scriveva la sua riga (foto di Mario delle 23:50).
  test('una copia sotto ha già scritto la riga: resta una riga sola, quella della copia attiva', async ($, on) => {
    const visti: unknown[] = []
    await avvio($, on, visti)
    copiaSotto = true
    const t = await giro($, 'prova questo')
    expect(t.split('🧠 Sforzo').length - 1).toBe(1)
    expect(t).not.toContain('Medio') // la riga giusta è quella di chi ha scelto il livello davvero mandato
  })
  test('per passo: dopo un comando riuscito Alto, dopo un errore Extra per 3 passi, la riga conta i passi', async ($, on) => {
    const visti: unknown[] = []
    await avvio($, on, visti, 1000, false, true) // C6 04-1: nella mod è spento; qui lo riaccendo per tenere provato il codice che resta
    await scrivo($, 'sistema il pannello e prova tutto')
    await passo($, 'xhigh', undefined, true, 0) // primo passo: scelta del messaggio
    await $.tool.call({ tool: 'Bash', command: 'ls' } as any)
    await passo($, 'xhigh', undefined, true, 1) // routine → Alto
    esito = { result: 'Exit code 1\nTraceback (most recent call last)' }
    await $.tool.call({ tool: 'Bash', command: 'x' } as any)
    esito = { result: {} }
    await passo($, 'xhigh', undefined, true, 2) // errore → Extra
    await $.tool.call({ tool: 'Bash', command: 'y' } as any)
    await passo($, 'xhigh', undefined, true, 3) // ancora pieno (2° dopo l'errore)
    await $.tool.call({ tool: 'Bash', command: 'z' } as any)
    await passo($, 'xhigh', undefined, true, 4) // ancora pieno (3°)
    await $.tool.call({ tool: 'Bash', command: 'w' } as any)
    const t = await passo($, 'xhigh', undefined, false, 5) // routine → Alto, ultima risposta
    await fine($)
    expect(visti).toEqual(['xhigh', 'high', 'xhigh', 'xhigh', 'xhigh', 'high'])
    expect(t).toContain('2 passi su 6 ad Alto')
    expect(JSON.stringify(await $.command.run({ command: 'sforzo', args: 'conto' } as any))).toContain('alleggeriti: 2 su 5')
  })
  // C6 04-2: il passo che porta un messaggio nuovo di Mario (in coda, a metà turno) non è «routine».
  test('C6 04-2: per passo riacceso, un messaggio di Mario arrivato a metà turno non parte un gradino sotto la chat', async ($, on) => {
    const visti: unknown[] = []
    await avvio($, on, visti, 1000, false, true) // la difesa serve solo col per passo acceso: la provo così
    await scrivo($, 'sistema il pannello e prova tutto')
    await passo($, 'max', undefined, true, 0)
    await $.tool.call({ tool: 'Bash', command: 'ls' } as any)
    await $.prompt.submit({ text: 'alle 14 voglio che hai finito', wait: false, origin: { kind: 'bridge' } }) // stesso turno
    await passo($, 'max', undefined, true, 1) // porta il messaggio nuovo: livello della chat
    await $.tool.call({ tool: 'Bash', command: 'ls' } as any)
    await passo($, 'max', undefined, true, 2) // dal passo dopo torna la routine
    await fine($)
    expect(visti).toEqual(['max', 'max', 'xhigh'])
  })
  // C6 04-1: sui soli esiti degli strumenti il motore non manda un livello nuovo (registro: 0 cambi su 370 passi).
  test('C6 04-1: a metà turno la mod non chiede livelli che il motore non manda; riga e conto non contano passi', async ($, on) => {
    const visti: unknown[] = []
    await avvio($, on, visti)
    await scrivo($, 'sistema il pannello e prova tutto')
    await passo($, 'xhigh', undefined, true, 0)
    await $.tool.call({ tool: 'Bash', command: 'ls' } as any)
    await passo($, 'xhigh', undefined, true, 1)
    await $.tool.call({ tool: 'Bash', command: 'ls' } as any)
    const t = await passo($, 'xhigh', undefined, false, 2)
    await fine($)
    expect(visti).toEqual(['xhigh', 'xhigh', 'xhigh'])
    expect(t).not.toContain('passi su')
    expect(JSON.stringify(await $.command.run({ command: 'sforzo', args: 'conto' } as any))).not.toContain('Passi dopo un comando')
    // i numeri della 0.8.0 rimasti nell'archivio («21 su 37») non si mostrano più
    const vecchio = { dal: '13/12/2026', alleggeriti: 0, haiku: 0, cent: 0, misura: { bassi: { n: 0, uscita: 0, letti: 0 }, pieni: { n: 0, uscita: 0, letti: 0 } }, passi: { giu: 21, tot: 37, rotture: 0 } }
    expect(testoConto(vecchio)).not.toContain('Passi dopo un comando')
  })
  // C6 04-3: scatola nera. Cosa la mod ha visto e chiesto a ogni passo, nell'archivio: zero token, niente nel contesto.
  test('C6 04-3: scatola nera, una riga per passo nell’archivio (ultime 300); il conto non ne ricava numeri', async ($, on) => {
    const visti: unknown[] = []
    await avvio($, on, visti, 100_000)
    archivio.set('nera', Array.from({ length: 299 }, () => ({ vecchia: true })))
    await scrivo($, 'sistema il pannello e prova tutto')
    await passo($, 'xhigh', undefined, true, 0)
    await $.tool.call({ tool: 'Bash', command: 'ls' } as any)
    await passo($, 'xhigh', undefined, true, 1)
    await $.tool.call({ tool: 'Bash', command: 'ls' } as any)
    await passo($, 'xhigh', undefined, false, 2)
    await fine($)
    const nera = (archivio.get('nera') ?? []) as any[]
    expect(nera.length).toBe(300) // 299 vecchie + 3 nuove: restano le ultime 300
    const t = `t${turno}`
    expect(nera.slice(-3).map(r => [r.turno, r.passo, r.visto, r.chiesto, r.messaggi])).toEqual([[t, 0, 'xhigh', 'xhigh', 2], [t, 1, 'xhigh', 'xhigh', 2], [t, 2, 'xhigh', 'xhigh', 1]])
    expect(typeof nera.at(-1).ora).toBe('string')
    const conto = async () => JSON.stringify(await $.command.run({ command: 'sforzo', args: 'conto' } as any))
    await giro($, 'grazie') // primo passo: il motore porta Extra, la mod chiede Basso
    const ultima = ((archivio.get('nera') ?? []) as any[]).at(-1)
    expect([ultima.passo, ultima.visto, ultima.chiesto]).toEqual([0, 'xhigh', 'low'])
    // «visto» diverso da «chiesto» è la mod che lavora, non un guasto: nessun contatore né riga del conto (sarebbe un altro E14)
    expect((archivio.get('conto') as any)?.scarti).toBeUndefined()
    expect(await conto()).not.toContain('Scarti')
  })
  // C6 04-6: un livello più basso che fa fare un passo in più non fa risparmiare: il confronto conta anche i passi.
  test('C6 04-6: la prova di confronto conta i passi per messaggio', async ($, on) => {
    const visti: unknown[] = []
    await avvio($, on, visti, 100_000)
    await giro($, 'prova questo') // prima misura della chat: poi niente Haiku
    await scrivo($, 'grazie')
    await passo($, 'xhigh', undefined, true, 0)
    await $.tool.call({ tool: 'Bash', command: 'ls' } as any)
    await passo($, 'xhigh', undefined, true, 1)
    await $.tool.call({ tool: 'Bash', command: 'ls' } as any)
    await passo($, 'xhigh', undefined, false, 2)
    await fine($)
    const bassi = (archivio.get('conto') as any).misura.bassi
    expect([bassi.n, bassi.passi, bassi.conPassi]).toEqual([1, 3, 1])
    expect(JSON.stringify(await $.command.run({ command: 'sforzo', args: 'conto' } as any))).toContain('Passi per messaggio: alleggeriti 3,0 · pieni —')
    // messaggi contati prima della 0.8.1 (senza passi): la media usa solo quelli coi passi; senza, la riga non c'è
    const g = { n: 5, uscita: 1000, letti: 0 }
    const c = { dal: '12/12/2026', alleggeriti: 5, haiku: 0, cent: 0, misura: { bassi: g, pieni: g } }
    expect(testoConto(c)).not.toContain('Passi per messaggio')
    expect(testoConto({ ...c, misura: { bassi: { ...g, passi: 9, conPassi: 2 }, pieni: { ...g, passi: 4, conPassi: 4 } } })).toContain('Passi per messaggio: alleggeriti 4,5 · pieni 1,0')
  })
  test('per passo: lo stesso errore due volte tiene il livello pieno fino a fine turno', async ($, on) => {
    const visti: unknown[] = []
    await avvio($, on, visti, 1000, false, true) // C6 04-1: nella mod è spento; qui lo riaccendo per tenere provato il codice che resta
    await scrivo($, 'sistema il pannello e prova tutto')
    await passo($, 'xhigh', undefined, true, 0)
    esito = { result: 'Exit code 1\nfatal: rifiutato' }
    for (let i = 1; i <= 6; i++) {
      if (i <= 2) await $.tool.call({ tool: 'Bash', command: 'git push' } as any)
      else {
        esito = { result: {} }
        await $.tool.call({ tool: 'Bash', command: 'ls' } as any)
      }
      await passo($, 'xhigh', undefined, true, i)
    }
    await fine($)
    expect(visti.slice(1).every(x => x === 'xhigh')).toBe(true)
  })
  // E10 quater (13/12, foto delle 01:45 con 5 righe): Claude copiava le righe dei messaggi prima.
  test('Claude copia le righe dei messaggi prima: tolte tutte, resta la riga vera, e il conto lo segna', async ($, on) => {
    const visti: unknown[] = []
    await avvio($, on, visti)
    imita = true
    const t = await giro($, 'prova questo')
    expect(t.split('🧠 Sforzo').length - 1).toBe(1)
    expect(t.startsWith('ok')).toBe(true)
    expect(JSON.stringify(await $.command.run({ command: 'sforzo', args: 'conto' } as any))).toContain('per imitazione e tolte: 2')
  })
  test('riga già prenotata da un\'altra copia in questo turno: niente seconda riga', async ($, on) => {
    const visti: unknown[] = []
    await avvio($, on, visti)
    await scrivo($, 'prova questo')
    archivio.set(RIGA, `t${turno}`) // un'altra copia ha già scritto la riga di questo turno
    expect(await passo($, 'xhigh')).toBe('ok')
    await fine($)
    expect(await giro($, 'prova questo')).toContain('🧠 Sforzo') // il turno dopo la riga torna
  })
  test('copia che non legge più l\'archivio: sta ferma, niente riga e livello com\'era (foto delle 01:36)', async ($, on) => {
    const visti: unknown[] = []
    await avvio($, on, visti, 20_000)
    archivioMuto = true
    expect(await giro($, 'grazie')).toBe('ok')
    expect(visti).toEqual(['xhigh'])
  })
  test('una copia vecchia lascia passare tutto: niente riga, livello e motore com’erano', async ($, on) => {
    const visti: unknown[] = []
    await avvio($, on, visti, 20_000)
    archivio.set(COPIA, 'segno-di-una-copia-caricata-dopo')
    expect(await giro($, 'grazie')).toBe('ok') // da sola andrebbe su Haiku con la riga
    expect(visti).toEqual(['xhigh'])
    expect(modelli).toEqual(['opus'])
  })

  // C6 04-4 (Mario 13/12, scelta 1): di serie ogni aiutante parte un gradino sotto la chat, mai sotto Alto;
  // /sforzo aiutanti pieno li lascia come la chat. La mod sa solo cosa ha CHIESTO: nessun numero nuovo per l'utente.
  const cmdA = async ($: any, args: string) => JSON.stringify(await $.command.run({ command: 'sforzo', args } as any))
  test('C6 04-4 a: di serie un aiutante a Max parte a Extra, senza riga 🧠', async ($, on) => {
    const visti: unknown[] = []
    await avvio($, on, visti)
    expect(await passo($, 'max', 'agente-1', true, 0)).toBe('ok')
    expect(visti).toEqual(['xhigh'])
  })
  test('C6 04-4 b: /sforzo aiutanti pieno li lascia come la chat, sotto li riabbassa, senza altro dice lo stato', async ($, on) => {
    const visti: unknown[] = []
    await avvio($, on, visti)
    expect(await cmdA($, 'aiutanti')).toContain('un gradino sotto') // di serie
    expect(await cmdA($, 'aiutanti pieno')).toContain('stesso livello della chat')
    expect(archivio.get('aiutanti')).toBe('pieno')
    await passo($, 'max', 'agente-1', true, 0)
    expect(await cmdA($, 'aiutanti')).toContain('stesso livello della chat')
    expect(await cmdA($, 'aiutanti sotto')).toContain('un gradino sotto')
    expect(archivio.get('aiutanti')).toBe('sotto')
    await passo($, 'max', 'agente-2', true, 0)
    archivio.set('aiutanti', 'boh') // valore strano: vale «sotto»
    await passo($, 'max', 'agente-3', true, 0)
    expect(await cmdA($, 'aiutanti')).toContain('un gradino sotto')
    expect(await cmdA($, 'aiutanti forse')).toContain('/sforzo aiutanti sotto') // parola sbagliata: dice cosa scrivere
    expect(archivio.get('aiutanti')).toBe('boh') // e non salva niente
    expect(visti).toEqual(['max', 'xhigh', 'xhigh'])
  })
  test('C6 04-4 c: aiutante ad Alto o meno resta com’è; un livello scelto apposta (diverso dalla chat) non si tocca', async ($, on) => {
    const visti: unknown[] = []
    await avvio($, on, visti)
    await passo($, 'high', 'agente-1', true, 0)
    await passo($, 'medium', 'agente-2', true, 0)
    await scrivo($, 'prova questo')
    await passo($, 'max', undefined, true, 0) // la chat è su Max
    await passo($, 'xhigh', 'agente-3', true, 0) // Extra scelto apposta per lui: resta
    await passo($, 'max', 'agente-4', true, 0) // Max preso dalla chat: un gradino sotto
    await fine($)
    expect(visti).toEqual(['high', 'medium', 'max', 'xhigh', 'xhigh'])
  })
  test('C6 04-4 d: i passi dopo il primo di un aiutante restano com’erano', async ($, on) => {
    const visti: unknown[] = []
    await avvio($, on, visti)
    expect(await passo($, 'max', 'agente-1', true, 1)).toBe('ok')
    expect(await passo($, 'max', 'agente-1', false, 2)).toBe('ok')
    expect(visti).toEqual(['max', 'max'])
    expect(archivio.get('nera')).toBeUndefined() // nessuna riga per i passi dopo il primo
  })
  test('C6 04-4 e: scatola nera, la riga del primo passo di ogni aiutante con agente, visto e chiesto', async ($, on) => {
    const visti: unknown[] = []
    await avvio($, on, visti)
    await passo($, 'max', 'agente-1', true, 0)
    const nera = (archivio.get('nera') ?? []) as any[] // salvata subito: un aiutante può finire dopo il turno della chat
    expect(nera.map(r => [r.agente, r.passo, r.visto, r.chiesto])).toEqual([['agente-1', 0, 'max', 'xhigh']])
    expect(typeof nera[0]?.ora).toBe('string')
    await cmdA($, 'aiutanti pieno')
    await passo($, 'max', 'agente-2', true, 0)
    await scrivo($, 'prova questo')
    await passo($, 'max')
    await fine($)
    const dopo = (archivio.get('nera') ?? []) as any[]
    expect(dopo.map(r => [r.agente ?? null, r.visto, r.chiesto])).toEqual([['agente-1', 'max', 'xhigh'], ['agente-2', 'max', 'max'], [null, 'max', 'max']])
    expect(await cmdA($, 'conto')).not.toContain('iutant') // nessun numero nuovo nel conto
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

