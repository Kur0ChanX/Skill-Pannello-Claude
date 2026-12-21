// Mod «Sforzo» (Mario 12/12/2026, dal video «MOD 1 · Effort Optimizer»): a ogni messaggio sceglie quanto far
// ragionare Claude. Zero token: legge solo il testo del messaggio con regole fisse, il modello non c'entra.
// - messaggi semplici (grazie, ciao, «rapido») → ragiona meno: risposta più veloce, meno consumo;
// - lavori difficili (bug, piano, «spiegami», «pensaci bene», testi lunghi) → ragiona di più;
// - nessun segnale chiaro → resta il livello della chat (nessun rischio di peggiorare le risposte).
// Nomi come nel selettore «Impegno» dell'app (Mario 12/12, foto): Basso, Medio, Alto, Extra, Max. Mai «Max» da sola: costa molto, solo se Mario lo fissa a mano. I sotto-agenti: solo il primo passo, un gradino sotto la chat e mai sotto Alto (C6 04-4; «/sforzo aiutanti pieno» li lascia come la chat).
// Col kit Ynoy (v0.2.0, Mario 12/12 «vedere abbinato al kit come si comporta»): gli hook del kit vedono sempre il livello
// della chat (provato: «effort» degli hook e CLAUDE_EFFORT restano quelli della chat). Il riassunto della Compattazione
// Ynoy non passa di qui (provato con un /compact vero: nessuna richiesta nella mod), quindi è sempre al livello pieno.
// Mai abbassare, invece: nella zona dei preavvisi del kit (dal 2° preavviso di .claude/riassunto.json, sennò 270k),
// nel primo messaggio dopo un riassunto (si rilegge il ponte), all'apertura di una chat nuova (parole, cambio account o create_session),
// e dopo un controllo del kit che fa ripartire Claude a fine risposta (Stop bloccato: si corregge a livello pieno).
import { atom, read, update } from 'claude-code'
import type { EngineInterface, Register, TurnStepChunk } from 'claude-code'

import type { Aiutanti, Conto, Gruppo, Livello, Mie, Modo, Nera, Scelta, Serbatoio, Usato } from '../types'

const ORDINE: Livello[] = ['low', 'medium', 'high', 'xhigh', 'max']
const NOMI: Record<Livello, string> = {
  low: 'Basso',
  medium: 'Medio',
  high: 'Alto',
  xhigh: 'Extra',
  max: 'Max',
}
const NESSUNA: Scelta = { livello: null, verso: null, motivo: '' }

// Cambiare il segno quando cambiano i campi: scarta quello salvato dalla versione prima.
const scelta = atom({ plugin: 'sforzo', key: 'scelta' } as const, NESSUNA, { shape: 'scelta-1' })
const usato = atom({ plugin: 'sforzo', key: 'usato' } as const, null as Usato | null, { shape: 'usato-1' })
// Fisso vale solo per questa chat: una chat nuova riparte da «auto» (così non resta «basso» per sempre per sbaglio).
const modo = atom({ plugin: 'sforzo', key: 'modo' } as const, 'auto' as Modo)
// Quanto è lunga la chat (token dell'ultima richiesta) e se si è appena riassunta: restano anche quando la mod si ricarica.
const contesto = atom({ plugin: 'sforzo', key: 'contesto' } as const, 0)
const dopoRiassunto = atom({ plugin: 'sforzo', key: 'dopoRiassunto' } as const, false)
// B374: il Serbatoio, l'ultima misura del motore (limiti dell'account, chat, memoria veloce) che la banda disegna.
const serbatoio = atom({ plugin: 'sforzo', key: 'serbatoio' } as const, null as Serbatoio | null, { shape: 'serbatoio-1' })

// Zona dei preavvisi del kit: da qui in su mai abbassare. Se il progetto ha .claude/riassunto.json vale il suo ultimo preavviso.
const ZONA_BASE = 270_000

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
  [
    'ragiona bene', 'ragionaci', 'pensaci bene', 'pensa bene', 'con calma', 'a fondo', 'attentamente', 'con attenzione',
    'ultrathink', 'massima attenzione', 'massima cura', 'cura e attenzione', 'massimo ragionamento', 'genialita',
    'genialità', 'fallo bene', 'senza fretta', 'in modo accurato', 'accuratamente', 'approfondita', 'approfondito',
    // correzioni (idea dagli esperti, 12/12: alzare dopo un tentativo fallito)
    'rifai', 'rifallo', 'hai sbagliato', 'hai saltato', 'non funziona', 'non va bene',
  ].join('|'),
)
// Chat nuova (parallela, cambio account): sempre al livello della chat.
const CHAT_NUOVA = parole('sessione nuova|nuova sessione|chat nuova|nuova chat|cambio account')
const RAPIDO = parole('rapido|veloce|al volo|in breve|breve|ferma|stop')
// «ok grazie» sì, «ok» da solo no: spesso vuol dire «procedi» (Mario 12/12, scelta 4: Haiku solo per i saluti).
const SALUTI = /^((ok|okay|perfetto|ottimo|va bene)[\s,.!]*)?(grazie( mille| tante)?|ciao|buongiorno|buonasera|buonanotte|notte|a dopo|a domani)[\s.!,]*(ciao|grazie)?[\s.!]*$/
const SCELTA_NUMERO = /^\s*\d{1,2}\s*[.)]?\s*$/
const DIFFICILE = parole(
  [
    'bug', 'errore', 'errori', 'non funziona', 'non va', 'non parte', 'si blocca', 'crash', 'debug',
    'analizza', 'analisi', 'progetta', 'architettura', 'refactor', 'ottimizza', 'confronta', 'ricerca',
    'sicurezza', 'migra', 'perche', 'perché', 'piano', 'spiegami', 'dimostra', 'calcola', 'strategia',
    'algoritmo', 'prestazioni', 'test', 'rifai', 'riscrivi', 'controlla tutto', 'specifica',
  ].join('|'),
)

// C6 14-1: una domanda breve con uno di questi verbi chiede un lavoro, non una risposta: non si abbassa (misurato su 53 messaggi veri).
const CHIEDE_LAVORO = parole('miglior\\w*|corregg\\w*|sistem\\w*|aggiung\\w*|togli\\w*|cambi\\w*|rifa\\w*|prendi\\w*|metti\\w*|crea\\w*|fai|fare|fallo|si puo|possiamo|puoi|riesci')
const conta = (re: RegExp, s: string): string[] => [...s.matchAll(re)].map(m => m[2] ?? '')
const esc = (t: string): string => t.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')
const senzaSegni = (t: string): string => t.replace(/[^a-z0-9àèéìòù ]+/g, ' ').replace(/\s+/g, ' ').trim()
const NESSUNE: Mie = { su: [], giu: [], imparate: [] }

/** Pulisce una parola di Mario come i messaggi (minuscole, senza accenti né segni). */
export const pulisciParola = (t: string): string => senzaSegni(pulisci(t))

/** Sceglie il livello di un messaggio. `conFoto`: il messaggio ha immagini o file. */
const IMPARATA = 'mi avevi corretto su questo messaggio: livello della chat'
const DELICATA = 'parola delicata'
const RISPOSTA = 'rispondi alla mia domanda: livello della chat'
// Un messaggio alleggerito che diventa un lavoro lungo torna al livello della chat (idea dai forum, 12/12).
export const PASSI_LUNGO = 10
// B374 (Mario 21/12: «lo sforzo lo scelgo io»): la mod non cambia più sforzo né motore, né della chat né degli aiutanti,
// e non scrive più la riga «🧠 Sforzo». Restano battito, riassunto da fermo, limiti, strumenti e skill (Serbatoio).
export const SCELTA = false
/** Solo le prove la riaccendono (come PROVA_PER_PASSO), per tenere provato il codice della scelta finché resta; nessun
 *  comando della mod la scrive: nella chat vera vale SCELTA. Letta all'avvio. */
