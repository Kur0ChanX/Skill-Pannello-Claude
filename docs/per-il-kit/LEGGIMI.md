# Per la chat che cura il kit (progetto RVC, altro account)

Da Mod Claude 🧩, Principale r3, 12/12/2026. Mario ha detto sì a tutte e due (12/12 «1 sì, correggi rete del riassunto e mod all'avvio»). Nel progetto Mod Claude sono già dentro e provate; se il kit non le prende, il prossimo aggiornamento le cancella.

Si applicano con: `git apply docs/per-il-kit/2026-12-12-rete-e-mod.patch` (file di questo repo, cartella `docs/per-il-kit/`).

## 1 · Rete del riassunto troppo presto (`.claude/hooks/handoff-check.py`)
- **Cosa è successo**: la chat Principale r2 si è fermata in giallo a ~330k ed è passata a una chat nuova, invece di riassumersi. Mario: «perché chat nuova?!?! se abbiamo la compattazione Ynoy».
- **Causa (dai numeri)**: `get_session` di r2 diceva `autocompact_state.threshold` = **345000** con la finestra 395000 (r3, stessa finestra: 300000). La rete «consegne» partiva a 350k − 30k = **320k**, prima del riassunto vero; da lì il giallo oltre 180k (C455) chiede le consegne.
- **Correzione**: `RETE_DA = 355000` (345k visti + 10k di margine) e `RETE` da `SOGLIA_TOKENS` senza il −30k; le consegne partono subito da 355k (~20k di consegne stanno nei 395k).
- **Prove** (`tools/test-handoff-check.py`, 91/91): 344k niente preavviso né consegne; ferma in giallo a 340k → niente consegne (con l'hook vecchio: rossa); 356k → consegne; giallo a 356k → consegne prima di fermarsi. `stop_t` ora accetta `remota`.

## 2 · Mod in prova perse nella chat nuova (`.claude/hooks/avvio-check.py`)
- **Cosa è successo**: la mod in prova vive in `~/.claude/dev-mods/<id locale>/`, nel contenitore: la chat nuova non l'aveva e la prova si sarebbe fermata in silenzio (errore E5 di Mod Claude).
- **Correzione**: `mod_in_prova(dati)`: le cartelle in `.claude/progetto.json` › `"mod_in_prova"` (es. `["sforzo"]`) si copiano nella cartella dei mod della sessione se mancano (senza i tipi del motore), con l'avviso «MOD IN PROVA DA ACCENDERE (E5)» → caricare la skill `plugin-authoring`. Una copia già lì non si tocca. Chiamata subito dopo `pannelli_arrivati`.
- **Prove** (`tools/test-avvio-check.py`, 0 errori): senza progetto.json muto; chat nuova → copia e avviso; riavvio → muto e copia intatta; numero ignoto → istruzioni; mod tolta dal repo → avviso.

## 3 · Quiz di lucidità che non c'è (12/12 13:18)
- **Cosa è successo**: dopo il riassunto `ponte-riassunto.py` (riga 359) chiede come PRIMA azione `python3 -I tools/quiz-riassunto.py prepara`, ma in Mod Claude `tools/quiz-riassunto.py` non esiste: il comando fallisce e il quiz salta.
- **Da fare nel kit**: mettere `tools/quiz-riassunto.py` fra i file che il kit copia, oppure far tacere la riga del ponte quando il file manca.

## 4 · Schede 📮 con la pagina su un altro account (`.claude/hooks/foto-chieste.py`)
- **Cosa è successo**: la pagina «Da fare per Mario» è dell'account del kit; da qui 404. Il controllo 📮 ha fermato la chat 13 volte in un giorno.
- **Correzione**: `pagina_raggiungibile(progetto)`: con `.claude/progetto.json` › `"pagina_da_fare": "altro account"` il controllo 📮 tace; senza chiave (o `true`) resta. Prove in `tools/test-foto-chieste.py` (242 ok).

## 5 · Errori che si ripetono (`.claude/hooks/spreco-token.py avvio`, Mario 12/12 «monitora i conflitti o problemi»)
- **Cosa manca**: i blocchi degli hook erano contati in archivio/consumo ma mai detti: un conflitto fra regole poteva ripetersi per giorni.
- **Correzione**: all'avvio, una volta al giorno, «ERRORI CHE SI RIPETONO»: i blocchi uguali (numeri dentro il nome uniti) ≥ 4 volte in 7 giorni, i primi 3, con l'invito a correggere la causa. Prove in `tools/test-spreco-token.py` (104 ok). Dal vivo sui dati veri ha trovato il caso del punto 4.
- Patch: `2026-12-12-errori-ripetuti.patch`.

## 6 · Idee dalle skill Northstar (Mario 13/12 «solo se migliorano senza consumare troppi token»)
- Fonte: github.com/Memnoc/northstar (licenza MIT, da Matt Pocock: citarli). Lette per intero debug, crosscheck, harden.
- **6a · skill nuova `debug`**: testo pronto in `docs/per-il-kit/2026-12-13-skill-debug.md` → `.claude/skills/debug/SKILL.md`. Costo: la sola riga della descrizione in ogni chat; il resto (~1,2k token) solo davanti a un guasto difficile. Perché: nel kit non c'è un metodo per i guasti, solo regole sparse; caso vero E9/E10 di Mod Claude.
- **6b · skill `pr`, una riga**: prima del push, «fa quello che ha chiesto Mario?»: rileggo le sue parole in `docs/lavori-in-corso/<C>.md` e segno cosa manca, cosa non era chiesto, cosa è fatto male, con la sua frase accanto. Senza aiutanti (crosscheck ne usa 2 a ogni revisione: troppi token).
- **6c · skill `nuova-funzione`, una riga**: alla fine una tabella, una riga per ogni cosa chiesta: passa (visto funzionare) · non passa · non verificabile (cosa manca). Leggere il codice vale solo come ultima strada, e si scrive.
- Scartati: crosscheck e harden interi (aiutanti, ticket di Northstar), fullstack-mentor (Mario: «insegnante non mi serve»), le altre 22 skill (doppioni del kit).
