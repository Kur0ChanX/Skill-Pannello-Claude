# Una chat che ne sostituisce un'altra si prende anche le sue domande (C25, E127)

Per il kit dopo il 146. Serve il sì di Mario: cambia `.claude/hooks/ponte-riassunto.py` e la skill `domande`.

## Cosa succede
Quando la Casa del Kit è passata in una chat nuova, 4 domande della pagina sono rimaste intestate alla vecchia. Una risposta di Mario sarebbe andata a una chat chiusa. La regola c'era già (skill `compattazione`, «Avvio», riga 24): nessuno la ricordava nel momento giusto.

## Proposta (niente controllo nuovo)
1. `ponte-riassunto.py erede <catena>` stampa le righe `📮 <lettera><n>` ancora aperte della catena, coi nomi delle schede da passare a sé. Il passo compare quando serve; la riga 24 della skill si accorcia al rimando (è 🔒: solo col sì).
2. Le righe `📮` non bastano: B12 era aperta nella pagina ma chiusa da noi dal 18/12. La ricerca giusta è sulla pagina: `progetto` = questo, `stato` aperta, sospesa o risposta, `chat.id` diverso da una chat viva.

## Insieme, nella skill `domande` (fatti della pagina, dalla chat Stato Avanzamento Progetti, 29/12; da ricontrollare nel suo `docs/SCHEDA-DOMANDA.md`)
- chi chiude una scheda scrive anche `esito`: una riga per Mario, al massimo 200 caratteri;
- Mario può allegare foto alla risposta: gli id in `risposta.foto` e in fondo a `risposta.testo`;
- una scheda porta al massimo 20 scelte e 40 passi, coi numeri tutti diversi;
- le ore si scrivono in UTC con `date -u`, mai a mano.