export const PROVA_SCELTA = 'prova-scelta'
let sceglie: boolean = SCELTA
export const sceltaAccesa = (): boolean => sceglie
// Cose che costano care se sbagliate: dati, soldi, chiavi, cose che non si annullano.
const DELICATE = /(^|[^a-z0-9])(cancell\w*|elimin\w*|password|chiav[ei]|segret\w*|soldi|pagament\w*|pubblic\w*|unisci|merge|push|reset|dati veri|irreversibil\w*|sicurezza|database|migrazion\w*)(?=[^a-z0-9]|$)/

export const scegli = (testo: string, conFoto = false, mie: Mie = NESSUNE): Scelta => {
  const r = scegliBase(testo, conFoto, mie)
  // Mario aveva corretto un abbassamento su questo stesso messaggio: non si abbassa più.
  if (r.verso === 'giu' && mie.imparate.includes(senzaSegni(pulisci(testo)))) {
    return { livello: null, verso: null, motivo: IMPARATA }
  }
  // Idea da Reddit (12/12): «lo sforzo segue quanto costa sbagliare». Parola delicata → mai abbassare, anche se breve.
  const delicata = r.verso === 'giu' ? pulisci(testo).match(DELICATE) : null
  if (delicata) return { livello: null, verso: null, motivo: `${DELICATA} «${delicata[0].trim()}»` }

  return r
}

const scegliBase = (testo: string, conFoto: boolean, mie: Mie): Scelta => {
  const s = pulisci(testo)
  if (s === '' && !conFoto) return NESSUNA

  const fondo = conta(A_FONDO, s)
  if (fondo.length > 0) return { livello: 'xhigh', verso: 'su', motivo: `hai scritto «${fondo[0]}»`, correzione: true }
  const tua = mie.su.find(w => w && conta(parole(esc(w)), senzaSegni(s)).length > 0)
  if (tua) return { livello: 'xhigh', verso: 'su', motivo: `hai scritto «${tua}» (parola tua)`, correzione: true }
  if (conta(CHAT_NUOVA, s).length > 0) return { livello: null, verso: null, motivo: 'chat nuova: livello della chat' }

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
  if (SALUTI.test(s)) return { livello: 'low', verso: 'giu', motivo: 'solo un saluto o un grazie', motore: 'haiku' }
  const tuaGiu = mie.giu.find(w => w && w === senzaSegni(s))
  if (tuaGiu) return { livello: 'low', verso: 'giu', motivo: `«${tuaGiu}» (parola tua)` }
  if (SCELTA_NUMERO.test(s)) return { livello: null, verso: null, motivo: 'risposta con un numero: livello della chat' }
  if (s.length <= 60 && s.endsWith('?') && conta(CHIEDE_LAVORO, s).length === 0) return { livello: 'medium', verso: 'giu', motivo: 'domanda breve' }

  return { livello: null, verso: null, motivo: 'nessun segnale: livello della chat' }
}

/** Le difese per il kit: una scelta che abbassa diventa «livello della chat» quando abbassare è rischioso. */
export const proteggi = (s: Scelta, p: { contesto: number; zona: number; dopoRiassunto: boolean }): Scelta => {
  if (s.verso !== 'giu') return s
  if (p.dopoRiassunto) return { livello: null, verso: null, motivo: 'chat appena riassunta' }
  if (p.contesto >= p.zona) return { livello: null, verso: null, motivo: 'chat vicina al riassunto' }

  return s
}

/** Una chiamata che apre una chat nuova o la fa ripartire nella stessa catena: `create_session`, la skill
 *  `cambio-account` o `ponte-riassunto.py erede` (chat nuova dopo un cambio account o una chat morta). */
