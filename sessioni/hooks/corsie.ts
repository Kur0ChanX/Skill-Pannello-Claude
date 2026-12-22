// Le tre corsie del pannello (C20, disegno scelto da Mario il 22/12, B412): Adesso, Ti chiedono, Al lavoro.
// Solo logica: niente rete, niente schermo. Prove: corsie.test.ts (claude plugin test sessioni).
import type { Cosa, Sessione, Tipo } from '../types'

// cosa = null: riga di una chat (errore o al lavoro), senza una cosa letta dal suo messaggio.
export type Riga = { chiave: string; sessione: string; progetto: string; chat: string; cosa: Cosa | null; di: Sessione | null; quando: string }
export type Corsie = { adesso: Riga[]; chiedono: Riga[]; lavoro: Riga[] }
export type Fonte = {
  cose: readonly Cosa[] // già scelte: del progetto, non fatte, non rimandate
  errori: readonly Sessione[]
  lavorano: readonly Sessione[]
  ferme: ReadonlySet<string> // chat ferme finché Mario non risponde
  nome: (s: Sessione) => string
  progetto: (s: Sessione) => string
}

const PESO: Record<Tipo, number> = { permesso: 0, decisiva: 1, domanda: 2, passo: 3, controllo: 4 }
// 🔐 e 🛑 davanti, poi la priorità della scheda (1 blocca, 2 normale, 3 poco urgente), poi il tipo.
const rango = (c: Cosa): number => (PESO[c.tipo] < 2 ? PESO[c.tipo] : 10 * (c.priorita ?? 2) + PESO[c.tipo])
const minimo = (l: readonly string[]): string => l.reduce((a, b) => (b < a ? b : a))

// Ogni chat entra in UNA corsia, la più urgente che merita, con tutte le sue cose vicine.
export function corsie(f: Fonte): Corsie {
  const perChat = new Map<string, Cosa[]>()
  for (const c of f.cose) {
    if (c.tipo === 'controllo') continue
    const l = perChat.get(c.sessione)
    if (l) l.push(c)
    else perChat.set(c.sessione, [c])
  }
  const inErrore = new Set(f.errori.map(s => s.id))
  const gruppi = [...perChat].map(([sessione, cose]) => {
    cose.sort((a, b) => rango(a) - rango(b) || a.quando.localeCompare(b.quando))
    return { cose, rango: rango(cose[0]!), da: minimo(cose.map(c => c.quando)), ferma: f.ferme.has(sessione), errore: inErrore.has(sessione) }
  })
  gruppi.sort((a, b) => Number(b.ferma) - Number(a.ferma) || a.rango - b.rango || a.da.localeCompare(b.da))
  const righe = (g: (typeof gruppi)[number]): Riga[] =>
    g.cose.map(c => ({ chiave: c.id, sessione: c.sessione, progetto: c.progetto, chat: c.chat, cosa: c, di: null, quando: c.quando }))
  const diChat = (lista: readonly Sessione[], viste: Set<string>): Riga[] => {
    const fuori: Riga[] = []
    for (const s of lista) {
      if (viste.has(s.id)) continue
      viste.add(s.id)
      fuori.push({ chiave: s.id, sessione: s.id, progetto: f.progetto(s), chat: f.nome(s), cosa: null, di: s, quando: s.aggiornata || s.creata })
    }

    return fuori
  }
  const viste = new Set(perChat.keys())
  const urgenti = gruppi.filter(g => g.rango < 2).sort((a, b) => a.rango - b.rango || a.da.localeCompare(b.da))
  const rotte = gruppi.filter(g => g.rango >= 2 && g.errore)
  const altre = gruppi.filter(g => g.rango >= 2 && !g.errore)
  const errori = diChat(f.errori, viste)

  return { adesso: [...urgenti.flatMap(righe), ...rotte.flatMap(righe), ...errori], chiedono: altre.flatMap(righe), lavoro: diChat(f.lavorano, viste) }
}

export type Scelta = { n: number; testo: string; consiglio: boolean; nota: string } // nota = la spiegazione (pro, contro)
const RIGA_SCELTA = /^[\s>*_•-]*(\d{1,2})\s*·\s+(.+)$/u
// Le scelte numerate di UNA domanda, col testo corto per il tasto. Numeri ripetuti (due domande) o con un buco: nessuna.
export function scelte(testo: string): Scelta[] {
  const fuori: Scelta[] = []
  for (const r of testo.split('\n')) {
    const m = RIGA_SCELTA.exec(r)
    if (!m) continue
    if (Number(m[1]) !== fuori.length + 1) return []
    const intero = m[2]!.replace(/^(?:\*\*|__)/u, '') // «1 · **Testo** …» e «**1 · Testo** …»: tutti e due
    const grassetto = /^(.*?)\*\*/u.exec(intero)?.[1] ?? intero
    const coda = grassetto === intero ? '' : intero.slice(intero.indexOf('**') + 2)
    const nota = coda.replace(/^\s*\((?:il mio )?consiglio\)/iu, '').replace(/\*\*|__|`/g, '').replace(/^[\s.:;–—-]+/u, '').trim()
    const corto = grassetto.replace(/\s*\((?:il mio )?consiglio\)/iu, '').replace(/[*_`]/g, '').replace(/[\s.:;]+$/u, '')
    fuori.push({ n: Number(m[1]), testo: corto.trim(), consiglio: /\((?:il mio )?consiglio\)/iu.test(intero), nota })
  }

  return fuori.length >= 2 ? fuori : []
}

// Quello che il clic copia: a quale domanda risponde e il numero («B412: 1»); senza codice, il titolo fra «».
export function risposta(c: Cosa, n: number): string {
  const codice = /\bB\d{1,4}\b/u.exec(`${c.titolo}\n${c.testo.split('\n')[0] ?? ''}`)?.[0]

  return codice ? `${codice}: ${n}` : `«${c.titolo.trim()}»: ${n}`
}

// La domanda di QUESTA chat, letta subito dal motore, è già in una corsia (letta dal server)? Allora non si mostra due volte.
const CODICI = /\bB\d{1,4}\b/gu
const liscio = (t: string): string => t.toLowerCase().replace(/[^\p{L}\p{N}]+/gu, ' ').trim()
export function giaInCorsia(domanda: string, c: Corsie): boolean {
  const codici = new Set(domanda.match(CODICI) ?? [])
  const testo = liscio(domanda)

  return [...c.adesso, ...c.chiedono].some(r => {
    if (!r.cosa) return false
    if ((r.cosa.titolo.match(CODICI) ?? []).some(x => codici.has(x))) return true
    const titolo = liscio(r.cosa.titolo)

    return titolo.length >= 12 && testo.includes(titolo)
  })
}
