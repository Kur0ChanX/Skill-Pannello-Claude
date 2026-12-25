export type Sessione = {
  id: string
  titolo: string
  creata: string
  aggiornata: string
  secchio: string
  progetto: string
  cosa: string
  chiede: string
  // v0.6.3: la chat che l'ha aperta (`parent_session_id` del server; '' = nessuna). Serve a capire chi è superata.
  padre: string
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
// v0.6.3: `msg` = uuid dell'evento (messaggio) da cui viene ('' = solo dallo stato del server); `quando` = ora di
// quel messaggio. «✓ fatto» vale per cosa + messaggio, così aprire la chat non la fa tornare.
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
  msg: string
  // v0.10.0: le cose che vengono da una scheda della pagina. link = dove porta il tocco (ultima chat della catena, o
  // la chat della scheda, o la pagina); vecchia = scheda importata (con `fonte`, senza `chat_nata`): sta fra le vecchie.
  link?: string
  vecchia?: boolean
  // C20 (22/12): riga di riserva senza una domanda riconoscibile (prime righe del messaggio): nell'elenco scritto sta in fondo.
  riserva?: boolean
  // v0.11.0: la priorità della scheda (1 blocca, 2 normale, 3 poco urgente): ordina «Da fare per te» dopo le 🛑.
  priorita?: number
}
// v0.6.4: «fatte» è passato in `Scheda.cassetto`; v0.6.5: «progetto» è passato in `vista.progetto` (un solo selettore).
// Un valore vecchio salvato coi campi in più non fa niente.
// v0.6.4: com'è la sezione «Da fare per te». periodo = ultimi 7 giorni o tutte; cassetto = da fare, fatte o più tardi;
// una = «▶ Una alla volta» acceso; salta = chat saltate in «Una alla volta»; rimanda = chat con le scelte di «⏰» aperte.
export type Scheda = { periodo: 'recenti' | 'tutte'; cassetto: '' | 'fatte' | 'dopo'; una: boolean; salta: string[]; rimanda: string }
// v0.6.5: sezioni della colonna chiuse («fare», «lavorano», «chat»); lunga = «Da fare» mostra tutte le righe, non 6.
// v0.6.6: perse = «🕳 Forse perse» aperta (al contrario delle altre: chiusa all'avvio; un valore vecchio senza il campo = chiusa).
// v0.12.0: tutte = «Cerca fra N chat» aperto (chiuso all'avvio); lunga vale per tutte le corsie.
export type Sezioni = { chiuse: string[]; lunga: boolean; perse?: boolean; tutte?: boolean }

// v0.8.0 · Pezzo 5 (docs/PIANO-COLONNA.md): memoria comune fra le chat, nel quaderno della pagina «Da fare per Mario».
// '' = non ancora saputo; 'ok' = il quaderno ha risposto; 'spento' = rifiutato o 3 errori di fila (solo negozio locale).
export type Comune = '' | 'ok' | 'spento'
// Documento `memoria/stato`. Chiavi = quelle del «fatto» (id@msg). fatte e tolte: chiave → ora del clic (ISO);
// dopo: chiave → scadenza (ISO); tolte = «↺ rimetti» (tenute 7 giorni, così l'unione non fa rinascere la cosa);
// per le 📌 la chiave in `tolte` è «fissata:<id della chat>».
export type Memoria = {
  fatte: Record<string, string>
  dopo: Record<string, string>
  tolte: Record<string, string>
  fissate: string[]
  agg: string
}
// Documento `quadro/adesso`: la fotografia che la pagina mostra.
export type RigaFoto = {
  k: string
  tipo: Tipo
  icona: string
  titolo: string
  testo: string
  progetto: string
  colore: string
  chat: string
  link: string
  quando: string
}
export type Foto = {
  da: string
  cose: RigaFoto[]
  perse: RigaFoto[]
  lavorano: { titolo: string; link: string; progetto: string }[]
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
      // agg = chiave della lettura (secchio|titolo|chiede|cosa); letta = ora dell'ultima lettura (ISO)
      cose: Shaped<Record<string, { agg: string; letta: string; cose: Cosa[] }>>
      fatte: string[]
      aperta: string
      // v0.12.0: casella aperta in fondo; ultima risposta copiata («chiave|numero»).
      casellaAperta: '' | 'prova' | 'dopo' | 'fatte' | 'perse'
      copiata: string
      dettagli: Record<string, string>
      scheda: Scheda
      // v0.6.4 «⏰ più tardi»: chiave della cosa (id@msg) → scadenza ISO. Copia nel negozio, chiave «dopo».
      rinvii: Record<string, string>
      sezioni: Sezioni
      // v0.6.6 «🕳 Forse perse»: id della chat vecchia → cose del suo ultimo messaggio ([] = niente). Copia nel negozio,
      // chiave «persa:<id>»: ogni chat si legge una volta sola.
      perse: Record<string, Cosa[]>
      // v0.8.0: stato della memoria comune (solo in memoria: si rifà a ogni avvio).
      comune: Comune
      // v0.10.0: le schede aperte della pagina «Da fare» (dichiarata solo dalla 0.11.0: prima mancava, validate rosso).
      schede: Cosa[]
    }
  }
}
