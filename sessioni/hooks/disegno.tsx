// Il disegno del pannello (C20, scelto da Mario il 22/12, B412: a corsie, colori pieni). Qui solo COME si vede: i dati
// arrivano pronti da register.tsx, le corsie da corsie.ts. Ogni scritta ha il suo colore: lo sfondo è nostro, quindi il
// tema dell'app (chiaro o scuro) non deve decidere il colore delle lettere.
import type { EngineInterface } from 'claude-code'

import { scelte, type Corsie, type Riga } from './corsie'
import type { Cosa } from '../types'

type Elementi = ReturnType<EngineInterface['ui']['resolve']>
export type Casella = 'prova' | 'dopo' | 'fatte' | 'perse'
export type Quadro = {
  corsie: Corsie
  aspettano: number
  attesa: string // non vuota = le chat non sono ancora lette (o non si riesce): mai «Niente ti aspetta»
  progetti: { id: string; nome: string }[]
  scelto: string
  aperta: string // chiave della riga aperta
  qui: string // la chat dove sta questo pannello: un link verso di lei non farebbe niente
  rimanda: string // chiave della riga con le scelte di «Più tardi»
  copiata: string // «chiave|numero» dell'ultima risposta copiata
  testi: Record<string, string> // testo intero delle cose che ricordano un'altra chat
  vecchie: number
  conVecchie: boolean
  lunga: boolean
  caselle: Record<Casella, number>
  casella: Casella | ''
  righeCasella: Riga[]
  tempo: (iso: string) => string
  daUnGiorno: (iso: string) => boolean
}
export type Azioni = {
  progetto: (id: string) => unknown
  aggiorna: () => unknown
  apri: (r: Riga) => unknown
  copia: (r: Riga, n: number, surface: unknown) => unknown
  fatto: (c: Cosa) => unknown
  rimetti: (c: Cosa) => unknown
  dopo: (r: Riga) => unknown
  rimanda: (c: Cosa, quanto: '4ore' | 'domani' | 'settimana') => unknown
  vecchie: () => unknown
  lunga: () => unknown
  casella: (k: Casella) => unknown
}

export const C = {
  sfondo: '#1a1f2b', casella: '#2a3142', riga: '#f6f7f9', bianco: '#ffffff', scritta: '#161b27', nota: '#566074', chiara: '#c3cad8', filo: '#d9dde5', ambra: '#a35a00',
}
const LATI = {
  adesso: { nome: 'Adesso', fondo: '#c4163a', su: '#ffffff', icona: '<path d="M13 2L4.5 13.5H11L10 22l8.5-11.5H12z"/>' },
  chiedono: { nome: 'Ti chiedono', fondo: '#f29a02', su: '#231500', icona: '<path d="M9 9a3 3 0 1 1 4.2 2.8c-.8.4-1.2 1-1.2 1.9"/><path d="M12 17.4v.1"/><circle cx="12" cy="12" r="10"/>' },
  lavoro: { nome: 'Al lavoro', fondo: '#007a6c', su: '#ffffff', icona: '<path d="M22 12h-4l-3 8L9 4l-3 8H2"/>' },
} as const
const CASELLE: readonly { k: Casella; nome: string; fondo: string; icona: string }[] = [
  { k: 'prova', nome: 'Da provare', fondo: '#0062c4', icona: '<circle cx="11" cy="11" r="7"/><path d="M16.2 16.2L21 21"/>' },
  { k: 'dopo', nome: 'Più tardi', fondo: '#5b3fd1', icona: '<circle cx="12" cy="12" r="9.5"/><path d="M12 7v5l3.5 2"/>' },
  { k: 'fatte', nome: 'Fatte', fondo: '#566074', icona: '<path d="M4 12.5l5.5 5.5L20 6.5"/>' },
  { k: 'perse', nome: 'Forse perse', fondo: '#a8325f', icona: '<path d="M4 13l3-8h10l3 8v6H4zM4 13h5l1.5 2.5h3L15 13h5"/>' },
]
const RINVII = [['4ore', '4 ore'], ['domani', 'Domani alle 8'], ['settimana', '7 giorni']] as const
const IN_CORSIA = 6 // righe per corsia, poi «mostra tutte»
const TETTO = 60 // righe disegnate al massimo per corsia o casella

