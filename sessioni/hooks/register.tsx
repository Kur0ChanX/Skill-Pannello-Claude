// Pannello «Sessioni» (Colonna 1, Mario 30/11/2026): la colonna di sinistra dell'app mette ogni
// sessione nuova DENTRO quella che l'ha aperta, quindi l'ultima resta nascosta. Qui, per ogni
// progetto: in cima l'ultima sessione di ogni catena, sotto tutte in fila dalla più nuova.
// Le vecchie restano tutte (Mario: «non voglio archiviarle»). Sul telefono non si apre da solo.
import { atom, read, update } from 'claude-code'
import type { EngineInterface, Register } from 'claude-code'

import { corsie, giaInCorsia, risposta, scelte, type Riga as RigaCorsia } from './corsie'
import { C, disegna, nomeCorto, type Casella } from './disegno'
import { rispondi, type Voce } from './elenco'
import type { Comune, Cosa, Domanda, Foto, Memoria, RigaFoto, Scheda, Sessione, Sezioni, Tipo } from '../types'

const PANE = 'sessioni'
const TITOLO = 'Sessioni'
const MCP = 'claude-code-remote'
const PAGINE_TUTTE = 20 // 100 sessioni a pagina: al massimo 2000
// Mario 30/11 13:30: «deve aggiornarsi sempre; se risponde a una domanda si deve aggiornare». Zero token:
// le letture vanno al server, il modello non c'entra (gli hook del progetto le saltano: «toolu_plugin_», C560).
// Mario 30/11 16:24: sul telefono il pannello non serve («così come adesso, come era prima»): le letture partono SOLO con
// l'app del PC collegata a questa chat. Senza, niente: né all'avvio, né sul timer, né a ogni messaggio.
const VELOCE_MS = 15_000 // app del PC collegata a questa chat (pannello davanti): la prima pagina ogni 15 secondi
const REPO_PER_GIRO = 25 // sessioni senza icona: progetto letto dal server, poche per volta

