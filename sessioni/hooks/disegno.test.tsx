// Il pannello VERO montato con chat finte (C20): cosa si vede, i clic, il telefono. Rete, negozio e orologio finti.
// Questo file NON va nell'elenco «file» di `sessioni/pubblicata.json`. Uso: claude plugin test sessioni
import { describe, expect, mock, test } from 'claude-code/testing'

import { azzeraPasso, coloreDelTitolo, coseDi, nomeENumero, stessaChat, superate } from './register'

const ORA = Date.parse('2026-12-22T11:00:00Z')
const fa = (minuti: number): string => new Date(ORA - minuti * 60_000).toISOString()
type Finta = { id: string; title: string; status_bucket: string; min: number; repo: string; testo?: string; finale?: string; prima?: string[]; mezzo?: string[]; stato?: string; adesso?: Record<string, unknown> } // adesso: com'è davvero, se la lista è rimasta indietro
const ORDINI = '❓ DOMANDE\n**DOMANDA B38 · Disattivare una persona: cosa succede ai suoi ordini?**\nQuando una persona lascia il lavoro, i suoi ordini restano nello storico.\n1 · **Restano col suo nome** (il mio consiglio)\n2 · **Passano a chi gestisce**\n3 · **Decido volta per volta**'
const CHAT: Finta[] = [
  { id: 'session_a', repo: 'RVC', title: '🛎️ 🔴 Video r4 · ferma', status_bucket: 'SESSION_STATUS_BUCKET_FAILED', min: 12 },
  { id: 'session_b', repo: 'Jona-ordini', title: '👨🏻‍🍳 🟡 Principale r31 ❓1 · persone', status_bucket: 'SESSION_STATUS_BUCKET_BLOCKED', min: 180, testo: ORDINI },
  { id: 'session_c', repo: 'Skill-Pannello-Claude', title: '🧩 🟡 Skill r21 ❓1 · kit', status_bucket: 'SESSION_STATUS_BUCKET_COMPLETED', min: 1500, testo: '❓ DOMANDE\n**DOMANDA B7 · Installo qui il kit nuovo?**\n1 · **Sì** (il mio consiglio)\n2 · **No**' },
  { id: 'session_d', repo: 'RVC', title: '🛎️ 🟢 Main r52 · pulizie', status_bucket: 'SESSION_STATUS_BUCKET_WORKING', min: 1 },
  { id: 'session_e', repo: 'Skill-Pannello-Claude', title: '🧩 🟢 Casa r43 · pannello nuovo', status_bucket: 'SESSION_STATUS_BUCKET_WORKING', min: 2 },
]
const riga = (c: Finta) => ({ id: c.id, title: c.title, status_bucket: c.status_bucket, session_status: c.stato ?? 'SESSION_STATUS_IDLE', created_at: fa(c.min + 3000), updated_at: fa(c.min) })

