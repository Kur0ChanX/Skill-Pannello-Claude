// B374: il Serbatoio (ultima misura del motore). p = percento usato; reset = ISO; memoriaFino = ms di $.clock.now().
export type Serbatoio = { settimana?: { p: number; reset?: string }; cinque?: { p: number; reset?: string }; contesto: number; soglia: number; memoriaFino?: number }

declare module 'claude-code' {
  interface PluginState {
    // contesto = token dell'ultima richiesta della chat (battito e riassunto da fermo); serbatoio = quello che la banda disegna.
    sforzo: { contesto: number; serbatoio: Shaped<Serbatoio | null> }
  }
}