export const tocca_chat_nuova = (tool: string, x: Record<string, unknown>): boolean =>
  (tool === 'Skill' && /cambio-account/i.test(String(x.skill ?? ''))) ||
  (tool === 'Bash' && /ponte-riassunto\.py["']?\s+erede\b/.test(String(x.command ?? ''))) ||
  tool.endsWith('create_session')

/** L'ultimo preavviso di .claude/riassunto.json del kit; ZONA_BASE se non c'è o non torna. */
export const zonaDalKit = (testo: string | null): number => {
  try {
    const d = JSON.parse(testo ?? '') as { preavvisi?: unknown }
    const n = Array.isArray(d.preavvisi) ? d.preavvisi.filter((x): x is number => typeof x === 'number') : []
    const z = n.length ? Math.max(...n) : 0

    return z >= 50_000 && z <= 1_000_000 ? z : ZONA_BASE
  } catch {
    return ZONA_BASE
  }
}

/** Sotto questa misura della chat Haiku costa meno di Opus anche rileggendo tutto (conti del 12/12:
 *  la memoria veloce è per motore; sopra ~80k Haiku costa 2-3 volte di più, sopra 100k il suo prezzo sale). */
export const HAIKU_FINO = 80_000

/** Il motore per questo passo: 'haiku' solo per un saluto, chat corta, primo passo del turno, modo automatico. */
export const motoreDa = (s: Scelta | null, p: { modo: Modo; contesto: number; primoPasso: boolean; modello: string }): string | undefined => {
  if (!s || s.motore !== 'haiku' || p.modo !== 'auto' || !p.primoPasso) return undefined
  if (p.contesto <= 0 || p.contesto >= HAIKU_FINO || /haiku/i.test(p.modello)) return undefined

  return 'haiku'
}

/** Il nome del motore come lo dice l'app. */
export const nomeMotore = (id: string): string => {
  for (const n of ['Opus', 'Sonnet', 'Haiku', 'Fable']) if (id.toLowerCase().includes(n.toLowerCase())) return n

  return id
}

// Prezzi per milione di token, in dollari: listino Anthropic del 09/11/2026, controllato il 12/12/2026.
// Scrittura nella memoria veloce: 5 minuti = 1,25 volte l'entrata, 1 ora = 2 volte (14/12: in cloud è sempre 1 ora).
const PREZZI = { opusLettura: 0.2, opusUscita: 20, haikuEntrata: 0.1, haikuScrittura: 0.125, haikuScrittura1h: 0.2, haikuLettura: 0.01, haikuUscita: 0.5 }
type Consumo = {
  input_tokens: number; output_tokens: number; cache_read_input_tokens: number; cache_creation_input_tokens: number
  ephemeral_5m_input_tokens?: number; ephemeral_1h_input_tokens?: number
}

/** Quanto ha fatto risparmiare una richiesta a Haiku, in centesimi di dollaro (stima prudente: Opus con la memoria veloce già
 *  pronta e con le stesse parole in uscita; Opus ne scriverebbe di più, pensando). */
export const stimaRisparmio = (u: Consumo): number => {
  const tutto = u.input_tokens + u.cache_read_input_tokens + u.cache_creation_input_tokens
  const opus = tutto * PREZZI.opusLettura + u.output_tokens * PREZZI.opusUscita
  const cinque = Math.min(u.cache_creation_input_tokens, u.ephemeral_5m_input_tokens ?? 0) // senza dettaglio: 1 ora (prudente)
  const scritti = cinque * PREZZI.haikuScrittura + (u.cache_creation_input_tokens - cinque) * PREZZI.haikuScrittura1h
  const haiku = u.input_tokens * PREZZI.haikuEntrata + scritti +
    u.cache_read_input_tokens * PREZZI.haikuLettura + u.output_tokens * PREZZI.haikuUscita

  return Math.max(0, (opus - haiku) / 10_000)
}

/** La riga sotto la risposta (Mario 12/12: dal telefono la riga sopra la casella non si vede). '' = nessuna riga:
 *  a ogni risposta a un messaggio di Mario (scelta 1 del 12/12), anche senza cambi. Claude non la legge: zero token. */
export const rigaSotto = (p: {
  da: Livello; a: Livello; motivo: string; protetta: string; poi: string; fisso: boolean
  motore?: { da: string; a: string; poi: boolean }; nota?: string; passi?: string
}): string => {
  const nota = (p.nota ? ` · ${p.nota}` : '') + (p.passi ? ` · ${p.passi}` : '')
  const m = p.motore
  if (m && m.a !== m.da) {
    const dopo = m.poi ? ` · poi ${nomeMotore(m.da)}` : ''

    return `🧠 Sforzo: ${nomeMotore(m.a)} invece di ${nomeMotore(m.da)}${p.motivo ? ` · ${p.motivo}` : ''}${dopo}${nota}`
  }
  if (p.a !== p.da) {
    const perche = p.fisso ? ' (fisso da te)' : p.motivo ? ` · ${p.motivo}` : ''
    const dopo = p.poi ? ` · poi ${NOMI[p.da]}: ${p.poi}` : ''

    return `🧠 Sforzo: ${NOMI[p.a]} invece di ${NOMI[p.da]}${perche}${dopo}${nota}`
  }
  if (p.protetta) return `🧠 Sforzo: resta ${NOMI[p.da]} · ${p.protetta}${nota}`

  if (p.nota) return `🧠 Sforzo: ${p.nota}${p.passi ? ` · ${p.passi}` : ''}`
  // Mario 12/12 (scelta 1): la riga a ogni risposta, anche senza cambi, così si vede che la mod è accesa.
  const chi = m ? `${nomeMotore(m.da)} · ` : ''

  return `🧠 Sforzo: ${chi}${NOMI[p.da]} · ${p.passi || 'nessun cambio'}`
}

/** Inizio del pezzo che la mod aggiunge alla risposta. */
export const INIZIO_RIGA = '\n\n_🧠 Sforzo: '

// E10 quater (13/12, misura): le righe in più non erano copie della mod. Dalle 00:38:54 nessuna ricarica (segno
// nell'archivio, data dei file), eppure le righe sono salite di una a ogni risposta (3, 4, 5): le scriveva Claude,
// imitando la fine dei suoi messaggi di prima, nonostante la regola a parole. Ora la copia attiva toglie dal testo che
// arriva dal motore ogni riga «_🧠 Sforzo: …» (anche spezzata fra più pezzi) e poi aggiunge la sua, una sola.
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

// Guasto del 12/12 (E10): la mod girava in 2-3 copie insieme (3 righe in una sola risposta, e una diceva «Medio» con la
// chat su Extra). Le copie non si vedono fra loro (provato: nemmeno da globalThis), ma leggono lo stesso archivio:
// ogni caricamento ci scrive il suo segno e solo l'ultima copia caricata sceglie e scrive; le altre lasciano passare tutto.
export const COPIA = 'copia-attiva'
export const nuovoSegno = (): string => `${Date.now().toString(36)}-${Math.random().toString(36).slice(2, 8)}`
// E10 ter (13/12, sonda): una sola copia ha segnato la sua riga, ma le righe erano due. L'altra era una copia rimasta
// indietro che non leggeva più l'archivio e, per la vecchia regola «archivio muto → lavora», scriveva lo stesso.
// Ora nel dubbio la copia sta ferma: lavora solo chi legge nell'archivio il proprio segno (livello della chat, nessuna riga).
const copiaAttiva = async ($: EngineInterface, mio: string): Promise<boolean> => {
  try {
    return (await $.store.get(COPIA)) === mio
  } catch {
    return false
  }
}

// E10 bis (13/12): col segno «copia-attiva» le righe doppie sono tornate dopo un riavvio. La riga del turno la scrive
// solo la copia che la prenota per prima nell'archivio: scrittura con condizione, decisa sotto il lucchetto dell'archivio,
// quindi una riga sola quante che siano le copie e comunque siano messe.
export const RIGA = 'riga-del-turno'
const prenotaRiga = async ($: EngineInterface, turno: string): Promise<boolean> => {
  try {
    const c = await $.store.get(RIGA, { isVersioned: true })
    if (c.value === turno) return false // un'altra copia l'ha già scritta
    const r = await $.store.set(RIGA, turno, { ifVersion: c.version })

    return r.isSet
  } catch {
    return false // archivio muto: nel dubbio nessuna riga (una in più confonde)
  }
}

// Un turno senza la sua fine (chat interrotta, contenitore riavviato) non deve bloccare la mod per sempre su «a metà turno».
export const MAX_TURNO_MS = 60 * 60_000

/** Detto a Claude in ogni richiesta (12/12: una volta ha scritto da solo una riga copiata, e sbagliata). */
export const REGOLA_RIGA =
  'Le righe in corsivo «🧠 Sforzo: …» in fondo alle risposte le aggiunge la mod Sforzo, non tu: non scriverle mai, non copiarle.'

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

// ---------- Sforzo per passo (v0.8.0, Mario 13/12 «rivoluzionala… salva token senza perdere lucidità») ----------
// Misura del registro (356 passi): il 68% del pensiero va nei passi dopo un esito di routine, il 16% nel primo passo
// (l'unico che la mod regolava). La leva è il passo: routine → un livello sotto, errore → pieno (lì serve lucidità).
export type Classe = 'inizio' | 'routine' | 'errore' | 'controllo'
const SEGNI_ERRORE =
  /exit code [1-9]|traceback|\(fail\)|\b[1-9]\d* fail(ed|s)?\b|\berror:|\berrno\b|fatal:|command not found|no such file|permission denied|\brejected\b/i
/** L'esito di uno strumento: errore se rifiutato, segnato come errore o con un segno di errore nel testo; sennò routine. */
export const classeEsito = (r: unknown): 'routine' | 'errore' => {
  if (!r || typeof r !== 'object') return 'routine'
  const x = r as Record<string, unknown>
  if (typeof x.deny === 'string' || x.isError === true) return 'errore'
  let t = ''
  try {
    t = JSON.stringify(x.result ?? '').slice(0, 20_000)
  } catch {
    t = ''
  }

  return SEGNI_ERRORE.test(t) ? 'errore' : 'routine'
}

/** La «firma» di un errore, per riconoscere lo stesso errore ripetuto (giro a vuoto); null se non è un errore. */
export const firmaErrore = (r: unknown): string | null => {
  try {
    const x = (r ?? {}) as Record<string, unknown>
    const t = typeof x.deny === 'string' ? x.deny : JSON.stringify(x.result ?? '').slice(0, 20_000)
    const m = SEGNI_ERRORE.exec(t)

    return m ? t.slice(m.index, m.index + 80).replace(/\d+/g, '#') : null
  } catch {
    return null
  }
}
/** C6 04-1 (13/12): spento. Sui soli esiti dei comandi il motore non manda un livello nuovo (registro: 0 cambi su 370 passi):
 *  il per passo non risparmiava niente, e riga e conto contavano passi mai alleggeriti. */
export const PER_PASSO = false
/** Solo le prove lo riaccendono, per tenere provate le difese del per passo finché il suo codice resta (C6 04-2).
 *  La mod sotto prova gira a parte, senza memoria in comune con la prova: l'unico filo è l'archivio ($.store).
 *  Questa chiave la scrivono solo le prove, nessun comando della mod: nella chat vera vale PER_PASSO. Letta all'avvio. */
export const PROVA_PER_PASSO = 'prova-per-passo'
let acceso: boolean = PER_PASSO
export const perPassoAcceso = (): boolean => acceso
/** Scatola nera (C6 04-3): cosa la mod ha visto e chiesto a ogni passo, nell'archivio della mod (ultime NERA_RIGHE righe).
 *  Zero token: niente entra nel contesto. Serve a provare le cause col registro della chat, invece di dedurle. */
export const NERA = 'nera'
export const NERA_RIGHE = 300
/** Aiutanti (C6 04-4, Mario 13/12 scelta 1): 22 aiutanti partiti a Max come la chat hanno finito il limite di 5 ore in 13 minuti.
 *  Di serie «sotto»: ogni aiutante parte un gradino sotto la chat, mai sotto Alto; «pieno» = come la chat (com'era fino alla 0.8.1).
 *  La scelta sta nell'archivio della mod (vale in tutte le chat); chiave assente o valore strano = «sotto». */
export const AIUTANTI = 'aiutanti'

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
/** Il livello da chiedere al primo passo di un aiutante; undefined = non toccare.
 *  suo = il livello con cui arriva; chat = l'ultimo visto a un passo della chat (null = la chat non ha ancora fatto passi).
 *  Alto o meno: resta. Diverso da quello della chat: è stato scelto apposta per lui, resta. Sennò un gradino sotto. */
export const livelloAiutante = (suo: Livello, chat: Livello | null): Livello | undefined => {
  const i = ORDINE.indexOf(suo)
  if (i <= ORDINE.indexOf('high')) return undefined
  if (chat !== null && chat !== suo) return undefined

  return ORDINE[i - 1]
}
/** Scatola nera: le righe in memoria in coda a quelle salvate; restano le ultime NERA_RIGHE. Mai un guasto per una misura.
 *  Un salvataggio alla volta (coda): più aiutanti partono insieme, e due «leggi poi scrivi» incrociati perderebbero righe. */
const salvaNera = ($: EngineInterface, righe: Nera[], coda: { p: Promise<void> }): Promise<void> => {
  coda.p = coda.p.then(async () => {
    if (!righe.length) return
    const nuove = righe.splice(0)
    try {
      const prima = await $.store.get(NERA)
      await $.store.set(NERA, [...(Array.isArray(prima) ? prima : []), ...nuove].slice(-NERA_RIGHE))
    } catch {
      righe.unshift(...nuove) // archivio non raggiungibile: le righe restano in memoria per il salvataggio dopo
    }
  })

  return coda.p
}
/** Dopo un errore o un controllo del kit: livello pieno per quel passo e i 2 dopo. */
export const PASSI_PIENI = 3
/** Autodifesa: un cambio di livello che fa riscrivere la memoria oltre questo (token) la rompe: torna il livello pieno. */
export const ROTTURA = 20_000
/** «6 passi su 9 ad Alto» */
export const testoPassi = (giu: number, tot: number, a: Livello, rotto: boolean): string =>
  giu ? `${giu} passi su ${tot} ${/^[AEIOU]/.test(NOMI[a]) ? 'ad' : 'a'} ${NOMI[a]}${rotto ? ' · poi pieno (memoria)' : ''}` : ''

/** Il livello di un passo. base = scelta del messaggio o chat; pieno = una difesa (errore recente, zona del riassunto,
 *  chat nuova, memoria rotta, prova di confronto) vuole almeno il livello della chat. Routine: un livello sotto, mai sotto Alto
 *  (non si sa quale passo sarà la risposta finale); un messaggio già alleggerito resta com'è. */
export const livelloPasso = (p: { chat: Livello; base: Livello; classe: Classe; pieno: boolean }): Livello => {
  const i = (l: Livello): number => ORDINE.indexOf(l)
  if (p.classe === 'inizio') return p.base
  if (p.pieno || p.classe !== 'routine') return i(p.base) > i(p.chat) ? p.base : p.chat
  if (i(p.base) <= i('high')) return p.base
  const sotto = ORDINE[i(p.base) - 1] ?? 'high'

  return i(sotto) < i('high') ? 'high' : sotto
}

const eLivello = (x: unknown): x is Livello => typeof x === 'string' && (ORDINE as string[]).includes(x)

// Parole che Mario può scrivere dopo /sforzo.
const DA_PAROLA: Record<string, Modo> = {
  auto: 'auto', automatico: 'auto',
  basso: 'low', low: 'low',
  medio: 'medium', medium: 'medium',
  alto: 'high', high: 'high',
  extra: 'xhigh', 'molto alto': 'xhigh', moltoalto: 'xhigh', xhigh: 'xhigh',
  massimo: 'max', max: 'max',
}

const lista = (x: unknown): string[] => (Array.isArray(x) ? x.filter((w): w is string => typeof w === 'string' && w !== '') : [])

/** Le parole di Mario e i messaggi imparati, da $.store; in caso di guasto nessuna (la mod va avanti con le sue). */
const leggiMie = async ($: EngineInterface): Promise<Mie> => {
  try {
    const p = ((await $.store.get('parole')) ?? {}) as { su?: unknown; giu?: unknown }

    return { su: lista(p.su), giu: lista(p.giu), imparate: lista(await $.store.get('imparate')) }
  } catch {
    return NESSUNE
  }
}

const oggi = (): string => {
  try {
    const d = new Date()

    return `${String(d.getDate()).padStart(2, '0')}/${String(d.getMonth() + 1).padStart(2, '0')}/${d.getFullYear()}`
  } catch {
    return ''
  }
}

// Prova di confronto (Mario 12/12 «fai quello che vuoi», idea da AutoMode): 1 messaggio semplice su QUOTA_CONFRONTO resta al
// livello pieno; i token scritti dei due gruppi dicono quanto fa risparmiare davvero il ragionamento più basso.
export const QUOTA_CONFRONTO = 4
export const MIN_CONFRONTO = 5 // messaggi per gruppo prima di dare una cifra

const gruppo = (g: unknown): Gruppo => {
  const x = (g ?? {}) as Partial<Gruppo>
  const n = (v: unknown): number => (typeof v === 'number' && Number.isFinite(v) ? v : 0)

  return { n: n(x.n), uscita: n(x.uscita), letti: n(x.letti), passi: n(x.passi), conPassi: n(x.conPassi) }
}

const leggiConto = async ($: EngineInterface): Promise<Conto> => {
  const c = ((await $.store.get('conto')) ?? {}) as Partial<Conto>
  const n = (x: unknown): number => (typeof x === 'number' && Number.isFinite(x) ? x : 0)

  const m = (c.misura ?? {}) as Partial<Conto['misura']>

  return {
    dal: typeof c.dal === 'string' && c.dal ? c.dal : oggi(),
    alleggeriti: n(c.alleggeriti),
    haiku: n(c.haiku),
    cent: n(c.cent),
    misura: { bassi: gruppo(m.bassi), pieni: gruppo(m.pieni) },
    copiate: n(c.copiate),
    passi: c.passi && typeof c.passi === 'object' ? { giu: n(c.passi.giu), tot: n(c.passi.tot), rotture: n(c.passi.rotture) } : undefined,
  }
}

/** Il testo di /sforzo conto. */
export const testoConto = (c: Conto): string => {
  const { bassi, pieni } = c.misura
  const virgola = (x: number): string => x.toFixed(1).replace('.', ',')
  // Centesimi per messaggio: scritto + riletto dalla memoria (idea dai forum, 12/12: il grosso della spesa è rileggere la chat).
  // Stima: senza la scrittura della memoria, uguale nei due gruppi.
  const cent = (g: Gruppo): number => (g.n ? (g.uscita * PREZZI.opusUscita + g.letti * PREZZI.opusLettura) / 10_000 / g.n : 0)
  const tok = (g: Gruppo): number => (g.n ? Math.round(g.uscita / g.n) : 0)
  // Passi per messaggio (C6 04-6): la media usa solo i messaggi contati coi passi (dalla 0.8.1), non quelli di prima.
  const pp = (g: Gruppo): string => (g.conPassi ? virgola((g.passi ?? 0) / g.conPassi) : '—')
  const pronti = pieni.n >= MIN_CONFRONTO && bassi.n >= MIN_CONFRONTO
  const esito = !pronti
    ? `· Ragionamento più basso: la cifra arriva con almeno ${MIN_CONFRONTO} messaggi per gruppo (ora ${bassi.n} alleggeriti e ${pieni.n} pieni)`
    : cent(bassi) > cent(pieni)
      ? '· Attenzione: i messaggi alleggeriti costano più di quelli pieni (rifanno lavoro): la mod va rivista'
      : `· Ragionamento più basso: circa ${virgola((cent(pieni) - cent(bassi)) * bassi.n)} centesimi di dollaro risparmiati (stima)`

  return [
    `🧠 Conto della mod Sforzo (dal ${c.dal})`,
    `· Messaggi alleggeriti: ${c.alleggeriti}`,
    `· Risposte con Haiku: ${c.haiku} · risparmio stimato ${virgola(c.cent)} centesimi di dollaro`,
    `· Prova di confronto (1 messaggio semplice su ${QUOTA_CONFRONTO} resta pieno): alleggeriti ${bassi.n}, in media ${tok(bassi)} token scritti e ${virgola(cent(bassi))} centesimi · pieni ${pieni.n}, ${tok(pieni)} token e ${virgola(cent(pieni))} centesimi`,
    ...(bassi.conPassi || pieni.conPassi ? [`· Passi per messaggio: alleggeriti ${pp(bassi)} · pieni ${pp(pieni)}`] : []),
    esito,
    ...(c.copiate ? [`· Righe Sforzo scritte da Claude per imitazione e tolte: ${c.copiate}`] : []),
    ...(perPassoAcceso() && c.passi?.tot ? [`· Passi dopo un comando riuscito alleggeriti: ${c.passi.giu} su ${c.passi.tot} · memoria rotta da un cambio: ${c.passi.rotture} volte`] : []),
  ].join('\n')
}

const corta = (t: string): string => (t.length > 30 ? `${t.slice(0, 29)}…` : t)

/** La scelta per gli aiutanti, da $.store; assente, strana o archivio muto = «sotto». */
const leggiAiutanti = async ($: EngineInterface): Promise<Aiutanti> => {
  try {
    return (await $.store.get(AIUTANTI)) === 'pieno' ? 'pieno' : 'sotto'
  } catch {
    return 'sotto'
  }
}
/** La frase di /sforzo aiutanti. Niente numeri: la mod sa solo cosa ha chiesto, non cosa il motore ha fatto. */
export const testoAiutanti = (a: Aiutanti): string =>
  a === 'pieno'
    ? '🧠 Aiutanti «pieno»: ogni aiutante parte allo stesso livello della chat (consuma di più). Per risparmiare: /sforzo aiutanti sotto'
    : `🧠 Aiutanti «sotto»: ogni aiutante parte un gradino sotto la chat, mai sotto ${NOMI.high} (chat su ${NOMI.max} → aiutanti su ${NOMI.xhigh}). Per lasciarli come la chat: /sforzo aiutanti pieno`

/** /sforzo su|giu|togli <parole>, parole, dimentica, conto, aiutanti. '' = non è uno di questi (allora è un livello). */
const comandoParole = async ($: EngineInterface, testo: string): Promise<string> => {
  const [primaParola = '', ...resto] = testo.split(' ')
  const w = pulisciParola(resto.join(' '))
  const mie = await leggiMie($)
  const salva = (su: string[], giu: string[]) => $.store.set('parole', { su, giu })
  if (primaParola === 'su' || primaParola === 'giu') {
    if (!w) return `Scrivi le parole dopo, es.: /sforzo ${primaParola} pensaci bene`
    const su = mie.su.filter(x => x !== w)
    const giu = mie.giu.filter(x => x !== w)
    await salva(primaParola === 'su' ? [...su, w] : su, primaParola === 'giu' ? [...giu, w] : giu)

    return primaParola === 'su'
      ? `🧠 Parola tua «${w}»: quando la scrivi, Claude ragiona di più (Extra).`
      : `🧠 Parola tua «${w}»: se il messaggio è solo questo, Claude ragiona di meno (Basso, stesso motore).`
  }
  if (primaParola === 'togli') {
    if (!mie.su.includes(w) && !mie.giu.includes(w)) return `«${w}» non è fra le tue parole. Elenco: /sforzo parole`
    await salva(mie.su.filter(x => x !== w), mie.giu.filter(x => x !== w))

    return `🧠 Tolta «${w}».`
  }
  if (primaParola === 'parole') {
    const elenco = (x: string[]) => (x.length ? x.map(y => `«${y}»`).join(', ') : 'nessuna')

    return [
      `🧠 Parole tue che alzano: ${elenco(mie.su)}`,
      `🧠 Parole tue che abbassano (solo se sono tutto il messaggio): ${elenco(mie.giu)}`,
      `🧠 Messaggi che non alleggerisco più (imparati): ${elenco(mie.imparate)}`,
    ].join('\n')
  }
  if (primaParola === 'dimentica') {
    await $.store.set('imparate', [])

    return `🧠 Dimenticati ${mie.imparate.length} messaggi imparati.`
  }
  if (primaParola === 'conto') {
    const f = ((await $.store.get(FERMO)) ?? {}) as { n?: number; battiti?: number }

    return [testoConto(await leggiConto($)), testoCosti((await $.store.get(COSTI)) as Costi | undefined), `Pause: riassunti ${f.n ?? 0} · battiti ${f.battiti ?? 0}.`].join('\n')
  }
  if (primaParola === 'aiutanti') {
    const v = resto.join(' ').trim()
    if (v === '') return testoAiutanti(await leggiAiutanti($))
    if (v !== 'sotto' && v !== 'pieno') return `Non conosco «${v}». Scrivi: /sforzo aiutanti sotto oppure /sforzo aiutanti pieno.`
    await $.store.set(AIUTANTI, v)

    return testoAiutanti(v)
  }

  return ''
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
  // La scelta del messaggio in corso; null = il turno non viene da un messaggio di Mario (resta tutto com'è).
  let corrente: Scelta | null = null
  let zona = ZONA_BASE
  let soglia = SOGLIA_BASE // B374: la soglia del riassunto per la banda
  let memTimer: { cancel(): void } | undefined
  // Per la riga sotto la risposta: il turno viene da un messaggio di Mario, cosa è partito, cosa è stato protetto.
  const fermo: FermoStato = { nuovo: false, letta: 0, mio, battiti: 0, battitoNo: false }
  const pesi = new Map<string, number>() // C8 B: misura degli strumenti, salvata al primo prompt dopo un cambio
  const dietro = new Set<string>()
  let pesiNuovi = false
  const costo: CostoStato = { fine: 0, pausa: false } // C8 passo 2: conto vero per turno // C8 riassunto da fermo: un timer per volta
  let daMario = false
  let primo: Usato | null = null
  let motivoTurno = ''
  let protetta = ''
  let poi = ''
  // La riga è già dentro la risposta di questo turno (una volta sola per turno).
  let scritta = false
  let copiate = 0 // righe Sforzo scritte dal modello in questo turno, tolte dal filtro
  // Sforzo per passo (13/12): com'è andato l'ultimo comando, e le difese che vogliono il livello pieno.
  let classePasso: Classe = 'routine'
  let pienoPassi = 0 // passi ancora pieni dopo un errore o un controllo
  let pienoTurno = false // stesso errore 2 volte: pieno fino a fine turno
  let rotto = false // un cambio ha rotto la memoria: pieno fino a fine turno
  const errori = new Map<string, number>()
  let routineN = 0 // passi di routine, per tenerne pieno 1 su QUOTA_CONFRONTO
  let passiTurno = 0
  let giuTurno = 0
  let livelloGiu: Livello = 'high'
  let livPrima: Livello | null = null // livello del passo prima, per l'autodifesa
  let mediaCrea = 0 // token scritti in memoria per passo, media fra i passi senza cambio
  let rottureTurno = 0
  const nera: Nera[] = [] // scatola nera: righe dei passi non ancora salvate nell'archivio
  // Ultimo livello che il motore ha portato a un passo della chat: un aiutante con un livello diverso lo ha scelto apposta (C6 04-4).
  let livChat: Livello | null = null
  const codaNera: { p: Promise<void> } = { p: Promise.resolve() } // i salvataggi della scatola nera, uno alla volta
  let rottureSessione = 0 // 2 rotture in una chat: per passo spento per questa chat (costerebbe più di quanto fa risparmiare)
  let inizioTurno = 0
  // Motore del turno (Haiku per un saluto): da quale a quale, e se dopo il primo passo è tornato quello della chat.
  let motoreTurno: { da: string; a: string; poi: boolean } | null = null
  let nota = '' // «imparato: …», detto nella riga
  let testoTurno = '' // il messaggio di Mario, pulito, per imparare dal prossimo
  let risparmio = 0 // centesimi risparmiati con Haiku in questo turno
  let confronto = false // questo messaggio semplice resta pieno per la prova di confronto
  let semplici = 0 // messaggi che la mod alleggerirebbe, per sceglierne 1 su QUOTA_CONFRONTO
  let uscitaTurno = 0 // token scritti nel turno (conversazione principale)
  // Un turno nato da un messaggio di Mario è in corso: un altro suo messaggio arrivato intanto entra nello stesso turno.
  let inCorso = false
  // L'ultima mia risposta finiva con una domanda o delle scelte: il «sì grazie» che segue è un via, non un saluto
  // (idea dai forum, 12/12: «ok vai» dopo un piano grosso non deve scendere).
  let chiedeva = false
  let lettiTurno = 0 // token riletti dalla memoria nel turno, per la prova di confronto
  let rifatto = false // questo turno rifà un messaggio alleggerito: il suo costo va sul conto degli alleggeriti
  // Il messaggio di Mario di prima: se era stato alleggerito e ora chiede «pensaci bene», la mod impara.
  let ultimo: { testo: string; abbassato: boolean } | null = null
  // La riga del turno, se c'è: solo per un messaggio di Mario, quando la mod ha cambiato o protetto il livello.
  const rigaTurno = (fisso: boolean): string => {
    if (!sceglie) return ''
    const p = primo
    if (!daMario || !p || !eLivello(p.da) || !eLivello(p.a)) return ''

    return rigaSotto({ da: p.da, a: p.a, motivo: motivoTurno, protetta, poi, fisso, motore: motoreTurno ?? undefined, nota, passi: testoPassi(giuTurno, passiTurno, livelloGiu, rotto) })
  }
  // Torna al livello della chat per il resto del turno (chat nuova, controlli del kit, riassunto).
  const rialza = (perche: string) => {
    if (corrente?.verso !== 'giu') return
    corrente = null
    poi = perche
  }

  on('session.start', async ($, e, next) => {
    try {
      await $.store.set(COPIA, mio) // da ora la copia attiva è questa
    } catch {
      // senza archivio questa copia sta ferma (copiaAttiva): nessuna riga, livello della chat
    }
    try {
      await armaFermo($, fermo) // mod ricaricata a chat ferma: nessuna fine turno la armerebbe (C8)
    } catch {
      // la pausa è un risparmio: mai un guasto per lei
    }
    try {
      acceso = PER_PASSO || (await $.store.get(PROVA_PER_PASSO)) === true // la chiave la scrivono solo le prove (C6 04-1)
      sceglie = SCELTA || (await $.store.get(PROVA_SCELTA)) === true // B374: la chiave la scrivono solo le prove
    } catch {
      acceso = PER_PASSO
      sceglie = SCELTA
    }
    await $.command.register({
      name: 'sforzo',
      description: 'Quanto far ragionare Claude: /sforzo auto|basso|medio|alto|extra|max · su/giu/togli <parole> · parole · dimentica · conto · aiutanti sotto|pieno',
    })
    try {
      const kit = await $.fs.read('.claude/riassunto.json')
      zona = zonaDalKit(kit)
      soglia = sogliaDalKit(kit)
    } catch {
      zona = ZONA_BASE // progetto senza kit o senza riassunto.json
      soglia = SOGLIA_BASE
    }

    return next(e)
  })

  on('prompt.submit', async ($, e, next) => {
    // Mai bloccare un messaggio: se qualcosa qui va storto, il messaggio passa lo stesso, al livello della chat.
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
      // Riassunto pronto del motore e memoria scaduta: lo mette adesso, prima di questo messaggio (13/12 22:50):
      // il messaggio è il primo dopo un riassunto, a livello pieno come con quelli della Compattazione.
      if (fermo.motore && (await $.clock.now()) - fermo.letta >= (fermo.ttl === '5m' ? 5 : 60) * 60_000) {
        fermo.motore = false
        await update($, dopoRiassunto, () => true)
        await update($, contesto, () => 0)
      }
    } catch {
      // mai un guasto per un messaggio
    }
    try {
      if (e.command || e.isMeta) {
        // un comando (/sforzo, /compact…) o un testo che Mario non vede: niente da scegliere
      } else if (AUTOMATICI.has(e.origin.kind)) {
        corrente = null // avvisi di lavori in sottofondo, compiti programmati, altre chat: livello della chat
      } else if (inCorso && Date.now() - inizioTurno < MAX_TURNO_MS) {
        // Guasto del 12/12: «se è meglio prendi tutto automode…?» arrivato mentre lavoravo ha abbassato a Medio il resto
        // del lavoro e scritto una seconda riga. Un messaggio a metà turno può solo alzare, mai abbassare.
        // C6 04-2: il passo che porta questo messaggio non è «routine»: almeno un passo al livello pieno.
        pienoPassi = Math.max(pienoPassi, 1)
        const g = scegli(e.text, (e.attachments?.length ?? 0) > 0, await leggiMie($))
        if (g.verso === 'su' && g.livello) {
          corrente = { ...g, motore: null }
          motivoTurno = g.motivo
          await update($, scelta, () => corrente)
        }
      } else {
        const dopo = await read($, dopoRiassunto)
        const mie = await leggiMie($)
        const grezza = scegli(e.text, (e.attachments?.length ?? 0) > 0, mie)
        nota = ''
        // Impara (Mario 12/12, scelta 4): il messaggio di prima era stato alleggerito e ora chiede di pensarci di più.
        rifatto = !!grezza.correzione && !!ultimo?.abbassato
        if (grezza.correzione && ultimo?.abbassato && ultimo.testo && !mie.imparate.includes(ultimo.testo)) {
          try {
            await $.store.set('imparate', [...mie.imparate, ultimo.testo].slice(-30))
            nota = `imparato: «${corta(ultimo.testo)}» non lo alleggerisco più (/sforzo dimentica per annullare)`
          } catch {
            nota = ''
          }
        }
        testoTurno = senzaSegni(pulisci(e.text))
        const risposta = chiedeva && grezza.verso === 'giu' && pulisci(e.text).length <= 40
        let s = proteggi(risposta ? { livello: null, verso: null, motivo: RISPOSTA } : grezza, {
          contesto: await read($, contesto),
          zona,
          dopoRiassunto: dopo,
        })
        confronto = false
        uscitaTurno = 0
        lettiTurno = 0
        if (s.verso === 'giu' && s.livello !== null && !grezza.motore && (await read($, modo)) === 'auto') {
          semplici += 1
          if (semplici % QUOTA_CONFRONTO === 0) {
            confronto = true
            s = { ...s, livello: null, verso: null, motivo: 'prova di confronto (1 messaggio semplice su 4 resta pieno, per misurare)' }
          }
        }
        if (dopo) await update($, dopoRiassunto, () => false) // protegge un messaggio solo
        corrente = s
        daMario = true
        primo = null
        motoreTurno = null
        risparmio = 0
        scritta = false
        motivoTurno = s.motivo
        inCorso = true
        inizioTurno = Date.now()
        protetta = (grezza.verso === 'giu' && s.livello === null) || grezza.motivo === IMPARATA || grezza.motivo.startsWith(DELICATA) || risposta || confronto ? s.motivo : ''
        poi = ''
        await update($, scelta, () => s)
      }
    } catch {
      corrente = null
    }

    return next(e)
  }).catch(($, e, next) => next(e))

  on('turn.step', async function* ($, e, next) {
    if (e.agentId !== undefined) {
      // Aiutanti (C6 04-4): solo il primo passo (ha un ingresso: il livello parte lì e resta), solo con un livello a parole.
      // Di serie un gradino sotto la chat, mai sotto Alto, salvo livello scelto apposta; «pieno» = com'era. Mai una riga 🧠.
      if (e.index !== 0 || !eLivello(e.effort) || !(await copiaAttiva($, mio))) return yield* next(e)
      const suo = e.effort
      const giu = sceglie && (await leggiAiutanti($)) === 'sotto' ? livelloAiutante(suo, livChat) : undefined
      try {
        // Scatola nera: anche il primo passo di ogni aiutante, per vedere dal registro se il motore obbedisce. Salvata subito:
        // un aiutante può finire dopo il turno della chat, e che turn.complete scatti anche per lui non è provato.
        nera.push({ ora: new Date().toISOString(), turno: String(e.turnId), passo: e.index, visto: suo, chiesto: giu ?? suo, messaggi: e.messageCount, agente: String(e.agentId) })
        await salvaNera($, nera, codaNera)
      } catch {
        // la scatola nera è solo una misura: mai un guasto per lei
      }

      return yield* next(giu ? { ...e, effort: giu } : e)
    }
    // La conversazione principale; un livello a numero o assente (modello senza livelli) non si tocca.
    if (!eLivello(e.effort) || !(await copiaAttiva($, mio))) return yield* next(e)
    const attuale = e.effort
    livChat = attuale
    let nuovo: Livello | undefined
    let motore: string | undefined
    try {
      // La chat è entrata nella zona del riassunto durante il turno: da qui in poi niente abbassamenti.
      if (corrente?.verso === 'giu' && (await read($, contesto)) >= zona) rialza('chat vicina al riassunto')
      if (corrente?.verso === 'giu' && e.index >= PASSI_LUNGO) rialza('lavoro più lungo del previsto')
      const m = await read($, modo)
      nuovo = sceglie ? decidi(m, corrente, attuale) : undefined
      passiTurno += 1
      if (sceglie && perPassoAcceso() && e.index > 0 && m === 'auto' && rottureSessione < 2) {
        const classe = classePasso
        let pieno = pienoPassi > 0 || pienoTurno || rotto || (await read($, contesto)) >= zona
        if (classe === 'routine' && !pieno) {
          routineN += 1
          pieno = routineN % QUOTA_CONFRONTO === 0 // prova di confronto: 1 passo di routine su 4 resta pieno
        }
        const lv = livelloPasso({ chat: attuale, base: nuovo ?? attuale, classe, pieno })
        nuovo = lv === attuale ? undefined : lv
        if (pienoPassi > 0) pienoPassi -= 1
        if (ORDINE.indexOf(lv) < ORDINE.indexOf(attuale) && classe === 'routine' && !pieno) {
          giuTurno += 1
          livelloGiu = lv
        }
      }
      classePasso = 'routine'
      const primoPasso = daMario && !primo
      motore = sceglie ? motoreDa(corrente, { modo: m, contesto: await read($, contesto), primoPasso, modello: e.model }) : undefined
      if (primoPasso) {
        primo = { da: attuale, a: nuovo ?? attuale }
        motoreTurno = { da: e.model, a: motore ?? e.model, poi: false }
      } else if (motoreTurno && motoreTurno.a !== motoreTurno.da) motoreTurno.poi = true
      if (e.index === 0 || nuovo) await update($, usato, () => ({ da: attuale, a: nuovo ?? attuale }))
    } catch {
      nuovo = undefined // in caso di guasto la richiesta parte com'era
      motore = undefined
    }

    try {
      // Scatola nera (C6 04-3): una riga per passo, in memoria fino a fine turno.
      const chiesto = nuovo ?? attuale
      nera.push({ ora: new Date().toISOString(), turno: String(e.turnId), passo: e.index, visto: attuale, chiesto, messaggi: e.messageCount })
      if (nera.length > NERA_RIGHE) nera.splice(0, nera.length - NERA_RIGHE) // un turno che non finisce non riempie la memoria
    } catch {
      // la scatola nera è solo una misura: mai un guasto per lei
    }

    // La riga va in fondo all'ultima risposta del turno, dentro il testo: così la vede anche il telefono
    // (Mario 12/12, scelta 1: le note sotto la risposta il telefono non le mostra).
    const comeChat = nuovo ? { ...e, effort: nuovo } : e
    // Haiku per un saluto (Mario 12/12, scelta 4): solo questo passo; i passi dopo tornano al motore della chat.
    let flusso = next(motore ? { ...comeChat, model: motore } : comeChat)
    let ultimoTesto = -1
    let strumenti = false
    // Dopo il testo il motore manda pezzi suoi («engine»: fra questi la chiusura del blocco). Un pezzo di testo
    // mandato dopo la chiusura si perde (provato 12/12 09:12): li tengo da parte finché non so se è l'ultima
    // risposta, e la riga entra PRIMA di loro, dentro il blocco ancora aperto. L'ordine degli altri non cambia.
    const tenuti: TurnStepChunk[] = []
    let dopoTesto = false
    let dato = false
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
    const passa = async function* (f: typeof flusso): AsyncGenerator<TurnStepChunk, void, unknown> {
      for await (const c0 of f) {
        dato = true
        for (const c of filtra(c0)) yield* uno(c)
      }
      for (const c of filtra(null)) yield* uno(c)
    }
    const uno = async function* (c: TurnStepChunk): AsyncGenerator<TurnStepChunk, void, unknown> {
        if (c.kind === 'engine' && dopoTesto) {
          tenuti.push(c)
          return
        }
        if (c.kind === 'text') ultimoTesto = c.index
        else if (c.kind === 'tool') strumenti = true
        else if (c.kind === 'stop' && c.stopReason === 'end_turn' && !strumenti && ultimoTesto >= 0 && !scritta) {
          let riga = ''
          try {
            riga = rigaTurno((await read($, modo)) !== 'auto')
          } catch {
            riga = '' // la riga è solo un avviso: mai un guasto per lei
          }
          if (riga) {
            scritta = true
            if (await prenotaRiga($, String(e.turnId))) yield { kind: 'text', index: ultimoTesto, text: `\n\n_${riga}_` }
          }
        }
        yield* tenuti.splice(0)
        dopoTesto = c.kind === 'text'
        yield c
    }
    try {
      yield* passa(flusso)
    } catch (err) {
      // Haiku non ha risposto (motore non disponibile, richiesta rifiutata) prima di dare qualcosa: la stessa richiesta
      // riparte col motore della chat. Dopo il primo pezzo no: Mario vedrebbe due risposte.
      if (!motore || dato) throw err
      if (motoreTurno) motoreTurno = { ...motoreTurno, a: motoreTurno.da }
      motore = undefined
      flusso = next(comeChat)
      yield* passa(flusso)
    }
    yield* tenuti.splice(0)
    copiate += filtro.tolte()
    const r = await flusso.result
    try {
      const u = r.usage
      if (u && e.agentId === undefined) {
        if ((u.ephemeral_1h_input_tokens ?? 0) > 0) fermo.ttl = '1h'
        else if ((u.ephemeral_5m_input_tokens ?? 0) > 0) fermo.ttl = '5m'
      }
      if (u) await update($, contesto, () => u.input_tokens + u.cache_read_input_tokens + u.cache_creation_input_tokens)
      if (u && motore) risparmio += stimaRisparmio(u)
      if (u) {
        const ora = nuovo ?? attuale
        const crea = u.cache_creation_input_tokens || 0
        if (livPrima !== null && livPrima !== ora && mediaCrea > 0 && crea > mediaCrea + ROTTURA) {
          rotto = true
          rottureTurno += 1
          rottureSessione += 1
        } else if (livPrima === ora) mediaCrea = mediaCrea ? (mediaCrea * 3 + crea) / 4 : crea
        livPrima = ora
        uscitaTurno += u.output_tokens || 0
        lettiTurno += u.cache_read_input_tokens || 0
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

  // Claude non deve mai scrivere la riga da sé: la scrive solo la mod, col livello vero.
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
    if (!sceglie) return r // B374: la riga non c'è più, la regola nemmeno (le copie vecchie le toglie il filtro)
    if (r.sections.some(x => x.id === 'sforzo:riga')) return r // un'altra copia l'ha già messa (la regola vale sempre)

    return { sections: [...r.sections, { id: 'sforzo:riga', text: REGOLA_RIGA, scope: 'session' as const }] }
  }).catch(($, e, next) => next(e)) // un guasto qui non ferma mai la chat

  // Chat nuova (create_session, cambio account): il resto del turno al livello della chat.
  on('tool.call', async ($, e, next) => {
    if (tocca_chat_nuova(e.tool, e as unknown as Record<string, unknown>) && (await copiaAttiva($, mio))) rialza('chat nuova')
    if (e.tool === 'Skill' && (e as { agentId?: unknown }).agentId === undefined) {
      try {
        const nome = String((e as { skill?: unknown }).skill ?? '')
        const u = ((await $.store.get(SKILL_USATE)) ?? {}) as Record<string, number>
        if (nome) await $.store.set(SKILL_USATE, { ...u, [nome]: await adesso($) })
      } catch {
        // solo una misura per il taglio delle skill vecchie
      }
    }
    const r = await next(e)
    try {
      if ((e as { agentId?: unknown }).agentId === undefined && classeEsito(r) === 'errore') {
        classePasso = 'errore'
        pienoPassi = PASSI_PIENI
        const f = firmaErrore(r)
        if (f) {
          const n = (errori.get(f) ?? 0) + 1
          errori.set(f, n)
          if (n >= 2) pienoTurno = true // giro a vuoto: lo stesso errore due volte
        }
      }
    } catch {
      // la classe è solo un consiglio: mai un guasto per lei
    }

    return r
  }).catch(($, e, next) => next(e)) // un guasto qui non ferma mai il kit né la chat

  // Un controllo del kit a fine risposta (cancello-fatto, lingua, domande…) blocca e fa ripartire Claude:
  // la correzione si fa al livello della chat, non a quello abbassato.
  on('classic.Stop', async ($, e, next) => {
    const r = await next(e)
    if (r.block && (await copiaAttiva($, mio))) {
      rialza('correzione chiesta da un controllo')
      classePasso = 'controllo'
      pienoPassi = PASSI_PIENI
    }

    return r
  }).catch(($, e, next) => next(e)) // un guasto qui non ferma mai il kit né la chat

  // Riassunto della chat (Compattazione Ynoy, /compact o automatico): il resto del turno e il messaggio dopo a livello pieno.
  on('session.compact', async ($, e, next) => {
    const r = await next(e)
    if (e.agentId === undefined && e.trigger === 'precompute') {
      // Riassunto PREPARATO dal motore (13/12 22:31, «installs nothing»): la chat è ancora intera. Prima la mod la
      // credeva vuota (contesto 0) e il timer della pausa diceva «piccola». Lo mette il motore al ritorno (prompt.submit).
      if (!('skip' in r && r.skip)) fermo.motore = true
    } else if (e.agentId === undefined && !('skip' in r && r.skip) && (await copiaAttiva($, mio))) {
      fermo.motore = false
      rialza('riassunto della chat')
      await update($, dopoRiassunto, () => true)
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
    let riga = ''
    try {
      // Già scritta dentro la risposta: niente nota doppia. Sennò (turno finito senza testo) la nota sotto.
      if (!scritta) riga = rigaTurno((await read($, modo)) !== 'auto')
    } catch {
      riga = '' // la riga è solo un avviso: mai un guasto per lei
    }
    if (daMario) {
      const fine = String((e as { answer?: unknown }).answer ?? '').trim().slice(-1200)
      chiedeva = /❓|rispondi col numero|\?$/i.test(fine)
      const p = primo
      const haiku = !!motoreTurno && motoreTurno.a !== motoreTurno.da
      const abbassato = haiku || (!!p && eLivello(p.da) && eLivello(p.a) && ORDINE.indexOf(p.a) < ORDINE.indexOf(p.da))
      ultimo = { testo: testoTurno, abbassato }
      if (abbassato || confronto || rifatto) {
        try {
          const c = await leggiConto($)
          const { bassi, pieni } = c.misura
          // Un turno che rifà un alleggerito aggiunge il suo costo agli alleggeriti senza contare un messaggio in più.
          const piu = (g: Gruppo, uno = 1): Gruppo =>
            ({ n: g.n + uno, uscita: g.uscita + uscitaTurno, letti: g.letti + lettiTurno, passi: (g.passi ?? 0) + passiTurno, conPassi: (g.conPassi ?? 0) + uno })
          await $.store.set('conto', {
            ...c,
            alleggeriti: c.alleggeriti + (abbassato ? 1 : 0),
            haiku: c.haiku + (haiku ? 1 : 0),
            cent: Math.round((c.cent + risparmio) * 1000) / 1000,
            // Haiku a parte: i suoi soldi sono già contati, e i suoi token scritti non si confrontano con Opus.
            misura: {
              bassi: abbassato && !haiku ? piu(bassi) : rifatto ? piu(bassi, 0) : bassi,
              pieni: confronto ? piu(pieni) : pieni,
            },
          })
        } catch {
          // il conto è solo un'informazione: mai un guasto per lui
        }
      }
    }
    if (copiate) {
      try {
        const c = await leggiConto($)
        await $.store.set('conto', { ...c, copiate: (c.copiate ?? 0) + copiate })
      } catch {
        // il conto è solo un'informazione
      }
    }
    if (perPassoAcceso() && passiTurno > 1) {
      try {
        const c = await leggiConto($)
        const v = c.passi ?? { giu: 0, tot: 0, rotture: 0 }
        await $.store.set('conto', { ...c, passi: { giu: v.giu + giuTurno, tot: v.tot + passiTurno - 1, rotture: v.rotture + rottureTurno } })
      } catch {
        // il conto è solo un'informazione
      }
    }
    await salvaNera($, nera, codaNera) // scatola nera: le righe del turno nell'archivio
    copiate = 0
    classePasso = 'routine'
    pienoPassi = 0
    pienoTurno = false
    rotto = false
    errori.clear()
    passiTurno = 0
    giuTurno = 0
    livPrima = null
    rottureTurno = 0
    corrente = null
    daMario = false
    inCorso = false
    confronto = false
    rifatto = false
    primo = null
    motoreTurno = null
    risparmio = 0
    nota = ''
    scritta = false

    return riga ? { ...r, text: riga } : r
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
    if (!sceglie && parola !== 'conto') return { text: 'Lo sforzo lo scegli tu dal selettore dell’app: la mod non lo cambia più (B374). Qui: /sforzo battito, fermo o strumenti.' }
    const altro = await comandoParole($, parola)
    if (altro) return { text: altro }
    const m = DA_PAROLA[parola] ?? DA_PAROLA[parola.replace(/\s+/g, '')]
    if (!m) {
      return { text: `Non conosco «${e.args.trim()}». Scrivi: /sforzo auto, basso, medio, alto, extra o max; /sforzo su, giu o togli <parole>; /sforzo parole, dimentica o conto; /sforzo aiutanti sotto o pieno; /sforzo fermo, battito o strumenti acceso o spento.` }
    }
    await update($, modo, () => m)

    return { text: `🧠 Ragionamento ${nomeModo(m)}.` }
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
