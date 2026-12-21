// Mod «Serbatoio» (cartella, archivio e comando restano «sforzo»: nata il 12/12/2026 come «Sforzo»). Zero token per Claude.
// B374 (Mario 21/12: «lo sforzo lo scelgo io»): la mod non sceglie più sforzo né motore, né della chat né degli aiutanti,
// e non scrive più la riga «🧠 Sforzo»: lo sforzo si sceglie dal selettore dell'app. Resta:
// - il Serbatoio: sopra la casella quanto resta della settimana e delle 5 ore, quanto manca al riassunto, memoria veloce;
// - nelle pause lunghe il battito (tiene viva la memoria veloce) o il riassunto da fermo;
// - la spesa vera e i limiti per giorno (/sforzo conto; .claude/hooks/spreco-token.py legge la chiave «costi»);
// - strumenti rari dietro la ricerca, skill vecchie e promemoria dei task fuori (/sforzo strumenti);
// - il filtro che toglie dalle risposte le righe «🧠 Sforzo» che Claude copia dai messaggi vecchi.
import { atom, read, update } from 'claude-code'
import type { EngineInterface, Register, TurnStepChunk } from 'claude-code'

import type { Serbatoio } from '../types'

// Quanto è lunga la chat (token dell'ultima richiesta): resta anche quando la mod si ricarica. Serve a battito e riassunto da fermo.
const contesto = atom({ plugin: 'sforzo', key: 'contesto' } as const, 0)
// B374: il Serbatoio, l'ultima misura del motore (limiti dell'account, chat, memoria veloce) che la banda disegna.
const serbatoio = atom({ plugin: 'sforzo', key: 'serbatoio' } as const, null as Serbatoio | null, { shape: 'serbatoio-1' })

// Parole dopo /sforzo: minuscole, senza accenti e spazi doppi.
const pulisci = (t: string): string => {
  let s = t.toLowerCase()
  try {
    s = s.normalize('NFD').replace(/[̀-ͯ]/g, '')
  } catch {
    // senza normalize: restano gli accenti (i comandi qui sotto non ne hanno)
  }

  return s.replace(/\s+/g, ' ').trim()
}

// E10 quater (13/12, misura): Claude imitava la fine dei suoi messaggi di prima e scriveva da sé righe «_🧠 Sforzo: …».
// Dal B374 la mod non scrive più la sua riga, ma le chat vecchie le hanno ancora nel contesto: il filtro toglie dal testo
// che arriva dal motore ogni riga «_🧠 Sforzo: …», anche spezzata fra più pezzi.
const MARCA = '_🧠 Sforzo:'
export const rigaCopiata = (riga: string): boolean => riga.replace(/^[ \t]+/, '').startsWith(MARCA)
const forseRiga = (pezzo: string): boolean => {
  const t = pezzo.replace(/^[ \t]+/, '')

  return t.length > 0 && (MARCA.startsWith(t) || t.startsWith(MARCA))
}
/** Filtro per un passo: di ogni blocco tiene da parte solo l'ultimo pezzo di riga che può essere l'inizio di una riga
 *  Sforzo, finché non arriva il suo a capo; tutto il resto passa subito, com'era. */
export const nuovoFiltro = () => {
  const resto = new Map<number, string>()
  let tolte = 0

  return {
    tolte: () => tolte,
    /** Il testo da far passare per questo pezzo ('' = niente). */
    testo(index: number, x: string): string {
      const parti = ((resto.get(index) ?? '') + x).split('\n')
      const ultimo = parti.pop() ?? ''
      let fuori = ''
      for (const p of parti) {
        if (rigaCopiata(p)) tolte += 1
        else fuori += `${p}\n`
      }
      if (forseRiga(ultimo)) resto.set(index, ultimo)
      else {
        resto.delete(index)
        fuori += ultimo
      }

      return fuori
    },
    /** Fine del testo (arriva un pezzo d'altro tipo): esce quello tenuto da parte, se non è una riga Sforzo. */
    svuota(): { index: number; text: string }[] {
      const fuori: { index: number; text: string }[] = []
      for (const [index, t] of resto) {
        if (rigaCopiata(t)) tolte += 1
        else fuori.push({ index, text: t })
      }
      resto.clear()

      return fuori
    },
  }
}

// Guasto del 12/12 (E10): la mod girava in 2-3 copie insieme. Le copie non si vedono fra loro (provato: nemmeno da
// globalThis), ma leggono lo stesso archivio: ogni caricamento ci scrive il suo segno e lavora solo l'ultima copia caricata;
// le altre lasciano passare tutto.
export const COPIA = 'copia-attiva'
export const nuovoSegno = (): string => `${Date.now().toString(36)}-${Math.random().toString(36).slice(2, 8)}`
// E10 ter (13/12, sonda): una copia rimasta indietro non leggeva più l'archivio e lavorava lo stesso. Ora nel dubbio
// la copia sta ferma: lavora solo chi legge nell'archivio il proprio segno.
const copiaAttiva = async ($: EngineInterface, mio: string): Promise<boolean> => {
  try {
    return (await $.store.get(COPIA)) === mio
  } catch {
    return false
  }
}

/** C8 (Mario 13/12 «la compattazione può migliorare???»): il riassunto da fermo del motore gira solo sul proprio PC
 *  (manuale settings-reference «idleCompaction», letto 13/12), mai in cloud: 4 pause oltre l'ora hanno riscritto tutta
 *  la chat (C6 19-1, circa un quinto della spesa). La mod lo rifà: a fine turno con la chat da FERMO_DA in su, dopo
 *  FERMO_DOPO senza messaggi lancia «/compact», solo se la memoria veloce (1 ora) è ancora viva. */
export const FERMO_DA = 200_000
export const FERMO_DOPO = 50 * 60_000
/** C8 battito (13/12, misura sul registro 12-13/12: 7 pause oltre l'ora, da 87 minuti a 6 ore, chat da 190k a 290k):
 *  nella pausa la mod rilegge la memoria veloce con `$.model.fork` (una domanda a parte: nella chat non resta niente)
 *  poco prima che scada. Costa 1/10 della chat a ogni ora; lasciarla scadere costa 2 volte la chat al ritorno
 *  (riscrittura da 1 ora); il riassunto circa 3/4 e perde dettagli. Sulle 7 pause (stima, unità di lettura): battito
 *  ~550k, riassunto ~1.300k, niente ~3.500k. Il riassunto resta solo vicino alla soglia del motore (registro: 9
 *  riassunti fra 294k e 302k), dove arriverebbe comunque dopo pochi messaggi. */
