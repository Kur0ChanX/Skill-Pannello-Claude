# C6 · correzioni · gruppo «titoli» (trovate 01-1 e 01-2)

Stato: IN CORSO (note scritte subito; si aggiornano a ogni trovata chiusa).

- Copia di lavoro: `/tmp/claude-0/s/232122482971/scratchpad/c6/f3/titoli/repo` (il repo vero non si tocca: solo queste note e la patch).
- File cambiati (nella copia): `.claude/hooks/titolo-forma.py`, `.claude/hooks/titolo-giallo.py`, `tools/test-titolo-forma.py`, `tools/test-titolo-giallo.py`.
- Prove di partenza (prima di ogni cambio), nella copia: `test-titolo-forma.py` «Tutto verde» · `test-titolo-giallo.py` «ok 68 controlli · ERRORI: 0» · `test-hook-vivi.py` «Hook vivi: 223 controlli riusciti, 0 falliti».

## Interruttore (spento di serie)
`.claude/progetto.json` › `"titolo_auto": {"segno": false, "verde": false}`. Senza la chiave, o con `false`, i due hook fanno come oggi.

## Forma dell'uscita (guida)
- Guida nel contenitore: `/tmp/claude-0/bundled-skills/2.1.346/a3b8a2b14c6d27d339639f9442085d9e/plugin-authoring/types/claude-code.d.ts`
  - righe 1946-1949: `hookSpecificOutput.sessionTitle` (UserPromptSubmit, SessionStart); riga 2014: campi di UserPromptSubmit = `additionalContext | sessionTitle | suppressOriginalPrompt`.
  - righe 12712-12724: PreToolUse = `allow`, `ask`, `deny` o nessuno dei tre («passes the call on to the normal permission flow»), più `updatedInput` («Replaces the tool's arguments; validated against the tool's schema before the tool runs»).
- Guida ufficiale letta il 13/12 (code.claude.com/docs/en/hooks, «PreToolUse decision control»): `updatedInput` sta dentro `hookSpecificOutput`, «Replaces the entire input object, so include unchanged fields»; «Combine with "allow" to auto-approve, or "ask"…»; «Deny and ask rules are still evaluated regardless of what the hook returns». UserPromptSubmit: `hookSpecificOutput.sessionTitle` «Sets the session title».
- NON letto: il paragrafo «PreToolUse updatedInput in auto mode» (Context7 a quota finita, la pagina è arrivata a pezzi).

## 01-1 · «❓N» corretto da solo (titolo-forma.py)
(in corso)

## 01-2 · verde a inizio turno messo dall'hook (titolo-giallo.py)
(in corso)
