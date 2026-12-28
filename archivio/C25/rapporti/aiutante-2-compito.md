# Compito 1 dell'aiutante fisso · conflitti fra le regole automatiche del kit (S3 di C25) · 28/12/2026

Lavori in una copia tua: `/tmp/claude-0/s/765275681647/scratchpad/aiutante-2/kit` (clone git senza collegamento a GitHub). È un «kit»: hook, strumenti Python, skill e regole che guidano una chat di Claude Code in circa 10 progetti. Il padrone (Mario, principiante di programmazione, legge dal telefono) ha chiesto: «miglioriamo il kit deve sempre automigliorarsi senza conflitti o problemi stando attento a token e luccidità di penseriero e ragionamento».

## 1 · Domanda
In quali momenti due pezzi del kit danno alla chat ordini che non possono essere rispettati insieme, oppure un avviso è sbagliato (parla quando non deve, o dice una cosa falsa)? Serve a decidere cosa TOGLIERE o correggere nel Kit 145. Due sotto-domande:
- a) VISTI: nel registro vero di questa chat, dove la chat ha obbedito a un ordine ed è stata fermata da un altro, o ha rifatto la stessa azione per un avviso che poi non contava?
- b) NASCOSTI: per ogni momento qui sotto, quali hook scattano insieme (`.claude/settings.json`) e quali coppie si contraddicono fra loro, o con `docs/kit-progetto/REGOLE.md` e le skill? Momenti: avvio · dopo un riassunto · arriva un messaggio di Mario · una domanda a Mario · rinominare il titolo · commit e push · aiutante o comando in sottofondo · fine turno · modo «da solo».

## 2 · Già noto (non rifare)
- I costi in token degli hook sono già misurati: tagliarli per peso NON serve. Cerchiamo solo conflitti e avvisi sbagliati.
- Vietato proporre regole o controlli in più senza toglierne uno: la correzione migliore toglie.
- Conflitti già risolti: `docs/pagina-kit.json`, voce `conflitti`; errori: `docs/ERRORI.md`.
- Tre fatti visti oggi, causa NON cercata (dimmi tu se sono conflitti veri): alle 17:31 `tools/fine-turno.py` ha accettato un titolo che un minuto dopo l'hook del titolo ha rifiutato («al massimo 3 parole»); `tools/prevolo.py` ha detto «2 fermano» su un messaggio che poi è passato; l'avviso dei 270 mila token dice «niente aiutanti nuovi» mentre Mario ne chiedeva uno.

## 3 · Dove guardare
- Registro della chat: `/root/.claude/projects/-home-user-Skill-Pannello-Claude/ebd0bd09-540c-5ff8-94b8-75704982f15f.jsonl` (24 MB: mai intero in chat). Usa `python3 -I tools/registro.py blocchi --registro <file>` e `python3 -I tools/cerca-chat.py <parole> --registro <file>` (le opzioni sono in testa ai file); per il resto `grep -o` stretti con uscite corte.
- Hook: `.claude/settings.json` dice quale scatta quando; in testa a ogni hook c'è cosa fa.
- Un conflitto sospettato si PROVA: lancia l'hook nella copia con un messaggio d'ingresso finto (come fanno `tools/test-<hook>.py`) e mostra le due uscite che si contraddicono. Senza prova resta «ipotesi».

## 4 · Fermati quando
Hai guardato tutti e 9 i momenti, oppure a 60 chiamate di strumenti (alla sessantesima scrivi con quello che hai). Limiti: sul computer gira già un controllo completo, quindi mai `tools/tutte-le-prove.py` né `tools/test-giro-*.py`, una prova alla volta, ogni comando con `timeout 60`, non più di 300 MB di file tuoi. Non correggere il kit, non toccare `/home/user/Skill-Pannello-Claude`, niente invii a GitHub, niente messaggi ad altre chat.

## 5 · Rapporto
`/tmp/claude-0/s/765275681647/scratchpad/aiutante-2/rapporto-conflitti.md`, al massimo 80 righe, scritto man mano. In testa la conclusione. Poi al massimo 10 conflitti, dal più dannoso: momento · i due ordini con `file:riga` · visto (ora nel registro, quante volte) o solo provato · cosa costa (azione rifatta, messaggio riscritto, cosa persa) · la correzione più piccola, meglio se toglie, e cosa si rischia a farla. Poi gli avvisi sbagliati, allo stesso modo. In fondo i momenti guardati in cui NON c'è conflitto, e cosa non hai guardato. Se sono pochi, scrivi che sono pochi: non gonfiare. Nomi di persone e progetti coperti: il repo è pubblico.
A me rispondi in 5 righe: quanti provati, i tre che correggeresti per primi e perché, cosa resta da guardare. Dopo il rapporto resti a disposizione: il prossimo compito arriva come messaggio, quindi tieni a mente ciò che hai capito del kit.
