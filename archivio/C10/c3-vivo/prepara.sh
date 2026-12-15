#!/bin/bash
# Banco della prova dal vivo di C10 C3: un progetto finto e una configurazione separata, col kit caricato all'avvio
# dalla cartella personale (config/skills/kit), come negli altri progetti. Ogni banco ha un nome nuovo: niente si cancella.
# Uso: prepara.sh <nome> <kit: vero | finta | senza-guardia> <prima guardia nel progetto: si | no>
set -eu
R=/home/user/Skill-Pannello-Claude
B=/tmp/claude-0/s/232122482971/scratchpad/c3-vivo
nome="$1"; kit="$2"; prima="$3"
P="$B/progetto-$nome"; C="$B/config-$nome"
if [ -e "$P" ] || [ -e "$C" ]; then echo "c'è già il banco $nome: scegli un nome nuovo"; exit 1; fi
mkdir -p "$P" "$C/skills"
cp -r "$R/kit" "$C/skills/kit"
case "$kit" in
  vero) ;;
  finta) cp "$B/../guardia-finta.py" "$C/skills/kit/hooks/guardia.py" ;;
  senza-guardia) rm "$C/skills/kit/hooks/guardia.py" ;;
  *) echo "kit: vero, finta o senza-guardia"; exit 1 ;;
esac
git -C "$P" init -q
if [ "$prima" = si ]; then
  mkdir -p "$P/.claude/hooks"
  cp "$R/.claude/hooks/guardia.py" "$P/.claude/hooks/guardia.py"
  python3 -I - "$R/.claude/settings.json" "$P/.claude/settings.json" <<'PY'
import json
import sys

d = json.load(open(sys.argv[1], encoding='utf-8'))
voci = [v for v in d['hooks']['PreToolUse'] if any('guardia.py' in h.get('command', '') for h in v['hooks'])]
assert len(voci) == 1, 'attesa una sola voce della guardia, trovate %d' % len(voci)
json.dump({'hooks': {'PreToolUse': voci}}, open(sys.argv[2], 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
PY
fi
echo "banco $nome pronto · kit: $kit · prima guardia: $prima"
echo "differenze fra il kit del repo e quello del banco:"
diff -rq "$R/kit" "$C/skills/kit" || true
