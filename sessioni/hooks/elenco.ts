// L'elenco scritto per il telefono (C20, Mario 22/12): lì il pannello non si disegna, «/sessioni» risponde in chat.
// Due livelli: tutti i progetti in breve, oppure un progetto solo con le domande intere. Solo testo: niente rete.
// Il grigio lo mette l'app: il colore lo portano le icone. Prove: elenco.test.ts (claude plugin test sessioni).
import { scelte } from './corsie'
import type { Tipo } from '../types'

export type Voce = {
  progetto: string // nome da mostrare («RVC»)
  icona: string
  tipo: Tipo | 'errore' | 'ferma'
  titolo: string
  testo: string
  codice?: string // «B38»
  segnate?: number // quante ne dice il titolo della chat («❓8»)
  chat: string
  link: string
  qui: boolean // è nella chat aperta: il link non porterebbe da nessuna parte (E77)
  quando: string
}
export type Lavora = { progetto: string; icona: string }

const BREVI = 3 // righe per progetto nella pagina iniziale
const PER_PAGINA = 5
const SEGNO: Record<Voce['tipo'], string> = { errore: '🔴', permesso: '🔴', decisiva: '🔴', domanda: '❓', passo: '👉', controllo: '🔎', ferma: '💤' }
const PESO: Record<Voce['tipo'], number> = { errore: 0, permesso: 1, decisiva: 2, domanda: 3, passo: 4, controllo: 5, ferma: 6 }
const urgente = (v: Voce): boolean => PESO[v.tipo] < 3
const norma = (t: string): string => t.normalize('NFD').toLowerCase().replace(/[^a-z0-9]/g, '')