// Colore di un progetto: «sulle righe chiare» «sullo sfondo scuro». Gli altri ne prendono uno fisso dal loro nome.
const TINTE: Record<string, string> = {
  'rvc': '#0062c4 #4aa3ff',
  'jonaordini': '#a35a00 #f0a24a',
  'skillpannelloclaude': '#5b3fd1 #9d86ff',
  'prontiintavola': '#8a6a00 #e3c04a',
  'disneylandparisguida': '#0b7285 #4fc3d9',
}
const ALTRE_TINTE = ['#a8325f #ee82a9', '#3d7a1f #8fd36a', '#7a4a35 #d3a18a', '#566074 #c3cad8']
const NOMI: Record<string, string> = {
  'jonaordini': 'Jona',
  'skillpannelloclaude': 'Mod Claude',
  'prontiintavola': 'Pronti in Tavola',
  'disneylandparisguida': 'Disneyland',
}
const norma = (s: string): string => s.toLowerCase().replace(/[^a-z0-9]/g, '')
export const nomeCorto = (progetto: string): string => NOMI[norma(progetto)] ?? progetto
export function tinta(progetto: string): readonly [string, string] {
  const n = norma(progetto)
  let somma = 0
  for (const x of n) somma = (somma * 31 + x.charCodeAt(0)) % 9973
  const [chiaro, scuro] = (TINTE[n] ?? ALTRE_TINTE[somma % ALTRE_TINTE.length]!).split(' ')

  return [chiaro!, scuro!]
}

const disegnino = (dentro: string, colore: string, lato: number): string =>
  `<svg xmlns="http://www.w3.org/2000/svg" width="${lato}" height="${lato}" viewBox="0 0 24 24" fill="none" stroke="${colore}" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round">${dentro}</svg>`
// Il titolo senza il capo del blocco («❓ DOMANDE») e senza la sigla («DOMANDA B38 ·»): a colpo d'occhio serve la domanda.
const CAPO = /^[^\p{L}\p{N}«"(]*(?:(?:DOMANDE|DA FARE TU|DOMANDA)\b[^\p{L}\p{N}«"(]*)*(?:[A-Z]{1,2}\d{1,4}\s*·\s*)?/u
export const titoloDi = (r: Riga): string => {
  const intero = (r.cosa ? r.cosa.titolo : r.di?.chiede || r.di?.cosa || r.chat).trim()

  return intero.replace(CAPO, '').trim() || intero || '(senza titolo)'
}

