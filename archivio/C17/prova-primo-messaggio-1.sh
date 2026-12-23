# Segue i passi 1, 2, 3, 5 e 6 di docs/kit-progetto/PRIMO-MESSAGGIO.md su un progetto finto (niente GitHub vero: origin è una cartella)
set -eo pipefail
P=/tmp/claude-0/s/221577547265/scratchpad; M=/home/user/Skill-Pannello-Claude/docs/kit-progetto/PRIMO-MESSAGGIO.md; T=$(mktemp -d $P/primo-XXXX); K=$T/kit-casa; cd $T
git init -q --bare origine.git; git clone -q origine.git prog 2>/dev/null; cd prog; git config user.name Prova; git config user.email p@example.com
git checkout -q -b claude/lavoro; mkdir -p .claude; echo claude/lavoro > .claude/ramo-di-lavoro.txt; printf '# Progetto finto\n' > CLAUDE.md; echo '{"permissions":{"allow":[]},"hooks":{}}' > .claude/settings.json; git add -A; git commit -qm inizio; git push -q -u origin claude/lavoro
# passo 1 e 2: i comandi presi dal messaggio, parola per parola
python3 -I - "$M" "$T" <<'FINE'
import re,sys
t=open(sys.argv[1],encoding='utf-8').read(); T=sys.argv[2]
uno=re.search(r'\*\*1 · La rete\.\*\* `(.+?)`\n',t).group(1); due=re.search(r'\*\*2 · .*?```bash\n(.*?)```',t,re.S).group(1)
open(T+'/uno.sh','w').write(uno+'\n'); open(T+'/due.sh','w').write(due.replace('/percorso/della/tua/scratchpad/kit-casa',T+'/kit-casa'))
FINE
echo "== passo 1"; bash $T/uno.sh | tr '\n' ' '; echo; echo "== passo 2"; bash $T/due.sh
echo "== passo 3"; (env -u KIT_URL -u RVC_KIT_URL python3 -I "$K/tools/installa-kit.py" --prova || true) | head -3 | cut -c1-300
mkdir -p tools .claude/hooks docs/kit-progetto && cp "$K/tools/scarica-kit.py" "$K/tools/installa-kit.py" tools/ && cp "$K/.claude/hooks/kit-aggiorna.py" .claude/hooks/
python3 -I - <<'FINE'
import json
f='.claude/settings.json'; j=json.load(open(f)); c=lambda a,x:{"type":"command","command":'python3 -I "$CLAUDE_PROJECT_DIR/.claude/hooks/kit-aggiorna.py"'+a+' 2>/dev/null || true',**x}
j['hooks']={"UserPromptSubmit":[{"hooks":[c('',{"timeout":5})]}],"Stop":[{"hooks":[c(' --lavora',{"async":True,"timeout":600})]}]}; json.dump(j,open(f,'w'),indent=2)
FINE
echo "Prova del fermo, si toglie al turno dopo" > docs/kit-progetto/KIT-FERMO.txt; git add -A; git commit -qm "kit: aggiornamento"; git push -q
echo "== passo 6 fermo"; python3 -I tools/installa-kit.py --serve || true; git rm -q docs/kit-progetto/KIT-FERMO.txt; git commit -qm "via il fermo"; git push -q
giro(){ echo '{"hook_event_name":"Stop","session_id":"prova"}' | env -u KIT_URL -u RVC_KIT_URL CLAUDE_PROJECT_DIR=$PWD timeout 580 python3 -I .claude/hooks/kit-aggiorna.py --lavora --attaccato || true; echo '{"hook_event_name":"UserPromptSubmit","prompt":"ciao","session_id":"prova"}' | CLAUDE_PROJECT_DIR=$PWD python3 -I .claude/hooks/kit-aggiorna.py | cut -c1-900; }
S=$(date +%s); echo "== passo 6 primo giro"; giro; echo; echo "secondi $(( $(date +%s)-S ))"; cat docs/kit-progetto/VERSIONE 2>/dev/null || true; cat docs/kit-progetto/DA-UNIRE.txt 2>/dev/null | head -20 || true; git log --oneline -4 | cat; echo "cartella $T"