export const accorcia = (t: string, n: number): string => (t.length <= n ? t : t.slice(0, n).replace(/[\s,;:(«]+\S*$/u, '') + '…')
export const collega = (testo: string, url: string): string => `[${testo.replace(/\[/g, '(').replace(/\]/g, ')')}](${url})`

// «B40: rispondi…», «DOMANDA B40 · Unisco i file?» → codice e frase, con la maiuscola.
export function pulisci(titolo: string): { codice: string; frase: string } {
  const t = titolo.replace(/[*_`]/g, '').replace(/https?:\/\/\S+/g, '').replace(/\s+/g, ' ').trim()
  const m = /^(?:DOMANDA\s+)?(B\d{1,4})\s*[·:.-]?\s*(.+)$/u.exec(t)
  const frase = (m ? m[2]! : t).replace(/^(?:🔁\s*)?te la ripropongo:\s*/iu, '').trim()

  return { codice: m?.[1] ?? '', frase: frase.charAt(0).toUpperCase() + frase.slice(1) }
}

type Gruppo = { nome: string; icona: string; voci: Voce[] }
// Un gruppo per progetto: prima chi ha urgenze, poi il progetto di questa chat, poi chi ha più cose.
export function gruppi(voci: readonly Voce[], qui = ''): Gruppo[] {
  const per = new Map<string, Gruppo>()
  for (const v of voci) {
    const g = per.get(v.progetto) ?? { nome: v.progetto, icona: v.icona, voci: [] }
    g.voci.push(v)
    per.set(v.progetto, g)
  }
  const lista = [...per.values()]
  for (const g of lista) g.voci.sort((a, b) => PESO[a.tipo] - PESO[b.tipo] || a.quando.localeCompare(b.quando))
  const conta = (g: Gruppo) => g.voci.filter(v => v.tipo !== 'ferma').length

  return lista.sort((a, b) =>
    Number(b.voci.some(urgente)) - Number(a.voci.some(urgente)) || Number(b.nome === qui) - Number(a.nome === qui) ||
    conta(b) - conta(a) || a.nome.localeCompare(b.nome))
}

// La parola da scrivere dopo il comando: la prima parola del nome, se basta a distinguerlo.
export function parola(nome: string, tutti: readonly string[]): string {
  const prima = nome.toLowerCase().split(/[\s-]+/u)[0] ?? ''

  return tutti.filter(t => norma(t).startsWith(norma(prima))).length === 1 ? prima : nome.toLowerCase()
}

const testata = (g: Gruppo): string => `### ${g.icona} ${g.nome.toUpperCase()}`
const righe = (g: Gruppo): number => g.voci.length

function breve(v: Voce): string {
  const { frase } = pulisci(v.titolo)
  const t = accorcia(v.tipo === 'ferma' ? `${v.chat}: ferma, senza una domanda` : frase, 70)

  return `- ${SEGNO[v.tipo]} ${v.qui ? `${t} *(è in questa chat)*` : collega(t, v.link)}`
}

const alLavoro = (l: readonly Lavora[]): string => {
  const conti = new Map<string, number>()
  for (const x of l) conti.set(`${x.icona} ${x.progetto}`, (conti.get(`${x.icona} ${x.progetto}`) ?? 0) + 1)

  return conti.size ? `🟢 Al lavoro: ${[...conti].map(([k, n]) => (n > 1 ? `${k} (${n})` : k)).join(' · ')}` : ''
}

export function paginaIniziale(voci: readonly Voce[], lavorano: readonly Lavora[], qui = '', comando = 'sessioni'): string {
  const g = gruppi(voci, qui)
  const nomi = g.map(x => x.nome)
  const fuori: string[] = []
  for (const x of g) {
    // Una riga sola in più si mostra: «e un'altra» occuperebbe lo stesso posto.
    const quante = righe(x) <= BREVI + 1 ? righe(x) : BREVI
    const altre = righe(x) - quante
    fuori.push(testata(x), [...x.voci.slice(0, quante).map(breve), ...(altre ? [`- … altre ${altre}: scrivi \`/${comando} ${parola(x.nome, nomi)}\``] : [])].join('\n'))
  }
  if (g.length === 0) fuori.push('✅ **Niente ti aspetta.**')
  const coda = [alLavoro(lavorano), g.length ? `Un progetto solo, con le scelte: \`/${comando} ${parola(g[0]!.nome, nomi)}\`` : ''].filter(Boolean)

  return [...fuori, '---', ...coda].join('\n\n').replace(/\n\n---$/u, '')
}

// Di cosa parla: la riga «📌 Di cosa parliamo», sennò la prima riga di testo che non è il titolo né una scelta.
function contesto(v: Voce): string {
  const pulite = v.testo.split('\n').slice(1).map(r => r.replace(/[*_`>#]/g, '').trim())
  const spilla = pulite.map(r => /^📌?\s*Di cosa parliamo\s*:\s*(.+)$/iu.exec(r)?.[1]).find(Boolean)
  const altra = pulite.find(r => r.length > 25 && !/^(?:\d+\s*[·.)]|💡|📌|❓|A cosa serve|⚙️|[─-]{3})/u.test(r) && norma(r) !== norma(v.titolo))

  return accorcia(spilla ?? altra ?? '', 260)
}

// Come si risponde SENZA cercare la domanda (Mario 22/12 20:10: «clicco lì, mi va la sessione, però poi la domanda non la
// trovo»): il link apre la chat ma non un suo punto; il codice basta, la chat sa di quale domanda si parla.
function comeRispondere(v: Voce, codice: string, quante: number): string {
  if (v.qui) return codice && quante ? `*È in questa chat: scrivi qui sotto* \`${codice}: 1\` *(o l'altro numero).*` : '*È in questa chat: rispondi qui sotto.*'
  if (!codice) return `👉 ${collega(`Rispondi in «${v.chat}»`, v.link)}`
  const apri = `👉 ${collega(`Apri «${v.chat}»`, v.link)}`
  if (v.tipo === 'passo') return `${apri}. Quando hai fatto scrivi \`${codice} fatto\`.`

  return quante ? `${apri} e scrivi \`${codice}: 1\` (o l'altro numero). Non serve cercarla.` : `${apri} e scrivi \`${codice}?\`: te la riscrive intera in fondo.`
}

// «/sessioni b342»: una domanda sola, con tutto il suo testo.
function tutta(v: Voce, comando: string): string {
  const { codice: scritto, frase } = pulisci(v.titolo)
  const codice = scritto || (v.codice ?? '')
  const corpo = v.testo.split('\n').slice(1).join('\n').trim()

  return [
    `### ${v.icona} ${v.progetto.toUpperCase()} · ${codice}`, `${SEGNO[v.tipo]} **${frase}**`,
    // Una riga per capoverso: il telefono unirebbe le scelte una dietro l'altra.
    ...(corpo ? [corpo.split('\n').map(r => r.trim()).filter(Boolean).join('\n\n')] : ["Nei messaggi della chat c'è solo il titolo."]),
    comeRispondere(v, codice, scelte(v.testo).length), '---', `Le altre di questo progetto: \`/${comando} ${norma(v.progetto)}\``,
  ].join('\n\n')
}

function intera(v: Voce): string {
  const { codice: scritto, frase } = pulisci(v.titolo)
  const codice = scritto || (v.codice ?? '')
  if (v.tipo === 'ferma') return breve(v).slice(2)
  const s = scelte(v.testo)
  const spiega = contesto(v)
  // Il consiglio sta nella scelta («(consiglio)», «← consiglio») o in fondo («💡 Consiglio: la 1»).
  const migliore = Number(/💡[\s*]*(?:Il mio )?consiglio[\s*:]*(?:la |il )?[\s*«]*(\d)/iu.exec(v.testo)?.[1] ?? 0)

  return [
    `${SEGNO[v.tipo]} **${codice ? codice + ' · ' : ''}${accorcia(frase, 160)}**`,
    ...(spiega ? [spiega] : []),
    ...(s.length ? [s.map(x => `- **${x.n}** · ${accorcia(x.testo.replace(/\s*←\s*consiglio.*$/iu, ''), 90)}${x.consiglio || x.n === migliore || /←\s*consiglio/iu.test(`${x.testo} ${x.nota}`) ? ' ← consiglio' : ''}`).join('\n')] : []),
    comeRispondere(v, codice, s.length),
  ].join('\n\n')
}

export function paginaProgetto(g: Gruppo, pagina: number, chiave: string, comando = 'sessioni'): string {
  const pagine = Math.max(1, Math.ceil(g.voci.length / PER_PAGINA))
  const p = Math.min(Math.max(1, pagina), pagine)
  const pezzo = g.voci.slice((p - 1) * PER_PAGINA, p * PER_PAGINA)
  const coda = [
    p < pagine ? `Pagina dopo: \`/${comando} ${chiave} ${p + 1}\`` : '', `Tutti i progetti: \`/${comando}\``,
  ].filter(Boolean).join(' · ')

  // Il titolo della chat ne segna di più di quelle che ho trovato nei suoi messaggi: si dice, non si nasconde.
  const inPiu = [...new Set(g.voci.map(v => v.chat))].map(chat => {
    const sue = g.voci.filter(v => v.chat === chat)
    const altre = Math.max(0, ...sue.map(v => v.segnate ?? 0)) - sue.length

    return altre > 0 ? `«${chat}» ne segna ${altre + sue.length}: ${altre === 1 ? "l'altra la trovi" : `le altre ${altre} le trovi`} aprendo la chat.` : ''
  }).filter(Boolean)

  const esempio = pezzo.map(v => pulisci(v.titolo).codice || (v.codice ?? '')).find(Boolean)

  return [`${testata(g)} · ${g.voci.length}${pagine > 1 ? ` · pagina ${p} di ${pagine}` : ''}`, pezzo.map(intera).join('\n\n---\n\n'), '---', ...inPiu, ...(esempio ? [`Una domanda con tutto il testo: \`/${comando} ${esempio.toLowerCase()}\``] : []), coda].join('\n\n')
}

// «/sessioni», «/sessioni rvc», «/sessioni rvc 2», «/sessioni mod claude».
export function rispondi(voci: readonly Voce[], lavorano: readonly Lavora[], args: string, qui = '', comando = 'sessioni', altri: readonly string[] = []): string {
  const m = /^(.*?)(?:\s+(\d{1,2}))?$/u.exec(args.trim())
  const cerca = norma(m?.[1] ?? '')
  if (!cerca) return paginaIniziale(voci, lavorano, qui, comando)
  if (/^[a-z]{1,2}\d{1,4}$/.test(cerca)) {
    const sue = voci.filter(v => norma(pulisci(v.titolo).codice || (v.codice ?? '')) === cerca)

    return sue.length ? sue.map(v => tutta(v, comando)).join('\n\n') : `Non trovo la domanda ${cerca.toUpperCase()}: forse hai già risposto.\n\nTutti i progetti: \`/${comando}\``
  }
  const g = gruppi(voci, qui)
  const nomi = g.map(x => x.nome)
  const trovato = g.find(x => norma(x.nome) === cerca) ?? g.find(x => norma(x.nome).startsWith(cerca)) ?? g.find(x => norma(x.nome).includes(cerca))
  if (trovato) return paginaProgetto(trovato, Number(m?.[2] ?? 1), parola(trovato.nome, nomi), comando)
  const vuoto = altri.find(n => norma(n).includes(cerca))
  if (vuoto) return `✅ **${vuoto}: niente ti aspetta.**\n\nTutti i progetti: \`/${comando}\``

  return `Non conosco «${accorcia(args.trim(), 40)}».${nomi.length ? `\n\nScrivi uno di questi:\n\n${g.map(x => `- ${x.icona} \`/${comando} ${parola(x.nome, nomi)}\``).join('\n')}` : ''}`
}