export const BATTITO_DA = 60_000
export const COMPATTA_DA = 250_000
export const MAX_BATTITI = 8 // una notte; il caso peggiore (chat lasciata) costa al massimo 8/10 della chat
export const BATTITO_SPENTO = 'battito-spento'
export const BATTITO_FREDDO = 'battito-freddo' // battiti che non hanno letto la memoria: da 2 in su, mai più (fino a «acceso»)
export const BATTITO_TESTO =
  'Keep-alive ping from a mod, not from the person: you have no tools. Answer straight away with the single word ok, without thinking it over.'
/** C8 (13/12): la scadenza VERA della memoria veloce (`promptCache.expiresAt`, gratis) al posto dei 50 minuti fissi:
 *  il riassunto parte FERMO_MARGINE prima, così Mario ha qualche minuto in più per tornare senza un riassunto inutile. */
export const FERMO_MARGINE = 4 * 60_000
export const quandoFermo = (pc: { ttl?: '5m' | '1h'; expiresAt?: number } | undefined, ora: number): number | null => {
  if (pc?.ttl === '5m') return null // memoria di 5 minuti: un riassunto dopo non salverebbe niente
  if (pc?.expiresAt === undefined) return FERMO_DOPO
  const dopo = pc.expiresAt - ora - FERMO_MARGINE

  return dopo < 60_000 ? null : dopo // memoria quasi persa: niente da salvare, e mai un riassunto subito dopo la risposta
}
export const FERMO = 'fermo'
export const FERMO_SPENTO = 'fermo-spento'
export type EsitoFermo = 'riassumi' | 'battito' | 'motore' | 'piccola' | 'nuovo' | 'breve' | 'scaduta' | 'spento' | 'lunga' | 'fredda'
export type PassoPausa = { fai: 'aspetta'; tra: number } | { fai: 'battito' } | { fai: 'riassumi' } | { fai: 'niente'; esito: EsitoFermo }
/** Cosa fare quando il timer della pausa suona. `scade` = la scadenza più tarda fra il dato del motore e l'ultimo battito. */
export const decidiPausa = (c: {
  contesto: number; ora: number; nuovo: boolean; spento: boolean; battitoNo: boolean; ttl?: '5m' | '1h'; scade: number; battiti: number
  motore?: boolean
}): PassoPausa => {
  if (c.spento) return { fai: 'niente', esito: 'spento' }
  if (c.nuovo) return { fai: 'niente', esito: 'nuovo' }
  // 13/12 22:31: il motore ha già un riassunto pronto (precompute) e lo mette al ritorno, solo se la memoria è scaduta
  // davvero: meglio del nostro «/compact» (che riassume anche se Mario torna prima). Il battito qui sarebbe sprecato.
  if (c.motore) return { fai: 'niente', esito: 'motore' }
  if (c.ttl === '5m') return { fai: 'niente', esito: 'breve' } // memoria di 5 minuti: niente da salvare
  if (c.contesto < BATTITO_DA) return { fai: 'niente', esito: 'piccola' }
  if (c.scade - c.ora > FERMO_MARGINE + 60_000) return { fai: 'aspetta', tra: c.scade - c.ora - FERMO_MARGINE }
  if (c.scade <= c.ora) return { fai: 'niente', esito: 'scaduta' } // timer arrivato tardi (contenitore fermo)
  if (c.contesto >= COMPATTA_DA) return { fai: 'riassumi' }
  if (!c.battitoNo && c.battiti < MAX_BATTITI) return { fai: 'battito' }
  if (c.contesto >= FERMO_DA) return { fai: 'riassumi' }

  return { fai: 'niente', esito: c.battitoNo ? 'fredda' : 'lunga' }
}

type FermoStato = {
  timer?: { cancel: () => void }; nuovo: boolean; letta: number; ttl?: '5m' | '1h'; mio: string; battiti: number; battitoNo: boolean
  motore?: boolean // il motore tiene un riassunto pronto (precompute) fino al prossimo riassunto vero
}
type Memoria = { isWarm?: boolean; ttl?: '5m' | '1h'; expiresAt?: number }
const memoriaOra = async ($: EngineInterface): Promise<Memoria | undefined> => {
  try {
    return (await $.session.usage()).promptCache
  } catch {
    return undefined // senza il dato: l'ora dall'ultima lettura
  }
}
const riassumiDaFermo = async ($: EngineInterface, f: FermoStato): Promise<void> => {
  f.timer = undefined
  try {
    if (!(await copiaAttiva($, f.mio))) return
    const ora = await $.clock.now()
    const pc = await memoriaOra($)
    const ttl = pc?.ttl ?? f.ttl
    const scade = Math.max(pc?.expiresAt ?? 0, f.letta + (ttl === '5m' ? 5 : 60) * 60_000)
    const c = await read($, contesto)
    const freddi = Number((await $.store.get(BATTITO_FREDDO)) ?? 0) || 0
    const passo = decidiPausa({
      contesto: c, ora, nuovo: f.nuovo, ttl, scade, battiti: f.battiti, motore: f.motore === true,
      spento: (await $.store.get(FERMO_SPENTO)) === true,
      battitoNo: f.battitoNo || freddi >= 2 || (await $.store.get(BATTITO_SPENTO)) === true,
    })
    if (passo.fai === 'aspetta') {
      f.timer = $.clock.after(passo.tra, () => void riassumiDaFermo($, f))

      return
    }
    let esito: EsitoFermo = passo.fai === 'niente' ? passo.esito : passo.fai
    let letti = 0
    let uscita = 0
    if (passo.fai === 'battito') {
      const r = (await $.model.fork({ prompt: BATTITO_TESTO })) as { usage?: { cache_read_input_tokens?: number; output_tokens?: number } }
      letti = r.usage?.cache_read_input_tokens ?? 0
      uscita = r.usage?.output_tokens ?? 0 // risposta e pensiero: quanto costa davvero la domanda (Mario 13/12 «con il punto consuma meno?»)
      if (letti >= c / 2) {
        f.battiti += 1
        f.letta = await $.clock.now()
        f.timer = $.clock.after(60 * 60_000 - FERMO_MARGINE, () => void riassumiDaFermo($, f))
      } else {
        f.battitoNo = true // la domanda a parte non legge la memoria: pagherebbe tutta la chat, si smette
        esito = 'fredda'
        await $.store.set(BATTITO_FREDDO, freddi + 1)
      }
    }
    if (passo.fai === 'riassumi') await $.command.run({ command: 'compact' })
    const prima = ((await $.store.get(FERMO)) ?? {}) as { n?: number; saltati?: number; battiti?: number; letti?: number; uscita?: number }
    await $.store.set(FERMO, {
      n: (prima.n ?? 0) + (esito === 'riassumi' ? 1 : 0), saltati: (prima.saltati ?? 0) + (passo.fai === 'niente' ? 1 : 0),
      battiti: (prima.battiti ?? 0) + (esito === 'battito' ? 1 : 0), letti: (prima.letti ?? 0) + letti, uscita: (prima.uscita ?? 0) + uscita,
      ultimo: esito, quando: new Date(ora).toISOString(),
    })
  } catch {
    // la pausa è un risparmio: mai un guasto per lei
  }
}
/** C8 passo 2 (Mario 13/12 «vai avanti col conto vero dei token»): la spesa vera la dà il motore. `$.session.usage()`
 *  è gratis e porta `cost.usd` (come /cost, stima del listino: in abbonamento non si pagano dollari) e `rateLimits`
 *  (5 ore e settimana, come la barra dell'utilizzo). Un turno costa la differenza fra la fine e l'inizio. */