// Cambiare il segno quando cambiano i campi di Sessione: scarta l'elenco salvato prima.
const elenco = atom({ plugin: 'sessioni', key: 'elenco' } as const, [] as Sessione[], {
  shape: 'sessioni-4', // 0.14.0: le archiviate nel secchio (prima: 3, campo `padre`)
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
// v0.6.0 «Da fare per te» (Mario 02/12 sera: «mi perdo domande, passi a mano, permessi… la chat si ferma, io mi
// dimentico e nascono problemi»; «1-1, 2-1, 3-1»; «mettimi dei filtri: urgenza, priorità, progetti»).
const cose = atom({ plugin: 'sessioni', key: 'cose' } as const, {} as Record<string, { agg: string; letta: string; cose: Cosa[] }>, { shape: 'cose-2' }) // 2: titoli presi dalla domanda vera
// v0.6.5: il progetto non sta più qui (un solo selettore, `vista.progetto`); un valore vecchio salvato non si legge più.
const fatte = atom({ plugin: 'sessioni', key: 'fatte' } as const, [] as string[])
// v0.6.4: la chat (riga) aperta con «▾ leggi»; prima era la cosa. Un valore vecchio non trova nessuna riga: tutte chiuse.
const aperta = atom({ plugin: 'sessioni', key: 'aperta' } as const, '')
// C20: la casella aperta in fondo («Da provare», «Più tardi», «Fatte», «Forse perse»), la riga con le scelte di «Più tardi» e
// l'ultima risposta copiata («chiave|numero»).
const casellaAperta = atom({ plugin: 'sessioni', key: 'casellaAperta' } as const, '' as Casella | '')
const copiata = atom({ plugin: 'sessioni', key: 'copiata' } as const, '')
const dettagli = atom({ plugin: 'sessioni', key: 'dettagli' } as const, {} as Record<string, string>)
// v0.6.4 (pezzo 2 del piano, regole dei professionisti): recenti/tutte, cassetti, «Una alla volta», «⏰ più tardi».
const scheda = atom({ plugin: 'sessioni', key: 'scheda' } as const, { periodo: 'recenti', cassetto: '', una: false, salta: [], rimanda: '' } as Scheda)
const rinvii = atom({ plugin: 'sessioni', key: 'rinvii' } as const, {} as Record<string, string>)
// v0.6.5 (pezzo 3): sezioni chiuse con un clic sul titolo («fare», «lavorano», «chat») e «mostra tutte» di «Da fare».
const sezioni = atom({ plugin: 'sessioni', key: 'sezioni' } as const, { chiuse: [], lunga: false } as Sezioni)
// v0.6.6 «🕳 Forse perse»: chat vecchia (superata) → le cose del suo ultimo messaggio ([] = niente). Copia nel negozio,
// una chiave per chat: «persa:<id>».
const perse = atom({ plugin: 'sessioni', key: 'perse' } as const, {} as Record<string, Cosa[]>)
// v0.8.0 (pezzo 5): come va la memoria comune (il quaderno della pagina). '' = non ancora saputo, 'ok' = ha risposto,
// 'spento' = rifiutato o 3 errori di fila: la colonna lavora solo col negozio di questa chat, come prima.
const comune = atom({ plugin: 'sessioni', key: 'comune' } as const, '' as Comune)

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
// I segni possono stare anche in mezzo: «❓ **DOMANDE**», «⚠️ **Aspettano te: 2**», «🛑 **DOMANDA B7 · …».
// C20: il numero di una domanda oggi è il codice della sua scheda («DOMANDA B412»); vale ancora «DOMANDA 2».
const NUMERO_DOMANDA = '(?:[A-Z]{1,2}\\d{1,4}|\\d{1,2})(?![\\p{L}\\d])'
const TITOLO_DOMANDE = new RegExp(`^${SEGNI}❓\\uFE0F?${SEGNI}DOMAND[AE]`, 'u')
const PRIMA_DOMANDA = new RegExp(`^${SEGNI}(?:🛑${SEGNI})?DOMANDA\\s+(?:1(?!\\d)|[A-Z]{1,2}\\d)`, 'u')
const UNA_DOMANDA = new RegExp(`^${SEGNI}(?:(?:🛑|❓|❗)\\uFE0F?${SEGNI})*DOMANDA\\s+(${NUMERO_DOMANDA})`, 'u')
// Dove finisce il blocco delle domande: la riga di stacco del kit («───») o il titolo di un altro blocco fisso.
const FINE_BLOCCO = new RegExp(
  `^${SEGNI}(?:[─━—-]{3,}\\s*$|⚙|(?:✅|💡|👉|🔎|⚠)\\uFE0F?${SEGNI}(?:FATTO|PARERE|DA FARE|DA PROVARE|ATTENZIONE|Aspettano))`,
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
  const pulito = testo.replace(/DOMANDA\s+[A-Z]{0,2}\d+/gu, ' ')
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
// motore li ricarica senza chiudere la chat (provato il 30/11: 0,25 secondi; l'hook del kit `riquadro-sessioni.py` dice il
// contrario, E586 di RVC: da riprovare). Zero token: sono letture di file, senza modello.
// Stessa cifra di `plugin.json` e di `pubblicata.json` (lo controlla `tools/test-pubblicata.py`, prima di unire su `main`). È il numero in fondo al pannello: lo
// scrive il codice che GIRA, quindi «v0.5.0» sullo schermo vuol dire che il codice nuovo è partito davvero.
export const VERSIONE = '0.13.0'
// v0.5.2 (02/12/2026): la fonte è un repo PUBBLICO col solo pannello, quindi si legge senza nessuna chiave (Regola n.2).
// Prima era il ramo privato di RVC: senza chiave rispondeva 404 e nelle chat il pannello non si aggiornava mai.
// v0.11.2: il repo pubblico del kit; quello di prima diventa privato e risponderebbe 404 per sempre.
const FONTE = 'https://raw.githubusercontent.com/Kur0ChanX/kit-ynoy'
const RAMO = 'main'
const CARTELLA_FONTE = 'sessioni' // dove sta il pannello dentro la fonte
const CARTELLA = '.claude/skills/sessioni' // dove sta la copia dell'utente, sotto la sua casa
const MANIFESTO = '.claude-plugin/plugin.json'
const MODULO = 'hooks/register.tsx'
const OGNI_MS = 60 * 60 * 1000 // oltre all'avvio di ogni chat e a «⟳ Aggiorna»: ogni ora (v0.6.5; prima 6 ore)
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

// Colore di ogni progetto sul suo tasto (Mario 02/12 sera: uno per progetto, «e così via»). I tasti dell'app non hanno colori propri: un quadratino colorato davanti al nome.
// Il beige non esiste fra i quadratini: il più vicino è il giallo.
const COLORI: Record<string, string> = { rvc: '🟩', prontiintavola: '🟨', disneylandparisguida: '🟦', jonaordini: '🟫' }
const ALTRI_COLORI = ['🟪', '🟧', '🟥', '⬜']
export function colore(progetto: string): string {
  const n = norma(progetto)
  if (COLORI[n]) return COLORI[n]!
  if (progetto === ALTRE || !n) return '⬛'
  let h = 0
  for (const c of n) h = (h * 31 + c.charCodeAt(0)) >>> 0

  return ALTRI_COLORI[h % ALTRI_COLORI.length]!
}

// C20: a ogni disegno il pannello rifaceva gli stessi conti su 2000 titoli (200 ms). Un titolo dà sempre la stessa
// risposta: si calcola una volta e si ricorda.
function ricorda<R>(f: (testo: string) => R): (testo: string) => R {
  let note = new Map<string, R>()

  return testo => {
    if (note.has(testo)) return note.get(testo)!
    if (note.size >= 8000) note = new Map()
    const r = f(testo)
    note.set(testo, r)

    return r
  }
}

const nomeProgetto = ricorda((p: string): string => {
  if (!p) return ALTRE
  const n = norma(p)

  return ORDINE.find(o => norma(o) === n) ?? p
})

function progettoDaTitolo(titolo: string): string {
  for (const pezzo of titolo.trim().split(/\s+/).slice(0, 3)) {
    const icona = ICONE[pezzo.replace(/️/g, '')]
    if (icona) return icona
  }

  return ''
}

// «❓N» nel titolo (kit: domande di QUELLA sessione ancora aperte, mai un promemoria).
const DOMANDE = /\s*❓\uFE0F?\s*(\d*)/u

const domande = ricorda((titolo: string): number => {
  const m = titolo.match(DOMANDE)

  return m ? Number(m[1] || 1) : 0
})

const senzaDomande = (titolo: string) => titolo.replace(DOMANDE, '')

// Chat finite: «✓ CHIUSA …», «✗ DOPPIONE · non usare», «… · si può cancellare».
export const chiusa = ricorda((titolo: string): boolean =>
  /^\s*[✓✔✗✘]|\bCHIUSA\b|DOPPIONE|non usare|si può cancellare/iu.test(titolo))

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
const catenaKit = ricorda((titolo: string): string | null => (progettoDaTitolo(titolo) ? catena(titolo) : null))

// Colore del titolo (kit, «## Catene» di docs/CHI-FA-COSA.md): verde lavora · giallo aspetta Mario · rosso chiusa · nero bloccata.
const GIALLI = ['🟡', '🟨', '📒', '✴', '💛']
const NERI = ['⚫', '⬛', '📓', '✖', '🖤']

// C20: il colore sta fra i segni prima del nome («🛎️ 🟡 Main r52»), non per forza primo: guardando solo il primo, con i
// titoli di oggi nessuna chat risultava gialla.
export const coloreDelTitolo = ricorda((titolo: string): 'giallo' | 'nero' | '' => {
  for (const pezzo of titolo.trim().split(/\s+/).slice(0, 3)) {
    if (/\p{L}/u.test(pezzo)) break
    const segno = pezzo.replace(/\uFE0F/g, '')
    if (GIALLI.includes(segno)) return 'giallo'
    if (NERI.includes(segno)) return 'nero'
  }

  return ''
})

// v0.5.5 (foto di Mario 02/12 20:50: 80 tasti «giro», «al», «di»…): il «Nome numero» vale solo all'inizio del titolo,
// dopo le icone; prima si prendeva in qualunque punto («… giro 3, GitHub» → catena «giro»).
// C20: vale anche «Nome r43» del kit di oggi, col nome fino a 4 parole («Casa del Kit r43»): senza, una chat rimpiazzata
// (cambio account, chat morta) restava accanto a quella nuova con le stesse domande.
const NOME_VERSIONE = /^(\p{L}[\p{L}'’]*(?:\s+\p{L}[\p{L}'’]*){0,3}?)\s+r(\d+)(?![\p{L}\d/.,:])/u
const NOME_NUMERO = /^(\p{L}[\p{L}'’]*)\s+(\d+)(?![\d/.,:])/u
export const nomeENumero = ricorda((titolo: string): { nome: string; n: number } | null => {
  const t = titolo.replace(/^[^\p{L}]*/u, '')
  const m = NOME_VERSIONE.exec(t) ?? NOME_NUMERO.exec(t)

  return m ? { nome: m[1]!, n: Number(m[2]) } : null
})
const catena = (titolo: string): string | null => nomeENumero(titolo)?.nome ?? null

// Il server risponde con del testo attorno al JSON: prendo il primo oggetto intero.
function primoJson(testo: string): any {
  return jsonDa(testo, testo.indexOf('{"ccr"') >= 0 ? testo.indexOf('{"ccr"') : testo.indexOf('{'))
}

// v0.8.0: il primo oggetto JSON intero che comincia alla posizione `i` (anche per il testo del quaderno).
function jsonDa(testo: string, i: number): any {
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
// chat che parlano italiano («Searching work items more loosely in to-do lists», Principale 188);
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

const archiviata = (r: any): boolean => /ARCHIVED/.test(String(r?.session_status ?? ''))
// Finita: chiusa dal titolo o archiviata da Mario. Mai fra le cose da fare, mai nel quadro; nell'elenco sta con le chiuse.
const finita = (s: Sessione): boolean => /ARCHIVED/.test(s.secchio) || chiusa(s.titolo)

export function daRiga(r: any): Sessione {
  const titolo = String(r?.title ?? '')
  const dopoTurno = r?.post_turn_summary ?? {}
  const richiesta = typeof dopoTurno.needs_action === 'string' ? dopoTurno.needs_action.trim() : ''
  // C560 (Colonna 6, 30/11): anche «cosa chiede» segue la lingua del ragionamento della chat (prova della Colonna 5).
  // In inglese non si nasconde: dice che la chat aspetta Mario. Al suo posto una frase fissa in italiano.
  // v0.6.3: un permesso chiesto in inglese («Approve …», «Allow …») resta un permesso: frase fissa che comincia con «Approva».
  const chiede = richiesta && inglese(richiesta)
    ? (CHIEDE_PERMESSO.test(richiesta) ? 'Approva il permesso che ti chiede: apri la chat.' : 'Ti chiede una cosa: apri la chat.')
    : richiesta
  const frasi = [r?.task_summary, dopoTurno.recent_action].map(f => (typeof f === 'string' ? f.trim() : ''))

  return {
    id: String(r?.id ?? ''),
    titolo,
    creata: String(r?.created_at ?? ''),
    aggiornata: String(r?.updated_at ?? ''),
    // Mario 22/12 19:1x: «mi apre chat anche archiviate»: lo stato «archiviata» sta a parte dal secchio (che resta «COMPLETED»).
    secchio: archiviata(r) ? 'SESSION_STATUS_BUCKET_ARCHIVED' : String(r?.status_bucket ?? ''),
    progetto: progettoDaTitolo(titolo),
    // Cosa sta facendo (riassunto del server, solo se in italiano) e, se c'è, cosa chiede a Mario dopo l'ultimo turno.
    cosa: frasi.find(f => f && !inglese(f)) ?? '',
    chiede,
    padre: String(r?.parent_session_id ?? ''),
  }
}

// v0.5.4 (Mario 02/12, Principale 150): nei progetti col kit la guardia del progetto (E23) rifiuta
// `list_sessions` con più di 4 righe («Guardia: list_sessions solo con limit 4 o meno»). Allora la colonna chiede quante
// ne dice la guardia, pagina dopo pagina, e se lo ricorda fino al ricarico. Zero token: il modello non c'entra.
let passo = 100
export function passoDaRifiuto(messaggio: string): number {
  const m = /limit\D{0,12}(\d{1,2})(?!\d)/i.exec(messaggio)
  const n = m ? Number(m[1]) : 0

  return n >= 1 && n < passo ? n : 0
}
// Nelle prove riparte tutto quello che il modulo ricorda fra una chat e l'altra (v0.6.4: anche i fumetti già dati).
export const azzeraPasso = (): void => {
  passo = 100
  urgentiViste = null
  chatViste = new Set()
  giroPerse = -Infinity
  passataAlle = -Infinity
  perseNelNegozio = new Set()
  tutteLette = false
  salvatoAlle = -Infinity
  salvaInAttesa = false
  // v0.8.0: memoria comune e fotografia (si riprova a ogni avvio)
  quadernoSpento = false
  // v0.10.0: le schede della pagina (si riprova a ogni avvio)
  schedeSpente = false
  schedeAlle = -Infinity
  schedeInCorso = false
  erroriDiFila = 0
  fila = Promise.resolve()
  clicInAttesa = []
  memoriaInFila = false
  fotoAlle = -Infinity
  fotoScritta = ''
  fotoVersione = null
  fotoInFila = false
  leggeroAlle = -Infinity
  questaCoda = null
}

// 📌: aggiunge o toglie una chat dalle fissate, nel negozio di questa chat; v0.8.0: poi, su un timer, nella memoria
// comune (così vale in tutte le chat). Al massimo 40 (prima 20): come nella memoria comune.
async function fissa($: EngineInterface, id: string): Promise<void> {
  const giaFissata = (await read($, fissate)).includes(id)
  await update($, fissate, l => (l.includes(id) ? l.filter(x => x !== id) : [id, ...l].slice(0, 40)))
  await $.store.set('fissate', await read($, fissate))
  mandaMemoria($, [{ k: id, cosa: giaFissata ? 'sfissa' : 'fissa', alle: new Date(await $.clock.now()).toISOString() }])
}


// ── «Da fare per te» (v0.6.0) ──
// Ordine di urgenza deciso con Mario (02/12, DOMANDA 1 «1»): prima quello che FERMA la chat.
const URGENZA: Record<Tipo, number> = { permesso: 0, decisiva: 1, domanda: 2, passo: 3, controllo: 4 }
const ICONA: Record<Tipo, string> = { permesso: '🔐', decisiva: '🛑', domanda: '❓', passo: '👉', controllo: '🔎' }
const OGNI_COSE_MS = 5 * 60_000 // lettura delle cose da fare: ogni 5 minuti
const PAGINE_EVENTI = 6 // pagine da 100 eventi lette a ritroso per trovare l'ultimo messaggio della chat
// Mario 02/12 21:2x: «anche le domande vecchie, non solo le nuove, sennò sono perse»: un anno intero (le chiuse no).
const GIORNI_COSE = 365
const TETTO_TESTO = 3000

const testa = (r: string) => r.replace(/[#>*_`]+/gu, '').trimStart()
// v0.6.3 (punto 6): la parola «permesso» in mezzo alla frase non basta più (falsi 🔐: «scegli la modalità che chiede il
// permesso»). Sonda del 02/12: negli eventi delle chat ferme non c'è una richiesta di permesso riconoscibile (vedi il
// piano), quindi vale la regola di riserva: 🔐 solo se la chat è ferma e «cosa chiede» COMINCIA con la richiesta.
const CHIEDE_PERMESSO = /^[\s"'«*_`>#-]*(?:approva|consenti|autorizza|dai\s+(?:il\s+|un\s+)?permess|approve|allow|authori[sz]e|grant|give\s+(?:the\s+|a\s+)?permission)/iu
const RILEGGI_MS = 30 * 60_000 // v0.6.3 (punto 4): anche senza novità, una chat da fare si rilegge ogni 30 minuti

// `msg` e `quando`: il messaggio da cui viene il pezzo, se non è quello del testo letto (domande coi tasti dell'app).
type Pezzo = { tipo: Tipo; titolo: string; testo: string; rif: string; msg?: string; quando?: string; riserva?: boolean }

// Prima riga utile di un blocco, senza segni di Markdown né «A cosa serve».
// «[📌 Bacheca](https://…)» → «📌 Bacheca»: nel pannello e nella pagina un indirizzo in mezzo al testo è solo rumore.
export const senzaLink = (t: string): string => t.replace(/\[([^\]]*)\]\((?:https?:\/\/|#)[^)\s]*\)/g, '$1')
const RIASSUNTO = /^(?:poi\s+altr[ei]\s+\d+|e\s+altr[ei]\s+\d+|(?:🔎\s*)?Da provare:\s*\d+)/iu

// Un passo che comincia con «Qui, dal telefono, scrivi:» non dice niente da solo: vale il suo «A cosa serve».
function titoloPasso(righe: readonly string[]): string {
  const prima = primaRiga(righe)
  if (!prima.endsWith(':')) return prima
  const serve = righe.map(r => /^A cosa serve\s*:\s*(.+)$/iu.exec(r.replace(/[*_`>#]/g, '').trim())?.[1]).find(Boolean)

  return serve ? (serve[0]!.toUpperCase() + serve.slice(1)).slice(0, 160) : prima
}

function primaRiga(righe: readonly string[]): string {
  for (const r of righe) {
    const t = senzaLink(r).replace(/[*_`>#]/g, '').replace(/^\s*(?:\d+[.)]|[-•·])\s*/u, '').trim()
    if (t && !/^A cosa serve/i.test(t)) return t.slice(0, 160)
  }

  return ''
}

// Una riga di «⚠️ Aspettano te»: chat, codice e frase stanno in ordine diverso da un kit all'altro («Principale 27 · …»,
// «B25 · dal 16/12 · 🟡 Principale r27 · C9», «18/12 · 🛑 · Casa del Kit r3 · B345 · dove gira il robot»).
export function voceElenco(voce: string): { rif: string; codice: string; titolo: string } {
  let rif = ''
  let codice = ''
  const resto: string[] = []
  for (const p of voce.split(/\s+·\s+/u).map(x => x.trim())) {
    const nudo = p.replace(/^[^\p{L}\p{N}«"(]+/u, '')
    if (nudo === '' || /^(?:dal\s+)?\d{1,2}\/\d{1,2}(?:\s+\d{1,2}:\d{2})?$/u.test(nudo)) continue
    if (!codice && /^[A-Z]{1,2}\d{1,4}$/.test(nudo) && nudo.startsWith('B')) codice = nudo
    else if (!rif && nomeENumero(nudo)) {
      const m = /^\p{L}[\p{L}'’ ]*?\s+r?\d+/u.exec(nudo)![0]
      rif = m
      const coda = nudo.slice(m.length).replace(/^[\s:·–—-]+/u, '')
      if (coda) resto.push(coda)
    } else resto.push(p)
  }
  const frase = resto.join(' · ')
  const titolo = frase.length >= 8 ? frase : [rif, frase].filter(Boolean).join(' · ')

  return { rif, codice, titolo: (titolo || voce).slice(0, 160) }
}
// Stessa chat: col kit di oggi la versione sale a ogni riassunto e la chat è sempre quella («r27» poi «r30»); coi numeri di
// una volta ogni numero era una chat diversa.
export function stessaChat(rif: string, titolo: string): boolean {
  const a = nomeENumero(rif)
  const b = nomeENumero(titolo)
  if (!a || !b) return false
  // La capo può avere la sigla davanti: «RVC Main r79» nel titolo, «Main r78» nelle sue righe (Mario 22/12, «RVC: niente ti aspetta»).
  const [x, y] = [a.nome.toLowerCase(), b.nome.toLowerCase()]
  if (x !== y && !x.endsWith(' ' + y) && !y.endsWith(' ' + x)) return false

  return /\sr\d+/u.test(rif) ? b.n >= a.n : a.n === b.n
}

// Le cose che aspettano Mario nel testo di UN messaggio, coi blocchi fissi del kit: «DOMANDA N» (🛑 = decisiva),
// «👉 DA FARE TU», «🔎 DA PROVARE», «⚠️ Aspettano te» (cose di altre chat della catena, una per riga: `rif`).
// Gli elenchi lunghi stanno in tabelle, un titolo per tipo (RVC Main, 22/12 19:25): «**🛑 Decisive (3)…**», «**Domande (17)**»,
// «**👉 Da fare a mano (7)**», «**🔎 Da guardare (7)**», sotto «| B342 | domanda | consiglio |».
const RIGA_TABELLA = /^\s*\|\s*[*`]*([A-Z]{1,2}\d{1,4})[*`]*\s*\|\s*(.+?)\s*\|(?:\s*(.*?)\s*\|)?\s*$/u
function daTabelle(testo: string): Pezzo[] {
  const fuori: Pezzo[] = []
  let tipo: Tipo | '' = ''
  for (const riga of testo.split('\n')) {
    const m = RIGA_TABELLA.exec(riga)
    if (m && tipo) {
      const titolo = senzaLink(m[2]!).replace(/[*_`]/g, '').trim()
      const nota = senzaLink(m[3] ?? '').replace(/[*_`]/g, '').trim()
      const cosa = tipo === 'passo' || tipo === 'controllo' ? 'Tempo' : 'Il consiglio della chat'
      fuori.push({ tipo, titolo, testo: `DOMANDA ${m[1]} · ${titolo}${nota ? `\n${cosa}: ${nota}` : ''}`.slice(0, TETTO_TESTO), rif: '' })
      continue
    }
    if (!riga.trim() || /^\s*\|/u.test(riga)) continue
    const t = riga.replace(/[*_`#]/g, '').trim()
    tipo = /^🛑\s*Decisiv/iu.test(t) ? 'decisiva' : /^(?:❓\uFE0F?\s*)?Domande\b/iu.test(t) ? 'domanda'
      : /^👉\s*Da fare/iu.test(t) ? 'passo' : /^🔎\s*Da (?:guardare|provare)/iu.test(t) ? 'controllo' : ''
  }

  return fuori
}
export function estraiCose(testo: string, questaChat = ''): Pezzo[] {
  const inTabella = daTabelle(testo)
  if (inTabella.length) {
    // Le righe di tabella si tolgono: quel che resta si legge coi blocchi di sempre, senza doppioni.
    const resto = estraiCose(testo.split('\n').filter(r => !/^\s*\|/u.test(r) && !/^[\s*]*(?:👉\s*Da fare a mano|🔎\s*Da guardare)/iu.test(r)).join('\n'), questaChat)
    const codici = inTabella.map(p => p.testo.split(' ')[1]!)

    return [...inTabella, ...resto.filter(p => !codici.some(c => haParola(p.testo.split('\n')[0] ?? '', c)))]
  }
  const fuori: Pezzo[] = []
  let ora: { tipo: Tipo | 'elenco'; testa: string; righe: string[] } | null = null
  const chiudi = () => {
    if (!ora) return
    if (ora.tipo !== 'elenco') {
      const corpo = ora.righe.join('\n').trim()
      const titolo = ora.tipo === 'decisiva' || ora.tipo === 'domanda'
        ? primaRiga([ora.testa.replace(/^.*?DOMANDA\s+[A-Z]{0,2}\d{1,4}(?:[\s*_`:·\u2013\u2014-]|\u{1F6D1}|\uFE0F)*/u, ''), ...ora.righe])
        : titoloPasso(ora.righe)
      if (titolo) fuori.push({ tipo: ora.tipo, titolo, testo: [ora.testa, corpo].join('\n').trim().slice(0, TETTO_TESTO), rif: '' })
    }
    ora = null
  }
  for (const riga of testo.split('\n')) {
    const t = testa(riga)
    const domanda = UNA_DOMANDA.exec(riga)
    if (domanda) {
      chiudi()
      ora = { tipo: /🛑/u.test(riga) ? 'decisiva' : 'domanda', testa: riga.trim(), righe: [] }
      continue
    }
    if (/^👉\s*DA FARE/u.test(t)) {
      chiudi()
      ora = { tipo: 'passo', testa: riga.trim(), righe: [] }
      continue
    }
    if (/^🔎\s*DA PROVARE/u.test(t)) {
      chiudi()
      ora = { tipo: 'controllo', testa: riga.trim(), righe: [] }
      continue
    }
    if (/^⚠️?\s*Aspettano/u.test(t)) {
      chiudi()
      ora = { tipo: 'elenco', testa: '', righe: [] }
      continue
    }
    if (FINE_BLOCCO.test(riga) || /^(?:✅|💡|📌\s*Di cosa)/u.test(t) && ora?.tipo === 'elenco') {
      chiudi()
      continue
    }
    if (ora?.tipo === 'elenco') {
      const m = /^\s*(?:[-•·*]|\d+[.)])\s+(.+)$/u.exec(riga)
      if (!m) continue
      // v0.8.1 (dati veri del 03/12): i link «[testo](indirizzo)» si leggono come «testo»; le righe di riassunto del
      // kit («poi altre 29: …», «🔎 Da provare: 10 …») non sono cose da fare.
      const voce = senzaLink(m[1]!).replace(/[*_`]/g, '').trim()
      if (RIASSUNTO.test(voce)) continue
      const { rif, codice, titolo } = voceElenco(voce)
      // Una cosa della chat stessa, o già scritta intera qui sopra (stesso codice): una volta sola.
      if (codice && fuori.some(p => haParola(p.testo.split('\n')[0] ?? '', codice))) continue
      const sua = rif !== '' && questaChat !== '' && stessaChat(rif, questaChat)
      if (sua && !codice) continue // le sue cose sono già nei suoi blocchi
      fuori.push({ tipo: /🛑/u.test(voce) ? 'decisiva' : 'domanda', titolo, testo: voce, rif: sua ? '' : rif })
      continue
    }
    if (ora) ora.righe.push(riga)
  }
  chiudi()

  return fuori
}

// L'ultimo messaggio della chat letto dal server: testo, uuid e ora dell'evento, domande coi tasti ancora aperte.
export type Messaggio = { testo: string; msg: string; quando: string; tasti: Pezzo[] }
const NIENTE: Messaggio = { testo: '', msg: '', quando: '', tasti: [] }

// v0.6.3 (punto 5): le chat senza kit chiedono coi tasti dell'app (strumento `AskUserQuestion`). Una domanda per riga ❓,
// col testo e le scelte numerate come quelle del kit.
export function domandeDaTasti(parti: readonly any[], msg = '', quando = ''): Pezzo[] {
  const fuori: Pezzo[] = []
  for (const b of parti) {
    if (b?.type !== 'tool_use' || b?.name !== 'AskUserQuestion') continue
    const domande: any[] = Array.isArray(b?.input?.questions) ? b.input.questions : []
    for (const q of domande) {
      const domanda = typeof q?.question === 'string' ? q.question.trim() : ''
      if (!domanda) continue
      const scelte = (Array.isArray(q?.options) ? q.options : [])
        .map((o: any, i: number) => {
          const nome = typeof o?.label === 'string' ? o.label.trim() : ''
          const spiega = typeof o?.description === 'string' && o.description.trim() ? ` — ${o.description.trim()}` : ''
          return nome ? `${i + 1} · ${nome}${spiega}` : ''
        })
        .filter(Boolean)
      const capo = typeof q?.header === 'string' && q.header.trim() ? `❓ ${q.header.trim()}` : '❓ Domanda coi tasti dell\'app'
      fuori.push({ tipo: 'domanda', titolo: domanda.replace(/\s+/g, ' ').slice(0, 160), testo: [capo, domanda, ...scelte].join('\n').slice(0, TETTO_TESTO), rif: '', msg, quando })
    }
  }

  return fuori
}

// Eventi «assistant» letti a ritroso a pagine da 100. Il testo è quello dell'ultimo messaggio scritto; le domande coi
// tasti contano solo se stanno nell'ULTIMO messaggio con contenuto (testo o strumento): dopo, la chat è andata avanti
// e quindi Mario ha risposto (le risposte sono eventi «user», che qui non si leggono).
export async function ultimoMessaggio($: EngineInterface, sessione: string): Promise<Messaggio> {
  let prima: string | undefined
  let tasti: Pezzo[] | null = null
  for (let p = 0; p < PAGINE_EVENTI; p++) {
    const j = await chiama($, 'list_events', { session_id: sessione, kinds: ['assistant'], limit: 100, ...(prima ? { before_id: prima } : {}) })
    const eventi: any[] = Array.isArray(j?.data) ? j.data : []
    for (let i = eventi.length - 1; i >= 0; i--) {
      const ev = eventi[i]
      const msg = ev?.assistant?.internal_anthropic_catchall?.message ?? ev?.assistant?.message
      const parti: any[] = Array.isArray(msg?.content) ? msg.content : []
      const testo = parti.map(b => (b?.type === 'text' && typeof b.text === 'string' ? b.text : '')).join('\n').trim()
      const strumenti = parti.some(b => b?.type === 'tool_use')
      if (!testo && !strumenti) continue // pensieri vuoti e simili
      const uuid = String(ev?.assistant?.uuid ?? ev?.uuid ?? msg?.id ?? '')
      const ora = typeof ev?.created_at === 'string' ? ev.created_at : ''
      if (tasti === null) tasti = domandeDaTasti(parti, uuid, ora)
      if (testo) return { testo, msg: uuid, quando: ora, tasti }
    }
    prima = j?.first_id
    if (!j?.has_more || !prima) break
  }

  return { ...NIENTE, tasti: tasti ?? [] }
}

// Solo il testo (per «▾ leggi» di una voce di un'altra chat).
export const ultimoTesto = async ($: EngineInterface, sessione: string): Promise<string> => (await ultimoMessaggio($, sessione)).testo

// ── v0.6.3 (punto 1): chi è superata ──
// Una chat è superata (non si legge e le sue cose non si mostrano) se c'è una chat più nuova dello STESSO progetto che
// (a) è della stessa catena del kit con numero più alto, oppure (b) è sua figlia (`padre`) e non è una prova né chiusa,
// oppure (c) ha lo stesso nome con «#numero» più alto (kit vecchio: «ATTIVA · #19 · Fornitori · da v0.10»).
const PROVA = /(?:^|[^\p{L}])(?:prov[ae]|sond[ae])(?!\p{L})|si può cancellare/iu
// Per nasconderla vale solo il NOME della chat: «RVC Main r79 · prove dell'aspetto» è una chat vera che sta provando (22/12).
const diProva = (titolo: string): boolean => PROVA.test(titolo.split(' · ')[0]!)

// Catena del kit con il suo numero. Basta un'icona davanti (anche di un progetto che la colonna non conosce: «👨🏻‍🍳»).
const anello = ricorda((titolo: string): { nome: string; n: number } | null => {
  const prefisso = /^[^\p{L}]*/u.exec(titolo)?.[0] ?? ''
  if (!progettoDaTitolo(titolo) && !/\p{Extended_Pictographic}/u.test(prefisso)) return null
  const m = nomeENumero(titolo)

  return m ? { nome: m.nome.toLowerCase(), n: m.n } : null
})

// Kit vecchio: «… #19 · Fornitori · …» → nome «fornitori» (il pezzo dopo il numero; se manca, quello prima).
const conCancelletto = ricorda((titolo: string): { nome: string; n: number } | null => {
  const m = /#(\d{1,5})(?!\d)/u.exec(titolo)
  if (!m) return null
  const pulisci = (t: string) => t.toLowerCase().replace(/[^\p{L}\p{N}]/gu, '')
  const dopo = pulisci(titolo.slice(m.index + m[0].length).split('·').find(x => x.trim()) ?? '')
  const prima = pulisci(titolo.slice(0, m.index).split('·').filter(x => x.trim()).pop() ?? '')
  const nome = dopo || prima

  return nome ? { nome, n: Number(m[1]) } : null
})

export function superate(tutte: readonly Sessione[]): Set<string> {
  const via = new Set<string>()
  // (a) e (c): per ogni nome la chat col numero più alto (a parità, la più nuova); tutte le altre sono superate.
  for (const [chiave, di] of [['k', anello], ['#', conCancelletto]] as const) {
    const migliore = new Map<string, { s: Sessione; n: number }>()
    const membri: [string, Sessione][] = []
    for (const s of tutte) {
      const a = di(s.titolo)
      if (!a) continue
      const k = `${chiave}|${nomeProgetto(s.progetto)}|${a.nome}`
      membri.push([k, s])
      const ora = migliore.get(k)
      if (!ora || a.n > ora.n || (a.n === ora.n && s.creata > ora.s.creata)) migliore.set(k, { s, n: a.n })
    }
    for (const [k, s] of membri) if (migliore.get(k)?.s.id !== s.id) via.add(s.id)
  }
  // (b): una figlia vera (non prova, non chiusa), più nuova e dello stesso progetto.
  const perId = new Map(tutte.map(s => [s.id, s] as const))
  for (const f of tutte) {
    const p = f.padre ? perId.get(f.padre) : undefined
    if (!p || PROVA.test(f.titolo) || chiusa(f.titolo) || f.creata <= p.creata) continue
    if (nomeProgetto(f.progetto) === nomeProgetto(p.progetto)) via.add(p.id)
  }

  return via
}

// Le chat da leggere: quelle non superate che aspettano Mario (server fermo, ❓, titolo giallo o «cosa chiede»).
export function daLeggere(tutte: readonly Sessione[], adesso: Date): Sessione[] {
  const via = superate(tutte)
  const fuori: Sessione[] = []
  for (const s of tutte) {
    if (via.has(s.id) || finita(s)) continue
    if (adesso.getTime() - Date.parse(s.aggiornata || s.creata) > GIORNI_COSE * 86_400_000) continue
    if (/BLOCKED/.test(s.secchio) || domande(s.titolo) > 0 || coloreDelTitolo(s.titolo) === 'giallo' || s.chiede) fuori.push(s)
  }

  return fuori
}

const nomeChat = (s: Sessione) => {
  const t = senzaDomande(s.titolo).replace(/^[^\p{L}✓✗]*/u, '')
  return t.length > 60 ? t.slice(0, 59) + '…' : t
}

// v0.6.3 (punto 7): riga di riserva = le prime 2 righe dell'ultimo messaggio, senza segni di Markdown né righe di stacco.
function primeRighe(testo: string): string {
  return testo
    .split('\n')
    .map(r => r.replace(/[*_`>#]/g, '').trim())
    .filter(r => r && !/^[─━—-]{3,}$/u.test(r))
    .slice(0, 2)
    .join(' ')
    .slice(0, 200)
}

// L'ultima frase con «?» del messaggio, senza segni di Markdown ('' = nessuna).
function ultimaDomanda(testo: string): string {
  const frasi = senzaLink(testo).replace(/[*_`>#]/g, '').match(/[^.!?\n]{12,220}\?/gu) ?? []

  return (frasi.pop() ?? '').replace(/^[\s\-•·\d.)]+/u, '').trim()
}

// Le cose di UNA chat: i blocchi del suo ultimo messaggio e le domande coi tasti; se non c'è niente (o, con la chat
// ferma, solo controlli e voci di altre chat), almeno una riga di riserva: così una chat ferma compare SEMPRE.
const nomeNelTitolo = (s: Sessione): string => (nomeENumero(s.titolo) ? s.titolo : '')

export function coseDi(s: Sessione, m: string | Messaggio): Cosa[] {
  const mess: Messaggio = typeof m === 'string' ? { ...NIENTE, testo: m } : m
  const pezzi = [...mess.tasti, ...estraiCose(mess.testo, nomeNelTitolo(s))]
  const ferma = /BLOCKED/.test(s.secchio)
  if (ferma && CHIEDE_PERMESSO.test(s.chiede) && !pezzi.some(p => p.tipo === 'permesso')) {
    pezzi.unshift({ tipo: 'permesso', titolo: s.chiede.slice(0, 160), testo: s.chiede, rif: '' })
  }
  // Le voci di altre chat (`rif`) non bastano: come doppioni possono sparire (punto 2), e la chat sparirebbe con loro.
  if (pezzi.length === 0 || (ferma && !pezzi.some(p => p.tipo !== 'controllo' && !p.rif))) {
    // Nessun blocco del kit: le prime righe del messaggio; senza messaggio letto (ancora), lo stato del server.
    // C20 (22/12, elenco di Mario dal telefono): prima quello che la chat chiede davvero; una chat che lavora ha come ultimo
    // messaggio una frase di cronaca, quindi dice solo quante cose ha per Mario.
    const lavora = /WORKING/.test(s.secchio)
    const n = domande(s.titolo)
    const vera = (ferma && s.chiede) || (lavora ? '' : ultimaDomanda(mess.testo)) || (n > 0 && lavora ? `Ha ${n === 1 ? 'una cosa' : `${n} cose`} per te: apri la chat.` : '')
    const frase = vera || primeRighe(mess.testo) || s.chiede || s.cosa || (ferma ? 'La chat è ferma e aspetta te: aprila.' : 'Aspetta una tua risposta: apri la chat.')
    pezzi.push({ tipo: 'domanda', titolo: frase.slice(0, 200), testo: (mess.testo || frase).slice(0, TETTO_TESTO), rif: '', ...(vera ? {} : { riserva: true }) })
  }

  return comeCose(s, pezzi, mess)
}

// I pezzi di un messaggio diventano cose della chat (stesso id, stessa chiave del «fatto» per tutte le sezioni).
function comeCose(s: Sessione, pezzi: readonly Pezzo[], mess: Messaggio): Cosa[] {
  const visti = new Set<string>()

  return pezzi
    .map(p => ({
      id: `${s.id}|${p.tipo}|${p.titolo.slice(0, 60)}`,
      sessione: s.id,
      progetto: nomeProgetto(s.progetto),
      chat: nomeChat(s),
      tipo: p.tipo,
      titolo: p.titolo,
      testo: p.testo,
      // v0.6.3 (punto 3): «da quanto» è l'ora del messaggio, non l'ultima volta che la chat è stata aperta.
      quando: p.quando || mess.quando || s.aggiornata || s.creata,
      rif: p.rif,
      msg: p.msg ?? mess.msg,
      ...(p.riserva ? { riserva: true } : {}),
    }))
    .filter(c => (visti.has(c.id) ? false : (visti.add(c.id), true)))
}

// v0.6.3 (punto 2): la voce di «⚠️ Aspettano te» che indica una chat letta di suo (una chat del suo progetto con quel
// «Nome numero» nel titolo) si butta: vale il blocco completo di quella chat.
const haRif = (titolo: string, rif: string): boolean =>
  stessaChat(rif, titolo) || new RegExp(`(^|[^\\p{L}])${rif.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')}(?!\\d)`, 'u').test(titolo)
const codiceDi = (c: Pick<Cosa, 'titolo' | 'testo'>): string => /\bB\d{1,4}\b/u.exec(`${c.titolo}\n${c.testo.split('\n')[0] ?? ''}`)?.[0] ?? ''
const senzaSegni = (t: string) => t.toLowerCase().replace(/[^\p{L}\p{N}]+/gu, ' ').trim()

// Doppioni: ogni chat del kit ripete le cose delle altre. Una riga sola per progetto + testo (senza segni, minuscolo).
// Le cose della chat stessa non si buttano mai (una chat ferma deve comparire): si buttano solo le voci col `rif`.
export function senzaDoppioni(lista: readonly Cosa[], lette: readonly Sessione[]): Cosa[] {
  // C20: due chat dello stesso progetto che fanno la STESSA domanda (stesso codice di scheda): resta la più recente.
  const ultimaCol = new Map<string, Cosa>()
  for (const c of lista) {
    const k = c.rif ? '' : codiceDi(c)
    const prima = k ? ultimaCol.get(`${c.progetto}|${k}`) : undefined
    if (k && (!prima || c.quando > prima.quando)) ultimaCol.set(`${c.progetto}|${k}`, c)
  }
  const proprie = lista.filter(c => {
    const k = c.rif ? '' : codiceDi(c)

    return !c.rif && (!k || ultimaCol.get(`${c.progetto}|${k}`) === c)
  })
  const visti = new Set([...proprie.map(c => `${c.progetto}|${senzaSegni(c.titolo)}`), ...ultimaCol.keys()])
  const fuori = [...proprie]
  for (const c of lista) {
    if (!c.rif) continue
    if (lette.some(s => s.id !== c.sessione && nomeProgetto(s.progetto) === c.progetto && haRif(s.titolo, c.rif))) continue
    const k = `${c.progetto}|${senzaSegni(c.titolo)}`
    const codice = codiceDi(c)
    if (visti.has(k) || (codice && visti.has(`${c.progetto}|${codice}`))) continue
    visti.add(k)
    if (codice) visti.add(`${c.progetto}|${codice}`)
    fuori.push(c)
  }

  return fuori
}

// Le cose da mostrare: solo delle chat da leggere adesso (mai di una superata, anche se letta prima), senza doppioni.
// Una chat non ancora letta ha subito una riga dallo stato del server (poi arriva il testo vero).
export function coseDaMostrare(lette: Record<string, { cose: Cosa[] }>, tutte: readonly Sessione[], adesso: Date): Cosa[] {
  const scelte = daLeggere(tutte, adesso)

  return senzaDoppioni(scelte.flatMap(s => lette[s.id]?.cose ?? coseDi(s, '')), scelte)
}

// ── v0.6.6 · «🕳 Forse perse» (pezzo 3b del piano; Mario 02/12 sera: «funzioni mai fatte perché aspettavano una mia
// risposta devono tornare a galla») ──
// Il pezzo 1 nasconde le chat superate: giusto contro il rumore, ma una domanda vecchia mai ripresa dalla chat nuova
// sparirebbe. Una passata lenta legge UNA volta l'ultimo messaggio delle superate che finivano con qualcosa per Mario;
// quello che non torna fra le cose di oggi dello stesso progetto sta in una sezione a parte, mai contata in «Da fare».
const PERSE_PER_GIRO = 40 // chat vecchie lette dal server per giro
const OGNI_PERSE_MS = 5 * 60_000 // un giro ogni 5 minuti, finché non sono finite
const TETTO_PERSA = 1500 // caratteri tenuti di ogni cosa persa (il negozio è uno solo per tutte: 4 MiB in tutto)
const COSE_PER_PERSA = 5

// Le superate da controllare: non chiuse, non prove, dell'ultimo anno, che finivano con qualcosa per Mario.
export function daControllare(tutte: readonly Sessione[], adesso: Date): Sessione[] {
  const via = superate(tutte)

  return tutte.filter(s =>
    via.has(s.id) && !finita(s) && !PROVA.test(s.titolo) &&
    !(adesso.getTime() - Date.parse(s.aggiornata || s.creata) > GIORNI_COSE * 86_400_000) &&
    (/BLOCKED/.test(s.secchio) || domande(s.titolo) > 0 || coloreDelTitolo(s.titolo) === 'giallo' || !!s.chiede))
}

// Le cose di una chat vecchia: solo blocchi del kit e domande coi tasti, senza controlli né voci di altre chat. Niente
// riga di riserva: se l'ultimo messaggio non ha una domanda o un passo riconoscibile, la chat non dà niente.
export function cosePerse(s: Sessione, mess: Messaggio): Cosa[] {
  const pezzi = [...mess.tasti, ...estraiCose(mess.testo, nomeNelTitolo(s))].filter(p => p.tipo !== 'controllo' && !p.rif)

  return comeCose(s, pezzi, mess).slice(0, COSE_PER_PERSA).map(c => ({ ...c, testo: c.testo.slice(0, TETTO_PERSA) }))
}

// Codici del kit (D60, C248, B168, K48): una o due lettere maiuscole e 2–4 cifre, parola intera.
const CODICE = /(?<![\p{L}\p{N}])[A-Z]{1,2}\d{2,4}(?![\p{L}\p{N}])/gu
const codici = (c: Cosa) => new Set(`${c.titolo}\n${c.testo}`.match(CODICE) ?? [])
// Stessa cosa: stesso progetto e stesso testo (come i doppioni) oppure un codice in comune.
function equivalenti(a: Cosa, b: Cosa): boolean {
  if (a.progetto !== b.progetto) return false
  if (senzaSegni(a.titolo) === senzaSegni(b.titolo)) return true
  const ca = codici(a)
  for (const k of codici(b)) if (ca.has(k)) return true

  return false
}

// Le forse perse: cose lette dalle chat da controllare ADESSO (una chiusa dopo non vale più), senza quelle che tornano
// fra le cose di oggi (`oggi` = coseDaMostrare, fatte e rimandate comprese), senza doppioni fra loro (resta la più
// recente), dalla più recente.
export function forsePerse(lette: Record<string, Cosa[]>, oggi: readonly Cosa[], tutte: readonly Sessione[], adesso: Date): Cosa[] {
  const fuori: Cosa[] = []
  const tutteLe = daControllare(tutte, adesso).flatMap(s => lette[s.id] ?? [])
  for (const c of [...tutteLe].sort((a, b) => b.quando.localeCompare(a.quando))) {
    if (oggi.some(o => equivalenti(o, c)) || fuori.some(o => equivalenti(o, c))) continue
    fuori.push(c)
  }

  return fuori
}

const buonaCosa = (x: any): x is Cosa =>
  !!x && typeof x.id === 'string' && typeof x.sessione === 'string' && typeof x.titolo === 'string' &&
  typeof x.testo === 'string' && typeof x.quando === 'string' && typeof x.progetto === 'string' && x.tipo in URGENZA

let perseInCorso = false
let giroPerse = -Infinity // ora dell'ultimo giro che ha letto dal server
let passataAlle = -Infinity // ora dell'ultima passata (anche senza letture): al massimo una al minuto
let perseNelNegozio = new Set<string>() // chat già cercate nel negozio in questo avvio (non si richiedono)
// Una passata: prima il negozio (esiti di un avvio di prima), poi al server al massimo 40 chat, 5 insieme, un giro ogni
// 5 minuti. L'esito (anche «niente») va nel negozio, chiave «persa:<id chat>», e nello stato: non si rilegge mai più.
async function passataPerse($: EngineInterface): Promise<void> {
  if (perseInCorso) return
  perseInCorso = true
  try {
    const ora = await $.clock.now()
    // Le cose di oggi si leggono a ogni giro (15 secondi): la passata delle vecchie no, basta una volta al minuto.
    if (ora - passataAlle < 60_000) return
    passataAlle = ora
    const prima = await read($, perse)
    const mancano = daControllare(await read($, elenco), new Date(ora)).filter(s => !(s.id in prima))
    if (mancano.length === 0) return
    const daCercare = mancano.filter(s => !perseNelNegozio.has(s.id))
    const salvati = await aGruppi(daCercare, INSIEME_NEGOZIO, s => $.store.get('persa:' + s.id).catch(() => undefined))
    const trovate: Record<string, Cosa[]> = {}
    daCercare.forEach((s, i) => {
      perseNelNegozio.add(s.id)
      const v = salvati[i]
      if (Array.isArray(v)) trovate[s.id] = v.filter(buonaCosa)
    })
    const giro = mancano.filter(s => !trovate[s.id]).slice(0, PERSE_PER_GIRO)
    if (giro.length > 0 && ora - giroPerse >= OGNI_PERSE_MS) {
      giroPerse = ora
      await aGruppi(giro, INSIEME, async s => {
        try {
          const esito = cosePerse(s, await ultimoMessaggio($, s.id))
          trovate[s.id] = esito
          await $.store.set('persa:' + s.id, esito).catch(() => undefined)
        } catch {
          // non letta: si riprova al giro dopo
        }
      })
    }
    if (Object.keys(trovate).length > 0) await update($, perse, p => ({ ...p, ...trovate }))
  } finally {
    perseInCorso = false
  }
}

// v0.6.3 (punto 4): si rilegge quando cambia quello che il server dice della chat, non quando qualcuno la apre
// (`updated_at` cambia anche così), più una volta ogni 30 minuti.
const chiaveLettura = (s: Sessione) => [s.secchio, s.titolo, s.chiede, s.cosa].join('|')

let coseInCorso: Promise<void> | null = null
// Legge le cose da fare: solo le chat cambiate dall'ultima lettura (chiave = data dell'ultima novità), 5 insieme.
const aggiornaCose = ($: EngineInterface): Promise<void> => (coseInCorso ??= leggiCose($).finally(() => { coseInCorso = null }))
async function leggiCose($: EngineInterface): Promise<void> {
  const adesso = new Date(await $.clock.now())
  const scelte = daLeggere(await read($, elenco), adesso)
  const prima = await read($, cose)
  const nuovo: Record<string, { agg: string; letta: string; cose: Cosa[] }> = {}
  const daFare = scelte.filter(s => {
    const v = prima[s.id]
    const fresca = !!v && v.agg === chiaveLettura(s) && adesso.getTime() - Date.parse(v.letta) < RILEGGI_MS
    if (fresca) nuovo[s.id] = v
    return !fresca
  })
  await aGruppi(daFare, INSIEME, async s => {
    try {
      nuovo[s.id] = { agg: chiaveLettura(s), letta: adesso.toISOString(), cose: coseDi(s, await ultimoMessaggio($, s.id)) }
    } catch {
      nuovo[s.id] = prima[s.id] ?? { agg: '', letta: '', cose: coseDi(s, '') }
    }
  })
  const uguali = Object.keys(nuovo).length === Object.keys(prima).length &&
    Object.keys(nuovo).every(k => prima[k]?.agg === nuovo[k]?.agg && prima[k]?.letta === nuovo[k]?.letta)
  if (!uguali) await update($, cose, () => nuovo)
  await avvisaNuove($, nuovo, adesso)
  // v0.8.0: la fotografia per la pagina (solo se cambiata, al massimo ogni 3 minuti; su un'altra fila).
  await mandaFoto($, nuovo, adesso).catch(() => undefined)
  // v0.6.6: dopo le cose di oggi, in sottofondo, le chat vecchie (poche per giro; mai dentro un clic né un disegno).
  void passataPerse($).catch(() => undefined)
}

// v0.6.4: il fumetto giornaliero «N cose ti aspettano» si toglie (col negozio per chat scattava in ogni chat nuova): al suo
// posto la riga gialla in cima alla sezione. Il fumetto «✋ Ti aspetta» resta SOLO per una cosa NUOVA che ferma il lavoro
// (🔐 permesso o 🛑 decisiva) in una chat già conosciuta: non per ogni chat che si ferma. Senza `key` (v0.6.1).
let urgentiViste: Set<string> | null = null // chiavi (id@msg) dei 🔐 e 🛑 già visti; null = primo giro, niente fumetti
let chatViste = new Set<string>() // chat dell'elenco al giro di prima
async function avvisaNuove($: EngineInterface, lette: Record<string, { cose: Cosa[] }>, adesso: Date): Promise<void> {
  const tutte = await read($, elenco)
  const via = new Set(await read($, fatte))
  const rimandate = await read($, rinvii)
  const urgenti = coseDaMostrare(lette, tutte, adesso).filter(c =>
    (c.tipo === 'permesso' || c.tipo === 'decisiva') && !via.has(chiaveFatta(c)) && !rinviata(rimandate, c, adesso))
  const prima = urgentiViste
  const note = chatViste
  urgentiViste = new Set([...(prima ?? []), ...urgenti.map(chiaveFatta)])
  chatViste = new Set(tutte.map(s => s.id))
  if (!prima) return
  // v0.8.0: senza l'app del PC (giro leggero per la pagina) niente fumetti: quelle letture non disegnano niente.
  if (!(await suPc($))) return
  const nuove = urgenti.filter(c => !prima.has(chiaveFatta(c)) && note.has(c.sessione))
  const c = nuove[0]
  if (!c) return
  const altre = nuove.length > 1 ? ` (e altre ${nuove.length - 1})` : ''
  void $.ui.toast(`✋ Ti aspetta: ${ICONA[c.tipo]} ${c.titolo.slice(0, 80)} · ${c.chat}${altre}`)
}

// ── v0.6.4 · una riga per chat, «⏰ più tardi», recenti e vecchie (pezzo 2 del piano) ──
const GIORNO_MS = 86_400_000
const RECENTI_MS = 7 * GIORNO_MS // «Recenti» = cose degli ultimi 7 giorni (per l'ora del messaggio)

// Recente = il messaggio è degli ultimi 7 giorni. Un'ora che non si legge conta come recente: meglio vista che persa.
// v0.10.0: una scheda importata vecchia (`vecchia`) sta sempre fra le vecchie, qualunque data abbia.
export const recente = (c: Cosa, adesso: Date): boolean => !c.vecchia && !(adesso.getTime() - Date.parse(c.quando) > RECENTI_MS)
// Rimandata = «⏰ più tardi» con la scadenza ancora davanti. Il messaggio nuovo della chat cambia la chiave: torna da sola.
const rinviata = (r: Record<string, string>, c: Cosa, adesso: Date): boolean => {
  const t = Date.parse(r[chiaveFatta(c)] ?? '')

  return Number.isFinite(t) && t > adesso.getTime()
}

// «⏰ più tardi»: fra 4 ore, domani mattina alle 8 (ora italiana), fra una settimana.
export type Rinvio = '4ore' | 'domani' | 'settimana'
export function scadenza(scelta: Rinvio, adesso: Date): string {
  if (scelta === '4ore') return new Date(adesso.getTime() + 4 * 3_600_000).toISOString()
  if (scelta === 'settimana') return new Date(adesso.getTime() + 7 * GIORNO_MS).toISOString()
  const r = roma(adesso)
  // Di notte (prima delle 5) «domani mattina» è la mattina che viene, non quella dopo.
  const otto = Date.UTC(r.getUTCFullYear(), r.getUTCMonth(), r.getUTCDate() + (r.getUTCHours() < 5 ? 0 : 1), 8)
  // Le 8 italiane sono le 7 o le 6 UTC (ora solare o legale): vale quella che, riportata a Roma, fa le 8.
  for (const ore of [1, 2]) {
    const t = otto - ore * 3_600_000
    if (roma(new Date(t)).getUTCHours() === 8) return new Date(t).toISOString()
  }

  return new Date(otto - 3_600_000).toISOString()
}

async function rimanda($: EngineInterface, chiavi: readonly string[], scelta: Rinvio | null): Promise<void> {
  const ora = await $.clock.now()
  const fino = scelta ? scadenza(scelta, new Date(ora)) : null
  await update($, rinvii, d => {
    // Le scadute si tolgono qui: il negozio non cresce per sempre.
    const n = Object.fromEntries(Object.entries(d).filter(([, v]) => Date.parse(v) > ora))
    for (const k of chiavi) {
      if (fino) n[k] = fino
      else delete n[k]
    }

    return n
  })
  await update($, scheda, (x): Scheda => (x.rimanda ? { ...x, rimanda: '' } : x))
  await $.store.set('dopo', await read($, rinvii))
  // v0.8.0: poi nella memoria comune (su un timer, mai dentro il clic). «↺ rimetti» = tolta (non rinasce dall'unione).
  const alle = new Date(ora).toISOString()
  mandaMemoria($, chiavi.map((k): Clic => (fino ? { k, cosa: 'dopo', alle, fino } : { k, cosa: 'tolta', alle })))
}

// Riga aperta: per una voce di «Aspettano te» (cosa di un'altra chat) si legge QUELLA chat (Mario: «poi quando me lo ricorda è riassuntiva»): su un timer, mai dentro il clic.
function leggiRif($: EngineInterface, c: Cosa): void {
  if (c.rif) $.clock.after(0, () => void leggiDettaglio($, c).catch(() => undefined))
}

async function leggiDettaglio($: EngineInterface, c: Cosa): Promise<void> {
  if ((await read($, dettagli))[c.id]) return
  const tutte = await read($, elenco)
  const fonte = tutte.find(s => nomeProgetto(s.progetto) === c.progetto && haRif(s.titolo, c.rif))
  let testo = ''
  try {
    if (fonte) {
      const tutto = await ultimoTesto($, fonte.id)
      const pezzi = estraiCose(tutto).filter(p => p.tipo !== 'controllo' && !p.rif)
      testo = (pezzi.length ? pezzi.map(p => p.testo).join('\n\n') : tutto).slice(0, TETTO_TESTO)
      testo = `Da «${nomeChat(fonte)}»:\n${testo}`
    } else {
      testo = `Non trovo la chat «${c.rif}» nell'elenco: apri la chat qui sotto.`
    }
  } catch (err) {
    testo = `Non riesco a leggerla adesso: ${String((err as Error)?.message ?? err).slice(0, 100)}`
  }
  await update($, dettagli, d => ({ ...d, [c.id]: testo }))
}

// ✓ Fatto (DOMANDA 2 «1»): la toglie a mano; «↺» la rimette. Resta nel negozio di questa chat (chiave «fatte»).
// Mario 02/12: «deve essere effettivamente fatto». Il segno vale solo per QUEL messaggio della chat (chiave = cosa +
// uuid del messaggio, v0.6.3): quando la chat scrive un messaggio nuovo, se la cosa c'è ancora torna fra le da fare; se
// Mario l'ha fatta davvero, la chat non la chiede più e sparisce da sola. Aprire la chat (cambia solo `updated_at`) no.
// v0.6.4: il tasto sta sulla riga della chat e vale per tutte le cose mostrate in quella riga.
export const chiaveFatta = (c: Cosa) => `${c.id}@${c.msg ?? ''}`
async function segnaFatte($: EngineInterface, chiavi: readonly string[], rimetti: boolean): Promise<void> {
  await update($, fatte, l => (rimetti ? l.filter(x => !chiavi.includes(x)) : [...chiavi.filter(k => !l.includes(k)), ...l].slice(0, 500)))
  await $.store.set('fatte', await read($, fatte))
  // v0.8.0: poi nella memoria comune (su un timer, mai dentro il clic).
  const alle = new Date(await $.clock.now()).toISOString()
  mandaMemoria($, chiavi.map((k): Clic => ({ k, cosa: rimetti ? 'tolta' : 'fatta', alle })))
}

let inCorso = false
let tutteLette = false // la prima lettura riuscita prende tutte le pagine, le altre solo la prima (riparte a ogni ricarico)

// v0.11.1 (C6 20-5): superfici non lette (errore del motore) = come senza PC; mai un errore che esce da un timer.
const suPc = async ($: EngineInterface): Promise<boolean> => {
  try {
    return (await $.session.surfaces()).includes('desktop')
  } catch {
    return false
  }
}

// v0.5.1 (Mario 02/12: «che parte veloce, ottimizziamola al massimo»): con 2000 sessioni la prima lista arrivava dopo
// ≈14 s (20 pagine ≈9 s + 25 progetti ≈5 s). Adesso: la prima pagina si mostra subito, le più vecchie arrivano dopo,
// scritte ogni SCRIVI_OGNI pagine (ogni scrittura ridisegna e riscrive fino a 2000 righe), i progetti per ultimi.
const SCRIVI_OGNI = 5
const INSIEME = 5 // letture dei progetti dal server fatte insieme
const INSIEME_NEGOZIO = 25 // letture del negozio fatte insieme
const VECCHIE = 'Carico le più vecchie…'

const CAMPI = ['id', 'titolo', 'creata', 'aggiornata', 'secchio', 'progetto', 'cosa', 'chiede', 'padre'] as const

// La riga come la scrive l'unione: il progetto già saputo resta se quella appena letta non lo dice.
const unita = (s: Sessione, prima: Sessione | undefined): Sessione => ({ ...s, progetto: s.progetto || prima?.progetto || '' })

// Vero se l'unione non cambierebbe niente: ogni riga appena letta c'è già, uguale campo per campo.
// v0.7.0: con `come` le due righe si confrontano dopo averle passate da lì (lettura a differenza: com'è nel salvato).
function giaUguali(vecchie: readonly Sessione[], righe: readonly Sessione[], come: (s: Sessione) => Sessione = s => s): boolean {
  if (righe.length === 0) return true
  const mappa = new Map(vecchie.map(s => [s.id, s] as const))
  return righe.every(s => {
    const prima = mappa.get(s.id)
    if (!prima) return false
    const u = come(unita(s, prima))
    const p = come(prima)

    return CAMPI.every(c => p[c] === u[c])
  })
}

// ── v0.7.0 · Partenza veloce (pezzo 4 del piano): l'elenco salvato nel negozio e la lettura a differenza ──
// All'avvio la colonna mostra SUBITO l'elenco salvato, poi legge le pagine dalla più nuova e si ferma alla prima pagina
// tutta già nota e uguale. Con la guardia del kit vecchio (4 righe per volta) erano ~400 chiamate a ogni avvio.
// Peso misurato il 02/12 con 1.600 chat finte realistiche (id veri, titoli del kit, date coi decimali, riassunti
// italiani; le stesse della prova in veloce.test.tsx, che lo rimisura a ogni giro): forma intera 670.021 caratteri,
// troppo (tetto scelto: 400.000; il negozio intero sta in 4 MiB, con le chiavi «repo:» e «persa:»). Forma ridotta:
// titolo al massimo 120 caratteri, `cosa` e `chiede` tolti per le chat chiuse o ferme da più di 30 giorni, secchio senza
// «SESSION_STATUS_BUCKET_» → 412.263, ancora troppo; in più il padre scritto come numero di riga → 387.877.
// Di `chiede` tolto resta il segno «?» (diventa la frase fissa): serve a sapere che quella chat aspettava Mario
// (`daLeggere`, «Forse perse»), il testo vero torna con la prima lettura completa («⟳ Aggiorna»).
const SALVATO = 'elenco-salvato'
const FORMA = 'elenco-2' // cambiare quando cambia la forma: un salvato con un altro segno si ignora
const SALVA_OGNI_MS = 60_000 // al massimo una scrittura al minuto
const TITOLO_SALVATO = 120
const RIDOTTA_MS = 30 * 86_400_000
const BUCKET = 'SESSION_STATUS_BUCKET_'
const CHIEDE_RIDOTTO = 'Ti chiede una cosa: apri la chat.'

// La riga com'è dopo essere passata dal salvato (la lettura a differenza confronta così le righe vecchie).
const ridotta = (s: Sessione, adesso: Date) => finita(s) || adesso.getTime() - Date.parse(s.aggiornata || s.creata) > RIDOTTA_MS
export function comeSalvata(s: Sessione, adesso: Date): Sessione {
  return ridotta(s, adesso)
    ? { ...s, titolo: s.titolo.slice(0, TITOLO_SALVATO), cosa: '', chiede: s.chiede ? CHIEDE_RIDOTTO : '' }
    : { ...s, titolo: s.titolo.slice(0, TITOLO_SALVATO) }
}

export function compatta(lista: readonly Sessione[], adesso: Date): { forma: string; righe: string[][] } {
  const posto = new Map(lista.map((x, i) => [x.id, i] as const))

  return {
    forma: FORMA,
    righe: lista.map(x => {
      const s = comeSalvata(x, adesso)
      const secchio = s.secchio.startsWith(BUCKET) ? s.secchio.slice(BUCKET.length) : '=' + s.secchio
      const chiede = ridotta(x, adesso) && s.chiede ? '?' : s.chiede

      // Il padre che sta nell'elenco si scrive come «#numero della riga» (un id intero costa 32 caratteri).
      const padre = posto.has(s.padre) ? '#' + posto.get(s.padre) : s.padre

      return [s.id, s.titolo, s.creata, s.aggiornata, secchio, s.progetto, s.cosa, chiede, padre]
    }),
  }
}

// Il salvato torna elenco; con un altro segno (forma vecchia) o rovinato: null. Le righe strane si saltano.
export function scompatta(v: unknown): Sessione[] | null {
  const o = v as { forma?: unknown; righe?: unknown } | null
  if (!o || typeof o !== 'object' || o.forma !== FORMA || !Array.isArray(o.righe)) return null
  const fuori: Sessione[] = []
  const id0 = (r: unknown) => (Array.isArray(r) && typeof r[0] === 'string' ? r[0] : '')
  for (const r of o.righe) {
    if (!Array.isArray(r) || r.length !== 9 || !r.every(x => typeof x === 'string') || !r[0]) continue
    const [id, titolo, creata, aggiornata, secchio, progetto, cosa, chiede, scritto] = r as string[]
    const padre = /^#\d+$/.test(scritto!) ? id0(o.righe[Number(scritto!.slice(1))]) : scritto
    fuori.push({
      id: id!, titolo: titolo!, creata: creata!, aggiornata: aggiornata!,
      secchio: secchio!.startsWith('=') ? secchio!.slice(1) : BUCKET + secchio,
      progetto: progetto!, cosa: cosa!, chiede: chiede === '?' ? CHIEDE_RIDOTTO : chiede!, padre: padre ?? '',
    })
  }

  return fuori
}

let salvatoAlle = -Infinity
let salvaInAttesa = false // c'è una novità non ancora salvata (arrivata prima del minuto)
// Si salva solo un elenco intero (dopo una lettura completa o a differenza riuscita in questo avvio): un salvato a metà
// farebbe fermare la lettura a differenza prima delle chat mancanti. Al massimo una volta al minuto: una novità più
// fitta resta in attesa e si scrive al primo giro dopo il minuto (i giri passano ogni 15 secondi). Niente timer.
async function salvaElenco($: EngineInterface): Promise<void> {
  if (!tutteLette) return
  const ora = await $.clock.now()
  if (ora - salvatoAlle < SALVA_OGNI_MS) {
    salvaInAttesa = true
    return
  }
  salvatoAlle = ora
  salvaInAttesa = false
  await $.store.set(SALVATO, compatta(await read($, elenco), new Date(ora)))
}

// All'avvio sul PC: con l'elenco vuoto e un salvato buono, subito il salvato e poi la lettura a differenza; senza, tutto.
async function partenza($: EngineInterface): Promise<void> {
  if ((await read($, elenco)).length === 0) {
    const salvato = scompatta(await $.store.get(SALVATO).catch(() => undefined))
    if (salvato && salvato.length > 0) {
      await update($, elenco, () => salvato.sort((a, b) => b.creata.localeCompare(a.creata)))
      await scriviStato($, 'Mostro l\'elenco salvato…')
      await carica($, false, true)
      // v0.7.1 (controllo di Fable): il server dà le chat per data di NASCITA, non di ultima novità. Una chat vecchia che
      // si è fermata ad aspettare Mario sta in fondo: fermarsi alla prima pagina nota la perderebbe. Quindi subito le
      // novità in cima (veloce), poi comunque la lettura completa in sottofondo (l'elenco è già a schermo).
      await carica($, true)
      return
    }
  }
  await carica($, true)
}

// Unisce le righe all'elenco (stessa unione e stesso ordine di prima). Se non cambia niente non si scrive: ogni scrittura
// ridisegna il pannello (a 15 secondi, quasi sempre la prima pagina è uguale a quella di prima).
async function unisci($: EngineInterface, righe: readonly Sessione[]): Promise<boolean> {
  const prima = await read($, elenco)
  if (giaUguali(prima, righe)) return false
  // v0.6.4: niente più fumetto per ogni chat che si ferma (era della v0.5.5): ora solo per una cosa nuova 🔐 o 🛑, vedi
  // `avvisaNuove`.
  await update($, elenco, vecchie => {
    const mappa = new Map(vecchie.map(s => [s.id, s] as const))
    for (const s of righe) mappa.set(s.id, unita(s, mappa.get(s.id)))

    return [...mappa.values()].sort((a, b) => b.creata.localeCompare(a.creata))
  })

  return true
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

// `tutte`: lettura completa (tutte le pagine; v0.7.0: alla fine toglie le chat che il server non dà più).
// `differenza` (v0.7.0, avvio con l'elenco salvato): pagine dalla più nuova finché una è tutta nota e uguale; non toglie
// mai niente. Altrimenti il giro veloce: solo la prima pagina (5 con la guardia del kit).
let lettura: Promise<void> = Promise.resolve() // la lettura in corso: chi risponde per iscritto la aspetta, i clic no
async function carica($: EngineInterface, tutte: boolean, differenza = false): Promise<void> {
  if (inCorso) return
  inCorso = true
  lettura = leggiChat($, tutte, differenza)
  await lettura
}
async function leggiChat($: EngineInterface, tutte: boolean, differenza: boolean): Promise<void> {
  const complete = tutte || (!tutteLette && !differenza)
  const aDifferenza = differenza && !complete
  const nuove: Sessione[] = []
  let scritte = 0 // quante di `nuove` sono già nell'elenco
  let cambiato = false
  const scriviLette = async () => {
    const pezzo = nuove.slice(scritte)
    scritte = nuove.length
    if (await unisci($, pezzo)) cambiato = true
  }
  try {
    // Il giro veloce (solo la prima pagina) non scrive «Aggiorno…»: resta «Aggiornato …» finché cambia davvero.
    if (complete) await scriviStato($, 'Aggiorno…')
    const ora = new Date(await $.clock.now())
    const note = aDifferenza ? await read($, elenco) : []
    let dopo: string | undefined
    let finite = false // il server ha dato l'ultima pagina
    // Con pagine piccole (guardia del kit): il giro veloce legge 5 pagine e si scrive ogni 25 pagine.
    const piccole = () => passo < 100
    const pagine = () => (complete || aDifferenza ? Math.ceil((PAGINE_TUTTE * 100) / passo) : piccole() ? 5 : 1)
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
      const lette = righe.filter(r => r?.id).map(daRiga)
      nuove.push(...lette)
      dopo = j?.last_id
      finite = !j?.has_more || !dopo || righe.length === 0
      // Lettura a differenza: questa pagina è tutta già nota e uguale (com'è nel salvato) → le più vecchie pure.
      if (aDifferenza && lette.length > 0 && giaUguali(note, lette, x => comeSalvata(x, ora))) break
      if (finite || p === pagine() - 1) break
      // Altre pagine in arrivo: la prima si mostra subito, poi ogni SCRIVI_OGNI pagine.
      if (p % (piccole() ? 25 : SCRIVI_OGNI) === 0) {
        await scriviLette()
        await scriviStato($, VECCHIE)
      }
    }
    await scriviLette()

    // I progetti dopo la lista: non la fanno mai aspettare.
    if (await unisci($, await progetti($, nuove))) cambiato = true
    // v0.7.0: dopo una lettura COMPLETA arrivata fino all'ultima pagina, le chat che il server non dà più (cancellate)
    // escono dall'elenco. Mai nelle letture a differenza né nei giri veloci: lì manca per forza qualcosa.
    if (complete && finite) {
      const viste = new Set(nuove.map(x => x.id))
      if ((await read($, elenco)).some(x => !viste.has(x.id))) {
        await update($, elenco, l => l.filter(x => viste.has(x.id)))
        cambiato = true
      }
    }
    if (complete || aDifferenza) tutteLette = true
    // v0.7.0: l'elenco intero nel negozio (al massimo una volta al minuto), per la partenza veloce della prossima chat.
    if (complete || aDifferenza || cambiato || salvaInAttesa) void salvaElenco($).catch(() => undefined)
    // Dopo la lista, mai dentro un clic; rilegge solo le chat cambiate (le altre costano zero chiamate).
    void aggiornaCose($).catch(() => undefined)
    const adesso = new Date(await $.clock.now())
    await scriviStato($, `Aggiornato ${quando(adesso.toISOString(), adesso)}`)
  } catch (err) {
    const perche = String((err as Error)?.message ?? err).slice(0, 160)
    // Quello che è già nel pannello resta; le pagine lette ma non ancora scritte si aggiungono.
    await scriviLette().catch(() => undefined)
    await scriviStato($, `${NON_LETTE}: ${perche}`).catch(() => undefined)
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
  if (giorno(r) === giorno(new Date(o.getTime() + 86_400_000))) return `domani ${hm}` // v0.6.4: «⏰ torna domani 08:00»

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
    // zitto: resta la versione che c'è, si riprova fra un'ora o alla prossima chat
  }
}

// ── v0.8.0 · Memoria comune e fotografia per la pagina (pezzo 5 DECISO del piano; Mario 03/12: «strada capiente») ──
// Il quaderno è il `db` della pagina «Da fare per Mario» (artefatto privato di Mario). La colonna ci parla con lo
// strumento `ArtifactData` (`$.tool.call`): niente modello, niente token (sonde del 03/12: nessuna finestra di permesso,
// ~0,4 s a chiamata). Due documenti: `memoria/stato` (✓ fatte, ⏰ più tardi, 📌, uguali in tutte le chat) e
// `quadro/adesso` (la fotografia delle cose, che la pagina mostra anche con tutte le chat spente).
// Regole: mai dentro un disegno; i clic rispondono subito col negozio di questa chat (come prima) e il quaderno viene
// dopo, su un timer; una chiamata alla volta; se il quaderno non risponde la colonna lavora ESATTAMENTE come prima.
// Quello che arriva dal quaderno lo scrive anche la pagina (cioè chi la apre): sono DATI, controllati campo per campo.
export const PAGINA = 'https://claude.ai/artifact/VKEQsDXECH91eVxZmdEhHy'
const MEMORIA = { collection: 'memoria', doc_id: 'stato' } as const
const QUADRO = { collection: 'quadro', doc_id: 'adesso' } as const
const ERRORI_MAX = 3 // errori di fila prima di spegnere il quaderno (fino al prossimo avvio)
const TETTO_FATTE = 400
const TETTO_DOPO = 200
const TETTO_FISSATE = 40
const TETTO_TOLTE = 400
const TOLTE_MS = 7 * GIORNO_MS // un «↺ rimetti» si ricorda 7 giorni
const TETTO_CHIAVE = 400 // caratteri di una chiave (id + tipo + 60 di titolo + msg: ben sotto)
const FOTO_COSE = 80
const FOTO_PERSE = 40
const FOTO_LAVORANO = 20
const FOTO_TETTO = 200_000 // caratteri della fotografia (un documento del quaderno sta in 256 KiB)
const FOTO_MIN_MS = 3 * 60_000 // la fotografia cambiata: al massimo una scrittura ogni 3 minuti
const FOTO_RINFRESCA_MS = 30 * 60_000 // anche uguale: ogni 30 minuti (per «aggiornato alle…» della pagina)
const LEGGERO_MS = 15 * 60_000 // senza PC: giro leggero a fine turno al massimo ogni 15 minuti
const FISSATA = 'fissata:'

// Esito di una chiamata al quaderno. `dati` = il documento letto (oggetto, non ancora controllato).
export type Esito = {
  ok: boolean
  dati: Record<string, unknown> | null
  versione: number | null
  assente: boolean
  rifiutato: boolean
  conflitto: boolean
}
const FALLITO: Esito = { ok: false, dati: null, versione: null, assente: false, rifiutato: false, conflitto: false }

let quadernoSpento = false
let erroriDiFila = 0
// Una chiamata al quaderno alla volta: ogni lavoro si mette in fila dietro al precedente.
let fila: Promise<unknown> = Promise.resolve()
function inFila<T>(fai: () => Promise<T>): Promise<T> {
  const p = fila.then(fai, fai)
  fila = p.catch(() => undefined)

  return p
}

// Un rifiuto di permesso (in una chat con un'altra modalità di permessi): si smette subito, niente insistenze.
const RIFIUTO = /permission|not permitted|not allowed|denied|requires approval|permess|rifiutat|non consentit/i
const oggetto = (v: unknown): v is Record<string, unknown> => !!v && typeof v === 'object' && !Array.isArray(v)
const numero = (v: unknown): number | null => (typeof v === 'number' && Number.isInteger(v) && v >= 0 ? v : null)

// Il documento letto dal testo della risposta: il campo `data` del risultato arriva VUOTO (sonda del 03/12); quello
// vero sta nel testo, nel primo oggetto JSON dopo la riga che comincia con «=== BEGIN ARTIFACT DB».
export function docDalTesto(testo: string): { data: Record<string, unknown>; version: number | null } | null {
  const riga = testo.search(/^=== BEGIN ARTIFACT DB/m)
  if (riga < 0) return null
  const capo = testo.indexOf('\n', riga)
  if (capo < 0) return null
  const j = jsonDa(testo, testo.indexOf('{', capo))
  if (!oggetto(j) || !oggetto(j.data)) return null

  return { data: j.data, version: numero(j.version) }
}

function spegni($: EngineInterface): void {
  quadernoSpento = true
  void scriviComune($, 'spento').catch(() => undefined)
}

async function scriviComune($: EngineInterface, v: Comune): Promise<void> {
  if ((await read($, comune)) !== v) await update($, comune, () => v)
}

// La sola porta verso il quaderno. Non lancia mai: risponde con un Esito.
export async function quaderno(
  $: EngineInterface,
  args: { action: 'get' | 'set'; collection: string; doc_id: string; data?: Record<string, unknown>; if_version?: number },
): Promise<Esito> {
  if (quadernoSpento) return { ...FALLITO, rifiutato: true }
  const sbaglio = (): Esito => {
    if (++erroriDiFila >= ERRORI_MAX) spegni($)
    return FALLITO
  }
  let r: any
  try {
    r = await $.tool.call({ tool: 'ArtifactData', url: PAGINA, ...args })
  } catch {
    return sbaglio()
  }
  if (!oggetto(r)) return sbaglio()
  if (typeof r.deny === 'string') {
    spegni($)
    return { ...FALLITO, rifiutato: true }
  }
  const testo = typeof r.text === 'string' ? r.text : ''
  if (r.isError) {
    // Scrittura su un documento cambiato nel frattempo: «… it is now at version N …». Non è un guasto.
    if (/version_mismatch/.test(testo)) {
      erroriDiFila = 0
      const n = /now at version\s+(\d{1,12})/i.exec(testo)

      return { ...FALLITO, conflitto: true, versione: n ? Number(n[1]) : null }
    }
    if (RIFIUTO.test(testo)) {
      spegni($)
      return { ...FALLITO, rifiutato: true }
    }

    return sbaglio()
  }
  const res = oggetto(r.result) ? r.result : {}
  if (args.action === 'set') {
    const w = oggetto(res.db_write) ? res.db_write : {}
    if (w.committed === false) return sbaglio()
    erroriDiFila = 0

    return { ...FALLITO, ok: true, versione: numero(w.version) }
  }
  const lettura = oggetto(res.db_read) ? res.db_read : {}
  if (lettura.found === false) {
    erroriDiFila = 0
    return { ...FALLITO, ok: true, assente: true }
  }
  const doc = docDalTesto(testo)
  const primo: unknown = Array.isArray(lettura.docs) ? lettura.docs[0] : undefined
  const versione = doc?.version ?? (oggetto(primo) ? numero(primo.version) : null)
  // Se un giorno `data` arriva pieno nel risultato, va bene lo stesso.
  const dati = doc?.data ?? (oggetto(primo) && oggetto(primo.data) && Object.keys(primo.data).length > 0 ? primo.data : null)
  if (!dati || versione === null) return sbaglio()
  erroriDiFila = 0

  return { ...FALLITO, ok: true, dati, versione }
}

// ── memoria/stato ──
const VUOTA: Memoria = { fatte: {}, dopo: {}, tolte: {}, fissate: [], agg: '' }
const buonaData = (v: unknown): v is string => typeof v === 'string' && v.length <= 40 && Number.isFinite(Date.parse(v))
const buonaChiave = (k: string) => k.length > 0 && k.length <= TETTO_CHIAVE
const buonId = (v: unknown): v is string => typeof v === 'string' && /^[\w-]{1,100}$/.test(v)

function mappaDate(v: unknown, tetto: number): Record<string, string> {
  if (!oggetto(v)) return {}
  const buone = Object.entries(v).filter((x): x is [string, string] => buonaChiave(x[0]) && buonaData(x[1]))

  // Più voci del tetto (scritte da chissà chi): si tengono le più recenti.
  return Object.fromEntries(buone.sort((a, b) => Date.parse(b[1]) - Date.parse(a[1])).slice(0, tetto))
}

// Quello che arriva dal quaderno, ripulito: campi coi tipi giusti, lunghezze tagliate, il resto ignorato.
export function pulisciMemoria(v: unknown): Memoria {
  if (!oggetto(v)) return { ...VUOTA }
  const fissate = Array.isArray(v.fissate) ? [...new Set(v.fissate.filter(buonId))].slice(0, TETTO_FISSATE) : []

  return {
    fatte: mappaDate(v.fatte, TETTO_FATTE),
    dopo: mappaDate(v.dopo, TETTO_DOPO),
    tolte: mappaDate(v.tolte, TETTO_TOLTE),
    fissate,
    agg: buonaData(v.agg) ? v.agg : '',
  }
}

// Un clic di questa chat non ancora scritto nel quaderno. `fino` = scadenza di «⏰ più tardi».
export type Clic = { k: string; cosa: 'fatta' | 'dopo' | 'tolta' | 'fissa' | 'sfissa'; alle: string; fino?: string }
export type Locale = { fatte: readonly string[]; rinvii: Readonly<Record<string, string>>; fissate: readonly string[] }

// UNIONE fra il quaderno e il negozio di questa chat, poi i clic di questa chat non ancora scritti (vincono loro: sono
// i più nuovi). Per una chiave presente da due parti vince la data più recente. Le fatte del negozio non hanno data:
// valgono «da sempre», quindi un «↺ rimetti» scritto nel quaderno (`tolte`) le batte e la cosa non rinasce.
export function unisciMemoria(r: Memoria, l: Locale, clic: readonly Clic[], ora: number): Memoria {
  const adessoIso = new Date(ora).toISOString()
  const tolte: Record<string, string> = Object.fromEntries(Object.entries(r.tolte).filter(([, t]) => ora - Date.parse(t) <= TOLTE_MS))
  const fatte: Record<string, string> = { ...r.fatte }
  for (const k of l.fatte) if (buonaChiave(k) && !(k in fatte) && !(k in tolte)) fatte[k] = adessoIso
  const dopo: Record<string, string> = { ...r.dopo }
  for (const [k, fino] of Object.entries(l.rinvii)) {
    if (!buonaChiave(k) || !buonaData(fino) || k in tolte) continue
    if (!dopo[k] || Date.parse(fino) > Date.parse(dopo[k]!)) dopo[k] = fino
  }
  let fissate = [...new Set([...l.fissate.filter(buonId), ...r.fissate])].filter(id => !(FISSATA + id in tolte))
  for (const c of clic) {
    if (c.cosa === 'fatta') {
      fatte[c.k] = c.alle
      delete tolte[c.k]
    } else if (c.cosa === 'dopo' && c.fino) {
      dopo[c.k] = c.fino
      delete tolte[c.k]
    } else if (c.cosa === 'tolta') {
      delete fatte[c.k]
      delete dopo[c.k]
      tolte[c.k] = c.alle
    } else if (c.cosa === 'fissa') {
      fissate = [c.k, ...fissate.filter(x => x !== c.k)]
      delete tolte[FISSATA + c.k]
    } else if (c.cosa === 'sfissa') {
      fissate = fissate.filter(x => x !== c.k)
      tolte[FISSATA + c.k] = c.alle
    }
  }
  // Una «rimessa» batte la fatta e il rinvio più vecchi; le scadenze passate da più di un giorno si tolgono.
  for (const [k, t] of Object.entries(fatte)) if (tolte[k] && Date.parse(tolte[k]!) >= Date.parse(t)) delete fatte[k]
  for (const [k, fino] of Object.entries(dopo)) if (tolte[k] || ora - Date.parse(fino) > GIORNO_MS) delete dopo[k]
  const piuNuove = (m: Record<string, string>, tetto: number) =>
    Object.fromEntries(Object.entries(m).sort((a, b) => Date.parse(b[1]) - Date.parse(a[1])).slice(0, tetto))

  return {
    fatte: piuNuove(fatte, TETTO_FATTE),
    dopo: piuNuove(dopo, TETTO_DOPO),
    tolte: piuNuove(tolte, TETTO_TOLTE),
    fissate: fissate.slice(0, TETTO_FISSATE),
    agg: adessoIso,
  }
}

// Stesso contenuto (senza `agg` e senza badare all'ordine delle chiavi).
const ordinata = (m: Record<string, string>) => Object.entries(m).sort((a, b) => a[0].localeCompare(b[0]))
const stessaMemoria = (a: Memoria, b: Memoria) =>
  JSON.stringify([ordinata(a.fatte), ordinata(a.dopo), ordinata(a.tolte), a.fissate]) ===
  JSON.stringify([ordinata(b.fatte), ordinata(b.dopo), ordinata(b.tolte), b.fissate])

let clicInAttesa: Clic[] = []
let memoriaInFila = false // c'è già un giro della memoria in fila che non è partito: prenderà anche i clic nuovi

// Dopo un clic (o all'avvio, o ogni 5 minuti): il giro della memoria parte su un timer, mai dentro il clic.
function mandaMemoria($: EngineInterface, nuovi: readonly Clic[] = []): void {
  if (quadernoSpento) return
  clicInAttesa.push(...nuovi)
  if (memoriaInFila) return
  memoriaInFila = true
  $.clock.after(0, () => void inFila(async () => {
    memoriaInFila = false
    await giroMemoria($)
  }).catch(() => undefined))
}

async function locale($: EngineInterface): Promise<Locale> {
  return { fatte: await read($, fatte), rinvii: await read($, rinvii), fissate: await read($, fissate) }
}

// Il risultato dell'unione nel negozio di questa chat (solo quello che cambia: ogni scrittura ridisegna).
async function applicaLocale($: EngineInterface, m: Memoria): Promise<void> {
  const nuoveFatte = Object.entries(m.fatte).sort((a, b) => Date.parse(b[1]) - Date.parse(a[1])).map(x => x[0])
  const prima = await locale($)
  if (JSON.stringify([...prima.fatte].sort()) !== JSON.stringify([...nuoveFatte].sort())) {
    await update($, fatte, () => nuoveFatte)
    await $.store.set('fatte', nuoveFatte)
  }
  if (JSON.stringify(ordinata({ ...prima.rinvii })) !== JSON.stringify(ordinata(m.dopo))) {
    await update($, rinvii, () => ({ ...m.dopo }))
    await $.store.set('dopo', { ...m.dopo })
  }
  if (JSON.stringify(prima.fissate) !== JSON.stringify(m.fissate)) {
    await update($, fissate, () => [...m.fissate])
    await $.store.set('fissate', [...m.fissate])
  }
}

// get → unione → set con la versione letta (senza, se il documento non c'è); su version_mismatch si rilegge e si
// riprova UNA volta. Poi il risultato va nel negozio di questa chat.
async function giroMemoria($: EngineInterface): Promise<void> {
  let letto = await quaderno($, { action: 'get', ...MEMORIA })
  for (let prova = 0; prova < 2 && letto.ok; prova++) {
    await scriviComune($, 'ok')
    const remota = letto.assente ? VUOTA : pulisciMemoria(letto.dati)
    const usati = [...clicInAttesa]
    const ora = await $.clock.now()
    const unita = unisciMemoria(remota, await locale($), usati, ora)
    const vuota = !unita.fissate.length && ![unita.fatte, unita.dopo, unita.tolte].some(m => Object.keys(m).length)
    const daScrivere = letto.assente ? !vuota : !stessaMemoria(remota, unita)
    if (daScrivere) {
      const scritto = await quaderno($, {
        action: 'set', ...MEMORIA, data: unita, ...(letto.assente || letto.versione === null ? {} : { if_version: letto.versione }),
      })
      if (scritto.conflitto && prova === 0) {
        letto = await quaderno($, { action: 'get', ...MEMORIA })
        continue
      }
      if (!scritto.ok) return
    }
    clicInAttesa = clicInAttesa.filter(c => !usati.includes(c))
    // I clic arrivati mentre si scriveva restano in attesa (li prende il prossimo giro) ma valgono già qui.
    await applicaLocale($, unisciMemoria(unita, await locale($), clicInAttesa, ora))

    return
  }
}

// ── quadro/adesso: la fotografia per la pagina ──
const tagliaTesto = (t: string, n: number) => (t.length > n ? t.slice(0, n - 1) + '…' : t)
function rigaFoto(c: Cosa): RigaFoto {
  return {
    k: chiaveFatta(c),
    tipo: c.tipo,
    icona: ICONA[c.tipo],
    titolo: tagliaTesto(c.titolo, 200),
    testo: tagliaTesto(c.testo, 1200),
    progetto: c.progetto,
    colore: colore(c.progetto),
    chat: c.chat,
    link: `https://claude.ai/code/${c.sessione}`,
    quando: c.quando,
  }
}

// Le cose come le mostra la colonna (stesse di `coseDaMostrare`: senza doppioni né superate), TUTTE, non solo le
// recenti (la pagina filtra da sé); senza le fatte e le rimandate non scadute. Le più urgenti e più nuove prima.
export function fotografia(
  lette: Record<string, { cose: Cosa[] }>,
  lettePerse: Record<string, Cosa[]>,
  tutte: readonly Sessione[],
  via: ReadonlySet<string>,
  rimandate: Readonly<Record<string, string>>,
  adesso: Date,
  da: string,
): Foto {
  const oggi = coseDaMostrare(lette, tutte, adesso)
  const libera = (c: Cosa) => !via.has(chiaveFatta(c)) && !rinviata({ ...rimandate }, c, adesso)
  const ordine = (a: Cosa, b: Cosa) =>
    Number(a.tipo === 'controllo') - Number(b.tipo === 'controllo') || URGENZA[a.tipo] - URGENZA[b.tipo] || b.quando.localeCompare(a.quando)

  return {
    da,
    cose: oggi.filter(libera).sort(ordine).slice(0, FOTO_COSE).map(rigaFoto),
    perse: forsePerse(lettePerse, oggi, tutte, adesso).filter(libera).slice(0, FOTO_PERSE).map(rigaFoto),
    lavorano: tutte
      .filter(s => s.secchio.endsWith('WORKING') && !finita(s))
      .slice(0, FOTO_LAVORANO)
      .map(s => ({ titolo: tagliaTesto(nomeChat(s), 200), link: `https://claude.ai/code/${s.id}`, progetto: nomeProgetto(s.progetto) })),
  }
}

// Il nome di QUESTA chat (per «aggiornato da…»): l'id del server è nella variabile della chat cloud, «cse_…» = «session_…».
// La variabile si legge una volta sola per avvio.
let questaCoda: string | null = null
async function nomeQuesta($: EngineInterface, tutte: readonly Sessione[]): Promise<string> {
  if (questaCoda === null) {
    const id = String((await $.env.get('CLAUDE_CODE_REMOTE_SESSION_ID').catch(() => undefined)) ?? '')
    questaCoda = /^[\w-]{1,100}$/.test(id) && id.includes('_') ? id.slice(id.indexOf('_') + 1) : ''
  }
  const coda = questaCoda
  const s = coda ? tutte.find(x => x.id.endsWith('_' + coda)) : undefined

  return s ? nomeChat(s) : 'una chat'
}

let fotoAlle = -Infinity // ultima prova di scrittura
let fotoScritta = '' // contenuto dell'ultima scrittura riuscita
let fotoVersione: number | null = null
let fotoInFila = false

// Alla fine di `aggiornaCose`: la fotografia si scrive solo se è cambiata (al massimo una volta ogni 3 minuti) e
// comunque ogni 30 minuti, per rinfrescare «aggiornato alle…».
async function mandaFoto($: EngineInterface, lette: Record<string, { cose: Cosa[] }>, adesso: Date): Promise<void> {
  if (quadernoSpento || fotoInFila) return
  const ora = adesso.getTime()
  const passato = ora - fotoAlle
  if (passato < FOTO_MIN_MS) return
  const tutte = await read($, elenco)
  const foto = fotografia(lette, await read($, perse), tutte, new Set(await read($, fatte)), await read($, rinvii), adesso, await nomeQuesta($, tutte))
  // Troppo grande (testi lunghi con tanti accenti): via prima le perse in fondo, poi le cose in fondo.
  while (JSON.stringify(foto).length > FOTO_TETTO && (foto.perse.length || foto.cose.length)) {
    if (foto.perse.length) foto.perse.pop()
    else foto.cose.pop()
  }
  const contenuto = JSON.stringify(foto)
  if (contenuto === fotoScritta && passato < FOTO_RINFRESCA_MS) return
  fotoAlle = ora
  fotoInFila = true
  void inFila(async () => {
    fotoInFila = false
    await scriviFoto($, { aggiornato: adesso.toISOString(), ...foto }, contenuto)
  }).catch(() => undefined)
}

// set con la versione dell'ultima scrittura; su version_mismatch la versione nuova è scritta nell'errore (se no si
// rilegge) e si riprova UNA volta. La fotografia è di chi scrive per ultimo: niente unione.
async function scriviFoto($: EngineInterface, dati: Record<string, unknown>, contenuto: string): Promise<void> {
  let versione = fotoVersione
  for (let prova = 0; prova < 2; prova++) {
    const w = await quaderno($, { action: 'set', ...QUADRO, data: dati, ...(versione === null ? {} : { if_version: versione }) })
    if (w.ok) {
      fotoVersione = w.versione
      fotoScritta = contenuto
      await scriviComune($, 'ok')
      return
    }
    if (!w.conflitto) return
    versione = w.versione
    if (versione === null) {
      const g = await quaderno($, { action: 'get', ...QUADRO })
      if (!g.ok) return
      versione = g.versione
    }
  }
}

// Senza l'app del PC (telefono): a fine turno, al massimo ogni 15 minuti, il giro leggero (prima pagina delle chat +
// `aggiornaCose`) SOLO per tenere fresca la fotografia della pagina. Mario non voleva letture «per il pannello» sul
// telefono: queste non disegnano niente, servono alla pagina. Solo se il quaderno ha già risposto (sennò a che serve).
let leggeroAlle = -Infinity
async function giroLeggero($: EngineInterface): Promise<void> {
  if (quadernoSpento || (await read($, comune)) !== 'ok' || (await suPc($))) return
  const ora = await $.clock.now()
  if (ora - leggeroAlle < LEGGERO_MS) return
  leggeroAlle = ora
  await carica($, false)
}

// ── v0.9.0 · Il postino (Mario 04/12, scheda D12: 1; docs/PIANO-DOMANDE.md «Il postino») ──
// Nella pagina il collegamento «Claude Code Remote» non si carica: la pagina scrive le richieste in `richieste/<id>` e
// la colonna, in ogni chat dove gira, le porta. Zero token (solo codice). Mai due invii uguali: si «prende» la
// richiesta con `if_version` e chi arriva secondo trova il conflitto e salta.
const POSTA = 'richieste'
const POSTINO_MS = 3 * 60_000
const PRESA_MS = 10 * 60_000
const TENTATIVI_MAX = 5
const PER_GIRO = 5
const PAGINE_ORIGINE = 30
export type Richiesta = {
  id: string
  versione: number
  dati: Record<string, unknown>
  tipo: 'messaggio' | 'origine'
  stato: string
  testo: string
  a: { chat_id: string; chat_titolo: string; catena: string; repo: string; tutta_catena: boolean; nata: string }
  provata_da: string[]
  schede: string[]
  scheda: string
  cerca: string
  tentativi: number
  presa: string
  creata: string
}

// Tutti i documenti di una lettura (list/query): uno per riga fra «=== BEGIN ARTIFACT DB» e «=== END ARTIFACT DB».
export function docsDalTesto(testo: string): { id: string; data: Record<string, unknown>; version: number | null }[] {
  const inizio = testo.search(/^=== BEGIN ARTIFACT DB/m)
  if (inizio < 0) return []
  const resto = testo.slice(inizio)
  const fine = resto.search(/^=== END ARTIFACT DB/m)
  const out: { id: string; data: Record<string, unknown>; version: number | null }[] = []
  for (const l of (fine < 0 ? resto : resto.slice(0, fine)).split('\n').slice(1)) {
    const t = l.trim()
    if (!t.startsWith('{')) continue
    try {
      const j = JSON.parse(t)
      if (oggetto(j) && typeof j.id === 'string' && oggetto(j.data)) out.push({ id: j.id, data: j.data, version: numero(j.version) })
    } catch {
      // riga rotta: saltata
    }
  }

  return out
}

const corto = (v: unknown, n: number): string => (typeof v === 'string' ? v.slice(0, n) : '')
export function pulisciRichiesta(id: string, d: Record<string, unknown>, versione: number | null): Richiesta | null {
  // v0.9.3: la pagina chiede l'origine con «origine2»: le colonne fino alla 0.9.2 non la conoscono e la lasciano stare
  // (04/12 17:55: una colonna vecchia, ancora accesa in un'altra chat, ha preso la prova e cercato nella chat sbagliata).
  // In `dati` resta «origine2», così anche dopo un errore la richiesta torna libera solo per le colonne nuove.
  const tipo = d.tipo === 'origine2' ? 'origine' : d.tipo
  if (!buonId(id) || versione === null || (tipo !== 'messaggio' && tipo !== 'origine')) return null
  const a = oggetto(d.a) ? d.a : {}
  const r: Richiesta = {
    id,
    versione,
    dati: d,
    tipo: tipo as Richiesta['tipo'],
    stato: corto(d.stato, 20),
    testo: corto(d.testo, 60_000),
    a: { chat_id: corto(a.chat_id, 100), chat_titolo: corto(a.chat_titolo, 160), catena: corto(a.catena, 80), repo: corto(a.repo, 160), tutta_catena: a.tutta_catena === true, nata: buonaData(a.nata) ? a.nata : '' },
    provata_da: Array.isArray(d.provata_da) ? d.provata_da.filter((x): x is string => typeof x === 'string').map(x => x.slice(0, 80)).slice(0, 20) : [],
    schede: Array.isArray(d.schede) ? d.schede.filter(buonId).slice(0, 50) : [],
    scheda: buonId(d.scheda) ? d.scheda : '',
    cerca: corto(d.cerca, 120),
    tentativi: numero(d.tentativi) ?? 0,
    presa: buonaData(d.presa) ? d.presa : '',
    creata: buonaData(d.creata) ? d.creata : '',
  }
  if (r.tipo === 'messaggio' && !r.testo) return null
  if (r.tipo === 'origine' && (!r.scheda || !r.cerca)) return null

  return r
}

type Risposta = { ok: boolean; testo: string; versione: number | null; conflitto: boolean; rifiutato: boolean }
const NO: Risposta = { ok: false, testo: '', versione: null, conflitto: false, rifiutato: false }
// La porta del postino verso la pagina: come `quaderno`, ma i suoi errori non spengono la memoria comune.
// v0.11.1 (C6 20-6): `action` obbligatoria, come vuole lo strumento (prima: errore di tipi TS2769).
async function posta($: EngineInterface, args: { action: 'get' | 'set' | 'update' | 'delete' | 'list' | 'query' | 'batch' } & Record<string, unknown>): Promise<Risposta> {
  let r: any
  try {
    r = await $.tool.call({ tool: 'ArtifactData', url: PAGINA, ...args })
  } catch {
    return NO
  }
  if (!oggetto(r)) return NO
  if (typeof r.deny === 'string') return { ...NO, rifiutato: true }
  const testo = typeof r.text === 'string' ? r.text : ''
  if (r.isError) return { ...NO, testo, conflitto: /version_mismatch/.test(testo), rifiutato: !/version_mismatch/.test(testo) && RIFIUTO.test(testo) }
  const res = oggetto(r.result) ? r.result : {}
  const w = oggetto(res.db_write) ? res.db_write : null
  if (w && w.committed === false) return NO

  return { ok: true, testo, versione: w ? numero(w.version) : null, conflitto: false, rifiutato: false }
}

// Una scheda della pagina con dei campi cambiati: rilegge, unisce, scrive con la versione letta (2 prove).
async function cambiaScheda($: EngineInterface, id: string, campi: Record<string, unknown>): Promise<boolean> {
  for (let prova = 0; prova < 2; prova++) {
    const g = await posta($, { action: 'get', collection: 'domande', doc_id: id })
    const doc = g.ok ? docDalTesto(g.testo) : null
    if (!doc || doc.version === null) return false
    const w = await posta($, { action: 'set', collection: 'domande', doc_id: id, data: { ...doc.data, ...campi }, if_version: doc.version })
    if (w.ok) return true
    if (!w.conflitto) return false
  }

  return false
}

const ultimoPezzo = (repo: string): string => (repo.replace(/\.git$/, '').split('/').pop() ?? '').toLowerCase()
// Le chat della catena dello stesso repo fra quelle che la colonna conosce, dalla più nuova.
async function anelli($: EngineInterface, tutte: Sessione[], a: Richiesta['a'], quanti: number): Promise<Sessione[]> {
  if (!a.catena) return []
  const re = new RegExp('(^|\\s)' + a.catena.replace(/[.*+?^${}()|[\]\\]/g, '\\$&') + '\\s+(\\d+)(?=\\s|$)')
  const candidati = tutte
    .map(s => ({ s, m: re.exec(s.titolo) }))
    .filter(x => x.m)
    .sort((x, y) => Number(y.m![2]) - Number(x.m![2]))
  const out: Sessione[] = []
  for (const c of candidati) {
    if (out.length >= quanti) break
    if (await stessoRepo($, c.s, a.repo)) out.push(c.s)
  }

  return out
}
async function stessoRepo($: EngineInterface, s: Sessione, repo: string): Promise<boolean> {
  const voluto = ultimoPezzo(repo)
  if (!voluto) return true
  // v0.9.2: il progetto dall'icona del titolo basta, senza chiedere al server: nelle chat col
  // kit la guardia può rifiutare get_session e il repo restava '' per sempre (B35, 04/12 11:35, mai portata).
  if (s.progetto) return norma(s.progetto) === norma(voluto)
  let r = (await $.store.get('repo:' + s.id)) as string | undefined
  if (r === undefined) {
    r = await repoDalServer($, s.id)
    await $.store.set('repo:' + s.id, r)
  }
  return ultimoPezzo(r) === voluto
}
// La chat a cui portare: l'ultima della catena (numero più alto) dello stesso repo, fra quelle che la colonna conosce;
// se no la chat scritta nella scheda. Per l'origine: la chat scritta (o quella col titolo uguale), mai l'ultima.
export async function destinatario($: EngineInterface, a: Richiesta['a'], ultima: boolean): Promise<{ id: string; titolo: string } | null> {
  const tutte = (await read($, elenco)).filter(s => !finita(s) && !/DOPPIONE/.test(s.titolo))
  if (ultima) {
    const [primo] = await anelli($, tutte, a, 1)
    if (primo) return { id: primo.id, titolo: primo.titolo.slice(0, 80) }
  }
  if (/^session_[A-Za-z0-9]{8,64}$/.test(a.chat_id)) {
    const s = tutte.find(x => x.id === a.chat_id)
    return { id: a.chat_id, titolo: (s?.titolo ?? a.chat_titolo).slice(0, 80) }
  }
  if (a.chat_titolo) {
    for (const s of tutte.filter(x => x.titolo.includes(a.chat_titolo))) if (await stessoRepo($, s, a.repo)) return { id: s.id, titolo: s.titolo.slice(0, 80) }
  }

  return null
}

// v0.9.1 · Origine di una scheda SENZA `chat_nata` (scritta prima del 04/12): `chat` cambia a ogni chat nuova
// della catena, quindi il messaggio d'origine può stare in una chat più vecchia della catena. Si leggono la chat scritta e
// le ANELLI_ORIGINE-1 prima di lei nella catena (chiuse comprese, non i doppioni, stesso repo; senza chat scritta: le
// ultime); vince il messaggio PIÙ VECCHIO con la parola, non il primo trovato (i richiami vengono dopo).
const ANELLI_ORIGINE = 12
const PAGINE_ANELLI = 150 // v0.9.2: in tutto, per tutta la catena (10 per chat non bastavano: prova vera D5, 04/12 13:08)
const MARGINE_NATA = 10 * 60_000
export async function chatDaCercare($: EngineInterface, a: Richiesta['a']): Promise<{ id: string; titolo: string }[]> {
  if (a.tutta_catena && a.catena) {
    const tutte = (await read($, elenco)).filter(s => !/DOPPIONE/.test(s.titolo))
    let catena = await anelli($, tutte, a, 400)
    const qui = catena.findIndex(s => s.id === a.chat_id)
    if (qui > 0) catena = catena.slice(qui)
    // v0.9.2: il messaggio d'origine non può stare in una chat nata DOPO la scheda (`nata` della scheda).
    const nata = Date.parse(a.nata)
    if (Number.isFinite(nata)) catena = catena.filter(s => !(Date.parse(s.creata) > nata + MARGINE_NATA))
    if (catena.length) return catena.slice(0, ANELLI_ORIGINE).map(s => ({ id: s.id, titolo: s.titolo.slice(0, 80) }))
  }
  const d = await destinatario($, a, false)
  return d ? [d] : []
}

// La parola cercata come parola intera: «M10» non deve trovare «M100» né «AM10».
export const haParola = (testo: string, chiave: string): boolean =>
  new RegExp('(^|[^\\p{L}\\p{N}])' + chiave.replace(/[.*+?^${}()|[\]\\]/g, '\\$&') + '(?![\\p{L}\\p{N}])', 'u').test(testo)

// Il PRIMO messaggio della chat che contiene la parola (non i richiami dopo): lettura all'indietro, al massimo 30 pagine.
export async function cercaNellaChat($: EngineInterface, id: string, chiave: string, maxPagine = PAGINE_ORIGINE, usata?: () => void): Promise<{ testo: string; quando: string } | null> {
  let prima: { testo: string; quando: string } | null = null
  let prima_id = ''
  for (let pagine = 0; pagine < maxPagine; pagine++) {
    usata?.()
    const c = await chiama($, 'list_events', { session_id: id, kinds: ['assistant'], limit: 100, ...(prima_id ? { before_id: prima_id } : {}) })
    const dati: any[] = Array.isArray(c?.data) ? c.data : []
    for (const ev of dati) {
      const blocchi = ev?.assistant?.internal_anthropic_catchall?.message?.content
      for (const b of Array.isArray(blocchi) ? blocchi : []) {
        if (b?.type === 'text' && typeof b.text === 'string' && haParola(b.text, chiave)) {
          const q = String(ev.created_at ?? '')
          if (!prima || q < prima.quando) prima = { testo: b.text.slice(0, 12_000), quando: q }
        }
      }
    }
    if (!c?.has_more || typeof c?.first_id !== 'string') break
    prima_id = c.first_id
  }

  return prima
}

let postinoSpento = false
let postinoAlle = -Infinity
let postinoInCorso = false
export const azzeraPostino = (): void => {
  postinoSpento = false
  postinoAlle = -Infinity
  postinoInCorso = false
}

async function giroPostino($: EngineInterface): Promise<void> {
  if (postinoSpento || postinoInCorso || quadernoSpento) return
  const ora = await $.clock.now()
  if (ora - postinoAlle < POSTINO_MS) return
  postinoAlle = ora
  postinoInCorso = true
  try {
    const l = await posta($, { action: 'list', collection: POSTA, query: { limit: 50 } })
    if (!l.ok) {
      if (l.rifiutato) postinoSpento = true
      return
    }
    const chi = await nomeQuesta($, await read($, elenco))
    const da = docsDalTesto(l.testo)
      .map(d => pulisciRichiesta(d.id, d.data, d.version))
      .filter((r): r is Richiesta => !!r && (r.stato === 'nuova' || (r.stato === 'presa' && !(ora - Date.parse(r.presa) < PRESA_MS))))
      .filter(r => !r.provata_da.includes(questaCoda || chi))
      .sort((x, y) => x.creata.localeCompare(y.creata))
      .slice(0, PER_GIRO)
    for (const r of da) {
      if (postinoSpento) return
      await porta($, r, new Date(ora).toISOString(), chi)
    }
  } finally {
    postinoInCorso = false
  }
}

async function porta($: EngineInterface, r: Richiesta, adesso: string, chi: string): Promise<void> {
  // 1. La prendo (se un'altra chat l'ha presa prima: conflitto, salto).
  const presa = { ...r.dati, stato: 'presa', presa: adesso, da: chi }
  const p = await posta($, { action: 'set', collection: POSTA, doc_id: r.id, data: presa, if_version: r.versione })
  if (!p.ok || p.versione === null) {
    if (p.rifiutato) postinoSpento = true
    return
  }
  const lascia = async (errore: string, conta: boolean, soloSchede = false): Promise<void> => {
    const tentativi = r.tentativi + (conta ? 1 : 0)
    const finita = soloSchede || tentativi >= TENTATIVI_MAX
    if (!soloSchede) await posta($, { action: 'set', collection: POSTA, doc_id: r.id, data: { ...presa, stato: finita ? 'non-riuscita' : 'nuova', tentativi, errore: errore.slice(0, 300) }, if_version: p.versione })
    if (finita && r.tipo === 'messaggio') {
      for (const s of r.schede) await cambiaScheda($, s, { consegna: { stato: 'non-riuscita', quando: adesso, errore: 'Il postino non è riuscito a portarla (' + errore.slice(0, 120) + '): usa «Copia il messaggio».' } })
    }
    if (finita && r.tipo === 'origine') await cambiaScheda($, r.scheda, { origine: { testo: '', nota: 'Il postino non è riuscito a leggere la chat (' + errore.slice(0, 120) + ').', cerca: r.cerca, quando: adesso } })
  }
  // v0.9.2: «non trovo la chat» dipende da quante chat conosce QUESTA colonna: conta una volta sola per chat, così la
  // prova un'altra chat (prima: 5 tentativi nella stessa chat in 4 minuti e la risposta di Mario restava ferma).
  const nonTrovo = async (): Promise<void> => {
    const provata_da = [...new Set([...r.provata_da, questaCoda || chi])].slice(-20)
    const finita = provata_da.length >= TENTATIVI_MAX
    await posta($, { action: 'set', collection: POSTA, doc_id: r.id, data: { ...presa, stato: finita ? 'non-riuscita' : 'nuova', tentativi: provata_da.length, provata_da, errore: 'non trovo la chat fra quelle che conosco' }, if_version: p.versione })
    if (finita) await lascia('non trovo la chat in ' + provata_da.length + ' colonne diverse', false, true)
  }
  try {
    if (r.tipo === 'messaggio') {
      const dest = await destinatario($, r.a, true)
      if (!dest) return await nonTrovo()
      await chiama($, 'send_message', { session_id: dest.id, message: r.testo })
      for (const s of r.schede) await cambiaScheda($, s, { consegna: { stato: 'fatta', quando: adesso, errore: '', a: dest.titolo, da: 'postino' } })
    } else {
      const dove = await chatDaCercare($, r.a)
      if (!dove.length) return await nonTrovo()
      let trovato: { testo: string; quando: string; chat: string } | null = null
      let restano = dove.length > 1 ? PAGINE_ANELLI : PAGINE_ORIGINE
      for (const [i, c] of dove.entries()) {
        if (restano < 1) break
        const parte = Math.max(Math.floor(restano / (dove.length - i)), Math.min(60, restano))
        const t = await cercaNellaChat($, c.id, r.cerca, parte, () => (restano -= 1))
        if (t && (!trovato || t.quando < trovato.quando)) trovato = { ...t, chat: c.titolo }
      }
      const nomi = dove.length > 1 ? 'Nelle ' + dove.length + ' chat della catena «' + r.a.catena + '»' : 'In «' + dove[0]!.titolo + '»'
      await cambiaScheda($, r.scheda, {
        origine: trovato
          ? { testo: trovato.testo, quando: trovato.quando, chat: trovato.chat, cerca: r.cerca }
          : { testo: '', nota: nomi + ' non trovo un messaggio con «' + r.cerca + '».', cerca: r.cerca, quando: adesso },
      })
    }
    await posta($, { action: 'delete', collection: POSTA, doc_id: r.id, if_version: p.versione })
  } catch (e) {
    const m = e instanceof Error ? e.message : String(e)
    // Un rifiuto di permesso in QUESTA chat: il postino qui si spegne, la richiesta torna libera per un'altra chat.
    if (RIFIUTO.test(m)) {
      postinoSpento = true
      return await lascia('permesso rifiutato in ' + chi, false)
    }
    await lascia(m || 'errore', true)
  }
}

// ── v0.10.0 · La colonna mostra le schede della pagina (Mario 05/12 ~02:20, DOMANDA 1 = 1; docs/PIANO-DOMANDE.md in
// fondo) ── Mario usa la pagina dal telefono e la colonna dal PC: erano due elenchi separati. La colonna LEGGE le schede
// aperte (zero token: ArtifactData, la stessa porta del postino) all'avvio, al massimo ogni 10 minuti e con «⟳ Aggiorna»;
// mai nel clic né nel disegno. Una scheda risposta/chiusa sparisce al giro dopo. Errore: si tiene l'ultima lettura;
// rifiuto (guardia del kit): si spegne solo questa parte, la colonna lavora come prima.
const SCHEDE_MS = 10 * 60_000
const STATI_APERTI = ['aperta', 'sospesa', 'verifica']
const TIPI_BUONI = new Set<Tipo>(['permesso', 'decisiva', 'domanda', 'passo', 'controllo'])
const schede = atom({ plugin: 'sessioni', key: 'schede' } as const, [] as Cosa[])
let schedeSpente = false
let schedeAlle = -Infinity
let schedeInCorso = false

// Il codice di una scheda («rvc--B242» → «B242»; «C31-2» → «C31»); '' per gli id senza codice (h14b90bff).
export function codiceScheda(id: string): string {
  const c = (id.split('--')[1] ?? '').replace(/-\d+$/, '')
  return /^[A-Z]{1,2}\d{1,4}$/.test(c) ? c : ''
}

// Una scheda della pagina → una cosa di «Da fare per te» (senza dove porta: lo mette `leggiSchede`).
export function cosaDaScheda(id: string, d: Record<string, unknown>): Cosa | null {
  if (!buonId(id) || !STATI_APERTI.includes(String(d.stato))) return null
  const titolo = corto(d.titolo, 300) || corto(d.domanda, 300)
  if (!titolo) return null
  const tipo = TIPI_BUONI.has(d.tipo as Tipo) ? (d.tipo as Tipo) : 'domanda'
  const scelte = Array.isArray(d.scelte)
    ? d.scelte.filter(oggetto).map(s => `${typeof s.n === 'number' ? s.n + '. ' : '• '}${corto(s.testo, 300)}`).filter(s => s.length > 3)
    : []
  const consiglio = oggetto(d.consiglio) && typeof d.consiglio.n === 'number' ? `Consiglio: ${d.consiglio.n}${d.consiglio.perche ? ' · ' + corto(d.consiglio.perche, 400) : ''}` : ''
  const testo = [corto(d.domanda, 2000), scelte.join('\n'), consiglio, corto(d.contesto, 2000)].filter(Boolean).join('\n\n').slice(0, TETTO_TESTO)
  const chat = oggetto(d.chat) ? d.chat : {}
  const nata = buonaData(d.nata) ? d.nata : buonaData(d.aggiornata) ? d.aggiornata : ''

  return {
    id: 'scheda:' + id,
    sessione: 'scheda|' + id,
    progetto: corto(d.progetto, 80),
    chat: corto(chat.titolo, 80) || 'pagina «Da fare»',
    tipo,
    titolo: (d.priorita === 1 ? '🧱 ' : '') + titolo,
    testo: testo || titolo,
    quando: nata,
    rif: '',
    msg: buonaData(d.aggiornata) ? d.aggiornata : '',
    link: typeof chat.link === 'string' && chat.link.startsWith('https://claude.ai/') ? chat.link : PAGINA,
    // Importata da un file vecchio (con `fonte`) e non scritta da una chat (senza `chat_nata`): fra le vecchie.
    vecchia: oggetto(d.fonte) && !oggetto(d.chat_nata),
    ...(d.priorita === 1 || d.priorita === 2 || d.priorita === 3 ? { priorita: d.priorita } : {}),
  }
}

// Doppioni: una cosa trovata nella chat e una scheda con lo stesso codice nello stesso progetto sono una riga sola:
// vince la scheda. Il codice si cerca nel titolo e nella prima riga del testo («👉 DA FARE TU (scheda B197)»).
export function conSchede(lista: readonly Cosa[], sch: readonly Cosa[]): Cosa[] {
  if (sch.length === 0) return [...lista]
  const codici = sch
    .map(s => ({ p: norma(s.progetto), c: codiceScheda(s.sessione.slice('scheda|'.length)) }))
    .filter(x => x.c)
  const doppia = (c: Cosa) => {
    const dove = `${c.titolo}\n${c.testo.split('\n')[0] ?? ''}`
    return codici.some(x => x.p === norma(c.progetto) && haParola(dove, x.c))
  }

  return [...lista.filter(c => !doppia(c)), ...sch]
}

async function leggiSchede($: EngineInterface, subito = false): Promise<void> {
  if (schedeSpente || schedeInCorso || quadernoSpento) return
  const ora = await $.clock.now()
  if (!subito && ora - schedeAlle < SCHEDE_MS) return
  schedeAlle = ora
  schedeInCorso = true
  try {
    // In fila col quaderno (una chiamata alla volta); quaderno spento (rifiuto o muto) = niente lettura.
    const l = await inFila(async () => (quadernoSpento ? null : await posta($, { action: 'query', collection: 'domande', query: { where: [['stato', 'in', STATI_APERTI]], limit: 1000 } })))
    if (!l) return
    if (!l.ok) {
      if (l.rifiutato) {
        schedeSpente = true
        await update($, schede, () => [])
      } else if (!l.conflitto && ++erroriDiFila >= ERRORI_MAX) spegni($) // un quaderno muto è muto per tutti
      return
    }
    erroriDiFila = 0
    const tutte = (await read($, elenco)).filter(s => !finita(s) && !/DOPPIONE/.test(s.titolo))
    const gruppi = new Map(tutte.map(s => [norma(nomeProgetto(s.progetto)), nomeProgetto(s.progetto)]))
    const dove = new Map<string, { id: string; titolo: string } | null>()
    const fuori: Cosa[] = []
    for (const doc of docsDalTesto(l.testo)) {
      const c = cosaDaScheda(doc.id, doc.data)
      if (!c) continue
      const d = doc.data
      const fonte = oggetto(d.fonte) ? d.fonte : {}
      const chat = oggetto(d.chat) ? d.chat : {}
      const repo = corto(fonte.repo, 160) || c.progetto
      // Il progetto col nome della colonna (i tasti in cima): dal repo, se no dal nome scritto nella scheda.
      c.progetto = gruppi.get(norma(ultimoPezzo(repo))) ?? gruppi.get(norma(c.progetto)) ?? nomeProgetto(ultimoPezzo(repo) || c.progetto)
      // v0.10.1 (Mario 08/12 14:13: «mi dice la sessione sbagliata, dentro non ci sono domande»): con `chat_nata` il
      // tocco apre la chat dove la domanda è NATA (lì si legge). `chat` la catena la sposta a ogni chat nuova:
      // serve al postino, non a leggere.
      const nataIn = oggetto(d.chat_nata) && /^session_[A-Za-z0-9]{8,64}$/.test(String(d.chat_nata.id)) ? d.chat_nata : null
      if (nataIn) {
        const id = String(nataIn.id)
        const nota = tutte.find(s => s.id === id)?.titolo ?? (await read($, elenco)).find(s => s.id === id)?.titolo ?? corto(nataIn.titolo, 80)
        c.link = `https://claude.ai/code/${id}`
        c.chat = ('nata in ' + (nota || 'chat d\'origine')).slice(0, 80)
        fuori.push(c)
        continue
      }
      // Senza `chat_nata` (schede importate): l'ULTIMA chat della catena (come il postino), se no la chat della scheda,
      // se no la pagina.
      const a: Richiesta['a'] = { chat_id: corto(chat.id, 100), chat_titolo: corto(chat.titolo, 160), catena: corto(d.catena, 80), repo, tutta_catena: false, nata: '' }
      const k = [a.catena, a.repo, a.chat_id, a.chat_titolo].join('|')
      if (!dove.has(k)) dove.set(k, a.catena || a.chat_id || a.chat_titolo ? await destinatario($, a, true).catch(() => null) : null)
      const dest = dove.get(k)
      if (dest) {
        c.link = `https://claude.ai/code/${dest.id}`
        c.chat = dest.titolo
      }
      fuori.push(c)
    }
    await update($, schede, () => fuori)
  } finally {
    schedeInCorso = false
  }
}

function statiChat(tutte: readonly Sessione[], adesso: Date): { lavorano: Sessione[]; errori: Sessione[] } {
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
    if (finita(s)) return null // «✗ DOPPIONE · non usare», «✓ CHIUSA»: mai nel quadro (foto di Mario 02/12 21:1x)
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
  const lavorano = tutte.filter(s => nelQuadro(s) === 'lavora')
  const errori = tutte.filter(s => nelQuadro(s) === 'errore')

  return { lavorano, errori }
}

// ── Dal telefono (C20, Mario 22/12) ── lì il pannello non si disegna: «/sessioni» risponde per iscritto (testo: elenco.ts).
const NON_LETTE = 'Non riesco a leggere le sessioni'
// Segni di stato davanti al titolo (cerchi, quadrati, cuori, libri): non sono l'icona del progetto.
const SEGNO_STATO = /^[\u{1F534}\u{1F535}\u{1F7E0}-\u{1F7EB}\u26AA\u26AB\u2B1B\u2B1C\u2764\u{1F9E1}\u{1F499}-\u{1F49C}\u{1F90D}\u{1F90E}\u{1F5A4}\u{1F4D2}-\u{1F4D9}\u2713\u2714\u2717\u2718\u2753]/u
const PITTOGRAMMA = /\p{Extended_Pictographic}(?:\uFE0F|[\u{1F3FB}-\u{1F3FF}]|\u200D\p{Extended_Pictographic}\uFE0F?)*/gu
export const iconaDi = (titolo: string): string =>
  (/^[^\p{L}]*/u.exec(titolo)?.[0].match(PITTOGRAMMA) ?? []).find(x => !SEGNO_STATO.test(x)) ?? ''

// Le domande vere di una chat che sta lavorando: l'ultimo suo messaggio coi blocchi del kit (l'ultimo in assoluto è cronaca).
// Prima i messaggi finali dei turni (uno per turno: una pagina copre giorni), poi, se non bastano, tutti i messaggi.
const testoFinale = (x: any, giu = 0): string => {
  if (!x || typeof x !== 'object' || giu > 5) return ''
  if (typeof x.result === 'string' && x.result.trim()) return x.result.trim()
  for (const v of Object.values(x)) {
    const t = testoFinale(v, giu + 1)
    if (t) return t
  }

  return ''
}
// Quanto dice di una domanda: 2 = ha le scelte, 1 = ha un testo (tabella), 0 = solo il titolo («⚠️ Aspettano te»).
const quantoDice = (testo: string): number => (scelte(testo).length ? 2 : testo.trim().includes('\n') ? 1 : 0)
const corta = (c: Pick<Cosa, 'tipo' | 'titolo' | 'testo'>): boolean =>
  (c.tipo === 'domanda' || c.tipo === 'decisiva') && quantoDice(c.testo) < 2 && codiceDi(c) !== ''
// `gia` = cose già lette. Le corte prendono il testo intero dal messaggio di prima con lo stesso codice (Mario 22/12 20:0x:
// tre decisive senza scelte, perché l'ultimo messaggio le nominava soltanto).
// `solo` = il codice chiesto da solo («/sessioni b342»): si cerca più indietro, perché la domanda può avere giorni (Mario 22/12
// 20:17, usciva «solo il titolo»: la ricerca si fermava ai messaggi finali anche quando il testo non c'era).
const intere = new Map<string, Pick<Cosa, 'titolo' | 'testo'>>() // testi già trovati, per non rileggere ogni volta
const PAGINE_SOLA = 30
const ENTRO_MS = 8_000 // tempo massimo della ricerca indietro; una domanda sola può aspettare di più
async function blocchiDi($: EngineInterface, s: Sessione, gia: readonly Cosa[] = [], solo = ''): Promise<Cosa[]> {
  let cose: Cosa[] = [...gia]
  const inizio = await $.clock.now()
  const manca = (c: Cosa): boolean => corta(c) && (!solo || codiceDi(c).toLowerCase() === solo)
  const basta = (ev: any, testo: string): boolean => {
    if (!testo) return false
    const pezzi = estraiCose(testo, nomeNelTitolo(s)).filter(x => x.tipo !== 'controllo')
    if (pezzi.length === 0) return false
    if (cose.length === 0) cose = comeCose(s, pezzi, { testo, msg: String(ev?.uuid ?? ''), quando: String(ev?.created_at ?? ''), tasti: [] })
    else cose = cose.map(c => {
      const intera = corta(c) ? pezzi.find(p => codiceDi(p) === codiceDi(c) && quantoDice(p.testo) > quantoDice(c.testo)) : undefined
      if (intera) intere.set(`${s.id}:${codiceDi(c)}`, { titolo: intera.titolo, testo: intera.testo })

      return intera ? { ...c, titolo: intera.titolo, testo: intera.testo } : c
    })

    return !cose.some(manca)
  }
  let prima: string | undefined
  for (let p = 0; p < (solo ? 5 : 1); p++) {
    const fine = await chiama($, 'list_events', { session_id: s.id, kinds: ['result'], limit: 100, ...(prima ? { before_id: prima } : {}) }).catch(() => null)
    for (const ev of (Array.isArray(fine?.data) ? [...fine.data] : []).reverse()) if (basta(ev, testoFinale(ev))) return cose
    prima = fine?.first_id
    if (!fine?.has_more || !prima) break
  }
  cose = cose.map(c => {
    const nota = corta(c) ? intere.get(`${s.id}:${codiceDi(c)}`) : undefined

    return nota && quantoDice(nota.testo) > quantoDice(c.testo) ? { ...c, ...nota } : c
  })
  if (cose.length > 0 && !cose.some(manca)) return cose
  prima = undefined
  for (let p = 0; p < (solo ? PAGINE_SOLA : PAGINE_EVENTI); p++) {
    if (p > 0 && (await $.clock.now()) - inizio > ENTRO_MS * (solo ? 3 : 1)) break
    const j = await chiama($, 'list_events', { session_id: s.id, kinds: ['assistant'], limit: 100, ...(prima ? { before_id: prima } : {}) })
    const eventi: any[] = Array.isArray(j?.data) ? j.data : []
    for (let i = eventi.length - 1; i >= 0; i--) {
      const ev = eventi[i]
      const msg = ev?.assistant?.internal_anthropic_catchall?.message ?? ev?.assistant?.message
      const testo = (Array.isArray(msg?.content) ? msg.content : []).map((b: any) => (b?.type === 'text' ? String(b.text ?? '') : '')).join('\n').trim()
      if (basta(ev, testo)) return cose
    }
    prima = j?.first_id
    if (!j?.has_more || !prima) break
  }

  return cose
}

// Il server dà la lista in ordine di creazione: la lettura veloce si ferma alle prime già note e non vede che una chat vecchia
// ma attiva è cambiata (nata il 10/12, ferma da un minuto). Le vive si rileggono una per una: poche e svelte.
const VIVE_MAX = 40
async function rinfresca($: EngineInterface): Promise<Set<string>> {
  const tutte = await read($, elenco)
  const via = superate(tutte)
  const da = (await $.clock.now()) - GIORNI_COSE * GIORNO_MS
  const vive = tutte.filter(s => !via.has(s.id) && !finita(s) && Date.parse(s.aggiornata || s.creata) > da)
    .sort((a, b) => b.aggiornata.localeCompare(a.aggiornata)).slice(0, VIVE_MAX)
  const nuove: Sessione[] = []
  await aGruppi(vive, INSIEME * 2, async s => {
    const r = await chiama($, 'get_session', { session_id: s.id }).catch(() => null)
    if (r?.id === s.id) nuove.push(daRiga(r))
  })
  if (nuove.length) await unisci($, nuove)

  return new Set(nuove.map(s => s.id))
}

export const tempi: Record<string, number> = {} // quanto dura ogni pezzo dell'ultimo elenco (ms), per misurare
export async function elencoScritto($: EngineInterface, args = '', comando = 'sessioni'): Promise<string> {
  let da = await $.clock.now()
  const segna = async (pezzo: string) => {
    const ora = await $.clock.now()
    tempi[pezzo] = ora - da
    da = ora
  }
  await lettura
  const fredda = (await read($, elenco)).length === 0
  await carica($, false, true)
  await segna('chat')
  const fresche = fredda ? null : await rinfresca($) // null = lista appena letta tutta: è già fresca
  await segna('chat vive')
  await Promise.all([aggiornaCose($), leggiSchede($, true).catch(() => undefined)])
  await segna('domande')
  const tutte = await read($, elenco)
  const adesso = new Date(await $.clock.now())
  const detto = await read($, stato)
  const vecchio = detto.startsWith(NON_LETTE)
  if (tutte.length === 0) return `${vecchio ? detto : NON_LETTE}. Riprova fra un minuto.`
  await nomeQuesta($, tutte)
  const perId = new Map(tutte.map(s => [s.id, s] as const))
  const lette = { ...(await read($, cose)) }
  const solo = /^\s*([a-z]{1,2}\d{1,4})\s*$/i.exec(args)?.[1]?.toLowerCase() ?? ''
  const mute = Object.keys(lette).map(id => perId.get(id)).filter((s): s is Sessione =>
    !!s && /WORKING/.test(s.secchio) && domande(s.titolo) > 0 && lette[s.id]!.cose.every(c => c.titolo.startsWith('Ha ')))
  await aGruppi(mute, INSIEME, async s => {
    const trovate = await blocchiDi($, s, [], solo).catch(() => [])
    if (trovate.length) lette[s.id] = { ...lette[s.id]!, cose: trovate }
  })
  const corte = Object.keys(lette).map(id => perId.get(id)).filter((s): s is Sessione => !!s && !mute.includes(s) && lette[s.id]!.cose.some(c => corta(c) && (!solo || codiceDi(c).toLowerCase() === solo)))
  await aGruppi(corte, INSIEME, async s => {
    lette[s.id] = { ...lette[s.id]!, cose: await blocchiDi($, s, lette[s.id]!.cose, solo).catch(() => lette[s.id]!.cose) }
  })
  await segna('domande di chi lavora')
  const via = new Set(await read($, fatte))
  const rimandate = await read($, rinvii)
  const daFare = conSchede(coseDaMostrare(lette, tutte, adesso), await read($, schede)).filter(c =>
    c.tipo !== 'controllo' && !via.has(chiaveFatta(c)) && !rinviata(rimandate, c, adesso) && recente(c, adesso) &&
    !diProva(perId.get(c.sessione)?.titolo ?? '') && !(c.riserva && adesso.getTime() - Date.parse(c.quando) > GIORNO_MS))
  // Archiviare non sposta la chat in cima alla lista: quelle che si mostrano si ricontrollano una per una.
  const archiviate = new Set<string>()
  await aGruppi(fresche ? [...new Set(daFare.map(c => c.sessione))].filter(id => !fresche.has(id)) : [], INSIEME, async id => {
    if (archiviata(await chiama($, 'get_session', { session_id: id }).catch(() => null))) archiviate.add(id)
  })
  await segna('archiviate')

  const conti = new Map<string, Map<string, number>>()
  for (const s of tutte) {
    const i = iconaDi(s.titolo)
    if (!i) continue
    const m = conti.get(nomeProgetto(s.progetto)) ?? new Map<string, number>()
    // L'icona vera è quella della chat capo; le altre contano poco (un progetto usciva 🃏, foto di Mario 22/12 19:33).
    conti.set(nomeProgetto(s.progetto), m.set(i, (m.get(i) ?? 0) + (/(?:^|[^\p{L}])(?:Principale|Main)\s/u.test(s.titolo) ? 1000 : 1)))
  }
  const icona = (progetto: string): string => [...(conti.get(progetto) ?? [])].sort((a, b) => b[1] - a[1])[0]?.[0].split('\u200D').pop() ?? colore(progetto) // il telefono spezza le emoji unite (👨🏻‍🍳): resta l'ultima
  const breve = (chat: string): string => chat.split(' · ')[0]!.trim()
  const questa = questaCoda ? 'session_' + questaCoda : ''
  const indirizzo = (id: string): string => `https://claude.ai/code/${id}`
  const stati = statiChat(tutte, adesso)
  const voci: Voce[] = daFare.filter(c => !archiviate.has(c.sessione)).map(c => ({
    progetto: nomeCorto(c.progetto), icona: icona(c.progetto), tipo: c.riserva ? 'ferma' : c.tipo, titolo: c.titolo, testo: c.testo, codice: codiceDi(c), segnate: domande(perId.get(c.sessione)?.titolo ?? ''),
    chat: breve(c.chat), link: c.link || indirizzo(c.sessione), qui: c.sessione === questa, quando: c.quando,
  }))
  // Rete di sicurezza: una chat viva col ❓, gialla o ferma non sparisce mai, anche se nei suoi messaggi non trovo la domanda.
  const conVoce = new Set(daFare.map(c => c.sessione))
  let rete = 0
  let vecchie = 0 // ferme da più di 3 giorni e senza una domanda: solo il conto, in fondo
  for (const s of daLeggere(tutte, adesso)) {
    const n = domande(s.titolo)
    if (conVoce.has(s.id) || archiviate.has(s.id) || diProva(s.titolo)) continue
    if (n === 0 && coloreDelTitolo(s.titolo) !== 'giallo' && !/BLOCKED/.test(s.secchio)) continue
    if (n === 0 && s.id === questa) continue
    if (n === 0 && adesso.getTime() - Date.parse(s.aggiornata || s.creata) > 3 * GIORNO_MS) {
      vecchie++
      continue
    }
    const p = nomeProgetto(s.progetto)
    const chat = breve(nomeChat(s))
    rete++
    voci.push({ progetto: nomeCorto(p), icona: icona(p), tipo: n > 0 ? 'domanda' : 'ferma', titolo: n === 0 ? `${chat}: ferma` : `${chat}: ${n === 1 ? 'una cosa' : `${n} cose`} per te`, testo: '', chat, link: indirizzo(s.id), qui: s.id === questa, quando: s.aggiornata })
  }
  Object.assign(tempi, { voci: voci.length, daRete: rete, chiLavora: mute.length, fredda: Number(fredda), rilette: fresche?.size ?? 0 })
  const gia = new Set(voci.map(v => v.link.split('/').pop()))
  for (const s of stati.errori) {
    if (gia.has(s.id) || conVoce.has(s.id) || diProva(s.titolo)) continue
    const p = nomeProgetto(s.progetto)
    voci.push({ progetto: nomeCorto(p), icona: icona(p), tipo: 'errore', titolo: `${breve(nomeChat(s))}: ferma per un errore`, testo: '', chat: breve(nomeChat(s)), link: indirizzo(s.id), qui: s.id === questa, quando: s.aggiornata })
  }
  const lavorano = stati.lavorano.map(s => ({ progetto: nomeCorto(nomeProgetto(s.progetto)), icona: icona(nomeProgetto(s.progetto)) }))
  const qui = perId.get(questa)
  // L'app mette «sessioni: » davanti alla prima riga: un titolo lì mostrerebbe i «###».
  const n = voci.filter(v => v.tipo !== 'ferma').length
  const pagina = `${/^\s*[a-z]{1,2}\d{1,4}\s*$/i.test(args) ? 'una domanda sola.' : args.trim() ? 'un progetto solo.' : n === 1 ? 'una cosa ti aspetta in tutto.' : `${n} cose ti aspettano in tutto.`}\n\n${rispondi(voci, lavorano, args, qui ? nomeCorto(nomeProgetto(qui.progetto)) : '', comando, [...conti.keys()].map(nomeCorto))}`
  const testo = vecchie && !args.trim() ? `${pagina}\n\n💤 ${vecchie === 1 ? 'Un\'altra chat ferma' : `Altre ${vecchie} chat ferme`} da più di 3 giorni, senza una domanda.` : pagina

  return vecchio ? `⚠️ Adesso le chat non si leggono: questo è l'elenco di prima.\n\n${testo}` : testo
}

export const register: Register = on => {
  on('session.start', async ($, e, next) => {
    await $.command.register({
      name: 'sessioni',
      description: 'Apre il pannello Sessioni: per ogni progetto le ultime in alto, poi tutte in fila',
    })
    if (await suPc($)) {
      void apri($)
      // v0.7.0: con l'elenco salvato, subito quello e poi la lettura a differenza; senza, tutto come prima.
      void partenza($).catch(() => undefined)
    } else void carica($, false, true).catch(() => undefined) // dal telefono: l'elenco è già letto quando Mario lo chiede (10 s la prima volta)
    const salvate = await $.store.get('fissate')
    if (Array.isArray(salvate)) await update($, fissate, () => salvate.filter((x): x is string => typeof x === 'string'))
    const giaFatte = await $.store.get('fatte')
    if (Array.isArray(giaFatte)) await update($, fatte, () => giaFatte.filter((x): x is string => typeof x === 'string'))
    const giaRimandate = await $.store.get('dopo')
    if (giaRimandate && typeof giaRimandate === 'object' && !Array.isArray(giaRimandate)) {
      const buone = Object.entries(giaRimandate as Record<string, unknown>).filter((x): x is [string, string] => typeof x[1] === 'string')
      await update($, rinvii, () => Object.fromEntries(buone))
    }
    // v0.8.0: la memoria comune all'avvio (anche senza PC), poi ogni 5 minuti col PC collegato. Sempre su un timer.
    mandaMemoria($)
    $.clock.every(OGNI_COSE_MS, () => void (async () => {
      if (await suPc($)) {
        mandaMemoria($)
        await aggiornaCose($)
        await leggiSchede($) // v0.10.0: al massimo ogni 10 minuti
      }
    })().catch(() => undefined))
    void aggiornaDomanda($) // chat già avviata (motore ripartito): la domanda rimasta aperta si ritrova da qui
    $.clock.every(VELOCE_MS, () => void leggiSeGuardato($)) // v0.11.1 (C6 20-5): con la rete di sicurezza
    // Mai dentro l'avvio né dentro un clic: su un timer, poi ogni ora (una chat può restare aperta giorni).
    $.clock.after(0, () => void controllaVersione($))
    // v0.10.0: le schede della pagina, all'avvio (col PC), su un timer
    $.clock.after(0, () => void (async () => {
      if (await suPc($)) await leggiSchede($)
    })().catch(() => undefined))
    $.clock.every(OGNI_MS, () => void controllaVersione($))
    // v0.9.0: il postino, anche senza PC (le risposte di Mario arrivano dal telefono).
    $.clock.every(POSTINO_MS, () => void giroPostino($).catch(() => undefined))

    return next(e)
  })

  // Sul PC il pannello si apre da solo; sul telefono no (Mario: «non mi deve incasinare lo smartphone»).
  on('session.attach', async ($, e, next) => {
    if (e.surface === 'desktop') {
      void apri($)
      void carica($, false) // apri la chat sul PC → elenco di adesso
      void aggiornaDomanda($)
      $.clock.after(0, () => void leggiSchede($).catch(() => undefined)) // v0.10.0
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
    if (e.agentId === undefined) {
      void aggiornaDomanda($) // solo la chat, non i suoi aiutanti
      void giroLeggero($).catch(() => undefined) // v0.8.0: senza PC, solo per la fotografia della pagina
      void giroPostino($).catch(() => undefined) // v0.9.0: al massimo ogni 3 minuti
    }

    return next(e)
  })

  on('command.run', { command: 'sessioni' }, async ($, e) => {
    const dove = await $.session.surfaces().catch(() => [] as string[])
    if (dove.length > 0 && dove.every(x => x === 'mobile')) return { text: await elencoScritto($, String(e.args ?? '')) }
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
    const elementi = $.ui.resolve(e)
    const { Box, Text, Button, Link, Select, Input } = elementi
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
    const { lavorano, errori } = statiChat(tutte, adesso)

    const v = await read($, vista)
    // v0.6.5 (pezzo 3): UN solo selettore di progetto per tutta la colonna; '' = «Tutti» (prima: il primo progetto).
    const scelto = v.progetto && gruppi.has(v.progetto) ? v.progetto : ''
    const delScelto = (progetto: string) => !scelto || progetto === scelto
    const lavoranoQui = lavorano.filter(s => delScelto(nomeProgetto(s.progetto)))
    const erroriQui = errori.filter(s => delScelto(nomeProgetto(s.progetto)))
    const parola = (await read($, cerca)).trim().toLowerCase()
    const mostraChiuse = await read($, conChiuse)
    const fisse = await read($, fissate)
    // Con una parola cercata: tutte le chat di tutti i progetti che la hanno nel titolo.
    // Con «Tutti»: le chat di tutti i progetti.
    const base = parola ? tutte.filter(s => s.titolo.toLowerCase().includes(parola)) : scelto ? (gruppi.get(scelto) ?? []) : tutte
    const quanteChiuse = base.filter(s => finita(s)).length
    const lista = mostraChiuse ? base : base.filter(s => !finita(s))
    const fissateOra = fisse.map(id => tutte.find(s => s.id === id)).filter((s): s is Sessione => !!s)

    const viste = new Set<string>()
    const ultime: Sessione[] = []
    for (const s of lista) {
      const k = nomeProgetto(s.progetto) + '|' + (catenaKit(s.titolo) ?? s.id) // con «Tutti» due progetti possono avere lo stesso nome di catena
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
    // Le catene sono di un progetto: con «Tutti» niente tasti delle catene (colonna più corta).
    const nomiCatene = parola || !scelto ? [] : ultime.map(s => catenaKit(s.titolo)).filter((c): c is string => !!c && conti.has(c))
    const stessoProgetto = scelto === v.progetto
    const sceltaCatena = scelto && stessoProgetto && conti.has(v.catena) ? v.catena : ''
    const mostrate = sceltaCatena ? lista.filter(s => catenaKit(s.titolo) === sceltaCatena) : lista
    const righe = Math.max(8, (e.viewport?.rows ?? 32) - 12)
    const pagine = Math.max(1, Math.ceil(mostrate.length / righe))
    const p = stessoProgetto ? Math.min(v.pagina, pagine - 1) : 0
    const pezzo = mostrate.slice(p * righe, (p + 1) * righe)
    // «Da fare per te» (v0.6.4): una riga per chat; cassetti da fare, «✓ Fatte», «⏰ Più tardi»; recenti (7 giorni) e vecchie.
    const sk = await read($, scheda)
    const via = new Set(await read($, fatte))
    const rimandate = await read($, rinvii)
    const aperto = await read($, aperta)
    const det = await read($, dettagli)
    // Solo le chat da leggere adesso (mai una superata), senza doppioni; le non ancora lette con una riga dal server.
    // v0.6.5: solo quelle del progetto scelto in cima (con «Tutti», tutte).
    // v0.10.0: più le schede della pagina (una cosa della chat con lo stesso codice di una scheda: vince la scheda).
    const coseOggi = conSchede(coseDaMostrare(await read($, cose), tutte, adesso), await read($, schede))
    const tutteCose = coseOggi.filter(c => delScelto(c.progetto))
    // v0.6.6 «🕳 Forse perse»: confronto con le cose di oggi di TUTTI i progetti (ognuna col suo), poi il selettore.
    const lettePerse = await read($, perse)
    const perseTutte = forsePerse(lettePerse, coseOggi, tutte, adesso).filter(c => delScelto(c.progetto))
    const fatta = (c: Cosa) => via.has(chiaveFatta(c))
    const dopoQuesta = (c: Cosa) => !fatta(c) && rinviata(rimandate, c, adesso)
    const daFare = tutteCose.filter(c => !fatta(c) && !rinviata(rimandate, c, adesso))
    // Il numero in alto conta solo «Adesso»: recenti, non rimandate, non fatte, non controlli (regola 3 dei professionisti).
    const vecchie = daFare.filter(c => c.tipo !== 'controllo' && !recente(c, adesso)).length
    // Le perse fatte o rimandate stanno negli stessi cassetti («✓ Fatte», «⏰ Più tardi»): da lì si rimettono.
    const neiCassetti = [...tutteCose, ...perseTutte]
    const quanteFatte = neiCassetti.filter(fatta).length
    const quanteDopo = neiCassetti.filter(dopoQuesta).length
    const perseQui = perseTutte.filter(c => !fatta(c) && !rinviata(rimandate, c, adesso))
    const mostrateOra = sk.periodo === 'tutte' ? daFare : daFare.filter(c => recente(c, adesso))
    // Ferma davvero = lo dice il server; il giallo del titolo lo ha ogni chat con una domanda e non distingue niente.
    const ferme = new Set(tutte.filter(s => s.secchio.endsWith('BLOCKED')).map(s => s.id))
    const treCorsie = corsie({
      cose: mostrateOra, errori: erroriQui, lavorano: lavoranoQui, ferme, nome: s => nomeChat(s), progetto: s => nomeProgetto(s.progetto),
    })
    const comeRighe = (l: readonly Cosa[]): RigaCorsia[] => [...l]
      .sort((a, b) => b.quando.localeCompare(a.quando))
      .map(c => ({ chiave: c.id, sessione: c.sessione, progetto: c.progetto, chat: c.chat, cosa: c, di: null, quando: c.quando }))
    const daProvare = daFare.filter(c => c.tipo === 'controllo')
    const quale = await read($, casellaAperta)
    const sez = await read($, sezioni)
    const testoStato = await read($, stato)
    const nonLegge = testoStato.startsWith('Non riesco')
    const arrivata = await read($, scaricata)
    const chiesta = await read($, domanda)
    const memoria = await read($, comune)

    // Le scritte hanno sempre il loro colore: lo sfondo è del pannello, non del tema (vedi disegno.tsx).
    const nota = (testo: string, key?: string) => <Text key={key} color={C.chiara} size="footnote">{testo}</Text>
    const tasto = (key: string, label: string, onPress: () => unknown, acceso = false) => (
      <Button key={key} label={label} plain onPress={() => void onPress()}>
        <Box paddingX="md" paddingY="xs" borderStyle="round" borderColor={acceso ? C.bianco : C.casella} backgroundColor={acceso ? C.bianco : C.casella}>
          <Text color={acceso ? C.scritta : C.bianco} size="footnote" weight="semibold">{label}</Text>
        </Box>
      </Button>
    )
    const STATI = { error: '#ff8a9b', warning: '#f7b84a', success: '#4fd1bd' } as const
    const riga = (s: Sessione, prima: string) => {
      const seg = segno(s, nuove.has(s.id))
      const q = nuove.has(s.id) ? domande(s.titolo) : 0

      return (
        <Box key={prima + s.id} flexDirection="row" gap="sm" alignItems="center">
          <Text color={C.chiara} size="footnote" tabular>{quando(s.creata, adesso)}</Text>
          <Box flexGrow={1} flexShrink={1}>
            <Link href={`https://claude.ai/code/${s.id}`}><Text color={C.bianco}>{senzaDomande(s.titolo) || '(senza titolo)'}</Text></Link>
          </Box>
          {seg ? <Text color={STATI[seg.colore]} size="footnote" weight="semibold">{`${seg.testo.replace(/^\S+\s/u, '')}${q > 0 ? ` · ${q}` : ''}`}</Text> : null}
          <Button key={'f-' + prima + s.id} label={fisse.includes(s.id) ? 'Togli da fissate' : 'Fissa'} plain onPress={() => void fissa($, s.id)}>
            <Box paddingX="xs"><Text color={fisse.includes(s.id) ? C.bianco : C.chiara}>{fisse.includes(s.id) ? '✕' : '📌'}</Text></Box>
          </Button>
        </Box>
      )
    }
    const chiaviCose = (l: readonly Cosa[]) => l.map(chiaveFatta)
    const chiudiRiga = async () => { await update($, aperta, () => ''); await update($, scheda, (x): Scheda => ({ ...x, rimanda: '' })) }
    const quadro = disegna(elementi, {
      corsie: treCorsie,
      aspettano: treCorsie.adesso.length + treCorsie.chiedono.length,
      attesa: tutte.length > 0 || testoStato.startsWith('Aggiornato') ? '' : nonLegge ? 'Non riesco a leggere le chat' : 'Carico le chat…',
      progetti: nomi.map(id => ({ id, nome: nomeCorto(id) })),
      scelto,
      aperta: aperto,
      qui: questaCoda ? 'session_' + questaCoda : '',
      rimanda: sk.rimanda,
      copiata: await read($, copiata),
      testi: det,
      vecchie,
      conVecchie: sk.periodo === 'tutte',
      lunga: sez.lunga,
      caselle: { prova: daProvare.length, dopo: quanteDopo, fatte: quanteFatte, perse: perseQui.length },
      casella: quale,
      righeCasella: quale === '' ? [] : comeRighe(quale === 'prova' ? daProvare : quale === 'dopo' ? neiCassetti.filter(dopoQuesta) : quale === 'fatte' ? neiCassetti.filter(fatta) : perseQui),
      tempo: iso => fa(iso, adesso),
      daUnGiorno: iso => adesso.getTime() - Date.parse(iso) > GIORNO_MS,
    }, {
      progetto: id => update($, vista, () => ({ progetto: id, catena: '', pagina: 0 })),
      // C560: la lettura parte su un timer, il clic finisce subito (oltre 10 s il motore salta il clic).
      aggiorna: () => { $.clock.after(0, () => { void carica($, true); void controllaVersione($); void leggiSchede($, true).catch(() => undefined) }) },
      apri: async r => {
        const ora = await read($, aperta)
        await update($, aperta, () => (ora === r.chiave ? '' : r.chiave))
        if (ora !== r.chiave && r.cosa) leggiRif($, r.cosa)
      },
      copia: async (r, n, surface) => {
        if (!r.cosa) return
        await $.ui.copy({ text: risposta(r.cosa, n), surface: surface as typeof e.surface })
        await update($, copiata, () => `${r.chiave}|${n}`)
      },
      fatto: async x => { await segnaFatte($, chiaviCose([x]), false); await chiudiRiga() },
      rimetti: async x => { await (quale === 'dopo' ? rimanda($, chiaviCose([x]), null) : segnaFatte($, chiaviCose([x]), true)); await chiudiRiga() },
      dopo: r => update($, scheda, (x): Scheda => ({ ...x, rimanda: x.rimanda === r.chiave ? '' : r.chiave })),
      rimanda: async (x, quanto) => { await rimanda($, chiaviCose([x]), quanto); await chiudiRiga() },
      vecchie: () => update($, scheda, (x): Scheda => ({ ...x, periodo: x.periodo === 'tutte' ? 'recenti' : 'tutte' })),
      lunga: () => update($, sezioni, x => ({ ...x, lunga: !x.lunga })),
      casella: k => update($, casellaAperta, x => (x === k ? '' : k)),
    })
    const tutteAperte = sez.tutte === true || parola !== ''

    return (
      <Box flexDirection="column" gap="md" padding="md" backgroundColor={C.sfondo}>
        {chiesta.id !== '' && !giaInCorsia(chiesta.testo, treCorsie) ? (
          <Box key="domanda" flexDirection="column" gap="xs" padding="md" borderStyle="round" borderColor="#f29a02" backgroundColor={C.riga}>
            <Text color={C.ambra} weight="bold">{chiesta.quante > 1 ? `Questa chat ti chiede · ${chiesta.quante} domande` : 'Questa chat ti chiede'}</Text>
            {chiesta.testo.split('\n').filter(x => x.trim() !== '').map((x, i) => <Text key={`d-${i}`} color={C.scritta} size="footnote">{x}</Text>)}
          </Box>
        ) : null}
        {quadro}
        <Box key="chat" flexDirection="column" gap="sm">
          {tasto('sez-chat', tutteAperte ? 'Chiudi l\'elenco delle chat' : `Cerca fra ${lista.length} chat`, () => update($, sezioni, x => ({ ...x, tutte: !tutteAperte })).then(() => update($, cerca, x => (tutteAperte ? '' : x))))}
          {tutteAperte ? (
            <Box key="chat-dentro" flexDirection="column" gap="sm">
              <Input
                key="cerca"
                placeholder="Cerca nei titoli…"
                value={parola}
                submitLabel="cerca"
                onInput={t => void update($, cerca, () => t)}
                onSubmit={t => void update($, cerca, () => t)}
              />
              <Box flexDirection="row" flexWrap="wrap" gap="sm" alignItems="center">
                {parola ? tasto('cerca-via', 'Togli ricerca', () => update($, cerca, () => '')) : null}
                {quanteChiuse > 0 || mostraChiuse ? tasto('chiuse', mostraChiuse ? 'Nascondi chiuse' : `Mostra chiuse · ${quanteChiuse}`, () => update($, conChiuse, x => !x)) : null}
                {nomiCatene.length > 1 ? [
                  tasto('c-tutte', `Tutte · ${lista.length}`, () => update($, vista, () => ({ progetto: scelto, catena: '', pagina: 0 })), sceltaCatena === ''),
                  ...nomiCatene.slice(0, CATENE_TASTI).map(c => tasto('c-' + c, `${c} · ${conti.get(c)}`, () => update($, vista, () => ({ progetto: scelto, catena: c, pagina: 0 })), c === sceltaCatena)),
                ] : null}
                {nomiCatene.length > CATENE_TASTI ? (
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
                ) : null}
              </Box>
              {fissateOra.length > 0 ? (
                <Box key="fissate" flexDirection="column" gap="xs">
                  <Text color={C.bianco} weight="semibold">Fissate</Text>
                  {fissateOra.map(s => riga(s, 'p-'))}
                </Box>
              ) : null}
              {mostrate.length === 0 ? nota('Nessuna chat trovata.', 'vuoto') : (
                <Box key="elenco" flexDirection="column" gap="xs">
                  {pezzo.flatMap((s, i) => {
                    const g = periodo(s.creata, adesso)

                    return i === 0 || periodo(pezzo[i - 1]!.creata, adesso) !== g ? [nota(g, 'g-' + s.id), riga(s, 't-')] : [riga(s, 't-')]
                  })}
                </Box>
              )}
              {pagine > 1 ? (
                <Box key="pagine" flexDirection="row" gap="sm" alignItems="center">
                  {tasto('piu-nuove', 'Più nuove', () => update($, vista, () => ({ progetto: scelto, catena: sceltaCatena, pagina: Math.max(0, p - 1) })))}
                  {nota(`pagina ${p + 1} di ${pagine}`)}
                  {tasto('piu-vecchie', 'Più vecchie', () => update($, vista, () => ({ progetto: scelto, catena: sceltaCatena, pagina: Math.min(pagine - 1, p + 1) })))}
                </Box>
              ) : null}
            </Box>
          ) : null}
        </Box>
        <Box key="piede" flexDirection="row" flexWrap="wrap" gap="sm" alignItems="center" justifyContent="space-between">
          <Text color={nonLegge ? STATI.warning : C.chiara} size="footnote">{testoStato || 'Carico…'}</Text>
          {memoria === 'spento' ? nota('Fatte e Più tardi valgono solo in questa chat') : null}
          {nota(`v${VERSIONE}${arrivata && arrivata !== VERSIONE ? ` · arriva la v${arrivata}` : ''}`)}
          <Link key="pagina" href={PAGINA}><Text color={C.chiara} size="footnote" weight="semibold">Pagina sempre accesa ↗</Text></Link>
        </Box>
      </Box>
    )
  })
}