export function mondo(on: any, chat: readonly Finta[] = CHAT, copie: string[] = [], rete = true, dove: 'desktop' | 'mobile' = 'desktop') {
  azzeraPasso()
  const orologio = mock.clock(on, { now: ORA })
  mock.store(on, Object.fromEntries(chat.map(c => ['repo:' + c.id, c.repo])))
  on('session.surfaces', async () => ({ value: [dove] }))
  on('ui.copy', async (_: unknown, e: { text: string }) => { copie.push(e.text); return { value: undefined } })
  on('ui.open', async () => ({ value: undefined }))
  on('command.run', async () => ({ text: '' }))
  on('mcp.call', async (_: unknown, e: any) => {
    const di = (j: unknown) => ({ value: { content: [{ type: 'text', text: JSON.stringify(j) }], isError: false } })
    const a = e.args ?? e.input ?? {}
    if (!rete) return { value: { content: [{ type: 'text', text: 'rete assente' }], isError: true } }
    if (e.tool === 'list_sessions') return di({ data: chat.map(riga), has_more: false })
    if (e.tool === 'get_session') {
      const c = chat.find(x => x.id === a.session_id)
      if (c?.adesso) return di({ ...riga(c), ...c.adesso })
    }
    if (e.tool === 'list_events') {
      const c = chat.find(x => x.id === a.session_id)
      if (a.kinds?.[0] === 'result') return di({ data: c?.finale ? [...(c.prima ?? []), c.finale].map((r, i) => ({ created_at: fa(c.min), uuid: 'f' + i, result: { subtype: 'success', result: r } })) : [], has_more: false })
      if (c?.mezzo) {
        const tutti = c.mezzo.map((t, i) => ({ id: 'e' + i, created_at: fa(c.min), assistant: { uuid: 'z' + i, message: { content: [{ type: 'text', text: t }] } } }))
        const fine = a.before_id ? tutti.findIndex(x => x.id === a.before_id) : tutti.length
        const pagina = tutti.slice(Math.max(0, fine - 100), fine)

        return di({ data: pagina, first_id: pagina[0]?.id, has_more: fine > 100 })
      }
      return di({ data: c?.testo ? [{ created_at: fa(c.min), assistant: { uuid: 'm-' + c.id, message: { content: [{ type: 'text', text: c.testo }] } } }] : [], has_more: false })
    }

    return { value: { content: [{ type: 'text', text: 'non c\'è' }], isError: true } }
  })

  return orologio
}
export async function apriPannello($: any, orologio: { advance: (ms: number) => Promise<void> }, surface = 'desktop') {
  await $.command.run({ command: 'sessioni', args: '' })
  await orologio.advance(400_000)

  return $.ui.mount({ plugin: 'sessioni', component: 'Pane', requestId: 'sessioni', props: {}, surface })
}

type Montato = { find: (q: any) => Promise<any>; findAll: (q: any) => Promise<any[]>; press: (q: any) => Promise<unknown>; drawn: () => Promise<unknown> }
export async function premi(ui: Montato, testo: RegExp): Promise<void> {
  const tasto = (await ui.findAll({ type: 'Button' })).find(b => testo.test(String(b.props?.label ?? '')))
  if (!tasto) throw new Error(`nessun tasto ${testo}`)
  await ui.press({ key: tasto.props.key })
}
const cE = async (ui: Montato, testo: RegExp): Promise<number> => (await ui.findAll({ type: 'Text' })).filter(x => testo.test(x.text)).length

// L'elenco vero di Mario dal telefono, 22/12 18:58 (archivio/C20/18-elenco-telefono-22-12.txt): su 7 «domande» 5 erano cronaca.
describe('la riga di una chat senza una domanda nel formato del kit', () => {
  const s = (secchio: string, titolo: string, chiede = ''): any =>
    ({ id: 'x', titolo, progetto: 'RVC', secchio, chiede, cosa: '', creata: fa(900), aggiornata: fa(1), padre: '' })
  const una = (x: any, testo: string) => coseDi(x, testo).filter(c => c.tipo !== 'controllo')[0]!
  test('una chat che lavora dice quante cose ha, mai la frase di cronaca', () => {
    const c = una(s('SESSION_STATUS_BUCKET_WORKING', '🛎️ 🟢 RVC Main r79 ❓8 · prove'), 'Cercandole tutte ne esce una quarta. Correggo anche quella e aggiungo una prova.')
    expect(c.titolo).toBe('Ha 8 cose per te: apri la chat.')
    expect(c.riserva).toBe(undefined)
  })
  test('una chat ferma dice quello che chiede davvero', () => {
    const c = una(s('SESSION_STATUS_BUCKET_BLOCKED', '🟡 👨🏻‍🍳 Main r9 · B40', 'Vuoi che unisca i 3 file del kit?'), 'ATTENZIONE: sulla B40 c\'è un fatto nuovo.')
    expect(c.titolo).toBe('Vuoi che unisca i 3 file del kit?')
  })
  test('senza «cosa chiede» vale l\'ultima frase con «?»', () => {
    const c = una(s('SESSION_STATUS_BUCKET_BLOCKED', '🧩 🟡 Skill r6 · chiave'), 'La lettura non è partita.\n\n**Vuoi che rilanci la lettura una volta sola?**\n\n⚙️ Motore: Opus')
    expect(c.titolo).toBe('Vuoi che rilanci la lettura una volta sola?')
    expect(c.riserva).toBe(undefined)
  })
  test('nessuna domanda: resta la riga, segnata «riserva»', () => {
    const c = una(s('SESSION_STATUS_BUCKET_BLOCKED', '🛎️ 🟡 Principale 682 · file'), 'Continua nella chat Principale aperta.')
    expect(c.riserva).toBe(true)
  })
  test('«DA FARE TU» che comincia con «scrivi e invia:» prende il suo «A cosa serve»', () => {
    const c = una(s('SESSION_STATUS_BUCKET_COMPLETED', '🧩 📒 Casa del Kit r46 ❓1 · elenco'), '👉 **DA FARE TU** (B418)\nA cosa serve: controllare l\'elenco vero.\n\nQui, dal telefono, scrivi e invia:\n```\n/elenco\n```')
    expect(c.titolo).toBe('Controllare l\'elenco vero.')
  })
})

