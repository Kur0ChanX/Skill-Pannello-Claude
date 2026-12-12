// Mod «Sforzo» (Mario 12/12/2026, dal video «MOD 1 · Effort Optimizer»): a ogni messaggio sceglie quanto far
// ragionare Claude. Zero token: legge solo il testo del messaggio con regole fisse, il modello non c'entra.
// - messaggi semplici (grazie, ciao, «rapido») → ragiona meno: risposta più veloce, meno consumo;
// - lavori difficili (bug, piano, «spiegami», «pensaci bene», testi lunghi) → ragiona di più;
// - nessun segnale chiaro → resta il livello della chat (nessun rischio di peggiorare le risposte).
// Mai «massimo» da sola: costa molto, solo se Mario lo fissa a mano. I sotto-agenti non si toccano.
import { atom, read, update } from 'claude-code'
import type { EngineInterface, Register } from 'claude-code'

import type { Livello, Modo, Scelta, Usato } from '../types'

const ORDINE: Livello[] = ['low', 'medium', 'high', 'xhigh', 'max']
const NOMI: Record<Livello, string> = {
  low: 'basso',
  medium: 'medio',
  high: 'alto',
  xhigh: 'molto alto',
  max: 'massimo',
}
const NESSUNA: Scelta = { livello: null, verso: null, motivo: '' }

// Cambiare il segno quando cambiano i campi: scarta quello salvato dalla versione prima.
const scelta = atom({ plugin: 'sforzo', key: 'scelta' } as const, NESSUNA, { shape: 'scelta-1' })
const usato = atom({ plugin: 'sforzo', key: 'usato' } as const, null as Usato | null, { shape: 'usato-1' })
// Fisso vale solo per questa chat: una chat nuova riparte da «auto» (così non resta «basso» per sempre per sbaglio).
const modo = atom({ plugin: 'sforzo', key: 'modo' } as const, 'auto' as Modo)

// ---------- le regole (funzione pura: la provano i test) ----------

const pulisci = (t: string): string => {
  let s = t.toLowerCase()
  try {
    s = s.normalize('NFD').replace(/[̀-ͯ]/g, '')
  } catch {
    // senza normalize: restano gli accenti, le regole qui sotto li accettano lo stesso
  }

  return s.replace(/\s+/g, ' ').trim()
}

// Una parola intera (o più parole), non un pezzo di parola: «piano» sì, «pianoforte» no.
const parole = (elenco: string): RegExp => new RegExp(`(^|[^a-z0-9])(${elenco})(?=[^a-z0-9]|$)`, 'g')

const A_FONDO = parole(
  'ragiona bene|ragionaci|pensaci bene|pensa bene|con calma|a fondo|attentamente|con attenzione|ultrathink|massima attenzione|fallo bene|senza fretta',
)
const RAPIDO = parole('rapido|veloce|al volo|in breve|breve|ferma|stop')
const SALUTI = /^(grazie( mille| tante)?|ciao|buongiorno|buonasera|buonanotte|notte|a dopo|a domani)[\s.!,]*(ciao|grazie)?[\s.!]*$/
const SCELTA_NUMERO = /^\s*\d{1,2}\s*[.)]?\s*$/
const DIFFICILE = parole(
  [
    'bug', 'errore', 'errori', 'non funziona', 'non va', 'non parte', 'si blocca', 'crash', 'debug',
    'analizza', 'analisi', 'progetta', 'architettura', 'refactor', 'ottimizza', 'confronta', 'ricerca',
    'sicurezza', 'migra', 'perche', 'perché', 'piano', 'spiegami', 'dimostra', 'calcola', 'strategia',
    'algoritmo', 'prestazioni', 'test', 'rifai', 'riscrivi', 'controlla tutto', 'specifica',
  ].join('|'),
)

const conta = (re: RegExp, s: string): string[] => [...s.matchAll(re)].map(m => m[2] ?? '')

