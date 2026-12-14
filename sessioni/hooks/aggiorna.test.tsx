// Prove dell'aggiornamento da solo del pannello (C6 trovata 20-3, rapporto `archivio/C6/rapporti/20-sessioni-pannello.md`).
// Rete e disco finti: nessun file vero toccato. Questo file NON va nell'elenco «file» di `sessioni/pubblicata.json`.
// Uso: claude plugin test sessioni
import { describe, expect, test } from 'claude-code/testing'

import { aggiornaDaSolo, piuNuova, type Strumenti } from './register'

// La fonte giusta (20-1: una fonte sbagliata risponde «già l'ultima» e nessuno si aggiorna più).
const FONTE = 'https://raw.githubusercontent.com/Kur0ChanX/Skill-Pannello-Claude'
const COMMIT = 'a'.repeat(40)
const RADICE = '/casa/.claude/skills/sessioni'

const manifesto = (v: string) => JSON.stringify({ name: 'sessioni', version: v })
const codice = (v: string) => `export const register = () => {}\nexport const VERSIONE = '${v}'\n`

type Mondo = { rete: Map<string, string>; disco: Map<string, string>; scritti: string[]; chiesti: string[] }

function mondo(locale: string | null, pubblicata: Record<string, unknown>, file: Record<string, string>): Mondo & { s: Strumenti } {
  const m: Mondo = { rete: new Map(), disco: new Map(), scritti: [], chiesti: [] }
  if (locale !== null) m.disco.set(`${RADICE}/.claude-plugin/plugin.json`, manifesto(locale))
  m.rete.set(`${FONTE}/main/sessioni/pubblicata.json`, JSON.stringify(pubblicata))
  for (const [n, t] of Object.entries(file)) m.rete.set(`${FONTE}/${String(pubblicata.commit)}/sessioni/${n}`, t)
  const s: Strumenti = {
    scarica: async url => {
      m.chiesti.push(url)
      const t = m.rete.get(url)

      return t === undefined ? { ok: false, text: '' } : { ok: true, text: t }
    },
    leggi: async p => m.disco.get(p) ?? null,
    scrivi: async (p, t) => {
      m.scritti.push(p.slice(RADICE.length + 1))
      m.disco.set(p, t)
    },
  }

  return { ...m, s }
}

const NOMI = ['.claude-plugin/plugin.json', 'hooks/hooks.json', 'hooks/register.tsx', 'types/index.d.ts']
const pubblicata = (v: string, altro: Record<string, unknown> = {}) => ({ nome: 'sessioni', versione: v, commit: COMMIT, file: NOMI, ...altro })
const fileDi = (v: string): Record<string, string> => ({
  '.claude-plugin/plugin.json': manifesto(v),
  'hooks/hooks.json': '{"modules": ["./register.tsx"]}',
  'hooks/register.tsx': codice(v),
  'types/index.d.ts': '// tipi',
})

describe('piuNuova', () => {
  test('a numeri, mai all\'indietro', () => {
    expect(piuNuova('0.10.0', '0.9.9')).toBe(true)
    expect(piuNuova('0.11.0', '0.11')).toBe(false)
    expect(piuNuova('0.11.0', '0.11.0')).toBe(false)
    expect(piuNuova('0.10.9', '0.11.0')).toBe(false)
    expect(piuNuova('1.0', 'x')).toBe(false)
    expect(piuNuova(undefined, '0.1.0')).toBe(false)
  })
})

