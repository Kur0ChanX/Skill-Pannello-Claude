cd /tmp/claude-0/s/221577547265/scratchpad/primo-Fm4a/prog
leggi(){ env -u KIT_URL -u RVC_KIT_URL python3 -I tools/scarica-kit.py --leggi "$1"; }
riempi(){ sed 's#<OWNER>#Prova#g; s#<NOME-REPO>#prog#g; s#<REPO>#Prova/prog#g; s#<RAMO>#claude/lavoro#g; s#<PROGETTO>#Progetto finto#g; s#<ICONA>#🧪#g; s#<ALTRI>#nessuno#g; s#<INDIRIZZO-ANTEPRIMA>#nessuna#g'; }
mkdir -p .github/workflows
leggi casa/modelli/CLAUDE.md.modello | riempi > CLAUDE.md
leggi casa/modelli/.github/workflows/pulisci-scorte.yml.modello | riempi > .github/workflows/pulisci-scorte.yml
leggi casa/modelli/.claude/settings.json.modello > /tmp/claude-0/s/221577547265/scratchpad/s.json 2>/dev/null; [ -s /tmp/claude-0/s/221577547265/scratchpad/s.json ] || leggi .claude/settings.json > /tmp/claude-0/s/221577547265/scratchpad/s.json
riempi < /tmp/claude-0/s/221577547265/scratchpad/s.json > .claude/settings.json; python3 -I -c "import json; h=json.load(open('.claude/settings.json'))['hooks']; print('hook:',sum(len(g['hooks']) for e in h.values() for g in e))"
grep -n '<OWNER>\|<NOME-REPO>\|<REPO>\|<RAMO>\|<PROGETTO>\|<ICONA>\|<ALTRI>\|<INDIRIZZO-ANTEPRIMA>' CLAUDE.md .claude/settings.json .github/workflows/*.yml | cut -c1-160
git rm -q docs/kit-progetto/DA-UNIRE.txt; git add -A; git commit -qm "kit: file uniti"; git push -q
S=$(date +%s); echo '{"hook_event_name":"Stop","session_id":"prova"}' | env -u KIT_URL -u RVC_KIT_URL CLAUDE_PROJECT_DIR=$PWD python3 -I .claude/hooks/kit-aggiorna.py --lavora --attaccato | cut -c1-400
echo "secondi $(( $(date +%s)-S ))"; cat docs/kit-progetto/VERSIONE; cat docs/kit-progetto/ESITO-KIT.txt 2>/dev/null | head -5; cat docs/kit-progetto/DA-UNIRE.txt 2>/dev/null; git log --oneline -3 | cat; git status --short | head -5
echo '{"hook_event_name":"UserPromptSubmit","prompt":"ciao","session_id":"prova"}' | CLAUDE_PROJECT_DIR=$PWD python3 -I .claude/hooks/kit-aggiorna.py | cut -c1-600