export const COSTI = 'costi'
export type Limite = { kind: string; percentUsed: number; resetsAt?: string }
export type Costi = {
  giorno: string; usd: number; n: number; max: { usd: number; ora: string }; pause: { n: number; usd: number }
  limiti: Limite[]; ieri?: { giorno: string; usd: number; n: number }
}
export const aggiornaCosti = (c: Costi | undefined, t: { giorno: string; usd: number; ora: string; pausa: boolean; limiti: Limite[] }): Costi => {
  const b: Costi = c && c.giorno === t.giorno ? c
    : { giorno: t.giorno, usd: 0, n: 0, max: { usd: 0, ora: '' }, pause: { n: 0, usd: 0 }, limiti: [], ieri: c ? { giorno: c.giorno, usd: c.usd, n: c.n } : undefined }
  return {
    ...b, usd: b.usd + t.usd, n: b.n + 1,
    max: t.usd > b.max.usd ? { usd: t.usd, ora: t.ora } : b.max,
    pause: t.pausa ? { n: b.pause.n + 1, usd: b.pause.usd + t.usd } : b.pause,
    limiti: t.limiti.length ? t.limiti : b.limiti,
  }
}
const dollari = (x: number): string => `${(Math.round(x * 100) / 100).toFixed(2).replace('.', ',')} $`
const NOMI_LIMITI: Record<string, string> = { five_hour: '5 ore', seven_day: 'settimana' }
export const testoCosti = (c: Costi | undefined): string => {
  if (!c || !c.n) return '💶 Spesa vera: ancora nessun turno contato (si conta dalla 0.9.1).'
  const righe = [
    `💶 Spesa vera oggi: ${dollari(c.usd)} in ${c.n} turni, in media ${dollari(c.usd / c.n)} (stima del motore come /cost; in abbonamento non li paghi: servono per confrontare).`,
    `Il turno più caro: ${dollari(c.max.usd)} alle ${c.max.ora}.`,
  ]
  if (c.pause.n) righe.push(`Dopo una pausa oltre l'ora: ${c.pause.n} turni, in media ${dollari(c.pause.usd / c.pause.n)} (memoria veloce scaduta).`)
  if (c.ieri) righe.push(`Giorno prima (${c.ieri.giorno}): ${dollari(c.ieri.usd)} in ${c.ieri.n} turni.`)
  if (c.limiti.length) righe.push(`Limiti: ${c.limiti.map((l) => `${NOMI_LIMITI[l.kind] ?? l.kind} ${Math.round(l.percentUsed)}%`).join(' · ')}.`)

  return righe.join('\n')
}
const quando = (ms: number): { giorno: string; ora: string } => {
  try {
    const f = new Intl.DateTimeFormat('sv-SE', { timeZone: 'Europe/Rome', year: 'numeric', month: '2-digit', day: '2-digit', hour: '2-digit', minute: '2-digit', hour12: false })
    const [g, o] = f.format(new Date(ms)).split(' ')
    if (g && o) return { giorno: g, ora: o.slice(0, 5) }
  } catch {
    // sotto: ora di Greenwich
  }
  const d = new Date(ms).toISOString()

  return { giorno: d.slice(0, 10), ora: d.slice(11, 16) }
}
type CostoStato = { inizio?: number; fine: number; pausa: boolean }
const adesso = async ($: EngineInterface): Promise<number> => {
  try {
    return await $.clock.now()
  } catch {
    return Date.now()
  }
}
const inizioCosto = async ($: EngineInterface, k: CostoStato): Promise<void> => {
  if (k.inizio !== undefined) return // messaggio a metà turno: il turno è lo stesso
  k.inizio = (await $.session.usage()).cost?.usd
  k.pausa = k.fine > 0 && (await adesso($)) - k.fine > 60 * 60_000
}
const fineCosto = async ($: EngineInterface, k: CostoStato): Promise<void> => {
  const u = await $.session.usage()
  try {
    const pc = (u as { promptCache?: { lastMissCauses?: string[]; recacheTokens?: number } }).promptCache
    const cause = pc?.lastMissCauses
    if (cause && cause.length) {
      const prima = ((await $.store.get(CACHE)) ?? []) as { cause: string[] }[]
      if (JSON.stringify(prima[prima.length - 1]?.cause) !== JSON.stringify(cause)) {
        await $.store.set(CACHE, [...prima, { ora: new Date(await adesso($)).toISOString(), cause, riscrive: pc?.recacheTokens ?? null }].slice(-12))
      }
    }
  } catch {
    // la spia è solo una misura
  }
  const fine = u.cost?.usd
  const inizio = k.inizio
  k.inizio = undefined
  const ora = await adesso($)
  k.fine = ora
  if (fine === undefined || inizio === undefined) return
  const usd = fine >= inizio ? fine - inizio : fine // spesa che scende = contenitore ripartito: conta da zero
  const q = quando(ora)
  const limiti = (u.rateLimits ?? []).map((l) => ({ kind: l.kind, percentUsed: l.percentUsed, ...(l.resetsAt ? { resetsAt: l.resetsAt } : {}) }))
  await $.store.set(COSTI, aggiornaCosti((await $.store.get(COSTI)) as Costi | undefined, { giorno: q.giorno, usd, ora: q.ora, pausa: k.pausa, limiti }))
}
/** C8 B (18-5): strumenti pesanti e rari dietro la ricerca (ToolSearch): il nome resta in vista, lo schema si carica
 *  quando serve, con un passo in più. Artifact da solo pesa ~17k token riletti a ogni passo (stima dal registro).
 *  Vale da una chat nuova o da /clear: un riassunto tiene il blocco degli strumenti. Mai `breakPromptCache`: rifarebbe
 *  tutta la memoria veloce e toglierebbe il pensiero di prima (un malus). Usati spesso (Bash, titoli, sveglie): restano. */