export function disegna(el: Elementi, d: Quadro, a: Azioni) {
  const { Box, Text, Button, Link } = el
  // Il terminale non ha i disegnini: lì bastano le scritte.
  const Svg = 'Svg' in el ? el.Svg : null
  const segno = (source: string, alt: string, lato: number) => (Svg ? <Svg source={source} alt={alt} width={lato} height={lato} /> : null)
  const tasto = (key: string, label: string, onPress: (e: { surface?: unknown }) => unknown, pieno = false) => (
    <Button key={key} label={label} plain onPress={onPress}>
      <Box paddingX="md" paddingY="xs" borderStyle="round" borderColor={pieno ? C.scritta : '#cfd4de'} backgroundColor={pieno ? C.scritta : C.bianco}>
        <Text color={pieno ? C.bianco : C.scritta} size="footnote" weight="semibold">{label}</Text>
      </Box>
    </Button>
  )
  // 0.13.2 (foto di Mario 24/12): l'app sul PC disegna solo fino al 7° livello di scatole. Livello 1 = il pannello,
  // 2 = questo disegno, 3 = la corsia, 4 = la colonna delle righe, 5 = la riga: dentro la riga al massimo DUE livelli
  // (6 e 7). Per questo i pezzi della riga sono figli diretti della riga e i tasti hanno una scritta sola, senza scatola.
  // Prova: hooks/livelli.test.tsx.
  const dentro = (r: Riga, dove: string) => {
    const c = r.cosa
    const testo = c ? (c.rif ? d.testi[c.id] ?? 'Leggo la domanda completa…' : c.testo) : ''
    const fila = c && c.tipo !== 'controllo' ? scelte(testo) : []
    // Il titolo sta già sopra: né ripetuto, né il capo del blocco.
    const nelTitolo = (x: string): boolean => {
      const pulita = x.replace(/[*_`]/g, '').trim()
      const senza = pulita.replace(CAPO, '').trim()

      return senza === '' || senza === titoloDi(r)
    }
    const numerata = /^[\s>*_•-]*\d{1,2}\s*·\s/u
    const righe = testo.split('\n').filter(x => x.trim() !== '' && !nelTitolo(x) && !(fila.length > 0 && numerata.test(x)))
    const pezzi = [
      ...righe.map((x, i) => <Text key={`t-${r.chiave}-${i}`} color={C.nota} size="footnote">{x.replace(/\*\*|__|`/g, '')}</Text>),
      ...fila.map(s => {
        const fatta = d.copiata === `${r.chiave}|${s.n}`
        const coda = fatta ? '  ✓ copiata, incollala' : s.consiglio ? '  · consiglio' : ''

        return (
          <Button key={`s-${r.chiave}-${s.n}`} label={`${s.n} · ${s.testo}`} plain onPress={e => a.copia(r, s.n, e.surface)}>
            <Text color={fatta ? LATI.lavoro.fondo : C.scritta} weight="semibold">{`${s.n} · ${s.testo}${s.nota ? ' — ' + s.nota : ''}${coda}`}</Text>
          </Button>
        )
      }),
    ]
    const tasto2 = (key: string, label: string, onPress: () => unknown, pieno = false) => (
      <Button key={key} label={label} plain onPress={onPress}>
        <Text color={pieno ? LATI.lavoro.fondo : C.scritta} size="footnote" weight="bold">{pieno ? `✓ ${label}` : `› ${label}`}</Text>
      </Button>
    )
    if (c) {
      if (dove === 'dopo' || dove === 'fatte') pezzi.push(tasto2(`r-${r.chiave}`, 'Rimetti', () => a.rimetti(c)))
      else pezzi.push(tasto2(`f-${r.chiave}`, 'Fatto', () => a.fatto(c), true), tasto2(`p-${r.chiave}`, 'Più tardi', () => a.dopo(r)))
      if (d.rimanda === r.chiave) pezzi.push(...RINVII.map(([k, nome]) => tasto2(`q-${k}-${r.chiave}`, nome, () => a.rimanda(c, k))))
    }

    return pezzi
  }
  const riga = (r: Riga, dove: string) => {
    const vecchia = dove !== 'lavoro' && dove !== 'fatte' && d.daUnGiorno(r.quando)
    const titolo = titoloDi(r)
    const qui = r.sessione === d.qui
    const aperta = d.aperta === r.chiave
    const verbo = aperta ? 'Chiudi' : r.cosa?.tipo === 'controllo' || dove === 'fatte' ? 'Leggi' : 'Rispondi'
    const altro = !r.cosa && dove === 'adesso' ? 'si è fermata con un errore' : qui ? 'questa chat' : titolo === r.chat ? '' : r.chat

    return (
      <Box key={`b-${dove}-${r.chiave}`} flexDirection="column" gap="xs" paddingX="md" paddingY="sm" backgroundColor={C.riga}>
        {qui && r.cosa ? (
          <Button key={`t-${dove}-${r.chiave}`} label={`Qui: ${titolo}`} plain onPress={() => a.apri(r)}>
            <Text color={C.scritta} weight="semibold" maxLines={aperta ? undefined : 2}>{titolo}</Text>
          </Button>
        ) : qui ? <Text key={`t-${dove}-${r.chiave}`} color={C.scritta} weight="semibold" maxLines={2}>{titolo}</Text> : (
          <Link key={`t-${dove}-${r.chiave}`} href={r.cosa?.link || `https://claude.ai/code/${r.sessione}`}><Text color={C.scritta} weight="semibold" maxLines={aperta ? undefined : 2}>{`${titolo}\u00a0↗`}</Text></Link>
        )}
        <Box key={`m-${dove}-${r.chiave}`} flexDirection="row" gap="sm" alignItems="center" flexWrap="wrap">
          <Text color={tinta(r.progetto)[0]} size="footnote" weight="semibold">{nomeCorto(r.progetto)}</Text>
          {altro ? <Text color={C.nota} size="footnote" wrap="truncate-end">{altro}</Text> : null}
          <Text color={vecchia ? C.ambra : C.nota} size="footnote" weight={vecchia ? 'semibold' : 'regular'} tabular>{d.tempo(r.quando)}</Text>
        </Box>
        {r.cosa ? (
          <Button key={`a-${dove}-${r.chiave}`} label={`${verbo}: ${titolo}`} plain onPress={() => a.apri(r)}>
            <Text color={C.ambra} size="footnote" weight="bold">{aperta ? '▴ Chiudi' : `▾ ${verbo}`}</Text>
          </Button>
        ) : null}
        {aperta ? dentro(r, dove) : null}
      </Box>
    )
  }
  const inPiu = (key: string, label: string, onPress: () => unknown) => (
    <Button key={key} label={label} plain onPress={onPress}>
      <Box paddingX="md" paddingY="sm" backgroundColor={C.riga}><Text color={C.nota} size="footnote" weight="semibold">{label}</Text></Box>
    </Button>
  )
  // Una corsia: a sinistra la fascia piena con icona, numero e nome (il numero sta SOLO lì), a destra le righe.
  const corsia = (k: keyof typeof LATI) => {
    const l = LATI[k]
    const righe = d.corsie[k]
    const codaVecchie = k === 'chiedono' && (d.vecchie > 0 || d.conVecchie)
    if (righe.length === 0 && !codaVecchie) return null
    const quante = d.lunga ? TETTO : IN_CORSIA

    return (
      <Box key={`c-${k}`} flexDirection="row" alignItems="stretch" overflow="hidden" borderStyle="round" borderColor={l.fondo} backgroundColor={l.fondo}>
        <Box width={11} flexShrink={0} flexDirection="column" alignItems="center" justifyContent="center" gap="xs" paddingY="md">
          {segno(disegnino(l.icona, l.su, 24), l.nome, 24)}
          <Text color={l.su} size="title" weight="bold" tabular>{String(righe.length)}</Text>
          <Text color={l.su} size="footnote" weight="semibold">{l.nome}</Text>
        </Box>
        <Box flexGrow={1} flexShrink={1} flexDirection="column" gap={0.06} backgroundColor={C.filo}>
          {righe.slice(0, quante).map(r => riga(r, k))}
          {righe.length > IN_CORSIA ? inPiu(`l-${k}`, d.lunga ? 'Mostra meno' : `Mostra tutte (${righe.length})`, a.lunga) : null}
          {d.lunga && righe.length > TETTO ? <Box paddingX="md" paddingY="sm" backgroundColor={C.riga}><Text color={C.nota} size="footnote">{`… e altre ${righe.length - TETTO}: scegli un progetto in alto`}</Text></Box> : null}
          {codaVecchie ? inPiu('vecchie', d.conVecchie ? 'Nascondi le più vecchie di 7 giorni' : d.vecchie === 1 ? 'Un\'altra, più vecchia di 7 giorni' : `Altre ${d.vecchie}, più vecchie di 7 giorni`, a.vecchie) : null}
        </Box>
      </Box>
    )
  }
  // Una casella: niente scatole in più (0.13.2): tasto → riga → icona, nome, numero (livelli 4, 5, 6).
  const casella = (x: (typeof CASELLE)[number]) => {
    const n = d.caselle[x.k]
    const accesa = n > 0 || d.casella === x.k
    const icona = `<svg xmlns="http://www.w3.org/2000/svg" width="28" height="28" viewBox="0 0 28 28"><rect width="28" height="28" rx="7" fill="${accesa ? x.fondo : C.casella}"/><g transform="translate(4 4) scale(.8333)" fill="none" stroke="${accesa ? C.bianco : C.chiara}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">${x.icona}</g></svg>`

    return (
      <Button key={`casella-${x.k}`} label={`${x.nome}: ${n}`} plain onPress={() => a.casella(x.k)}>
        <Box flexDirection="row" alignItems="center" gap="md" paddingX="sm" paddingY="sm" borderStyle="round" borderColor={d.casella === x.k ? C.bianco : C.casella} backgroundColor={C.casella}>
          {segno(icona, '', 28)}
          <Text color={accesa ? C.bianco : C.chiara} weight="semibold" wrap="truncate-end">{`${x.nome} · ${n}`}</Text>
        </Box>
      </Button>
    )
  }
  const n = d.aspettano

  return (
    <Box key="corsie" flexDirection="column" gap="md">
      <Box flexDirection="row" alignItems="center" justifyContent="space-between">
        <Text color={C.bianco} size="title" weight="bold">{d.attesa !== '' ? d.attesa : n === 0 ? 'Niente ti aspetta' : n === 1 ? '1 cosa ti aspetta' : `${n} cose ti aspettano`}</Text>
        <Button key="aggiorna" label="Aggiorna" plain onPress={() => a.aggiorna()}>
          <Box paddingX="sm" paddingY="xs">{segno(disegnino('<path d="M20 12a8 8 0 1 1-2.4-5.7M20 3v5h-5"/>', C.chiara, 20), "Aggiorna", 20)}</Box>
        </Button>
      </Box>
      <Box key="progetti" flexDirection="row" flexWrap="wrap" gap="sm">
        {[{ id: '', nome: 'Tutti' }, ...d.progetti].map(p => {
          const su = p.id === d.scelto

          return (
            <Button key={`p-${p.id || 'tutti'}`} label={p.nome} plain onPress={() => a.progetto(p.id)}>
              <Box flexDirection="row" alignItems="center" gap="sm" paddingX="md" paddingY="xs" borderStyle="round" borderColor={su ? C.bianco : C.casella} backgroundColor={su ? C.bianco : C.casella}>
                {p.id ? segno(`<svg xmlns="http://www.w3.org/2000/svg" width="9" height="9"><rect width="9" height="9" rx="3" fill="${tinta(p.id)[su ? 0 : 1]}"/></svg>`, '', 9) : null}
                <Text color={su ? C.scritta : C.bianco} size="footnote" weight="semibold">{p.nome}</Text>
              </Box>
            </Button>
          )
        })}
      </Box>
      {corsia('adesso')}
      {corsia('chiedono')}
      {corsia('lavoro')}
      <Box key="caselle" flexDirection="row" flexWrap="wrap" gap="sm" marginTop="sm">{CASELLE.map(casella)}</Box>
      {d.casella !== '' ? (
          <Box key="dentro-casella" flexDirection="column" gap={0.06} overflow="hidden" borderStyle="round" borderColor={C.riga} backgroundColor={C.filo}>
            {d.righeCasella.length === 0
              ? <Box paddingX="md" paddingY="sm" backgroundColor={C.riga}><Text color={C.nota}>Qui non c'è niente.</Text></Box>
              : d.righeCasella.slice(0, TETTO).map(r => riga(r, d.casella))}
            {d.righeCasella.length > TETTO ? <Box paddingX="md" paddingY="sm" backgroundColor={C.riga}><Text color={C.nota} size="footnote">{`… e altre ${d.righeCasella.length - TETTO}`}</Text></Box> : null}
          </Box>
        ) : null}
    </Box>
  )
}
