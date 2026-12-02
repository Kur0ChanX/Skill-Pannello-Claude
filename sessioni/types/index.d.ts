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
    }
  }
}
