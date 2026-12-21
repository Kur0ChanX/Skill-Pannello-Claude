// Livelli di ragionamento che Claude Code accetta (dal più leggero al più profondo).
export type Livello = 'low' | 'medium' | 'high' | 'xhigh' | 'max'

// Cosa ha deciso la mod per l'ultimo messaggio di Mario.
// `livello` null = nessun segnale chiaro: resta il livello della chat.
// `verso` dice se il livello è un tetto ('giu': al massimo questo) o un minimo ('su': almeno questo).
export type Scelta = {
  livello: Livello | null
  verso: 'giu' | 'su' | null
  motivo: string
  // 'haiku' = messaggio così semplice che può rispondere Haiku (solo nelle chat corte, solo il primo passo).
  motore?: 'haiku' | null
  // true = Mario ha chiesto di ragionare di più («pensaci bene» o una sua parola): la mod impara dal messaggio prima.
  correzione?: boolean
}

// B374: il Serbatoio (ultima misura del motore). p = percento usato; reset = ISO; memoriaFino = ms di $.clock.now().
export type Serbatoio = { settimana?: { p: number; reset?: string }; cinque?: { p: number; reset?: string }; contesto: number; soglia: number; memoriaFino?: number }

// Le parole di Mario (in $.store: valgono in tutte le chat). `giu` vale solo se è tutto il messaggio.
export type Mie = { su: string[]; giu: string[]; imparate: string[] }

// Il conto della mod (in $.store). `cent` = risparmio stimato con Haiku, in centesimi di dollaro.
// Prova di confronto (idea presa da AutoMode, 12/12): token scritti dai messaggi semplici alleggeriti e da quelli lasciati pieni.
// passi = passi fatti dai messaggi del gruppo; conPassi = quanti messaggi sono contati coi passi (dalla 0.8.1, C6 04-6):
// un livello più basso che fa fare un passo in più non fa risparmiare.
export type Gruppo = { n: number; uscita: number; letti: number; passi?: number; conPassi?: number }
// copiate: righe «🧠 Sforzo» scritte dal modello per imitazione e tolte dal filtro (E10 quater, 13/12).
export type Conto = { dal: string; alleggeriti: number; haiku: number; cent: number; misura: { bassi: Gruppo; pieni: Gruppo }; copiate?: number; passi?: { giu: number; tot: number; rotture: number } }

// Scatola nera (C6 04-3): una riga per passo, in $.store alla chiave 'nera' (ultime 300). Zero token: niente entra nel contesto.
// visto = il livello che il motore porta al passo; chiesto = quello che la mod passa avanti. Si unisce al registro della chat per ora.
// agente = l'id dell'aiutante, solo nella riga del suo primo passo (C6 04-4); senza = un passo della chat.
export type Nera = { ora: string; turno: string; passo: number; visto: Livello; chiesto: Livello; messaggi: number; agente?: string }

// Come partono gli aiutanti (in $.store alla chiave 'aiutanti'): 'sotto' = un gradino sotto la chat, mai sotto Alto (di serie); 'pieno' = come la chat.
export type Aiutanti = 'sotto' | 'pieno'

// Il livello davvero mandato all'ultima richiesta: `da` = quello della chat, `a` = quello usato.
export type Usato = { da: string; a: string }

// 'auto' = sceglie la mod; un livello = fisso per questa chat.
export type Modo = 'auto' | Livello

declare module 'claude-code' {
  interface PluginState {
    sforzo: { scelta: Shaped<Scelta>; usato: Shaped<Usato | null>; modo: Modo; contesto: number; dopoRiassunto: boolean; serbatoio: Shaped<Serbatoio | null> }
  }
}