export const DIFFERITI: readonly string[] = [
  'Artifact',
  'Workflow',
  'ReportFindings',
  'mcp__claude-code-remote__request_credential',
  'mcp__claude-code-remote__update_trigger',
  'mcp__claude-code-remote__confirm_repository_trust',
]
export const STRUMENTI_SPENTO = 'strumenti-spento' // spegne anche il taglio delle skill vecchie (sotto)
/** C8 (13/12, registro): dopo ogni riassunto il motore rimette il testo intero di ogni skill usata in TUTTA la chat
 *  (`invoked_skills`): workflow-authoring 6 volte, usata una volta sola, ~5k token riletti a ogni passo. Restano le
 *  skill usate nelle ultime SKILL_RECENTI e quelle che la mod non ha mai visto chiamare (prudenza); le vecchie diventano
 *  una riga col nome: se servono si richiamano (le regole del kit già dicono di aprirle prima del lavoro). */
export const SKILL_USATE = 'skill-usate'
/** C8 (registro 12-13/12): 124 promemoria dei task in 2 giorni, ognuno resta nella chat fino al riassunto; il kit non
 *  usa i task. Via (stesso interruttore di /sforzo strumenti). */
export const PROMEMORIA_VIA: readonly string[] = ['task_reminder', 'todo_reminder']
export const SKILL_RECENTI = 3 * 3_600_000
export const filtraSkill = (testo: string, usate: Record<string, number>, ora: number): string => {
  const parti = testo.split(/\n(?=### Skill: )/)
  if (parti.length < 2) return testo
  const tenute = [parti[0]]
  const tolte: string[] = []
  for (const p of parti.slice(1)) {
    const nome = /^### Skill: (.+)$/m.exec(p)?.[1]?.trim() ?? ''
    const quando = usate[nome]
    if (nome && typeof quando === 'number' && ora - quando > SKILL_RECENTI) tolte.push(nome)
    else tenute.push(p)
  }
  if (!tolte.length) return testo

  return `${tenute.join('\n').replace(/\n+---\n*$/, '')}\n\n(Skill usate più di 3 ore fa, testo tolto per risparmio: ${tolte.join(', ')}. Se servono di nuovo, richiamale con lo strumento Skill.)`
}
/** Misura vera: caratteri della descrizione di ogni strumento (i 12 più pesanti) e quali sono andati dietro. */
export const STRUMENTI = 'strumenti'
export type Pesi = { dietro: string[]; pesi: [string, number][]; ora?: string }
export const pesiStrumenti = (pesi: ReadonlyMap<string, number>, dietro: ReadonlySet<string>): Pesi => ({
  dietro: [...dietro].sort(),
  pesi: [...pesi].sort((a, b) => b[1] - a[1] || a[0].localeCompare(b[0])).slice(0, 12),
})
const nomeCorto = (n: string): string => n.split('__').pop() ?? n
export const testoStrumenti = (spento: boolean, s?: Partial<Pesi>): string => {
  const righe = [
    `🧰 Strumenti rari dietro la ricerca: ${spento ? 'spento' : 'acceso'} (${DIFFERITI.map(nomeCorto).join(', ')}).`,
    'Vale per le chat che partono dopo (non serve aprirne una apposta). Quando servono, Claude li carica con un passo in più.',
    'Dopo un riassunto, delle skill usate prima resta il testo solo di quelle delle ultime 3 ore; via i promemoria dei task (stesso interruttore).',
  ]
  if (s?.pesi?.length) {
    const dietro = new Set(s.dietro ?? [])
    righe.push(`Più pesanti (caratteri della descrizione): ${s.pesi.slice(0, 6).map(([n, c]) => `${nomeCorto(n)} ${Math.round(c / 1000)}k${dietro.has(n) ? ' (dietro)' : ''}`).join(' · ')}.`)
  }

  return righe.join('\n')
}
/** C8 passo 3: spia del prompt. Dopo il riassunto la memoria veloce si perde 3 volte su 8 con gli stessi strumenti
 *  caricati (registro 12-13/12): la causa non è l'elenco degli strumenti. Si salva l'impronta di strumenti e sezioni del
 *  prompt di sistema solo quando cambia (ultime 12): al prossimo riassunto rotto si vede cosa è cambiato. */
export const IMPRONTE = 'impronte'
/** C8 3b: la causa UFFICIALE dell'ultima memoria persa (`promptCache.lastMissCauses` di `$.session.usage()`:
 *  tools_changed, system_prompt_changed, model_changed, ttl_expired_1h, likely_server_side…). Salvata a fine turno
 *  quando cambia, ultime 12, con l'ora e quanto va riscritto: dice perché il riassunto ha perso la memoria. */
export const CACHE = 'cache'
const fnv = (t: string): string => {
  let h = 0x811c9dc5
  for (let i = 0; i < t.length; i++) h = Math.imul(h ^ t.charCodeAt(i), 0x01000193) >>> 0

  return h.toString(16)
}
export type Impronta = { model: string; strumenti: string; n: number; sezioni: [string, string, string][]; ora?: string }
export const impronta = (model: string, tools: readonly string[], sez: readonly { id: string; text: string; scope: string }[]): Impronta =>
  ({ model, strumenti: fnv(tools.join('|')), n: tools.length, sezioni: sez.map((x) => [x.id, x.scope, `${fnv(x.text)}:${x.text.length}`]) })
/** A fine turno: cancella il timer vecchio e, con la chat piena, ne arma uno nuovo. Un messaggio nuovo lo cancella. */
const armaFermo = async ($: EngineInterface, f: FermoStato): Promise<void> => {
  f.timer?.cancel()
  f.timer = undefined
  f.nuovo = false
  if ((await read($, contesto)) < BATTITO_DA) return
  f.battiti = 0
  const ora = await $.clock.now()
  const dopo = quandoFermo((await memoriaOra($)) ?? (f.ttl ? { ttl: f.ttl } : undefined), ora)
  if (dopo === null) return
  f.letta = ora // fine dell'ultima risposta: senza il dato del motore la memoria conta da qui (margine in FERMO_MARGINE)
  f.timer = $.clock.after(dopo, () => void riassumiDaFermo($, f))
}

/** B374: la risposta alle parole dello sforzo (auto, basso, su, parole, aiutanti…) e a quelle che la mod non conosce. */
export const NON_SCEGLIE = 'Lo sforzo lo scegli tu dal selettore dell’app: la mod non lo cambia più (B374). Qui: /sforzo battito, fermo, strumenti o conto.'
/** Righe «🧠 Sforzo» copiate da Claude e tolte dal filtro: campo `copiate` della chiave CONTO (gli altri campi
 *  sono della scelta spenta col B374: restano com'erano, nessuno li legge più). */
export const CONTO = 'conto'
const leggiConto = async ($: EngineInterface): Promise<Record<string, unknown>> => {
  const c = await $.store.get(CONTO)

  return c && typeof c === 'object' && !Array.isArray(c) ? (c as Record<string, unknown>) : {}
}
const numero = (x: unknown): number => (typeof x === 'number' && Number.isFinite(x) ? x : 0)

/** /sforzo conto: spesa vera e limiti, le pause e le righe copiate tolte dal filtro (solo se ce ne sono). */
const conto = async ($: EngineInterface): Promise<string> => {
  const f = ((await $.store.get(FERMO)) ?? {}) as { n?: number; battiti?: number }
  const copiate = numero((await leggiConto($)).copiate)

  return [
    testoCosti((await $.store.get(COSTI)) as Costi | undefined),
    `Pause: riassunti ${f.n ?? 0} · battiti ${f.battiti ?? 0}.`,
    ...(copiate ? [`Righe «🧠 Sforzo» scritte da Claude per imitazione e tolte dal filtro: ${copiate}.`] : []),
  ].join('\n')
}

/** /sforzo senza parole: cosa fa la mod e come sono i suoi interruttori. */
const riassunto = async ($: EngineInterface): Promise<string> => {
  const righe = ['⛽ Serbatoio: sopra la casella i limiti dell’account, la chat e la memoria veloce. Lo sforzo lo scegli tu dal selettore dell’app.']
  try {
    const stato = async (k: string): Promise<string> => ((await $.store.get(k)) === true ? 'spento' : 'acceso')
    const freddi = Number((await $.store.get(BATTITO_FREDDO)) ?? 0) || 0
    const battito = (await $.store.get(BATTITO_SPENTO)) !== true && freddi < 2 ? 'acceso' : 'spento'
    righe.push(`Pause lunghe: ${await stato(FERMO_SPENTO)} · battito: ${battito} · strumenti rari dietro la ricerca: ${await stato(STRUMENTI_SPENTO)}.`)
  } catch {
    // archivio muto: solo le righe fisse
  }
  righe.push('Comandi: /sforzo battito, fermo o strumenti (acceso o spento) · /sforzo conto (spesa e limiti).')

  return righe.join('\n')
}

// ---------- gli agganci ----------

/** B374 (Mario 21/12: «come possiamo renderla utile senza scegliere il motore»): il Serbatoio. Cosa resta dei limiti
 *  dell'account e della chat, dai dati che il motore dà già a ogni risposta (`session.measure`): zero token. */
export const SOGLIA_BASE = 300_000
/** La soglia del riassunto: ~0,8 × (finestra − 20k) di .claude/riassunto.json (come soglia-riassunto.py); senza: SOGLIA_BASE. */
export const sogliaDalKit = (testo: string | null): number => {
  try {
    const f = (JSON.parse(testo ?? '') as { finestra?: unknown }).finestra

    return typeof f === 'number' && f >= 100_000 && f <= 2_000_000 ? Math.round(0.8 * (f - 20_000)) : SOGLIA_BASE
  } catch {
    return SOGLIA_BASE
  }
}
const GIORNI = ['dom', 'lun', 'mar', 'mer', 'gio', 'ven', 'sab']
/** Ora italiana corta («9:05»; con il giorno «lun 9:05»); '' se la data non si legge. */
export const oraRoma = (quando: string | number, conGiorno = false): string => {
  try {
    const d = new Date(quando)
    if (Number.isNaN(d.getTime())) return ''
    const t = new Intl.DateTimeFormat('sv-SE', { timeZone: 'Europe/Rome', year: 'numeric', month: '2-digit', day: '2-digit', hour: '2-digit', minute: '2-digit', hour12: false }).format(d)
    const m = /^(\d{4})-(\d{2})-(\d{2}) (\d{2}):(\d{2})/.exec(t)
    if (!m) return ''
    const ora = `${Number(m[4])}:${m[5]}`

    return conGiorno ? `${GIORNI[new Date(Date.UTC(Number(m[1]), Number(m[2]) - 1, Number(m[3]))).getUTCDay()]} ${ora}` : ora
  } catch {
    return ''
  }
}
/** Dalla misura del motore al Serbatoio. Un dato che manca resta fuori: mai inventato. */
export const serbatoioDa = (u: { context?: { tokens?: number }; rateLimits?: readonly Limite[]; promptCache?: { isWarm: boolean; expiresAt?: number } }, soglia: number): Serbatoio => {
  const lim = (k: string) => {
    const x = (u.rateLimits ?? []).find(r => r.kind === k)

    return x ? { p: x.percentUsed, ...(x.resetsAt ? { reset: x.resetsAt } : {}) } : undefined
  }
  const settimana = lim('seven_day')
  const cinque = lim('five_hour')

  return {
    ...(settimana ? { settimana } : {}),
    ...(cinque ? { cinque } : {}),
    contesto: u.context?.tokens ?? 0,
    soglia,
    ...(u.promptCache?.expiresAt !== undefined ? { memoriaFino: u.promptCache.expiresAt } : {}),
  }
}
export type Spia = 'ok' | 'giallo' | 'rosso'
export const spia = (p: number): Spia => (p >= 95 ? 'rosso' : p >= 80 ? 'giallo' : 'ok')
/** Le righe della banda: limiti dell'account (se ci sono) e chat con la memoria veloce. */
export const righeSerbatoio = (s: Serbatoio, ora: number): { testo: string; spia: Spia }[] => {
  const out: { testo: string; spia: Spia }[] = []
  const lim: string[] = []
  let peggio = 0
  for (const [nome, x, giorno] of [['Settimana', s.settimana, true], ['5 ore', s.cinque, false]] as const) {
    if (!x) continue
    const quando = x.reset ? oraRoma(x.reset, giorno) : ''
    lim.push(`${nome} ${Math.round(x.p)}%${quando ? ` (riparte ${quando})` : ''}`)
    peggio = Math.max(peggio, x.p)
  }
  if (lim.length) out.push({ testo: `⛽ ${lim.join(' · ')}`, spia: spia(peggio) })
  const pezzi: string[] = []
  if (s.contesto > 0) pezzi.push(`💬 Chat ${Math.round(s.contesto / 1000)}k su ${Math.round(s.soglia / 1000)}k, poi si riassume`)
  if (s.memoriaFino !== undefined) {
    pezzi.push(s.memoriaFino > ora
      ? `🧊 memoria pronta fino alle ${oraRoma(s.memoriaFino)}: rispondere prima costa meno`
      : '🧊 memoria scaduta: la prossima risposta rilegge tutta la chat')
  }
  if (pezzi.length) out.push({ testo: pezzi.join(' · '), spia: s.soglia > 0 ? spia((100 * s.contesto) / s.soglia) : 'ok' })

  return out
}
export const GRADINI = [80, 90, 95] as const
export const AVVISI = 'serbatoio-avvisi'
/** L'avviso a comparsa della settimana: una volta per gradino (80, 90, 95%) e per settimana (cambia `reset`). */
export const avvisoSettimana = (prima: { reset?: string; gradino: number } | undefined, x: { p: number; reset?: string } | undefined): { testo: string; stato: { reset?: string; gradino: number } } | null => {
  if (!x) return null
  const base = prima && prima.reset === x.reset ? prima.gradino : 0
  const g = [...GRADINI].reverse().find(v => x.p >= v) ?? 0
  if (g <= base) return null
  const quando = x.reset ? oraRoma(x.reset, true) : ''

  return { testo: `⛽ Settimana al ${Math.round(x.p)}%${quando ? `: riparte ${quando}` : ''}`, stato: { ...(x.reset ? { reset: x.reset } : {}), gradino: g } }
}

export const register: Register = on => {
  const mio = nuovoSegno()
  let soglia = SOGLIA_BASE // B374: la soglia del riassunto per la banda
  let memTimer: { cancel(): void } | undefined
  const fermo: FermoStato = { nuovo: false, letta: 0, mio, battiti: 0, battitoNo: false } // C8 riassunto da fermo: un timer per volta
  const pesi = new Map<string, number>() // C8 B: misura degli strumenti, salvata al primo prompt dopo un cambio
  const dietro = new Set<string>()
  let pesiNuovi = false
  const costo: CostoStato = { fine: 0, pausa: false } // C8 passo 2: conto vero per turno
  let copiate = 0 // righe Sforzo scritte dal modello in questo turno, tolte dal filtro

  on('session.start', async ($, e, next) => {
    try {
      await $.store.set(COPIA, mio) // da ora la copia attiva è questa
    } catch {
      // senza archivio questa copia sta ferma (copiaAttiva): lascia passare tutto
    }
    try {
      await armaFermo($, fermo) // mod ricaricata a chat ferma: nessuna fine turno la armerebbe (C8)
    } catch {
      // la pausa è un risparmio: mai un guasto per lei
    }
    await $.command.register({
      name: 'sforzo',
      description: 'Serbatoio (limiti, chat, memoria veloce): /sforzo battito|fermo|strumenti acceso|spento · conto. Lo sforzo lo scegli tu dal selettore dell’app.',
    })
    try {
      soglia = sogliaDalKit(await $.fs.read('.claude/riassunto.json'))
    } catch {
      soglia = SOGLIA_BASE // progetto senza kit o senza riassunto.json
    }

    return next(e)
  })

  on('prompt.submit', async ($, e, next) => {
    // Mai bloccare un messaggio: se qualcosa qui va storto, il messaggio passa lo stesso.
    fermo.timer?.cancel() // C8: arriva un messaggio, niente riassunto da fermo
    fermo.timer = undefined
    fermo.nuovo = true
    try {
      await inizioCosto($, costo)
    } catch {
      // il conto è solo un conto: mai un guasto per lui
    }
    if (!(await copiaAttiva($, mio))) return next(e)
    try {
      // Riassunto pronto del motore e memoria scaduta: lo mette adesso, prima di questo messaggio (13/12 22:50).
      if (fermo.motore && (await $.clock.now()) - fermo.letta >= (fermo.ttl === '5m' ? 5 : 60) * 60_000) {
        fermo.motore = false
        await update($, contesto, () => 0)
      }
    } catch {
      // mai un guasto per un messaggio
    }

    return next(e)
  }).catch(($, e, next) => next(e))

  // B374: la richiesta parte sempre com'era (sforzo e motore non si toccano). Restano il filtro delle righe copiate
  // e le misure per il battito e il riassunto da fermo (quanto è lunga la chat, quanto dura la memoria veloce).
  on('turn.step', async function* ($, e, next) {
    // Aiutanti e copie non attive: tutto com'era.
    if (e.agentId !== undefined || !(await copiaAttiva($, mio))) return yield* next(e)
    const flusso = next(e)
    const filtro = nuovoFiltro()
    // Il filtro non deve mai rompere una risposta: se sbaglia, il pezzo passa com'era.
    const filtra = (c0: TurnStepChunk | null): TurnStepChunk[] => {
      try {
        if (c0?.kind === 'text') {
          const t = filtro.testo(c0.index, c0.text)

          return t ? [{ ...c0, text: t }] : []
        }
        const via: TurnStepChunk[] = filtro.svuota().map(x => ({ kind: 'text', index: x.index, text: x.text }))

        return c0 ? [...via, c0] : via
      } catch {
        return c0 ? [c0] : []
      }
    }
    for await (const c0 of flusso) yield* filtra(c0)
    yield* filtra(null)
    copiate += filtro.tolte()
    const r = await flusso.result
    try {
      const u = r.usage
      if (u) {
        if ((u.ephemeral_1h_input_tokens ?? 0) > 0) fermo.ttl = '1h'
        else if ((u.ephemeral_5m_input_tokens ?? 0) > 0) fermo.ttl = '5m'
        await update($, contesto, () => u.input_tokens + u.cache_read_input_tokens + u.cache_creation_input_tokens)
      }
    } catch {
      // la misura manca: resta quella di prima
    }

    return r
  })

  // C8 B: gli strumenti rari e pesanti dietro la ricerca (si legge solo il nome finché non servono).
  on('tool.describe', async ($, e, next) => {
    const r = await next(e)
    pesi.set(e.tool, Math.max(pesi.get(e.tool) ?? 0, r.description.length))
    pesiNuovi = true
    if (!DIFFERITI.includes(e.tool) || r.isDeferred === true) return r
    if (!(await copiaAttiva($, mio)) || (await $.store.get(STRUMENTI_SPENTO)) === true) return r
    dietro.add(e.tool)

    return { ...r, isDeferred: true }
  }).catch(($, e, next) => next(e)) // un guasto lascia lo strumento dov'era

  // C8: dopo il riassunto, delle skill usate prima restano solo le recenti.
  on('prompt.attachment', { type: 'invoked_skills' }, async ($, e, next) => {
    const r = await next(e)
    if ((e as { agentId?: unknown }).agentId !== undefined) return r
    if (!(await copiaAttiva($, mio)) || (await $.store.get(STRUMENTI_SPENTO)) === true) return r
    const prima = typeof r.text === 'string' ? r.text : e.text
    const dopo = filtraSkill(prima, ((await $.store.get(SKILL_USATE)) ?? {}) as Record<string, number>, await adesso($))

    return dopo === prima ? r : { ...r, text: dopo }
  }).catch(($, e, next) => next(e)) // un guasto lascia il testo com'era

  for (const tipo of PROMEMORIA_VIA) {
    on('prompt.attachment', { type: tipo }, async ($, e, next) => {
      if (!(await copiaAttiva($, mio)) || (await $.store.get(STRUMENTI_SPENTO)) === true) return next(e)

      return { text: null }
    }).catch(($, e, next) => next(e))
  }

  // C8 passo 3: la spia del prompt (impronte) e il peso degli strumenti. Nessuna sezione in più nelle istruzioni.
  on('prompt.compose', async ($, e, next) => {
    const r = await next(e)
    try {
      if (await copiaAttiva($, mio)) {
        const imp = impronta(e.model, e.tools, r.sections)
        const prima = ((await $.store.get(IMPRONTE)) ?? []) as Impronta[]
        const ult = prima[prima.length - 1]
        if (!ult || JSON.stringify({ ...ult, ora: undefined }) !== JSON.stringify({ ...imp, ora: undefined })) {
          await $.store.set(IMPRONTE, [...prima, { ...imp, ora: new Date(await adesso($)).toISOString() }].slice(-12))
        }
        if (pesiNuovi) {
          pesiNuovi = false
          await $.store.set(STRUMENTI, { ...pesiStrumenti(pesi, dietro), ora: new Date(await adesso($)).toISOString() })
        }
      }
    } catch {
      // la spia è solo una misura: mai un guasto per lei
    }

    return r
  }).catch(($, e, next) => next(e)) // un guasto qui non ferma mai la chat

  // C8: le skill chiamate, per il taglio delle skill vecchie dopo il riassunto.
  on('tool.call', async ($, e, next) => {
    if (e.tool === 'Skill' && (e as { agentId?: unknown }).agentId === undefined) {
      try {
        const nome = String((e as { skill?: unknown }).skill ?? '')
        const u = ((await $.store.get(SKILL_USATE)) ?? {}) as Record<string, number>
        if (nome) await $.store.set(SKILL_USATE, { ...u, [nome]: await adesso($) })
      } catch {
        // solo una misura per il taglio delle skill vecchie
      }
    }

    return next(e)
  }).catch(($, e, next) => next(e)) // un guasto qui non ferma mai il kit né la chat

  // Riassunto della chat (Compattazione Ynoy, /compact o automatico): la chat riparte corta.
  on('session.compact', async ($, e, next) => {
    const r = await next(e)
    if (e.agentId === undefined && e.trigger === 'precompute') {
      // Riassunto PREPARATO dal motore (13/12 22:31, «installs nothing»): la chat è ancora intera. Prima la mod la
      // credeva vuota (contesto 0) e il timer della pausa diceva «piccola». Lo mette il motore al ritorno (prompt.submit).
      if (!('skip' in r && r.skip)) fermo.motore = true
    } else if (e.agentId === undefined && !('skip' in r && r.skip) && (await copiaAttiva($, mio))) {
      fermo.motore = false
      await update($, contesto, () => 0)
    }

    return r
  }).catch(($, e, next) => next(e)) // un guasto qui non ferma mai il kit né la chat

  on('turn.complete', async ($, e, next) => {
    const r = await next(e)
    if (e.agentId !== undefined || !(await copiaAttiva($, mio))) return r
    try {
      await fineCosto($, costo)
    } catch {
      // il conto è solo un conto: mai un guasto per lui
    }
    try {
      await armaFermo($, fermo)
    } catch {
      // mai un guasto per il riassunto da fermo
    }
    if (copiate) {
      try {
        const c = await leggiConto($)
        await $.store.set(CONTO, { ...c, copiate: numero(c.copiate) + copiate })
      } catch {
        // il conto è solo un'informazione
      }
    }
    copiate = 0

    return r
  }).catch(($, e, next) => next(e))

  on('command.run', { command: 'sforzo' }, async ($, e) => {
    const parola = pulisci(e.args)
    if (parola === '') return { text: await riassunto($) }
    if (parola === 'fermo' || parola.startsWith('fermo ')) {
      const p = parola.slice(5).trim()
      if (p === 'spento' || p === 'acceso') await $.store.set(FERMO_SPENTO, p === 'spento')
      const st = ((await $.store.get(FERMO)) ?? {}) as { n?: number; battiti?: number; ultimo?: string; quando?: string }
      const spento = (await $.store.get(FERMO_SPENTO)) === true
      if (p !== '' && p !== 'spento' && p !== 'acceso') return { text: 'Scrivi /sforzo fermo acceso oppure /sforzo fermo spento.' }

      return { text: `Pause lunghe: ${spento ? 'spento' : 'acceso'}. Poco prima che scada la memoria veloce (circa 56 minuti senza messaggi): chat da 250k in su → riassunto; più piccola → battito (/sforzo battito). Riassunti: ${st.n ?? 0} · battiti: ${st.battiti ?? 0}${st.ultimo ? ` · ultimo: ${st.ultimo} (${st.quando ?? '?'})` : ''}.` }
    }
    if (parola === 'battito' || parola.startsWith('battito ')) {
      const p = parola.slice(7).trim()
      if (p !== '' && p !== 'spento' && p !== 'acceso') return { text: 'Scrivi /sforzo battito acceso oppure /sforzo battito spento.' }
      if (p !== '') await $.store.set(BATTITO_SPENTO, p === 'spento')
      if (p === 'acceso') await $.store.set(BATTITO_FREDDO, 0)
      const st = ((await $.store.get(FERMO)) ?? {}) as { battiti?: number }
      const freddi = Number((await $.store.get(BATTITO_FREDDO)) ?? 0) || 0
      const acceso = (await $.store.get(BATTITO_SPENTO)) !== true && freddi < 2

      return { text: `💓 Battito della memoria: ${acceso ? 'acceso' : 'spento'}${freddi >= 2 ? ' (non leggeva la memoria: riaccendi con /sforzo battito acceso)' : ''}. Nelle pause tiene viva la memoria veloce con una domanda a parte ogni ~56 minuti, fino a ${MAX_BATTITI} ore: al ritorno la chat non si riscrive e non perde niente. Battiti fatti: ${st.battiti ?? 0}.` }
    }
    if (parola === 'strumenti' || parola.startsWith('strumenti ')) {
      const p = parola.slice(9).trim()
      if (p !== '' && p !== 'spento' && p !== 'acceso') return { text: 'Scrivi /sforzo strumenti acceso oppure /sforzo strumenti spento.' }
      if (p !== '') await $.store.set(STRUMENTI_SPENTO, p === 'spento')

      return { text: testoStrumenti((await $.store.get(STRUMENTI_SPENTO)) === true, ((await $.store.get(STRUMENTI)) ?? undefined) as Partial<Pesi> | undefined) }
    }
    if (parola === 'conto') return { text: await conto($) }

    return { text: NON_SCEGLIE }
  })

  // B374: la misura del motore (limiti, chat, memoria veloce) → il Serbatoio della banda; avviso a comparsa a 80, 90, 95%.
  on('session.measure', async ($, e, next) => {
    try {
      if (await copiaAttiva($, mio)) {
        const s = serbatoioDa(e, soglia)
        await update($, serbatoio, () => s)
        const prima = ((await $.store.get(AVVISI)) ?? undefined) as { reset?: string; gradino: number } | undefined
        const a = avvisoSettimana(prima, s.settimana)
        if (a) {
          await $.store.set(AVVISI, a.stato)
          $.ui.toast(a.testo)
        }
        // La memoria scade da sola: allo scadere la banda si ridisegna e dice «scaduta».
        memTimer?.cancel()
        memTimer = undefined
        const ora = await $.clock.now()
        if (s.memoriaFino !== undefined && s.memoriaFino > ora) {
          memTimer = $.clock.after(s.memoriaFino - ora + 1_000, () => void update($, serbatoio, x => (x ? { ...x } : x)))
        }
      }
    } catch {
      // la banda è solo un aiuto: mai un guasto per lei
    }

    return next(e)
  }).catch(($, e, next) => next(e))

  // La banda sopra la casella di scrittura (B374): il Serbatoio, anche sul telefono. Senza dati: niente banda.
  on('ui.render', { component: 'AbovePrompt' }, async ($, e, next) => {
    if (e.props.hasSurvey) return next(e)
    const s = await read($, serbatoio)
    if (!s) return next(e)
    const righe = righeSerbatoio(s, await $.clock.now())
    if (!righe.length) return next(e)
    const { Box, Text } = $.ui.resolve(e)

    return (
      <Box flexDirection="column">
        {righe.map((r, i) => (
          <Text key={`serbatoio-${i}`} dimColor={r.spia === 'ok'} color={r.spia === 'rosso' ? 'error' : r.spia === 'giallo' ? 'warning' : undefined} wrap="truncate-end">
            {r.testo}
          </Text>
        ))}
      </Box>
    )
  })
}