describe('aggiornaDaSolo', () => {
  test('versione più nuova: scrive tutto, il manifesto per ultimo', async () => {
    const m = mondo('0.11.0', pubblicata('0.12.0'), fileDi('0.12.0'))
    expect(await aggiornaDaSolo(m.s, RADICE)).toBe('0.12.0')
    expect(m.scritti).toEqual(['hooks/hooks.json', 'types/index.d.ts', 'hooks/register.tsx', '.claude-plugin/plugin.json'])
    expect(m.disco.get(`${RADICE}/hooks/register.tsx`)).toBe(codice('0.12.0'))
    expect(m.chiesti[0]).toBe(`${FONTE}/main/sessioni/pubblicata.json`)
  })

  test('un file già uguale non si riscrive', async () => {
    const m = mondo('0.11.0', pubblicata('0.12.0'), fileDi('0.12.0'))
    m.disco.set(`${RADICE}/types/index.d.ts`, '// tipi')
    expect(await aggiornaDaSolo(m.s, RADICE)).toBe('0.12.0')
    expect(m.scritti).not.toContain('types/index.d.ts')
  })

  test('stessa versione o più vecchia: legge solo il puntatore, non scrive', async () => {
    for (const v of ['0.11.0', '0.10.5']) {
      const m = mondo('0.11.0', pubblicata(v), fileDi(v))
      expect(await aggiornaDaSolo(m.s, RADICE)).toBe('')
      expect(m.chiesti).toHaveLength(1)
      expect(m.scritti).toHaveLength(0)
    }
  })

  test('puntatore che non torna: niente scritto', async () => {
    const casi: Record<string, unknown>[] = [
      pubblicata('0.12.0', { commit: 'main' }),
      pubblicata('0.12.0', { commit: 'A'.repeat(40) }),
      pubblicata('0.12.0', { file: [...NOMI, '../fuori.tsx'] }),
      pubblicata('0.12.0', { file: [...NOMI, '/etc/passwd'] }),
      pubblicata('0.12.0', { file: [...NOMI, NOMI[1]] }),
      pubblicata('0.12.0', { file: NOMI.filter(n => n !== 'hooks/register.tsx') }),
      pubblicata('0.12.0', { file: Array.from({ length: 13 }, (_, i) => `hooks/f${i}.ts`) }),
      pubblicata('0.12.0', { nome: 'altro' }),
    ]
    for (const p of casi) {
      const m = mondo('0.11.0', p, fileDi('0.12.0'))
      expect(await aggiornaDaSolo(m.s, RADICE)).toBe('')
      expect(m.scritti).toHaveLength(0)
    }
  })

  test('file che non torna al commit: niente scritto (o tutto o niente)', async () => {
    const guasti: Record<string, string>[] = [
      { ...fileDi('0.12.0'), 'hooks/register.tsx': codice('0.11.9') },
      { ...fileDi('0.12.0'), '.claude-plugin/plugin.json': manifesto('0.11.9') },
      { ...fileDi('0.12.0'), 'hooks/register.tsx': `export const VERSIONE = '0.12.0'\n` },
      { ...fileDi('0.12.0'), 'types/index.d.ts': 'x'.repeat(200_001) },
      { ...fileDi('0.12.0'), 'types/index.d.ts': '' },
    ]
    for (const f of guasti) {
      const m = mondo('0.11.0', pubblicata('0.12.0'), f)
      expect(await aggiornaDaSolo(m.s, RADICE)).toBe('')
      expect(m.scritti).toHaveLength(0)
    }
    const manca = fileDi('0.12.0')
    delete manca['hooks/hooks.json']
    const m = mondo('0.11.0', pubblicata('0.12.0'), manca)
    expect(await aggiornaDaSolo(m.s, RADICE)).toBe('')
    expect(m.scritti).toHaveLength(0)
  })

  test('senza copia, senza rete o con errori: risponde vuoto, non lancia mai', async () => {
    expect(await aggiornaDaSolo(mondo(null, pubblicata('0.12.0'), fileDi('0.12.0')).s, RADICE)).toBe('')
    const senzaRete = mondo('0.11.0', pubblicata('0.12.0'), fileDi('0.12.0'))
    senzaRete.rete.clear()
    expect(await aggiornaDaSolo(senzaRete.s, RADICE)).toBe('')
    const rotta = mondo('0.11.0', pubblicata('0.12.0'), fileDi('0.12.0'))
    rotta.rete.set(`${FONTE}/main/sessioni/pubblicata.json`, '{non è json')
    expect(await aggiornaDaSolo(rotta.s, RADICE)).toBe('')
    const lancia = mondo('0.11.0', pubblicata('0.12.0'), fileDi('0.12.0'))
    lancia.s.scrivi = async () => {
      throw new Error('disco pieno')
    }
    expect(await aggiornaDaSolo(lancia.s, RADICE)).toBe('')
  })
})
