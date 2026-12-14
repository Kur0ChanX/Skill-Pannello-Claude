# C9 · Ricerca lunga su tutto il kit, compattazione e cambio motore (Mario 14/12)

## Parole di Mario (intere)
- 14/12 ~10:3x: «Vai una ricerca lunga accurata per migliorare tutto e ripeto tutto il kit che abbiamo creato dall'inizio se ci sono conflitti su regole ecc poi anche per la compattazione e una ricerca super accurato per il cambio motore per non sprecare token e riparmiarli e pensiero non compromesso mettici tutto il tempo che vuoi falla molto esamina tutto maniacalmente e studiaci come se fossi un programmatore di fama mondiale per creare delle soluzioni geniali»

## Scelte (io, 14/12)
- Base: i 22 rapporti del 13/12 (`archivio/C6/rapporti/`) e la tabella di C6 §F2: non si rifanno, si va dove non sono arrivati (il 22 «kit da zero» ha avuto 12 minuti) e su ciò che è cambiato dopo.
- Settimana al 4% (si azzera il 20/12): il costo non frena; resta la regola del risparmio.
- Motori: analista (Opus) per i giudizi, cercatore (Sonnet) per misure e ricerca sul web. Niente Fable: costa circa il doppio e il kit lo lega a un piano salvato (skill `fable-opus`); su questa ricerca guadagna poco.
- Tappe: 1) quattro aiutanti insieme: conflitti fra regole, hook a fondo e kit da zero, il mondo (novità dal 13/12), misure dal registro; 2) con misure e novità: compattazione e cambio motore; 3) un analista prova a smontare le proposte; 4) io: tabella per Mario, correzioni ovvie fatte, proposte grandi chieste.
- Rapporti nello scratchpad (`c9/rapporti/`), poi copiati in `archivio/C9/rapporti/` con un commit.

## Diario
- 14/12 09:0x Tappa 1 lanciata (4 aiutanti).
- 14/12 09:0x Rapporto 05 (mondo) arrivato, nello scratchpad. Da verificare in tappa 3: «riassunto a riposo non in cloud» (contro il nostro registro, E17), `PreModelSwitch`, `model` e `context_window_size` negli hook, cache del livello che resta su Opus 5.5.
- 14/12 09:0x Rapporto 06 (misure) arrivato: 526 $ stimati in 3 giorni (aiutanti 280, di cui Fable 259); 11 riassunti, 36 ricostruzioni di cache (42 $); testi degli hook ~55k token (avvio 38k); fine turno respinti 14/38/1; uscita ~74% ragionamento (stima).
- 14/12 09:1x Rapporto 02 (hook a fondo) arrivato: hook veloci (0,1-0,5 s), costo vero = blocchi a fine turno (~5M token riletti al giorno, stima) e testo versato (~26k/giorno, 55% dal ponte); primo da fare C9-2-6 (blocco falso di titolo-giallo su «🔎 DA PROVARE»). Lanciato il tema 4 (cambio motore, analista).
- 14/12 09:1x Rapporto 01 (conflitti) arrivato: 13 trovate; più forti C9-1-1 (risposte nascoste dopo un blocco: prima una foto di Mario), C9-1-3 (controllo 📮 spento per sbaglio), C9-1-2 (prova e commit nello stesso comando), C9-1-5 (unire su main: «sì di Mario» contro «unisco da sola»), C9-1-4 (avvio conta dalle consegne). Lanciato il tema 3 (compattazione).
- 14/12 09:2x Correzioni ovvie: C9-1-3 (chiave `pagina_da_fare` tolta, schede B12 e B13 per le due righe senza 📮), C9-2-6 (riga nella skill `domande`: niente 🔎 vuoti; nota per il kit da scrivere in tappa 4), E20 (ore dei diari). C9-1-9 lasciata: le skill hanno già la via «progetto senza».
- 14/12 09:2x Rapporto 04 (motore) arrivato. CORREZIONE: la spesa dei 3 giorni è ~301 $, non 526 $ (detto a Mario: da correggere nel prossimo messaggio). Causa: nel brief del 06 ho dato io prezzi a memoria (Opus 5/25, Fable 10/50, lettura 0,1×); i prezzi veri (rapporto 05, pagina prompt-caching) sono Opus 4/20, Fable 8/40, lettura 0,20 $/M (E21). Aiutanti Fable 146 $, non 259 $.
- CONCLUSIONI 04: leva vera = aiutanti dei Workflow che ereditano Fable e «max» (28 aiutanti del 13/12 con `modelNotNamed`: 105 $, su Opus 61 $); `aiutanti.py:29` e `spreco-token.py:236` guardano solo Agent/Task, non Workflow → rimedio: hook `agent.spawn` nella mod Sforzo (dai tipi, NON provato) oppure regola+hook sul Workflow. Cambio livello tiene la cache (28/28). Haiku: giusto non usarlo (vantaggio 0,6 centesimi a saluto). Scartate col conto: opusplan, cache 1 ora agli aiutanti, livello più basso in chat. Classifica: 1) Workflow mai su Fable ereditato; 2) già fatto aiutanti.py; 3) livello degli aiutanti dichiarato, mai «max» ereditato; 4) Fable in chat solo per il piano; 5) aiutanti in fila per condividere la cache; 6) PreModelSwitch che mostra il costo. Stima: giorno come il 13/12 −30%. Dubbio: 437 `prefix_binding_mismatch` (ragionamento vecchio tolto), causa ignota → al tema compattazione/verifica.
- Rapporti 01, 02, 04, 05, 06 copiati in `archivio/C9/rapporti/`; 03 ancora in corsa.
- ORDINE: prima arriva 03 (compattazione, aiutante in corsa); poi UN analista avversario su 01-06 (dopo il riassunto della chat, non prima: avviso 270k); poi tabella a Mario con la correzione 526→301; poi nota per il kit (skill `domande` riga 🔎, C9-1-3) e rimedi scelti.
- PUNTO ESATTO: aspetto 03. Niente aiutanti nuovi fino al riassunto.
