// Pannello «Sessioni» (Colonna 1, Mario 30/11/2026): la colonna di sinistra dell'app mette ogni
// sessione nuova DENTRO quella che l'ha aperta, quindi l'ultima resta nascosta. Qui, per ogni
// progetto: in cima l'ultima sessione di ogni catena, sotto tutte in fila dalla più nuova.
// Le vecchie restano tutte (Mario: «non voglio archiviarle»). Sul telefono non si apre da solo.
import { atom, read, update } from 'claude-code'
import type { EngineInterface, Register } from 'claude-code'

import type { Domanda, Sessione } from '../types'

const PANE = 'sessioni'
const TITOLO = 'Sessioni'
const MCP = 'claude-code-remote'
const PAGINE_TUTTE = 20 // 100 sessioni a pagina: al massimo 2000
// Mario 30/11 13:30: «deve aggiornarsi sempre; se risponde a una domanda si deve aggiornare». Zero token:
// le letture vanno al server, il modello non c'entra (gli hook del progetto le saltano: «toolu_plugin_», C560).
// Mario 30/11 16:24: sul telefono il pannello non serve («così come adesso, come era prima»): le letture partono SOLO con
// l'app del PC collegata a questa chat. Senza, niente: né all'avvio, né sul timer, né a ogni messaggio.
const VELOCE_MS = 15_000 // app del PC collegata a questa chat (pannello davanti): la prima pagina ogni 15 secondi
const IN_CIMA = 6 // quante «ultime, una per catena»
const REPO_PER_GIRO = 25 // sessioni senza icona: progetto letto dal server, poche per volta

// Cambiare il segno quando cambiano i campi di Sessione: scarta l'elenco salvato prima.
const elenco = atom({ plugin: 'sessioni', key: 'elenco' } as const, [] as Sessione[], {
  shape: 'sessioni-2',
})
// Progetto, catena e pagina in un valore solo: un clic = un ridisegno (Mario 30/11: «ci mette un po' quando passo da un tasto all'altro»).
// catena '' = tutte; le catene sono il «Nome» del titolo (Bacheca, NZXT, Risparmio…; Mario 30/11: «dividerle anche per ramo»).
const vista = atom({ plugin: 'sessioni', key: 'vista' } as const, { progetto: '', catena: '', pagina: 0 })
const stato = atom({ plugin: 'sessioni', key: 'stato' } as const, '')
// Mario 30/11 14:1x: «non c'è un tasto che me lo fa aprire?» Chiuso dalla x del pannello → sopra la casella di scrittura
// compare «📋 Apri Sessioni» (solo sul PC); si apre col clic, senza scrivere /sessioni. Nessun tasto rapido: i tasti
// dei mod valgono solo dentro il loro riquadro (guida dei mod, `hotkey`).
const chiuso = atom({ plugin: 'sessioni', key: 'chiuso' } as const, false)
// Versione appena scaricata dal pannello stesso ('' = nessuna). Lo stato resta al ricarico: quando parte il codice nuovo
// è uguale a VERSIONE e la nota in fondo al pannello sparisce da sola.
const scaricata = atom({ plugin: 'sessioni', key: 'scaricata' } as const, '')
// v0.5.5 (Mario 02/12: «3000 tasti… mettile tutte»): parola cercata, chiuse mostrate sì/no, chat fissate (📌; restano
// fra una chat e l'altra nel negozio del plugin, chiave «fissate»).
const cerca = atom({ plugin: 'sessioni', key: 'cerca' } as const, '')
const conChiuse = atom({ plugin: 'sessioni', key: 'conChiuse' } as const, false)
const fissate = atom({ plugin: 'sessioni', key: 'fissate' } as const, [] as string[])
const CATENE_TASTI = 5 // catene mostrate come tasti; le altre nella tendina

// ── «Questa chat ti chiede» (C560 tappa 2, passo D3; Mario 01/12: «clic alla domanda») ──
// In testa al pannello la domanda che QUESTA chat ha fatto a Mario e che aspetta ancora, senza risalire la chat.
// Zero token: si legge la conversazione dal motore (`$.session.messages`), niente modello e niente rete.
export const NESSUNA: Domanda = { id: '', testo: '', scelte: [], quante: 0 }
const domanda = atom({ plugin: 'sessioni', key: 'domanda' } as const, NESSUNA)
// Inizio (80 caratteri) dei messaggi arrivati alla chat NON da Mario (sveglie, altre chat, notifiche): dopo una domanda
// non contano come risposta. Lo dice il motore a ogni messaggio (`prompt.submit`, campo `origin`), mai il testo.
const automatici = atom({ plugin: 'sessioni', key: 'automatici' } as const, [] as string[])
const GUARDA = 300 // righe della chat lette a ritroso (una chiamata a uno strumento = 2 righe)
const TETTO_DOMANDA = 1200 // caratteri mostrati
const TENUTI = 40 // inizi di messaggi automatici ricordati

// Riga della chat come la dà `$.session.messages` (solo i campi usati qui).
export type Riga = { role: 'user' | 'assistant'; text: string; uuid?: string }

export const inizio = (t: string): string => t.replace(/\s+/g, ' ').trim().slice(0, 80)

