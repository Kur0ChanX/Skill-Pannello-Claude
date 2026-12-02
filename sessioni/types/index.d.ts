export type Sessione = {
  id: string
  titolo: string
  creata: string
  aggiornata: string
  secchio: string
  progetto: string
  cosa: string
  chiede: string
}

// La domanda che QUESTA chat ha fatto a Mario e che aspetta ancora (C560 tappa 2, passo D3). `id` = uuid della riga
// della chat ('' = nessuna domanda aperta); `scelte` = numeri delle scelte, solo se la domanda è una sola.
export type Domanda = {
  id: string
  testo: string
  scelte: string[]
  quante: number
}

// v0.6.0 «Da fare per te»: una cosa che aspetta Mario, letta dall'ultimo messaggio di una chat (zero token).
export type Tipo = 'permesso' | 'decisiva' | 'domanda' | 'passo' | 'controllo'
export type Cosa = {
  id: string
  sessione: string
  progetto: string
  chat: string
  tipo: Tipo
  titolo: string
  testo: string
  quando: string
  rif: string
}
export type Filtri = { tipo: string; progetto: string; ordine: string; controlli: boolean; fatte: boolean }

declare module 'claude-code' {
  interface PluginState {
    sessioni: {
      elenco: Shaped<Sessione[]>
      vista: { progetto: string; catena: string; pagina: number }
      stato: string
      chiuso: boolean
      scaricata: string
      domanda: Domanda
      automatici: string[]
      cerca: string
      conChiuse: boolean
      fissate: string[]
      cose: Record<string, { agg: string; cose: Cosa[] }>
      filtri: Filtri
      fatte: string[]
      aperta: string
      dettagli: Record<string, string>
    }
  }
}
