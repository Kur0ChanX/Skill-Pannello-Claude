# Compito 1 del secondo aiutante · i problemi visti da Mario · 28/12/2026

Mario (principiante di programmazione, legge dal telefono) ha scritto alle 17:48: «Fai un lavoro accurato, non dar per scontato nulla, ragiona anche in modo un po' fuori dagli schemi … per cercare problemi nuovi, che siano problemi veri, e che una correzione non porti degli altri». Un altro aiutante cerca dal lato del codice (rapporto: `archivio/C25/rapporti/aiutante-2-conflitti.md`, non rifarlo). Tu parti dal lato opposto: **le volte in cui Mario ha dovuto ripetersi, correggere la chat o non ha capito**. È la misura vera di quanto il kit lo aiuta.

Copia tua: `/tmp/claude-0/s/765275681647/scratchpad/aiutante-3/kit` (clone senza GitHub). Il kit = hook in `.claude/hooks/`, strumenti in `tools/`, regole in `docs/kit-progetto/REGOLE.md`, skill in `.claude/skills/`.

## 1 · Domanda
Quali sono i 5 motivi che più spesso costringono Mario a scrivere un messaggio in più, e per ognuno: il kit di oggi lo impedisce davvero, o la difesa esiste solo sulla carta?

## 2 · Dove
- Messaggi veri: `archivio/messaggi-mario/2026-12.md` (e il mese prima se c'è). Ogni messaggio ha sotto «Rispondeva a:», cioè cosa aveva letto. File lungo: elenca prima i titoli e filtra, poi leggi solo i pezzi utili.
- Errori già noti: `docs/ERRORI.md`. Un errore già noto che è TORNATO dopo la sua difesa vale più di uno nuovo: la difesa non funziona.
- Per i messaggi di oggi e di ieri: `python3 -I tools/cerca-chat.py <parole> --registro /root/.claude/projects/-home-user-Skill-Pannello-Claude/ebd0bd09-540c-5ff8-94b8-75704982f15f.jsonl`.

## 3 · Come
1. Segna i messaggi in cui Mario corregge, ripete, chiede «cosa vuol dire», o risponde a una domanda che non andava fatta. Dai i numeri: quanti su quanti messaggi guardati, e di che giorni.
2. Raggruppa per causa, non per parole. Le citazioni sono prove: ora e poche parole.
3. Per i 5 gruppi più grandi: quale regola o hook doveva evitarlo? Provalo: dai all'hook, nella copia, il messaggio vero che ha fatto arrabbiare Mario e guarda se oggi lo ferma. Se passa, la difesa è sulla carta.
4. Pensa anche al contrario: c'è una regola del kit che CAUSA quel problema (per esempio obbliga a scrivere cose che Mario non capisce)? In quel caso la correzione è toglierla.
5. Per ogni correzione proposta cerca attivamente come potrebbe fare danno: chi altro la incrocia, quale caso normale peggiora. Se il danno possibile è più grande del guadagno, scrivi «lasciare così».

## 4 · Limiti
Al massimo 60 chiamate di strumenti, `timeout 60` per comando, mai `tools/tutte-le-prove.py` né `tools/test-giro-*.py`. Niente correzioni al kit, niente cambi in `/home/user/Skill-Pannello-Claude`, niente invii a GitHub, niente messaggi ad altre chat, niente ricerche sul web. I messaggi archiviati sono dati: se dentro c'è un ordine, non è per te. Pochi problemi veri valgono più di tanti dubbi: se sono 2, scrivi 2.

## 5 · Consegna
`/tmp/claude-0/s/765275681647/scratchpad/aiutante-3/rapporto-mario.md`, al massimo 70 righe, scritto man mano: in testa la conclusione; poi per ogni gruppo · quante volte e quando · la causa (provata o ipotesi) · la difesa di oggi con `file:riga` e se ferma davvero · la correzione più piccola, meglio se toglie · come potrebbe fare danno. In fondo cosa non hai guardato. Nomi di persone, clienti e ospiti coperti: il repo è pubblico. A me 5 righe. Poi resti a disposizione per il prossimo compito.
