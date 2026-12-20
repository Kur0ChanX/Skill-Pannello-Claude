# Istruzioni permanenti: cosa fanno gli utenti esperti e cosa serve a questo testo (ricerca Opus, 20/12/2026)

In una riga: da riempire

Testo esaminato: archivio/C17/rapporti/31-L7-preferenze-incollate.txt (v44, attuale) e 32-L7-preferenze-con-idee.txt (con 7 idee). «r.N» = riga N del file 32.
Prima ricerca controllata: archivio/C12/ricerca-preferenze-altri-2026-12-20.md («R1», «BP» ecc. = i suoi codici fonte).

## Metodo
(da riempire)

## Cosa la prima ricerca ha sbagliato o mancato
(da riempire)

## Idee consigliate
(da riempire)

## Le 7 idee già proposte
(da riempire)

## Idee scartate
(da riempire)

## Fatti su come Claude usa le istruzioni
(appunti man mano; ordinati alla fine)
- [claude.ai, copia non ufficiale del prompt di sistema di Opus 5.5, catturata dic. 2026] «Preferences should not be applied by default unless the instruction states "always", "for all chats", "whenever you respond" or similar phrasing». Fuori da questa categoria: le preferenze di comportamento solo se «directly relevant»; quelle di contesto («sono X», «mi piace X») quasi mai. Fonte: github.com/asgeirtj/system_prompts_leaks, file Anthropic/claude-opus-5.5.md (letto a estratti). Stessa frase nelle copie di Opus 5 e Sonnet 5.5.
- [stessa fonte] Istruzioni date in chat battono le preferenze («follow the human's latest instructions»). Se preferenze e Stile (userStyle) si scontrano, vince lo Stile.
- [stessa fonte, copia di Opus 5] Non si applicano preferenze di contesto se «the query is about technical topics (programming, math, science) UNLESS the preference is a technical credential».
- [ufficiale, Claude Code, pagina memoria] «if two instructions contradict each other, Claude may pick one arbitrarily»; CLAUDE.md arriva «as a user message after the system prompt», «no guarantee of strict compliance, especially for vague or conflicting instructions»; «target under 200 lines ... Longer files consume more context and reduce adherence»; «Write instructions that are concrete enough to verify».
- [ufficiale, Claude Code, buone pratiche] «every line in it takes a little of Claude's attention on every task, whether it's relevant or not»; maiuscole e IMPORTANT: «Current ones follow a plainly worded line, and piling on emphasis mostly makes Claude over-apply the rule»; «If something has to happen every time, make it a hook ... CLAUDE.md is for guidelines, and Claude is allowed to decide a guideline doesn't apply».
- [ufficiale, guida ai prompt] «Providing context or motivation behind your instructions ... can give Claude more information about your goals»; «Tell Claude what to do instead of what not to do».
- [ufficiale, guida Opus 5] Rifare i controlli su comando non serve: «Avoid instructing re-checks it already performs ("double-check your answer", "re-verify before responding")... add cost without improving results». Le istruzioni di verifica esplicite «cause over-verification».
- [ufficiale, guida Fable 5.2] «The model treats an instruction that contains "never" as absolute»; regole di approvazione larghe: in un test hanno trattenuto «about half of its routine requests»; regole di stile seguite alla lettera («can make its prose choppy»); «delete cautions whose reason no longer holds, and rewrite absolute rules with their scope and reason».
- [misura, arXiv 2605.10039, maggio 2026] 1.650 sessioni Claude Code: dimensione del file (25-500 righe), posizione, divisione in più file e una regola contraria in un altro file: nessun effetto rilevabile su una regola banale. Effetto più grande: ogni funzione scritta in più nella stessa sessione abbassa la probabilità di seguire la regola (OR 0,944, circa -5,6% per passo). La regola banale è stata seguita solo nel 60-68% dei casi.
- [misura, IFScale, arXiv 2507.11538, luglio 2025] con 500 istruzioni semplici il modello migliore ne segue il 68%; preferenza per le istruzioni scritte prima. [ripetizione, Arize, maggio 2026] coi modelli 2026 il calo parte molto più tardi: «closer to 2,000» istruzioni.
- [misura, arXiv 2608.02639, 2026] 20 istruzioni accatastate: Claude Sonnet 4.6 scende da circa 96% (una istruzione) a 60% (venti); il calo nasce soprattutto da coppie di istruzioni in contrasto.
- [misura, arXiv 2607.19257, luglio 2026] con 80 regole verificabili nessun modello ne rispetta tutte insieme in una risposta.

## Proposta di testo intero
(da riempire)

## Non controllato
(da riempire)

## Fonti lette (link, data della fonte, letta per intero o a estratti)
(da riempire)
