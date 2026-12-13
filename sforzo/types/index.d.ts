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

// Le parole di Mario (in $.store: valgono in tutte le chat). `giu` vale solo se è tutto il messaggio.
export type Mie = { su: string[]; giu: string[]; imparate: string[] }

// Il conto della mod (in $.store). `cent` = risparmio stimato con Haiku, in centesimi di dollaro.
// Prova di confronto (idea presa da AutoMode, 12/12): token scritti dai messaggi semplici alleggeriti e da quelli lasciati pieni.
export type Gruppo = { n: number; uscita: number; letti: number }
// copiate: righe «🧠 Sforzo» scritte dal modello per imitazione e tolte dal filtro (E10 quater, 13/12).
export type Conto = { dal: string; alleggeriti: number; haiku: number; cent: number; misura: { bassi: Gruppo; pieni: Gruppo }; copiate?: number; passi?: { giu: number; tot: number; rotture: number } }

// Il livello davvero mandato all'ultima richiesta: `da` = quello della chat, `a` = quello usato.
export type Usato = { da: string; a: string }

// 'auto' = sceglie la mod; un livello = fisso per questa chat.
export type Modo = 'auto' | Livello

declare module 'claude-code' {
  interface PluginState {
    sforzo: { scelta: Shaped<Scelta>; usato: Shaped<Usato | null>; modo: Modo; contesto: number; dopoRiassunto: boolean }
  }
}