describe('il pannello montato', () => {
  test('ogni cosa si vede una volta sola, senza sigle, coi numeri giusti', async ($, on) => {
    const ui = await apriPannello($, mondo(on))
    expect(await cE(ui, /^3 cose ti aspettano$/)).toBe(1)
    expect(await cE(ui, /^Disattivare una persona: cosa succede ai suoi ordini\?$/)).toBe(1)
    expect(await cE(ui, /DOMANDE|B38|B7\b/)).toBe(0)
    expect(await cE(ui, /^Video r4 · ferma$/)).toBe(1)
    expect(await cE(ui, /^(Adesso|Ti chiedono|Al lavoro)$/)).toBe(3)
  })
  test('il titolo di ogni riga è un link alla sua chat (C20, 22/12: «le domande cliccabili»)', async ($, on) => {
    const ui = await apriPannello($, mondo(on))
    const link = (await ui.findAll({ type: 'Link' })).map(x => `${x.text} ${x.props.href}`)
    expect(link.some(x => /Disattivare una persona: cosa succede ai suoi ordini\?\s↗ https:\/\/claude\.ai\/code\/session_b$/.test(x))).toBe(true)
    expect(link.some(x => /Video r4 · ferma\s↗ https:\/\/claude\.ai\/code\/session_a$/.test(x))).toBe(true)
  })
  test('la domanda della chat aperta non è un link: il tocco apre le risposte (E77, video del 22/12)', async ($, on) => {
    const orologio = mondo(on)
    on('env.get', async (_: unknown, e: { name: string }) => ({ value: e.name === 'CLAUDE_CODE_REMOTE_SESSION_ID' ? 'cse_b' : undefined }))
    const ui = await apriPannello($, orologio)
    const link = (await ui.findAll({ type: 'Link' })).map(x => String(x.props.href))
    expect(link.some(x => x.endsWith('/session_b'))).toBe(false)
    expect(link.some(x => x.endsWith('/session_a'))).toBe(true)
    expect(await cE(ui, /^questa chat$/)).toBe(1)
    await premi(ui, /^Qui: Disattivare/)
    expect(await cE(ui, /^Restano col suo nome$/)).toBe(1)
  })
  test('dal telefono «/sessioni» risponde con l\'elenco scritto (B417, foto del 22/12)', async ($, on) => {
    mondo(on, CHAT, [], true, 'mobile')
    on('env.get', async (_: unknown, e: { name: string }) => ({ value: e.name === 'CLAUDE_CODE_REMOTE_SESSION_ID' ? 'cse_c' : undefined }))
    const { text = '' } = await $.command.run({ command: 'sessioni', args: '' })
    expect(text).toContain('### 🛎️ RVC')
    expect(text).toContain('- 🔴 [Video r4: ferma per un errore](https://claude.ai/code/session_a)')
    expect(text).toContain('### 🍳 JONA')
    expect(text.startsWith('#')).toBe(false)
    expect(text).toContain('- ❓ [Disattivare una persona: cosa succede ai suoi ordini?](https://claude.ai/code/session_b)')
    expect(text).toContain('- ❓ Installo qui il kit nuovo? *(è in questa chat)*')
    expect(text).toContain('🟢 Al lavoro: ')
    const jona = (await $.command.run({ command: 'sessioni', args: 'jona' })).text ?? ''
    expect(jona).toContain('**B38 · Disattivare una persona: cosa succede ai suoi ordini?**')
    expect(jona).not.toContain('RVC')
    expect(text).not.toContain('Pannello Sessioni aperto')
  })
  test('una chat viva col ❓ non sparisce mai: niente «niente ti aspetta» (Mario 22/12, RVC Main ❓8)', async ($, on) => {
    const main: Finta = { id: 'session_m', repo: 'RVC', title: '🛎️ 🟢 RVC Main r79 ❓8 · prove', status_bucket: 'SESSION_STATUS_BUCKET_WORKING', min: 1, testo: 'Cercandole tutte ne esce una quarta.' }
    const assegna: Finta = { id: 'session_n', repo: 'RVC', title: '📒 🛎️ Assegna r16 · aspetta Mario', status_bucket: 'SESSION_STATUS_BUCKET_REVIEW_READY', min: 4000, testo: 'Ho finito il collaudo e chiudo qui.' }
    mondo(on, [main, assegna], [], true, 'mobile')
    const { text = '' } = await $.command.run({ command: 'sessioni', args: 'rvc' })
    expect(text).toContain('8 cose per te')
    expect(text).toContain('Assegna r16')
    expect(text).not.toContain('niente ti aspetta')
  })
  test('una chat vecchia cambiata dopo la lista si vede com\'è adesso (22/12: la lista è in ordine di nascita)', async ($, on) => {
    const jona: Finta = { ...CHAT[1]! }
    const capo: Finta = { id: 'session_v', repo: 'RVC', title: '🛎️ 🟢 RVC Main r79 · lavora', status_bucket: 'SESSION_STATUS_BUCKET_WORKING', min: 2 }
    mondo(on, [jona, capo], [], true, 'mobile')
    const prima = (await $.command.run({ command: 'sessioni', args: '' })).text ?? ''
    expect(prima).toContain('Disattivare una persona')
    expect(prima).not.toContain('per te](')
    jona.adesso = { session_status: 'SESSION_STATUS_ARCHIVED' }
    capo.adesso = { title: '🛎️ 🟡 RVC Main r79 ❓3 · aspetta', status_bucket: 'SESSION_STATUS_BUCKET_REVIEW_READY' }
    const dopo = (await $.command.run({ command: 'sessioni', args: '' })).text ?? ''
    expect(dopo).not.toContain('Disattivare una persona')
    expect(dopo).toContain('session_v')
  })
  test('chi lavora mostra le domande vere del turno finito; le ferme vecchie solo contate', async ($, on) => {
    const main: Finta = { id: 'session_m', repo: 'RVC', title: '🛎️ 🟢 RVC Main r79 ❓1 · prove', status_bucket: 'SESSION_STATUS_BUCKET_WORKING', min: 1, testo: 'Lancio le prove.', finale: ORDINI }
    const vecchia: Finta = { id: 'session_o', repo: 'RVC', title: '📒 🛎️ Consulto 7 · ferma', status_bucket: 'SESSION_STATUS_BUCKET_REVIEW_READY', min: 9000, testo: 'Ho finito.' }
    mondo(on, [main, vecchia], [], true, 'mobile')
    const { text = '' } = await $.command.run({ command: 'sessioni', args: '' })
    expect(text).toContain('Disattivare una persona')
    expect(text).not.toContain('Consulto 7')
    expect(text).toContain('Un\'altra chat ferma da più di 3 giorni')
  })
  test('le domande scritte in tabella (forma vera di RVC Main, 22/12 19:25)', async ($, on) => {
    const finale = ['Ecco le cose aperte.', '', '**🛑 Decisive (3): il lavoro è fermo finché non rispondi**', '', '| Codice | Domanda | Consiglio |', '|---|---|---|', '| B342 | Chi vede gli incassi della giornata? | 1 · solo chi gestisce |', '',
      '**Domande (17)**', '', '| Codice | Domanda | Consiglio |', '|---|---|---|', '| B351 | Il tasto resta in alto? | 2 · in basso |', '',
      '**👉 Da fare a mano (7)**', '', '| Codice | Cosa | Tempo |', '|---|---|---|', '| B360 | Accendere gli avvisi di spesa | 5 minuti |', '',
      '**🔎 Da guardare (7)**', '', '| Codice | Cosa | Tempo |', '|---|---|---|', '| B370 | La foto della mappa | 1 minuto |', '', '💡 **PARERE**', 'Parti dalle prime due.'].join('\n')
    const main: Finta = { id: 'session_m', repo: 'RVC', title: '🛎️ 🟢 RVC Main r80 ❓8 · prove', status_bucket: 'SESSION_STATUS_BUCKET_WORKING', min: 1, testo: 'Leggo.', finale }
    mondo(on, [main], [], true, 'mobile')
    const { text = '' } = await $.command.run({ command: 'sessioni', args: 'rvc' })
    expect(text).toContain('🔴 **B342 · Chi vede gli incassi della giornata?**')
    expect(text).toContain('Il consiglio della chat: 1 · solo chi gestisce')
    expect(text).toContain('❓ **B351 · Il tasto resta in alto?**')
    expect(text).toContain('👉 **B360 · Accendere gli avvisi di spesa**')
    expect(text).not.toContain('B370')
    expect(text).toContain('RVC · 3')
  })
  test('una domanda nominata in breve prende testo e scelte dal messaggio di prima (Mario 22/12, tre decisive senza scelte)', async ($, on) => {
    const breve = '⚠️ Aspettano te: 8\n- 🛑 RVC Main r81 · B342 · Chi sposta una camera\n- 🛑 RVC Main r81 · B351 · Il tasto in alto'
    const intera = '❓ DOMANDE\n**DOMANDA B342 🛑 · Quando si sposta una camera, chi lo deve sapere?**\n📌 Di cosa parliamo: oggi lo vede solo chi la sposta, gli altri se ne accorgono dopo.\n1 · **Tutti subito**\n2 · **Solo i capi**\n\n💡 Consiglio: la 2, perché basta.'
    const tabella = '**Domande (2)**\n\n| Codice | Domanda | Consiglio |\n|---|---|---|\n| B351 | Il tasto resta in alto o va in basso? | 2 · in basso |'
    const main: Finta = { id: 'session_m', repo: 'RVC', title: '🛎️ 🟢 RVC Main r81 ❓8 · apertura', status_bucket: 'SESSION_STATUS_BUCKET_WORKING', min: 1, testo: 'Leggo.', finale: breve, prima: [intera, tabella, 'Tutto salvato.'] }
    const ferma: Finta = { ...main, id: 'session_f', repo: 'Jona-ordini', title: '👨🏻‍🍳 🟡 Main r10 ❓2 · aspetta', status_bucket: 'SESSION_STATUS_BUCKET_REVIEW_READY', testo: breve.replace(/RVC Main r81/g, 'Main r10') }
    mondo(on, [main, ferma], [], true, 'mobile')
    for (const progetto of ['rvc', 'jona']) {
      const { text = '' } = await $.command.run({ command: 'sessioni', args: progetto })
      expect(text).toContain('🔴 **B342 · Quando si sposta una camera, chi lo deve sapere?**')
      expect(text).toContain('oggi lo vede solo chi la sposta')
      expect(text).toContain('- **1** · Tutti subito\n- **2** · Solo i capi ← consiglio')
      expect(text).toContain('B351 · Il tasto resta in alto o va in basso?')
      expect(text).toContain('Il consiglio della chat: 2 · in basso')
      expect(text.includes('ne segna 8: le altre 6')).toBe(progetto === 'rvc')
      expect(text).toContain('e scrivi `B342: 1` (o l\'altro numero). Non serve cercarla.')
      expect(text).toContain('e scrivi `B351?`: te la riscrive intera in fondo.')
      expect(text).toContain('`/sessioni b342`')
    }
    const sola = (await $.command.run({ command: 'sessioni', args: 'B342' })).text ?? ''
    expect(sola).toContain('### 🛎️ RVC · B342')
    expect(sola).toContain('📌 Di cosa parliamo: oggi lo vede solo chi la sposta, gli altri se ne accorgono dopo.')
    expect(sola).toContain('💡 Consiglio: la 2, perché basta.')
    expect((await $.command.run({ command: 'sessioni', args: 'b999' })).text).toContain('Non trovo la domanda B999')
  })
  test('la domanda intera si trova anche fuori dai messaggi finali, e indietro di giorni se si chiede quella sola (Mario 22/12 20:17, B342: «solo il titolo»)', async ($, on) => {
    const breve = '⚠️ Aspettano te: 2\n- 🛑 RVC Main r81 · B342 · Chi sposta una camera\n- 🛑 RVC Main r81 · B359 · Carta a garanzia'
    const intera = (b: string) => `❓ DOMANDE\n**DOMANDA ${b} 🛑 · Domanda intera ${b}?**\n📌 Di cosa parliamo: testo di ${b}.\n1 · **Tutti**\n2 · **Solo i capi**\n\n💡 Consiglio: la 2, perché basta.`
    const cronaca = (n: number) => Array.from({ length: n }, (_, i) => `Leggo il file ${i}.`)
    const main: Finta = { id: 'session_m', repo: 'RVC', title: '🛎️ 🟢 RVC Main r81 ❓2 · apertura', status_bucket: 'SESSION_STATUS_BUCKET_WORKING', min: 1, testo: 'Leggo.', finale: breve,
      mezzo: [intera('B359'), ...cronaca(1500), intera('B342'), ...cronaca(150)] }
    mondo(on, [main], [], true, 'mobile')
    const tutte = (await $.command.run({ command: 'sessioni', args: 'rvc' })).text ?? ''
    expect(tutte).toContain('Domanda intera B342?')
    expect(tutte).toContain('- **1** · Tutti\n- **2** · Solo i capi ← consiglio')
    const lontana = (await $.command.run({ command: 'sessioni', args: 'b359' })).text ?? ''
    expect(lontana).toContain('testo di B359.')
    expect(lontana).toContain('e scrivi `B359: 1`')
  })
  test('la capo con la sigla nel titolo riconosce le sue righe senza sigla', () => {
    expect(stessaChat('Main r78', '🛎️ 🟢 RVC Main r79 ❓8 · prove')).toBe(true)
    expect(stessaChat('Assegna r16', '🛎️ 🟢 RVC Main r79 ❓8 · prove')).toBe(false)
  })
  test('una chat archiviata non compare, anche col ❓ nel titolo (Mario 22/12: «mi apre chat anche archiviate»)', async ($, on) => {
    const via: Finta = { ...CHAT[1]!, id: 'session_z', title: '🛎️ 🟡 Concierge 158 ❓2 · email', repo: 'RVC', stato: 'SESSION_STATUS_ARCHIVED', testo: ORDINI.replace('B38', 'B99').replace('Disattivare', 'Archiviare') }
    mondo(on, [...CHAT, via], [], true, 'mobile')
    const { text = '' } = await $.command.run({ command: 'sessioni', args: '' })
    expect(text).toContain('Disattivare una persona')
    expect(text).not.toContain('Archiviare una persona')
    expect(text).not.toContain('Concierge')
  })
  test('dal telefono senza rete: «/sessioni» lo dice, col motivo, e non apre niente', async ($, on) => {
    mondo(on, CHAT, [], false, 'mobile')
    const { text = '' } = await $.command.run({ command: 'sessioni', args: '' })
    expect(text).toContain('Non riesco a leggere le sessioni')
    expect(text).toContain('Riprova fra un minuto.')
    expect(text).not.toContain('Niente ti aspetta')
  })
  test('riga aperta: le scelte si cliccano e la risposta è copiata', async ($, on) => {
    const copie: string[] = []
    const ui = await apriPannello($, mondo(on, CHAT, copie))
    expect(await cE(ui, /Restano col suo nome/)).toBe(0)
    await premi(ui, /^(Rispondi|Leggi|Chiudi): Disattivare/)
    expect(await cE(ui, /^Restano col suo nome$/)).toBe(1)
    expect(await cE(ui, /^consiglio$/)).toBe(1)
    await premi(ui, /^2 · Passano/)
    expect(copie.length).toBe(1)
    expect(copie[0]).toContain('2')
    expect(copie[0]).toContain('B38')
    expect(await cE(ui, /^copiata, incollala$/)).toBe(1)
    await premi(ui, /^(Rispondi|Leggi|Chiudi): Disattivare/)
    expect(await cE(ui, /Restano col suo nome/)).toBe(0)
  })
  test('Fatto e Rimetti: la cosa va in «Fatte» e torna', async ($, on) => {
    const ui = await apriPannello($, mondo(on))
    await premi(ui, /^(Rispondi|Leggi|Chiudi): Installo qui/)
    await premi(ui, /^Fatto$/)
    expect(await cE(ui, /^2 cose ti aspettano$/)).toBe(1)
    await premi(ui, /^Fatte: 1$/)
    await premi(ui, /^(Rispondi|Leggi|Chiudi): Installo qui/)
    await premi(ui, /^Rimetti$/)
    expect(await cE(ui, /^3 cose ti aspettano$/)).toBe(1)
  })
  test('Più tardi: 4 ore, poi torna da sola', async ($, on) => {
    const orologio = mondo(on)
    const ui = await apriPannello($, orologio)
    await premi(ui, /^(Rispondi|Leggi|Chiudi): Installo qui/)
    await premi(ui, /^Più tardi$/)
    await premi(ui, /^4 ore$/)
    expect(await cE(ui, /^2 cose ti aspettano$/)).toBe(1)
    await premi(ui, /^Più tardi: 1$/)
    expect(await cE(ui, /^Installo qui/)).toBe(1)
  })
  test('niente da fare: lo dice, senza corsie vuote', async ($, on) => {
    const ui = await apriPannello($, mondo(on, []))
    expect(await cE(ui, /^Niente ti aspetta$/)).toBe(1)
    expect(await cE(ui, /^(Adesso|Ti chiedono|Al lavoro)$/)).toBe(0)
  })
  test('80 domande: 6 righe, poi «Mostra tutte» fino a 60, e lo dice', async ($, on) => {
    const tante = Array.from({ length: 80 }, (_, i): Finta => ({ id: `session_t${i}`, repo: 'RVC', title: `🛎️ 🟡 Alfa${String.fromCharCode(97 + Math.floor(i / 26), 97 + (i % 26))} r1 ❓1 · x`, status_bucket: 'SESSION_STATUS_BUCKET_COMPLETED', min: 10 + i, testo: `❓ **DOMANDE**\n**DOMANDA B${100 + i} · Domanda numero ${i}?**\n1 · Sì\n2 · No` }))
    const ui = await apriPannello($, mondo(on, tante))
    expect(await cE(ui, /^80 cose ti aspettano$/)).toBe(1)
    expect(await cE(ui, /^Domanda numero \d+\?$/)).toBe(6)
    await premi(ui, /^Mostra tutte \(80\)$/)
    expect(await cE(ui, /^Domanda numero \d+\?$/)).toBe(60)
    expect(await cE(ui, /altre 20/)).toBe(1)
  })
  test('titolo lunghissimo: due righe da chiuso, intero da aperto', async ($, on) => {
    const lungo = 'Una domanda molto lunga che continua ancora e ancora '.repeat(3).trim() + '?'
    const ui = await apriPannello($, mondo(on, [{ ...CHAT[2]!, testo: `❓ DOMANDE\n**DOMANDA B9 · ${lungo}**\n1 · Sì\n2 · No` }]))
    const corte = async () => (await ui.findAll({ type: 'Text' })).filter((x: any) => /Una domanda molto/.test(x.text) && x.props.maxLines === 2).length
    expect(await corte()).toBe(1)
    await premi(ui, /^(Rispondi|Leggi|Chiudi): Una domanda molto/)
    expect(await corte()).toBe(0)
  })
  test('senza rete: niente «Niente ti aspetta» finto, dice che non riesce a leggere', async ($, on) => {
    const ui = await apriPannello($, mondo(on, CHAT, [], false))
    expect(await cE(ui, /^Niente ti aspetta$/)).toBe(0)
    expect(await cE(ui, /^Non riesco a leggere le chat$/)).toBe(1)
  })
  test('si disegna anche in VS Code e nel terminale', async ($, on) => {
    const orologio = mondo(on)
    for (const dove of ['vscode', 'terminal']) {
      const ui = await apriPannello($, orologio, dove)
      expect(await cE(ui, /^3 cose ti aspettano$/)).toBe(1)
      await ui.unmount()
    }
  })
})