// Davanti al titolo di un blocco il modello può mettere segni di Markdown: «## ❓ DOMANDE», «**DOMANDA 1**», «> …».
const SEGNI = '[\\s#>*_`]*'
const TITOLO_DOMANDE = new RegExp(`^${SEGNI}❓\\uFE0F?\\s*DOMAND[AE]`, 'u')
const PRIMA_DOMANDA = new RegExp(`^${SEGNI}DOMANDA\\s+1(?!\\d)`, 'u')
const UNA_DOMANDA = new RegExp(`^${SEGNI}DOMANDA\\s+(\\d{1,2})(?!\\d)`, 'u')
// Dove finisce il blocco delle domande: la riga di stacco del kit («───») o il titolo di un altro blocco fisso.
const FINE_BLOCCO = new RegExp(
  `^${SEGNI}(?:[─━—-]{3,}\\s*$|✅\\uFE0F?\\s*FATTO|💡\\s*PARERE|👉\\s*DA FARE|🔎\\s*DA PROVARE|⚠\\uFE0F?\\s*(?:ATTENZIONE|Aspettano))`,
  'u',
)
// Messaggi che il kit o il motore scrivono al posto di una persona e che il motore di una chat già avviata non ha
// visto passare: una riga che comincia con un segnaposto fra «<…>», il testo di avvio di una sessione, una skill caricata.
const AUTOMATICA = /^(?:<[a-z][\w-]*[\s>]|\[AVVIO\]|\[SYSTEM NOTIFICATION|Base directory for this skill:|Stop hook feedback)/

function diPersona(r: Riga, noti: readonly string[]): boolean {
  const t = r.text.trim()
  if (r.role !== 'user' || t === '' || AUTOMATICA.test(t)) return false

  return !noti.includes(inizio(t))
}

// Numeri delle scelte «1 · … · 2 · …» (skill `domande`), in fila da 1: servono ai tasti di risposta (passo D4).
function scelteDi(testo: string): string[] {
  const visti = new Set<number>()
  const pulito = testo.replace(/DOMANDA\s+\d+/gu, ' ')
  for (const m of pulito.matchAll(/(?:^|[\s«(*·])(\d{1,2})\s*·\s+\S/gmu)) visti.add(Number(m[1]))
  const fila: string[] = []
  for (let n = 1; visti.has(n) && n <= 9; n++) fila.push(String(n))

  return fila.length >= 2 ? fila : []
}

function domandaDi(r: Riga): Domanda | null {
  const righe = r.text.split('\n')
  const titolo = righe.findIndex(x => TITOLO_DOMANDE.test(x))
  const da = titolo >= 0 ? titolo + 1 : righe.findIndex(x => PRIMA_DOMANDA.test(x))
  if (da < 0) return null
  const dopo = righe.slice(da)
  const fine = dopo.findIndex(x => FINE_BLOCCO.test(x))
  const blocco = (fine < 0 ? dopo : dopo.slice(0, fine))
    .map(x => x.replace(/\*\*|__|`/g, '').replace(/^\s*#+\s*/, '').trimEnd())
    .join('\n')
    .replace(/\n{3,}/g, '\n\n')
    .trim()
  if (blocco === '') return null
  const numeri = new Set(blocco.split('\n').map(x => x.match(UNA_DOMANDA)?.[1]).filter(Boolean))
  const quante = Math.max(1, numeri.size)

  return {
    id: r.uuid ?? '',
    testo: blocco.length > TETTO_DOMANDA ? `${blocco.slice(0, TETTO_DOMANDA).trimEnd()}…` : blocco,
    // Più domande insieme: Mario risponde «1:1 2:2», un tasto «1» da solo confonderebbe.
    scelte: quante === 1 ? scelteDi(blocco) : [],
    quante,
  }
}

// A ritroso dall'ultima riga: prima una riga di Mario → ha già risposto (o ha scritto altro: la chat richiede, se serve);
// prima un messaggio della chat col blocco delle domande → quella è la domanda che aspetta.
export function trovaDomanda(righe: readonly Riga[], noti: readonly string[]): Domanda {
  for (let i = righe.length - 1; i >= 0; i--) {
    const r = righe[i]
    if (!r) continue
    if (diPersona(r, noti)) return NESSUNA
    const d = r.role === 'assistant' && r.uuid ? domandaDi(r) : null
    if (d) return d
  }

  return NESSUNA
}

const stessa = (a: Domanda, b: Domanda) => a.id === b.id && a.testo === b.testo

async function aggiornaDomanda($: EngineInterface): Promise<void> {
  try {
    const righe = await $.session.messages({ last: GUARDA })
    if ('deny' in righe) return
    const nuova = trovaDomanda(righe, await read($, automatici))
    if (!stessa(await read($, domanda), nuova)) await update($, domanda, () => nuova)
  } catch {
    // chat non letta: resta quello che c'era, si riprova a fine turno
  }
}

// Chi ha scritto lo dice il motore (`origin.kind`, un elenco chiuso), non il testo. Automatico = sveglie, altre chat,
// notifiche, altri mod. «unclassified» e i tipi nuovi contano come Mario: nel dubbio la domanda si toglie, non resta finta.
const NON_PERSONA = new Set(['task-notification', 'scheduled-trigger', 'peer', 'peer-send-message', 'projects-relay', 'coordinator', 'observer', 'observer-activity', 'auto-continuation'])

// Di questi si ricorda l'inizio: arrivano scritti come un messaggio qualunque. Le notifiche no: nel cloud arrivano come
// «<task-notification>» (sveglie e altre chat comprese, sonda del 01/12) e si riconoscono dalla forma; così, se un giorno
// il motore segnasse come notifica un messaggio di Mario, la domanda si toglierebbe lo stesso a fine turno.
const DA_RICORDARE = new Set(['scheduled-trigger', 'peer', 'peer-send-message', 'projects-relay', 'coordinator', 'observer', 'observer-activity', 'plugin'])

export function scrittoDaMario(e: { isMeta?: boolean; origin?: { kind?: string; asUser?: boolean } }): boolean {
  const tipo = String(e.origin?.kind ?? '')
  if (e.isMeta || NON_PERSONA.has(tipo)) return false

  return tipo !== 'plugin' || e.origin?.asUser === true
}

async function apri($: EngineInterface): Promise<void> {
  await $.ui.open({ id: PANE, title: TITOLO }) // prima il pannello: se lo stato non si salva, si apre lo stesso
  await update($, chiuso, () => false).catch(() => undefined) // stato non salvato: il pannello è già aperto
}

// ── Il pannello si aggiorna da solo (C560; Mario 30/11 16:24: «ogni aggiornamento piccolo che faccio devo rincollare sempre
// da tutte le parti e anche negli altri account … un lavoraccio») ──
// Lo script dell'ambiente si incolla UNA volta: mette una copia del pannello in `~/.claude/skills/sessioni`. Da lì il pannello
// guarda da solo se nella fonte ne è stata PUBBLICATA una più nuova e scrive i file nuovi nella propria cartella: il
// motore li ricarica senza chiudere la chat (provato il 30/11: 0,25 secondi). Zero token: sono letture di file, senza modello.
// Stessa cifra di `plugin.json` (lo controlla `tools/controlla.sh`). È il numero in fondo al pannello: lo
// scrive il codice che GIRA, quindi «v0.5.0» sullo schermo vuol dire che il codice nuovo è partito davvero.
export const VERSIONE = '0.5.5'
// v0.5.2 (02/12/2026): la fonte è un repo PUBBLICO col solo pannello, quindi si legge senza nessuna chiave (Regola n.2).
// Prima era il ramo privato di RVC: senza chiave rispondeva 404 e nelle chat il pannello non si aggiornava mai.
const FONTE = 'https://raw.githubusercontent.com/Kur0ChanX/Skill-Pannello-Claude'
const RAMO = 'main'
const CARTELLA_FONTE = 'sessioni' // dove sta il pannello dentro la fonte
const CARTELLA = '.claude/skills/sessioni' // dove sta la copia dell'utente, sotto la sua casa
const MANIFESTO = '.claude-plugin/plugin.json'
const MODULO = 'hooks/register.tsx'
const OGNI_MS = 6 * 60 * 60 * 1000 // oltre all'avvio di ogni chat: ogni 6 ore
const TETTO_FILE = 200_000 // caratteri: un file più grande non è il pannello
// Solo file del pannello, dentro la sua cartella: mai «..», mai un percorso che parte da «/».
const PERCORSO_BUONO = /^(?:\.claude-plugin\/plugin\.json|hooks\/[a-z0-9][a-z0-9_-]*(?:\.[a-z0-9]+)*\.(?:json|tsx?)|types\/[a-z0-9][a-z0-9_-]*\.d\.ts)$/

const numeri = (v: unknown): number[] | null =>
  typeof v === 'string' && /^\d{1,6}(?:\.\d{1,6}){1,3}$/.test(v) ? v.split('.').map(Number) : null

// Vero solo se `remota` è più nuova di `locale`, a numeri (0.10.0 > 0.9.9). Mai all'indietro; una versione che non si
// capisce (anche quella di casa) = non si tocca niente.
export function piuNuova(remota: unknown, locale: unknown): boolean {
  const r = numeri(remota)
  const l = numeri(locale)
  if (!r || !l) return false
  for (let i = 0; i < Math.max(r.length, l.length); i++) {
    const d = (r[i] ?? 0) - (l[i] ?? 0)
    if (d !== 0) return d > 0
  }

  return false
}

function versioneDi(testo: string | null | undefined): string {
  try {
    const j = JSON.parse(testo ?? '')

    return j?.name === 'sessioni' && numeri(j.version) ? j.version : ''
  } catch {
    return ''
  }
}

// La rete e il disco passano da qui: nel pannello sono `$.http` e `$.fs`, nelle prove sono finti.
export type Strumenti = {
  scarica: (url: string) => Promise<{ ok: boolean; text: string }>
  leggi: (percorso: string) => Promise<string | null> // null = il file non c'è
  scrivi: (percorso: string, testo: string) => Promise<void>
}

// Risponde con la versione appena scritta in `radice`, o '' se non c'era niente da fare o qualcosa non tornava.
// Sul ramo legge solo `pubblicata.json` (100 byte): dice versione e COMMIT. I file li prende da quel commit, che è una
// fotografia: letti dal ramo uno per volta potrebbero essere di momenti diversi (GitHub tiene ogni file in una copia
// veloce per 5 minuti, `Cache-Control: max-age=300`) → codice vecchio col numero nuovo, che non si aggiornerebbe mai più.
// Non lancia mai errori: senza rete o senza chiave (404) resta la versione che c'è.
export async function aggiornaDaSolo(s: Strumenti, radice: string): Promise<string> {
  try {
    const locale = versioneDi(await s.leggi(`${radice}/${MANIFESTO}`))
    if (!locale) return ''
    const puntatore = await s.scarica(`${FONTE}/${RAMO}/${CARTELLA_FONTE}/pubblicata.json`)
    if (!puntatore.ok) return ''
    const j = JSON.parse(puntatore.text)
    if (j?.nome !== 'sessioni' || !piuNuova(j.versione, locale)) return ''
    if (typeof j.commit !== 'string' || !/^[0-9a-f]{40}$/.test(j.commit)) return ''
    if (!Array.isArray(j.file) || j.file.length > 12 || new Set(j.file).size !== j.file.length) return ''
    if (!j.file.every((n: unknown) => typeof n === 'string' && PERCORSO_BUONO.test(n))) return ''
    const nomi = j.file as string[]
    if (!nomi.includes(MANIFESTO) || !nomi.includes(MODULO)) return ''

    // Prima tutto in memoria e controllato; solo dopo si scrive: o tutto o niente.
    const testi = new Map<string, string>()
    for (const n of nomi) {
      const r = await s.scarica(`${FONTE}/${j.commit}/${CARTELLA_FONTE}/${n}`)
      if (!r.ok || !r.text || r.text.length > TETTO_FILE) return ''
      testi.set(n, r.text)
    }
    if (versioneDi(testi.get(MANIFESTO)) !== j.versione) return ''
    const codice = testi.get(MODULO) ?? ''
    if (!codice.includes('export const register') || !codice.includes(`VERSIONE = '${j.versione}'`)) return ''

    // Il codice penultimo e il manifesto per ULTIMO: una scrittura a metà non cambia la versione e al prossimo giro si
    // riprova. Un file già uguale non si riscrive (il motore non ricaricherebbe comunque: niente giri a vuoto).
    const ordine = [...nomi.filter(n => n !== MODULO && n !== MANIFESTO).sort(), MODULO, MANIFESTO]
    for (const n of ordine) {
      const percorso = `${radice}/${n}`
      const testo = testi.get(n) ?? ''
      if ((await s.leggi(percorso)) !== testo) await s.scrivi(percorso, testo)
    }

    return j.versione
  } catch {
    return ''
  }
}

// Icona del titolo (kit: «<segno> <icona> <Nome> <numero> · <cosa fa>») → progetto.
// Senza icona nota il progetto si legge dal server (get_session) e si tiene nel negozio.
const ICONE: Record<string, string> = {
  '🛎': 'RVC',
  '🍝': 'pronti-in-tavola',
  '🏰': 'DisneylandParis-Guida',
  '🃏': 'DisneylandParis-Guida',
}
const ORDINE = ['RVC', 'pronti-in-tavola', 'DisneylandParis-Guida']
const ALTRE = 'Altre'

const norma = (s: string) => s.toLowerCase().replace(/[^a-z0-9]/g, '')

function nomeProgetto(p: string): string {
  if (!p) return ALTRE
  const n = norma(p)

  return ORDINE.find(o => norma(o) === n) ?? p
}

function progettoDaTitolo(titolo: string): string {
  for (const pezzo of titolo.trim().split(/\s+/).slice(0, 3)) {
    const icona = ICONE[pezzo.replace(/️/g, '')]
    if (icona) return icona
  }

  return ''
}

// «❓N» nel titolo (kit: domande di QUELLA sessione ancora aperte, mai un promemoria).
const DOMANDE = /\s*❓\uFE0F?\s*(\d*)/u

function domande(titolo: string): number {
  const m = titolo.match(DOMANDE)

  return m ? Number(m[1] || 1) : 0
}

const senzaDomande = (titolo: string) => titolo.replace(DOMANDE, '')

// Chat finite: «✓ CHIUSA …», «✗ DOPPIONE · non usare», «… · si può cancellare».
export const chiusa = (titolo: string): boolean =>
  /^\s*[✓✔✗✘]|\bCHIUSA\b|DOPPIONE|non usare|si può cancellare/iu.test(titolo)

// Titoletto del giorno nell'elenco (ora italiana come `quando`).
export function periodo(iso: string, adesso: Date): string {
  const t = Date.parse(iso)
  if (!Number.isFinite(t)) return 'Prima'
  const g = (d: number) => Math.floor(roma(new Date(d)).getTime() / 86_400_000)
  const diff = g(adesso.getTime()) - g(t)
  if (diff <= 0) return 'Oggi'
  if (diff === 1) return 'Ieri'
  if (diff < 7) return 'Questa settimana'

  return 'Prima'
}

// Catena per i tasti: solo coi titoli del kit (icona del progetto), così «Fix 2 bug» non diventa una catena.
const catenaKit = (titolo: string) => (progettoDaTitolo(titolo) ? catena(titolo) : null)

// Colore del titolo (kit, «## Catene» di docs/CHI-FA-COSA.md): verde lavora · giallo aspetta Mario · rosso chiusa · nero bloccata.
const GIALLI = ['🟡', '🟨', '📒', '✴', '💛']
const NERI = ['⚫', '⬛', '📓', '✖', '🖤']

function coloreDelTitolo(titolo: string): 'giallo' | 'nero' | '' {
  const primo = (titolo.trim().split(/\s+/)[0] ?? '').replace(/\uFE0F/g, '')
  if (GIALLI.includes(primo)) return 'giallo'
  if (NERI.includes(primo)) return 'nero'

  return ''
}

// v0.5.5 (foto di Mario 02/12 20:50: 80 tasti «giro», «al», «di»…): il «Nome numero» vale solo all'inizio del titolo,
// dopo le icone; prima si prendeva in qualunque punto («… giro 3, GitHub» → catena «giro»).
function catena(titolo: string): string | null {
  const m = titolo.replace(/^[^\p{L}]*/u, '').match(/^(\p{L}[\p{L}'’]*)\s+\d+(?![\d/.,:])/u)

  return m?.[1] ?? null
}

// Il server risponde con del testo attorno al JSON: prendo il primo oggetto intero.
function primoJson(testo: string): any {
  const i = testo.indexOf('{"ccr"') >= 0 ? testo.indexOf('{"ccr"') : testo.indexOf('{')
  if (i < 0) return null
  let livello = 0
  let inStringa = false
  let fuga = false
  for (let k = i; k < testo.length; k++) {
    const c = testo[k]
    if (inStringa) {
      if (fuga) fuga = false
      else if (c === '\\') fuga = true
      else if (c === '"') inStringa = false
      continue
    }
    if (c === '"') inStringa = true
    else if (c === '{') livello++
    else if (c === '}') {
      livello--
      if (livello === 0) {
        try {
          return JSON.parse(testo.slice(i, k + 1))
        } catch {
          return null
        }
      }
    }
  }

  return null
}

async function chiama($: EngineInterface, tool: string, args: Record<string, unknown>): Promise<any> {
  const r = await $.mcp.call(MCP, tool, args)
  const testo = (r.content ?? [])
    .map(b => (b && b.type === 'text' ? b.text : ''))
    .join('\n')
  if (r.isError) throw new Error(testo.slice(0, 200) || 'errore del server')
  const j = primoJson(testo)

  return j?.ccr ?? j
}

// C560 (Colonna 5, 30/11): il riassunto «dal vivo» del server (`task_summary`, chat al lavoro) è in inglese anche per le
// chat che parlano italiano («Searching work items more loosely in to-do lists», Principale 188 di Pronti in Tavola);
// quello di fine turno (`recent_action`, `needs_action`) è in italiano. Mario vuole capire tutto (Preferenze: italiano):
// una frase inglese non si mostra (il titolo dice già in italiano cosa fa la chat). Zero token: solo parole contate.
const PAROLE_EN = new Set(['the', 'and', 'of', 'to', 'for', 'with', 'from', 'into', 'on', 'by', 'while', 'after', 'before', 'this', 'that', 'is', 'are', 'its', 'their', 'whether', 'you', 'your', 'or', 'put', 'write', 'at', 'as', 'an', 'be', 'it', 'if', 'then', 'when', 'which', 'not', 'has', 'have', 'was', 'were', 'will', 'can', 'should', 'need', 'needs', 'here', 'there', 'new', 'newer', 'please', 'waiting', 'choose', 'confirm', 'approve', 'review', 'reply', 'answer', 'user'])
const PAROLE_IT = new Set(['il', 'lo', 'la', 'gli', 'le', 'di', 'del', 'della', 'dei', 'delle', 'e', 'è', 'che', 'per', 'con', 'su', 'da', 'dal', 'dalla', 'al', 'alla', 'ai', 'un', 'una', 'non', 'nel', 'nella', 'sul', 'sulla', 'come', 'più'])

export function inglese(frase: string): boolean {
  // Frasi miste (foto di Mario 30/11 15:53: «In the newer kit project, write `prepara il pacchetto…`»): le parole citate
  // fra `…`, «…» o "…" non contano, sennò l'italiano citato fa passare una frase inglese.
  const senzaCitazioni = frase.replace(/`[^`]*`|«[^»]*»|"[^"]*"/g, ' ')
  const parole = senzaCitazioni.toLowerCase().match(/[a-zàèéìòù']+/g) ?? []
  const en = parole.filter(p => PAROLE_EN.has(p)).length + (/^[a-z]+ing$/.test(parole[0] ?? '') ? 1 : 0)
  const it = parole.filter(p => PAROLE_IT.has(p)).length

  return en > it
}

function daRiga(r: any): Sessione {
  const titolo = String(r?.title ?? '')
  const dopoTurno = r?.post_turn_summary ?? {}
  const richiesta = typeof dopoTurno.needs_action === 'string' ? dopoTurno.needs_action.trim() : ''
  // C560 (Colonna 6, 30/11): anche «cosa chiede» segue la lingua del ragionamento della chat (prova della Colonna 5).
  // In inglese non si nasconde: dice che la chat aspetta Mario. Al suo posto una frase fissa in italiano.
  const chiede = richiesta && inglese(richiesta) ? 'Ti chiede una cosa: apri la chat.' : richiesta
  const frasi = [r?.task_summary, dopoTurno.recent_action].map(f => (typeof f === 'string' ? f.trim() : ''))

  return {
    id: String(r?.id ?? ''),
    titolo,
    creata: String(r?.created_at ?? ''),
    aggiornata: String(r?.updated_at ?? ''),
    secchio: String(r?.status_bucket ?? ''),
    progetto: progettoDaTitolo(titolo),
    // Cosa sta facendo (riassunto del server, solo se in italiano) e, se c'è, cosa chiede a Mario dopo l'ultimo turno.
    cosa: frasi.find(f => f && !inglese(f)) ?? '',
    chiede,
  }
}

// v0.5.4 (Mario 02/12, Jona Ordini · Principale 150): nei progetti col kit la guardia del progetto (E23) rifiuta
// `list_sessions` con più di 4 righe («Guardia: list_sessions solo con limit 4 o meno»). Allora la colonna chiede quante
// ne dice la guardia, pagina dopo pagina, e se lo ricorda fino al ricarico. Zero token: il modello non c'entra.
let passo = 100
export function passoDaRifiuto(messaggio: string): number {
  const m = /limit\D{0,12}(\d{1,2})(?!\d)/i.exec(messaggio)
  const n = m ? Number(m[1]) : 0

  return n >= 1 && n < passo ? n : 0
}
export const azzeraPasso = (): void => {
  passo = 100
}

// 📌: aggiunge o toglie una chat dalle fissate; resta anche nelle altre chat (negozio del plugin).
async function fissa($: EngineInterface, id: string): Promise<void> {
  await update($, fissate, l => (l.includes(id) ? l.filter(x => x !== id) : [id, ...l].slice(0, 20)))
  await $.store.set('fissate', await read($, fissate))
}

let inCorso = false
let tutteLette = false // la prima lettura riuscita prende tutte le pagine, le altre solo la prima (riparte a ogni ricarico)

const suPc = async ($: EngineInterface): Promise<boolean> => (await $.session.surfaces()).includes('desktop')

// v0.5.1 (Mario 02/12: «che parte veloce, ottimizziamola al massimo»): con 2000 sessioni la prima lista arrivava dopo
// ≈14 s (20 pagine ≈9 s + 25 progetti ≈5 s). Adesso: la prima pagina si mostra subito, le più vecchie arrivano dopo,
// scritte ogni SCRIVI_OGNI pagine (ogni scrittura ridisegna e riscrive fino a 2000 righe), i progetti per ultimi.
const SCRIVI_OGNI = 5
const INSIEME = 5 // letture dei progetti dal server fatte insieme
const INSIEME_NEGOZIO = 25 // letture del negozio fatte insieme
const VECCHIE = 'Carico le più vecchie…'

const CAMPI = ['id', 'titolo', 'creata', 'aggiornata', 'secchio', 'progetto', 'cosa', 'chiede'] as const

// La riga come la scrive l'unione: il progetto già saputo resta se quella appena letta non lo dice.
const unita = (s: Sessione, prima: Sessione | undefined): Sessione => ({ ...s, progetto: s.progetto || prima?.progetto || '' })

// Vero se l'unione non cambierebbe niente: ogni riga appena letta c'è già, uguale campo per campo.
function giaUguali(vecchie: readonly Sessione[], righe: readonly Sessione[]): boolean {
  if (righe.length === 0) return true
  const mappa = new Map(vecchie.map(s => [s.id, s] as const))
  return righe.every(s => {
    const prima = mappa.get(s.id)
    const u = unita(s, prima)

    return !!prima && CAMPI.every(c => prima[c] === u[c])
  })
}

// Unisce le righe all'elenco (stessa unione e stesso ordine di prima). Se non cambia niente non si scrive: ogni scrittura
// ridisegna il pannello (a 15 secondi, quasi sempre la prima pagina è uguale a quella di prima).
async function unisci($: EngineInterface, righe: readonly Sessione[]): Promise<void> {
  const prima = await read($, elenco)
  if (giaUguali(prima, righe)) return
  // v0.5.5 (Mario 02/12: «mi perdo le domande»): una chat che ADESSO si è fermata ad aspettarti → fumetto (solo sul PC,
  // solo se la conoscevo già: niente valanga di fumetti al primo caricamento).
  const vecchia = new Map(prima.map(s => [s.id, s] as const))
  for (const s of righe) {
    const v = vecchia.get(s.id)
    if (v && /BLOCKED/.test(s.secchio) && !/BLOCKED/.test(v.secchio)) {
      void $.ui.toast(`✋ Ti aspetta: ${senzaDomande(s.titolo) || 'una chat'}`, { key: 'aspetta-' + s.id })
    }
  }
  await update($, elenco, vecchie => {
    const mappa = new Map(vecchie.map(s => [s.id, s] as const))
    for (const s of righe) mappa.set(s.id, unita(s, mappa.get(s.id)))

    return [...mappa.values()].sort((a, b) => b.creata.localeCompare(a.creata))
  })
}

// Lo stato si riscrive solo se il testo cambia (stesso motivo: niente ridisegni a vuoto).
async function scriviStato($: EngineInterface, testo: string): Promise<void> {
  if ((await read($, stato)) !== testo) await update($, stato, () => testo)
}

// `fai` su ogni elemento, `n` per volta; l'ordine dei risultati è quello della lista.
async function aGruppi<T, R>(lista: readonly T[], n: number, fai: (x: T) => Promise<R>): Promise<R[]> {
  const esiti: R[] = []
  for (let i = 0; i < lista.length; i += n) esiti.push(...(await Promise.all(lista.slice(i, i + n).map(fai))))

  return esiti
}

async function repoDalServer($: EngineInterface, id: string): Promise<string> {
  try {
    const g = await chiama($, 'get_session', { session_id: id })
    const fonte = (g?.session_context?.sources ?? []).find((x: any) => x?.git_repository?.url)
    const url = String(fonte?.git_repository?.url ?? '')

    return url ? (url.replace(/\.git$/, '').split('/').pop() ?? '') : ''
  } catch {
    return '' // si tiene '' nel negozio: non si richiede a ogni giro
  }
}

// Progetti delle sessioni senza icona: prima il negozio ('repo:' + id), poi il server per le prime REPO_PER_GIRO mai
// chieste. Risponde con le righe a cui il progetto è stato trovato.
async function progetti($: EngineInterface, nuove: readonly Sessione[]): Promise<Sessione[]> {
  const senza = nuove.filter(s => !s.progetto)
  const salvati = await aGruppi(senza, INSIEME_NEGOZIO, async s => (await $.store.get('repo:' + s.id)) as string | undefined)
  const daChiedere = senza.filter((_, i) => salvati[i] === undefined).slice(0, REPO_PER_GIRO)
  const chiesti = new Map<string, string>()
  await aGruppi(daChiedere, INSIEME, async s => {
    const repo = await repoDalServer($, s.id)
    await $.store.set('repo:' + s.id, repo)
    chiesti.set(s.id, repo)
  })
  const trovate: Sessione[] = []
  senza.forEach((s, i) => {
    s.progetto = salvati[i] ?? chiesti.get(s.id) ?? ''
    if (s.progetto) trovate.push(s)
  })

  return trovate
}

async function carica($: EngineInterface, tutte: boolean): Promise<void> {
  if (inCorso) return
  inCorso = true
  const complete = tutte || !tutteLette
  const nuove: Sessione[] = []
  let scritte = 0 // quante di `nuove` sono già nell'elenco
  const scriviLette = async () => {
    const pezzo = nuove.slice(scritte)
    scritte = nuove.length
    await unisci($, pezzo)
  }
  try {
    // Il giro veloce (solo la prima pagina) non scrive «Aggiorno…»: resta «Aggiornato …» finché cambia davvero.
    if (complete) await scriviStato($, 'Aggiorno…')
    let dopo: string | undefined
    // Con pagine piccole (guardia del kit): il giro veloce legge 5 pagine e si scrive ogni 25 pagine.
    const piccole = () => passo < 100
    const pagine = () => (complete ? Math.ceil((PAGINE_TUTTE * 100) / passo) : piccole() ? 5 : 1)
    for (let p = 0; p < pagine(); p++) {
      const args = (limit: number) => ({ limit, mine: true, ...(dopo ? { after_id: dopo } : {}) })
      let j: any
      try {
        j = await chiama($, 'list_sessions', args(passo))
      } catch (err) {
        const n = passoDaRifiuto(String((err as Error)?.message ?? err))
        if (!n) throw err
        passo = n
        j = await chiama($, 'list_sessions', args(passo))
      }
      const righe: any[] = Array.isArray(j?.data) ? j.data : []
      for (const r of righe) if (r?.id) nuove.push(daRiga(r))
      dopo = j?.last_id
      if (!j?.has_more || !dopo || righe.length === 0 || p === pagine() - 1) break
      // Altre pagine in arrivo: la prima si mostra subito, poi ogni SCRIVI_OGNI pagine.
      if (p % (piccole() ? 25 : SCRIVI_OGNI) === 0) {
        await scriviLette()
        await scriviStato($, VECCHIE)
      }
    }
    await scriviLette()

    // I progetti dopo la lista: non la fanno mai aspettare.
    await unisci($, await progetti($, nuove))
    if (complete) tutteLette = true
    const adesso = new Date(await $.clock.now())
    await scriviStato($, `Aggiornato ${quando(adesso.toISOString(), adesso)}`)
  } catch (err) {
    const perche = String((err as Error)?.message ?? err).slice(0, 160)
    // Quello che è già nel pannello resta; le pagine lette ma non ancora scritte si aggiungono.
    await scriviLette().catch(() => undefined)
    await scriviStato($, `Non riesco a leggere le sessioni: ${perche}`).catch(() => undefined)
  } finally {
    inCorso = false
  }
}

// Ora italiana senza Intl: ora legale dall'ultima domenica di marzo all'ultima di ottobre (01:00 UTC).
function ultimaDomenica(anno: number, mese: number): Date {
  const d = new Date(Date.UTC(anno, mese + 1, 0, 1))
  d.setUTCDate(d.getUTCDate() - d.getUTCDay())

  return d
}

function roma(d: Date): Date {
  const anno = d.getUTCFullYear()
  const legale = d >= ultimaDomenica(anno, 2) && d < ultimaDomenica(anno, 9)

  return new Date(d.getTime() + (legale ? 2 : 1) * 3_600_000)
}

const due = (n: number) => String(n).padStart(2, '0')
const giorno = (x: Date) => `${x.getUTCFullYear()}-${x.getUTCMonth()}-${x.getUTCDate()}`

function quando(iso: string, adesso: Date): string {
  const d = new Date(iso)
  if (Number.isNaN(d.getTime())) return ''
  const r = roma(d)
  const o = roma(adesso)
  const hm = `${due(r.getUTCHours())}:${due(r.getUTCMinutes())}`
  if (giorno(r) === giorno(o)) return `oggi ${hm}`
  if (giorno(r) === giorno(new Date(o.getTime() - 86_400_000))) return `ieri ${hm}`

  return `${due(r.getUTCDate())}/${due(r.getUTCMonth() + 1)} ${hm}`
}

// Fra quanto tempo dall'ultima novità: «adesso», «5 min fa», «2 ore fa», «ieri 18:02».
function fa(iso: string, adesso: Date): string {
  const d = new Date(iso)
  if (Number.isNaN(d.getTime())) return ''
  const min = Math.floor((adesso.getTime() - d.getTime()) / 60_000)
  if (min < 1) return 'adesso'
  if (min < 60) return `${min} min fa`
  if (min < 12 * 60) return `${Math.floor(min / 60)} ${min < 120 ? 'ora' : 'ore'} fa`

  return quando(iso, adesso)
}

type Stato = { chiave: 'errore' | 'aspetta' | 'lavora' | 'bloccata'; testo: string; colore: 'success' | 'warning' | 'error' }

// Lo stato del server prima (errore, aspetta te, lavora); il colore del titolo solo sull'ultima della catena.
function segno(s: Sessione, ultima: boolean): Stato | null {
  if (s.secchio.endsWith('FAILED')) return { chiave: 'errore', testo: '⚠ errore', colore: 'error' }
  if (s.secchio.endsWith('BLOCKED')) return { chiave: 'aspetta', testo: '✋ aspetta te', colore: 'warning' }
  if (s.secchio.endsWith('WORKING')) return { chiave: 'lavora', testo: '▶ lavora', colore: 'success' }
  const colore = ultima ? coloreDelTitolo(s.titolo) : ''
  if (colore === 'giallo') return { chiave: 'aspetta', testo: '✋ aspetta te', colore: 'warning' }
  if (colore === 'nero') return { chiave: 'bloccata', testo: '⛔ bloccata', colore: 'error' }

  return null
}

const IN_QUADRO = 8 // righe per gruppo del quadro

async function leggiSeGuardato($: EngineInterface): Promise<void> {
  try {
    if (await suPc($)) await carica($, false)
  } catch {
    // superfici non lette: si riprova al prossimo giro del timer
  }
}

// Si aggiorna SOLO la copia dell'utente (`~/.claude/skills/sessioni`, messa dallo script dell'ambiente): mai la cartella di
// un progetto (RVC ha il pannello nel suo repo: scriverci sporcherebbe il lavoro) né quella dei mod di una sessione.
async function radiceUtente($: EngineInterface): Promise<string> {
  const qui = String($.plugin.root ?? '').replace(/\/+$/, '')
  const casa = await $.env.get('HOME').catch(() => undefined)
  const case_ = [casa, '/root', '/home/claude'].filter((c): c is string => typeof c === 'string' && c.startsWith('/'))

  return case_.some(c => `${c.replace(/\/+$/, '')}/${CARTELLA}` === qui) ? qui : ''
}

async function controllaVersione($: EngineInterface): Promise<void> {
  try {
    const radice = await radiceUtente($)
    if (!radice) return
    const nuova = await aggiornaDaSolo(
      {
        scarica: async url => {
          const r = await $.http.fetch(url)

          return { ok: r.ok, text: r.text }
        },
        leggi: async percorso => ((await $.fs.exists(percorso)) ? String(await $.fs.read(percorso)) : null),
        scrivi: (percorso, testo) => $.fs.write(percorso, testo),
      },
      radice,
    )
    if (nuova) await update($, scaricata, () => nuova)
  } catch {
    // zitto: resta la versione che c'è, si riprova fra 6 ore o alla prossima chat
  }
}

export const register: Register = on => {
  on('session.start', async ($, e, next) => {
    await $.command.register({
      name: 'sessioni',
      description: 'Apre il pannello Sessioni: per ogni progetto le ultime in alto, poi tutte in fila',
    })
    if (await suPc($)) {
      void apri($)
      void carica($, true)
    }
    const salvate = await $.store.get('fissate')
    if (Array.isArray(salvate)) await update($, fissate, () => salvate.filter((x): x is string => typeof x === 'string'))
    void aggiornaDomanda($) // chat già avviata (motore ripartito): la domanda rimasta aperta si ritrova da qui
    $.clock.every(VELOCE_MS, () => void (async () => {
      if (await suPc($)) await carica($, false)
    })())
    // Mai dentro l'avvio né dentro un clic: su un timer, poi ogni 6 ore (una chat può restare aperta giorni).
    $.clock.after(0, () => void controllaVersione($))
    $.clock.every(OGNI_MS, () => void controllaVersione($))

    return next(e)
  })

  // Sul PC il pannello si apre da solo; sul telefono no (Mario: «non mi deve incasinare lo smartphone»).
  on('session.attach', async ($, e, next) => {
    if (e.surface === 'desktop') {
      void apri($)
      void carica($, false) // apri la chat sul PC → elenco di adesso
      void aggiornaDomanda($)
    }

    return next(e)
  })

  // Mario risponde (qui) o la chat finisce il turno: lo stato cambia adesso, non fra 15 secondi.
  on('prompt.submit', async ($, e, next) => {
    void leggiSeGuardato($)
    // La domanda si toglie nel momento in cui Mario scrive; un messaggio automatico si ricorda e non la toglie.
    try {
      if (scrittoDaMario(e)) await update($, domanda, () => NESSUNA)
      else if (!e.isMeta && DA_RICORDARE.has(e.origin.kind) && inizio(e.text)) await update($, automatici, l => [...l.filter(x => x !== inizio(e.text)), inizio(e.text)].slice(-TENUTI))
    } catch {
      // stato non scritto: a fine turno la chat si rilegge
    }

    return next(e)
  })

  on('turn.complete', async ($, e, next) => {
    void leggiSeGuardato($)
    if (e.agentId === undefined) void aggiornaDomanda($) // solo la chat, non i suoi aiutanti

    return next(e)
  })

  on('command.run', { command: 'sessioni' }, async $ => {
    await apri($)
    if (await suPc($)) void carica($, true)

    return { text: `Pannello Sessioni aperto · v${VERSIONE}.` }
  })

  on('ui.close', async ($, e, next) => {
    if (e.id === PANE) await update($, chiuso, () => true)

    return next(e)
  })

  on('ui.render', { component: 'AbovePrompt' }, async ($, e, next) => {
    if (e.surface !== 'desktop' || e.props.hasSurvey || !(await read($, chiuso))) return next(e)
    const { Box, Button } = $.ui.resolve(e)

    return (
      <Box>
        <Button key="apri-sessioni" label="📋 Apri Sessioni" onPress={() => void apri($)} />
      </Box>
    )
  })

  on('ui.render', { component: 'Pane', requestId: PANE }, async ($, e) => {
    const { Box, Text, Button, Link, Select, Input } = $.ui.resolve(e)
    if (e.surface === 'mobile') {
      return <Text dimColor>Il pannello «Sessioni» si usa dal PC.</Text>
    }

    const tutte = await read($, elenco)
    const adesso = new Date(await $.clock.now())
    const gruppi = new Map<string, Sessione[]>()
    for (const s of tutte) {
      const g = nomeProgetto(s.progetto)
      const lista = gruppi.get(g) ?? []
      lista.push(s)
      gruppi.set(g, lista)
    }
    const nomi = [
      ...ORDINE.filter(o => gruppi.has(o)),
      ...[...gruppi.keys()].filter(k => !ORDINE.includes(k) && k !== ALTRE).sort(),
      ...(gruppi.has(ALTRE) ? [ALTRE] : []),
    ]
    // Quadro di tutti i progetti: l'ultima sessione di ogni catena (le altre una per una), divise per stato.
    const capi = new Set<string>()
    const ultimeTutte: Sessione[] = []
    for (const s of tutte) {
      const k = nomeProgetto(s.progetto) + '|' + (catenaKit(s.titolo) ?? s.id)
      if (!capi.has(k)) {
        capi.add(k)
        ultimeTutte.push(s)
      }
    }
    const ultimaDi = new Set(ultimeTutte.map(s => s.id))
    // «Lavora» da tutte (il server lo sa adesso). Aspetta ed errore solo dall'ultima della catena: la vecchia ha passato
    // le domande alla nuova (foto di Mario 30/11 13:47: «Aspettano te: 55» con Gameplay 8 e 9 mentre la 10 lavora).
    // Sessioni fuori dalle catene del kit ed errori: solo se toccate nelle ultime 48 ore (sennò un «⛔» del 22/11 per sempre).
    const nelQuadro = (s: Sessione): 'aspetta' | 'lavora' | 'errore' | null => {
      const ultima = ultimaDi.has(s.id)
      const st = segno(s, ultima)
      if (st?.chiave === 'lavora') return 'lavora'
      if (!ultima) return null
      const recente = adesso.getTime() - Date.parse(s.aggiornata) < 48 * 3_600_000
      if (!recente && !catenaKit(s.titolo)) return null
      if (st?.chiave === 'aspetta') return 'aspetta'
      if (st) return recente ? 'errore' : null
      if (domande(s.titolo) > 0) return 'aspetta'

      return null
    }
    const aspettano = tutte.filter(s => nelQuadro(s) === 'aspetta')
    const lavorano = tutte.filter(s => nelQuadro(s) === 'lavora')
    const errori = tutte.filter(s => nelQuadro(s) === 'errore')

    const v = await read($, vista)
    const scelto = gruppi.has(v.progetto) ? v.progetto : (nomi[0] ?? '')
    const parola = (await read($, cerca)).trim().toLowerCase()
    const mostraChiuse = await read($, conChiuse)
    const fisse = await read($, fissate)
    // Con una parola cercata: tutte le chat di tutti i progetti che la hanno nel titolo.
    const base = parola ? tutte.filter(s => s.titolo.toLowerCase().includes(parola)) : (gruppi.get(scelto) ?? [])
    const quanteChiuse = base.filter(s => chiusa(s.titolo)).length
    const lista = mostraChiuse ? base : base.filter(s => !chiusa(s.titolo))
    const fissateOra = fisse.map(id => tutte.find(s => s.id === id)).filter((s): s is Sessione => !!s)

    const viste = new Set<string>()
    const ultime: Sessione[] = []
    for (const s of lista) {
      const k = catenaKit(s.titolo) ?? s.id
      if (!viste.has(k)) {
        viste.add(k)
        ultime.push(s)
      }
    }
    // Il ❓ solo sull'ultima della catena: nelle vecchie la domanda è vecchia (Mario 30/11: «non le domande vecchie»).
    const nuove = new Set(ultime.map(s => s.id))
    // Tasti delle catene, dalla più attiva di recente; le sessioni senza «Nome numero» nel titolo stanno solo in «Tutte».
    const conti = new Map<string, number>()
    for (const s of lista) {
      const c = catenaKit(s.titolo)
      if (c) conti.set(c, (conti.get(c) ?? 0) + 1)
    }
    const nomiCatene = parola ? [] : ultime.map(s => catenaKit(s.titolo)).filter((c): c is string => !!c && conti.has(c))
    const stessoProgetto = scelto === v.progetto
    const sceltaCatena = stessoProgetto && conti.has(v.catena) ? v.catena : ''
    const mostrate = sceltaCatena ? lista.filter(s => catenaKit(s.titolo) === sceltaCatena) : lista
    const inCima = sceltaCatena || parola ? [] : ultime.slice(0, IN_CIMA)
    const righe = Math.max(8, (e.viewport?.rows ?? 32) - inCima.length - 12)
    const pagine = Math.max(1, Math.ceil(mostrate.length / righe))
    const p = stessoProgetto ? Math.min(v.pagina, pagine - 1) : 0
    const pezzo = mostrate.slice(p * righe, (p + 1) * righe)
    const testoStato = await read($, stato)
    const arrivata = await read($, scaricata)
    const chiesta = await read($, domanda)

    const riga = (s: Sessione, prima: string) => {
      const seg = segno(s, nuove.has(s.id))
      const q = nuove.has(s.id) ? domande(s.titolo) : 0

      return (
        <Box key={prima + s.id} flexDirection="row" gap={1}>
          <Text dimColor tabular>
            {quando(s.creata, adesso)}
          </Text>
          <Link href={`https://claude.ai/code/${s.id}`} label={senzaDomande(s.titolo) || '(senza titolo)'} />
          {seg && <Text color={seg.colore}>{seg.testo}</Text>}
          {q > 0 && <Text color="warning">{`❓ ${q} ${q === 1 ? 'domanda' : 'domande'}`}</Text>}
          <Button
            key={'f-' + prima + s.id}
            label={fisse.includes(s.id) ? '✕' : '📌'}
            plain
            onPress={() => void fissa($, s.id)}
          />
        </Box>
      )
    }

    // Riga del quadro: prima lo stato, poi il titolo e da quanto; sotto, in piccolo, cosa chiede o cosa fa.
    const rigaQuadro = (s: Sessione, prima: string) => {
      const seg = segno(s, ultimaDi.has(s.id))
      const q = ultimaDi.has(s.id) ? domande(s.titolo) : 0
      const sotto = s.chiede || s.cosa

      return (
        <Box key={prima + s.id} flexDirection="column">
          <Box flexDirection="row" flexWrap="wrap" gap={1}>
            {seg && <Text color={seg.colore} weight="semibold">{seg.testo}</Text>}
            {q > 0 && <Text color="warning" weight="semibold">{`❓ ${q} ${q === 1 ? 'domanda' : 'domande'}`}</Text>}
            <Link href={`https://claude.ai/code/${s.id}`} label={senzaDomande(s.titolo) || '(senza titolo)'} />
            <Text dimColor>{fa(s.aggiornata, adesso)}</Text>
          </Box>
          {sotto ? (
            <Text dimColor size="footnote" maxLines={2}>
              {`   ${sotto}`}
            </Text>
          ) : null}
        </Box>
      )
    }
    const gruppo = (titolo: string, colore: 'success' | 'warning' | 'error', lista: Sessione[], chiave: string, vuoto: string) => (
      <Box key={chiave} flexDirection="column">
        <Text color={colore} weight="bold">{`${titolo}: ${lista.length}`}</Text>
        {lista.length === 0 ? <Text dimColor>{vuoto}</Text> : lista.slice(0, IN_QUADRO).map(s => rigaQuadro(s, chiave))}
        {lista.length > IN_QUADRO ? <Text dimColor>{`… e altre ${lista.length - IN_QUADRO}`}</Text> : null}
      </Box>
    )

    return (
      <Box flexDirection="column" gap={1}>
        {chiesta.id !== '' && (
          <Box key="domanda" flexDirection="column">
            <Text color="warning" size="heading" weight="bold">
              {chiesta.quante > 1 ? `❓ Questa chat ti chiede · ${chiesta.quante} domande` : '❓ Questa chat ti chiede'}
            </Text>
            {chiesta.testo.split('\n').map((riga, i) => (
              <Text key={`d-${i}`}>{riga || ' '}</Text>
            ))}
          </Box>
        )}
        <Box flexDirection="column" gap={1}>
          <Text size="heading" weight="bold">Quadro di tutti i progetti</Text>
          {gruppo('✋ Aspettano te', 'warning', aspettano, 'qa-', 'Nessuna chat ti aspetta.')}
          {gruppo('▶ Lavorano adesso', 'success', lavorano, 'ql-', 'Nessuna chat sta lavorando.')}
          {errori.length > 0 ? gruppo('⚠ Errori o bloccate', 'error', errori, 'qe-', '') : null}
        </Box>
        <Text size="heading" weight="bold">Per progetto</Text>
        <Box flexDirection="row" flexWrap="wrap" gap={1}>
          {nomi.map(n => (
            <Button
              key={'p-' + n}
              label={`${n} · ${gruppi.get(n)?.length ?? 0}`}
              variant={n === scelto ? 'primary' : 'secondary'}
              onPress={() => update($, vista, () => ({ progetto: n, catena: '', pagina: 0 }))}
            />
          ))}
          {/* C560 (Colonna 6, 30/11): il clic aspettava la lettura intera e il motore lo saltava (oltre 10 s, «ui.press hook
              skipped»). La lettura parte su un timer (guida dei mod: il lavoro lungo va su `$.clock`), il clic finisce subito. */}
          <Button key="aggiorna" label="⟳ Aggiorna" plain onPress={() => { $.clock.after(0, () => void carica($, true)) }} />
        </Box>
        {nomiCatene.length > 1 && (
          <Box flexDirection="row" flexWrap="wrap" gap={1}>
            <Button
              key="c-tutte"
              label={`Tutte · ${lista.length}`}
              variant={sceltaCatena === '' ? 'primary' : 'secondary'}
              onPress={() => update($, vista, () => ({ progetto: scelto, catena: '', pagina: 0 }))}
            />
            {nomiCatene.slice(0, CATENE_TASTI).map(c => (
              <Button
                key={'c-' + c}
                label={`${c} · ${conti.get(c)}`}
                variant={c === sceltaCatena ? 'primary' : 'secondary'}
                onPress={() => update($, vista, () => ({ progetto: scelto, catena: c, pagina: 0 }))}
              />
            ))}
            {nomiCatene.length > CATENE_TASTI && (
              <Select
                key="c-altre"
                label="Altre catene"
                value={nomiCatene.slice(CATENE_TASTI).includes(sceltaCatena) ? sceltaCatena : ''}
                options={[
                  { value: '', label: `scegli (${nomiCatene.length - CATENE_TASTI})` },
                  ...[...nomiCatene.slice(CATENE_TASTI)].sort((a, b) => a.localeCompare(b)).map(c => ({ value: c, label: `${c} · ${conti.get(c)}` })),
                ]}
                onSelect={c => void update($, vista, () => ({ progetto: scelto, catena: c, pagina: 0 }))}
              />
            )}
          </Box>
        )}
        <Box flexDirection="row" flexWrap="wrap" gap={1} alignItems="center">
          <Input
            key="cerca"
            placeholder="🔍 Cerca nei titoli…"
            value={parola}
            submitLabel="cerca"
            onInput={t => void update($, cerca, () => t)}
            onSubmit={t => void update($, cerca, () => t)}
          />
          {parola ? <Button key="cerca-via" label="✕ Togli ricerca" plain onPress={() => void update($, cerca, () => '')} /> : null}
          {quanteChiuse > 0 || mostraChiuse ? (
            <Button
              key="chiuse"
              label={mostraChiuse ? 'Nascondi chiuse' : `Mostra chiuse · ${quanteChiuse}`}
              plain
              onPress={() => void update($, conChiuse, x => !x)}
            />
          ) : null}
        </Box>
        {fissateOra.length > 0 && (
          <Box flexDirection="column">
            <Text weight="semibold">📌 Fissate</Text>
            {fissateOra.map(s => riga(s, 'p-'))}
          </Box>
        )}
        <Text dimColor size="footnote">
          {testoStato || 'Carico…'} · {tutte.length} sessioni in tutto
        </Text>
        {lista.length === 0 && <Text dimColor>Nessuna sessione ancora.</Text>}
        {inCima.length > 0 && (
          <Box flexDirection="column">
            <Text weight="semibold">In cima: l'ultima di ogni catena</Text>
            {inCima.map(s => riga(s, 'u-'))}
          </Box>
        )}
        {mostrate.length > 0 && (
          <Box flexDirection="column">
            <Text weight="semibold">
              {parola ? `Cerca «${parola}»: ${mostrate.length}` : sceltaCatena ? `${sceltaCatena}, dalla più nuova` : 'Tutte, dalla più nuova'}
            </Text>
            {pezzo.flatMap((s, i) => {
              const g = periodo(s.creata, adesso)
              const titoletto = i === 0 || periodo(pezzo[i - 1]!.creata, adesso) !== g
              return titoletto
                ? [<Text key={'g-' + s.id} dimColor weight="semibold">{`— ${g} —`}</Text>, riga(s, 't-')]
                : [riga(s, 't-')]
            })}
          </Box>
        )}
        {pagine > 1 && (
          <Box flexDirection="row" gap={1} alignItems="center">
            <Button
              key="piu-nuove"
              label="◀ Più nuove"
              plain
              onPress={() => update($, vista, () => ({ progetto: scelto, catena: sceltaCatena, pagina: Math.max(0, p - 1) }))}
            />
            <Text dimColor>
              pagina {p + 1} di {pagine}
            </Text>
            <Button
              key="piu-vecchie"
              label="Più vecchie ▶"
              plain
              onPress={() => update($, vista, () => ({ progetto: scelto, catena: sceltaCatena, pagina: Math.min(pagine - 1, p + 1) }))}
            />
          </Box>
        )}
        {/* Serve a vedere se la versione nuova è arrivata senza rincollare lo script (C560). */}
        <Text dimColor size="footnote">
          {`Sessioni v${VERSIONE}${arrivata && arrivata !== VERSIONE ? ` · v${arrivata} scaricata, parte fra poco` : ''}`}
        </Text>
      </Box>
    )
  })
}