/** Sceglie il livello di un messaggio. `conFoto`: il messaggio ha immagini o file. */
export const scegli = (testo: string, conFoto = false): Scelta => {
  const s = pulisci(testo)
  if (s === '' && !conFoto) return NESSUNA

  const fondo = conta(A_FONDO, s)
  if (fondo.length > 0) return { livello: 'xhigh', verso: 'su', motivo: `hai scritto «${fondo[0]}»` }

  const difficili = [...new Set(conta(DIFFICILE, s))]
  const codice = /```|traceback|exception|\bat [\w.$]+ ?\(.*:\d+/.test(testo)
  const lungo = testo.length > 1500
  const punti = difficili.length + (codice ? 1 : 0) + (lungo ? 1 : 0)
  const rapido = conta(RAPIDO, s)

  if (rapido.length > 0) {
    // «rapido» = Mario vuole solo il risultato: si ragiona meno, ma su un lavoro difficile non sotto «medio».
    const livello: Livello = punti > 0 ? 'medium' : 'low'

    return { livello, verso: 'giu', motivo: `hai scritto «${rapido[0]}»` }
  }
  if (punti >= 3) {
    const perche = difficili.slice(0, 2).map(p => `«${p}»`).join(', ')

    return { livello: 'xhigh', verso: 'su', motivo: `lavoro impegnativo (${perche || 'testo lungo'})` }
  }
  if (punti > 0) {
    const perche = difficili[0] ? `«${difficili[0]}»` : codice ? 'codice o errori incollati' : 'messaggio lungo'

    return { livello: 'high', verso: 'su', motivo: `lavoro da pensare (${perche})` }
  }
  if (conFoto) return { livello: null, verso: null, motivo: 'c’è una foto o un file: livello della chat' }
  if (SALUTI.test(s)) return { livello: 'low', verso: 'giu', motivo: 'solo un saluto o un grazie' }
  if (SCELTA_NUMERO.test(s)) return { livello: null, verso: null, motivo: 'risposta con un numero: livello della chat' }
  if (s.length <= 60 && s.endsWith('?')) return { livello: 'medium', verso: 'giu', motivo: 'domanda breve' }

  return { livello: null, verso: null, motivo: 'nessun segnale: livello della chat' }
}

/** Il livello da mandare, dato quello della chat (`attuale`). undefined = non cambiare niente. */
export const decidi = (m: Modo, s: Scelta | null, attuale: Livello): Livello | undefined => {
  if (m !== 'auto') return m === attuale ? undefined : m
  if (!s || s.livello === null) return undefined
  const i = ORDINE.indexOf(attuale)
  const j = ORDINE.indexOf(s.livello)
  // 'giu' = tetto: mai alzare per un messaggio semplice. 'su' = minimo: mai abbassare un lavoro difficile.
  const k = s.verso === 'giu' ? Math.min(i, j) : Math.max(i, j)
  const nuovo = ORDINE[k]

  return nuovo === attuale ? undefined : nuovo
}

// Messaggi che non scrive Mario: per questi la mod non cambia niente.
const AUTOMATICI = new Set([
  'task-notification', 'scheduled-trigger', 'peer', 'peer-send-message', 'projects-relay', 'coordinator',
  'observer', 'observer-activity', 'auto-continuation', 'plugin', 'suggestion',
])

const eLivello = (x: unknown): x is Livello => typeof x === 'string' && (ORDINE as string[]).includes(x)

// Parole che Mario può scrivere dopo /sforzo.
const DA_PAROLA: Record<string, Modo> = {
  auto: 'auto', automatico: 'auto',
  basso: 'low', low: 'low',
  medio: 'medium', medium: 'medium',
  alto: 'high', high: 'high',
  'molto alto': 'xhigh', moltoalto: 'xhigh', xhigh: 'xhigh',
  massimo: 'max', max: 'max',
}

const nomeModo = (m: Modo): string => (m === 'auto' ? 'automatico' : `fisso su «${NOMI[m]}» (solo questa chat)`)

const riassunto = async ($: EngineInterface): Promise<string> => {
  const m = await read($, modo)
  const s = await read($, scelta)
  const u = await read($, usato)
  const righe = [`🧠 Ragionamento ${nomeModo(m)}.`]
  if (u) {
    const da = eLivello(u.da) ? NOMI[u.da] : u.da
    const a = eLivello(u.a) ? NOMI[u.a] : u.a
    righe.push(da === a ? `Ultimo messaggio: ${a} (come la chat).` : `Ultimo messaggio: ${a} (la chat era su ${da}).`)
  }
  if (m === 'auto' && s.motivo) righe.push(`Perché: ${s.motivo}.`)

  return righe.join('\n')
}

// ---------- gli agganci ----------

export const register: Register = on => {
  // La scelta del messaggio in corso; null = il turno non viene da un messaggio di Mario (resta tutto com'è).
  let corrente: Scelta | null = null

  on('session.start', async ($, e, next) => {
    await $.command.register({
      name: 'sforzo',
      description: 'Quanto far ragionare Claude: /sforzo auto | basso | medio | alto | molto alto | massimo',
    })

    return next(e)
  })

  on('prompt.submit', async ($, e, next) => {
    // Mai bloccare un messaggio: se qualcosa qui va storto, il messaggio passa lo stesso, al livello della chat.
    try {
      if (e.command || e.isMeta) {
        // un comando (/sforzo, /compact…) o un testo che Mario non vede: niente da scegliere
      } else if (AUTOMATICI.has(e.origin.kind)) {
        corrente = null // avvisi di lavori in sottofondo, compiti programmati, altre chat: livello della chat
      } else {
        const s = scegli(e.text, (e.attachments?.length ?? 0) > 0)
        corrente = s
        await update($, scelta, () => s)
      }
    } catch {
      corrente = null
    }

    return next(e)
  }).catch(($, e, next) => next(e))

  on('turn.step', async function* ($, e, next) {
    // Solo la conversazione principale; un livello a numero o assente (modello senza livelli) non si tocca.
    if (e.agentId !== undefined || !eLivello(e.effort)) return yield* next(e)
    const attuale = e.effort
    let nuovo: Livello | undefined
    try {
      nuovo = decidi(await read($, modo), corrente, attuale)
      if (e.index === 0 || nuovo) await update($, usato, () => ({ da: attuale, a: nuovo ?? attuale }))
    } catch {
      nuovo = undefined // in caso di guasto la richiesta parte com'era
    }

    return yield* next(nuovo ? { ...e, effort: nuovo } : e)
  })

  on('turn.complete', async ($, e, next) => {
    if (e.agentId === undefined) corrente = null

    return next(e)
  })

  on('command.run', { command: 'sforzo' }, async ($, e) => {
    const parola = pulisci(e.args)
    if (parola === '') return { text: await riassunto($) }
    const m = DA_PAROLA[parola] ?? DA_PAROLA[parola.replace(/\s+/g, '')]
    if (!m) return { text: `Non conosco «${e.args.trim()}». Scrivi: /sforzo auto, basso, medio, alto, molto alto o massimo.` }
    await update($, modo, () => m)

    return { text: `🧠 Ragionamento ${nomeModo(m)}.` }
  })

  // La riga sopra la casella di scrittura: cosa ha scelto e i tasti per cambiarlo.
  on('ui.render', { component: 'AbovePrompt' }, async ($, e, next) => {
    if (e.props.hasSurvey) return next(e)
    const { Box, Button, Text } = $.ui.resolve(e)
    const m = await read($, modo)
    const s = await read($, scelta)
    const u = await read($, usato)

    let riga: string
    if (m !== 'auto') riga = `🧠 Ragionamento fisso: ${NOMI[m]} (solo questa chat)`
    else if (!u) riga = '🧠 Ragionamento automatico: sceglie da solo a ogni messaggio'
    else {
      const a = eLivello(u.a) ? NOMI[u.a] : u.a
      const cambiato = u.a !== u.da
      riga = `🧠 Auto: ${a}${cambiato ? ` (invece di ${eLivello(u.da) ? NOMI[u.da] : u.da})` : ''}${s.motivo ? ` · ${s.motivo}` : ''}`
    }

    const tasti: { id: string; etichetta: string; m: Modo }[] = [
      { id: 'auto', etichetta: 'Auto', m: 'auto' },
      { id: 'low', etichetta: 'Basso', m: 'low' },
      { id: 'medium', etichetta: 'Medio', m: 'medium' },
      { id: 'high', etichetta: 'Alto', m: 'high' },
      { id: 'xhigh', etichetta: 'Molto alto', m: 'xhigh' },
    ]

    return (
      <Box flexDirection="column">
        <Text dimColor wrap="truncate-end">{riga}</Text>
        <Box flexDirection="row" flexWrap="wrap" columnGap={1}>
          {tasti.map(t => (
            <Button
              key={`sforzo-${t.id}`}
              label={m === t.m ? `● ${t.etichetta}` : t.etichetta}
              onPress={() => void update($, modo, () => t.m)}
            />
          ))}
        </Box>
      </Box>
    )
  })
}
