# Q5 · tracce delle consegne ancora vive nel Kit 87 · aiutante analista (impegno max), 21/12/2026 ~18:55 · sola lettura, 46 chiamate, 116k token
Guardato HEAD ae0a3a9 (dopo c9c5255 i file del kit non sono cambiati). Nessun comando di settings.json punta a file tolti (59 e 58 comandi, controllati con uno script); nessun file del kit importa moduli tolti; «erede» solo per cambio account o chat morta.

VIVE (da correggere: Kit 88)
1. casa/modelli/docs/ERRORI.md:10 = docs/ERRORI.md:10: «RVC E11 La sessione nuova la apre Claude con `create_session` (catena di 8); a 8 la apre Mario: nel testo per lui il repo esatto e il ramo». Lo legge ogni chat all'avvio; arriva in TUTTI i progetti (installa-kit.py:63 e :285 riscrivono «## Lezioni ereditate»). Correzione: togliere la riga o «Chat nuova solo per una catena nuova; mai per continuare (skill compattazione)».
2. .claude/skills/chat-parallela/SKILL.md:30: «Se è morta: una riga a Mario con il testo da incollare» (contro REGOLE.md:63 «mai testi da copiare»). Correzione: «Se è morta: a Mario una riga: apri la chat sul repo e scrivi solo il nome della catena (skill compattazione)».
3. .claude/skills/fable-opus/SKILL.md:89 («Cambio di motore»): «`create_session` col motore e l'impegno della sessione che chiude (C474)»; :76 «Al cambio (stessa chat o sessione nuova)». Correzione: togliere la 89; alla 76 «Al cambio (nella stessa chat, dopo /compact)».
4. .claude/hooks/spreco-token.py:304: «per domande e letture basta Opus …, dalla prossima chat (qui il contesto è Nk…)», passato alla chat come contesto (riga 126) con «dillo a Mario». Correzione: «dopo il prossimo riassunto (o /compact, poi cambia motore)».

DUBBI
5. docs/ERRORI.md:43 (solo casa) E25 «altro modello, poi chat nuova» → aggiungere «della stessa catena (skill compattazione)».
6. ponte-riassunto.py:890-892 (stampata da avvio-check.py:1258) «CHAT NUOVA (cambio account o chat morta?) … chiedi quale»: uscirebbe anche per una catena nuova aperta con create_session (ipotesi).
7. titolo-forma.py:116, :122 (rifiuto su create_session): «le domande della sessione di prima restano…»; la 116 («r<N> arriva col primo riassunto») contrasta con compattazione SKILL.md:32 («r<N> da quando nasce»).
8. avvio-check.py:665 «messaggi di Mario arrivati dopo il passaggio, E391» → «dopo il cambio di chat».
9. scorta.py:258 solo commento «prompt di avvio scritto dalla sessione che chiude (#58)».
10. tools/registro.py:334: 'docs/PROSSIMA-SESSIONE' nell'elenco CARTA (voce morta; lasciata come storia il 21/12).
11. tools/test-spreco-token.py:591-605: blocco per docs/misure/c575-misura-passaggio.py «--consegne», programma che non c'è: sempre saltato, si può togliere.
12. docs/kit-progetto/INSTALLATO.txt della casa (righe 6, 10, 19, 42, 65, 66, 83, 84, 97): elenca ancora handoff-check, consegne-push, fable_segno, skill consegne, consegne.py; fermo al Kit 76 (e47ce76, 12/12); lo legge file-snelli.py:81.
13. Mod: sessioni/hooks/register.tsx:2211 «usa «Copia il messaggio»» (anche 0.11.0 su main, riga 2202; pulsante forse non più esistente); sforzo/hooks/register.tsx:656 «Vale dalla prossima chat nuova».
14. Logica (ipotesi): installa-kit.py:17-21, settings.json «sorvegliante» → «DA UNIRE · sì di Mario» al primo giro; con «TUTTO O NIENTE» in un progetto col settings.json vecchio il Kit 87 non arriva finché Mario non dà il sì: fino ad allora handoff-check, consegne-push e la skill consegne restano vivi lì.

Pulito: settings.json e modello, REGOLE.md, compattazione, cambio-account, CAMBIO-ACCOUNT.md, PREFERENZE-CHAT.txt v47, agents, kit/hooks, ambiente/; soglia-riassunto.py:51-53 dice già «mai una chat nuova per continuare»; sforzo register.tsx:66, :120 usano «chat nuova» solo per alzare lo sforzo.