describe('i titoli di oggi («icona colore Nome r43 · cosa»)', () => {
  test('nome e versione, anche col nome di più parole', () => {
    expect(nomeENumero('🧩 📗 Casa del Kit r43 · pannello nuovo')).toEqual({ nome: 'Casa del Kit', n: 43 })
    expect(nomeENumero('🛎️ 🟢 Main r52 ❓1 · pulizie')).toEqual({ nome: 'Main', n: 52 })
    expect(nomeENumero('🛎️ Principale 188 · giro')).toEqual({ nome: 'Principale', n: 188 })
    expect(nomeENumero('🛎️ Correggo in fretta 2 difetti')).toBe(null)
  })
  test('giallo e nero anche dopo l\'icona del progetto', () => {
    expect(coloreDelTitolo('🛎️ 🟡 Main r52 · x')).toBe('giallo')
    expect(coloreDelTitolo('🧩 📒 Skill r21 · x')).toBe('giallo')
    expect(coloreDelTitolo('🟡 Main 12')).toBe('giallo')
    expect(coloreDelTitolo('🧩 📓 Skill r21 · x')).toBe('nero')
    expect(coloreDelTitolo('🧩 📗 Skill r21 · foto 🟡')).toBe('')
  })
  test('una chat rimpiazzata da quella dopo della stessa catena non si mostra più', () => {
    const s = (id: string, titolo: string, creata: string, progetto = 'RVC') => ({ id, titolo, creata, aggiornata: creata, secchio: '', progetto, cosa: '', chiede: '', padre: '' })
    const via = superate([
      s('v', '🛎️ 🟡 Main r52 ❓1 · x', '2026-12-01T10:00:00Z'), s('n', '🛎️ 🟢 Main r53 · x', '2026-12-20T10:00:00Z'),
      s('altra', '🛎️ 🟡 Concierge r9 ❓1 · x', '2026-12-01T10:00:00Z'), s('altroProgetto', '👨🏻‍🍳 🟡 Main r3 ❓1 · x', '2026-12-01T10:00:00Z', 'Jona-ordini'),
    ])
    expect([...via]).toEqual(['v'])
  })
})
