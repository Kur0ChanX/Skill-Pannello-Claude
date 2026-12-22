#!/usr/bin/env bash
# Prima copia del kit nel repo pubblico kit-ynoy (C17, B381 passo 4; disegno: archivio/C17/rapporti/46 sezione H). Una volta sola.
# Uso: bash prima-copia.sh <cartella della casa> <cartella del clone di kit-ynoy> [--manda]
#   senza --manda: prepara i due commit nel clone e li controlla, non invia niente · con --manda: invia ciò che è già pronto.
# Si ferma al primo dubbio: repo sbagliato, repo non vuoto, casa senza kit pubblicato, file vietati, pulizia non a zero.
set -eo pipefail
CASA=$(cd "$1" && pwd); LA=$(cd "$2" && pwd); MANDA=${3:-}
RAMO=claude/kit-ramo-definitivo; KP=docs/kit-progetto
ferma() { echo "FERMO: $1"; exit 1; }
git -C "$LA" remote get-url origin | grep -Eq '/kit-ynoy(\.git)?/?$' || ferma "la seconda cartella non è il clone di kit-ynoy"
[ -z "$(git -C "$LA" ls-remote --heads origin)" ] || ferma "kit-ynoy su GitHub non è vuoto: la prima copia si fa una volta sola"

if [ "$MANDA" = "--manda" ]; then
  [ -z "$(git -C "$LA" status --porcelain)" ] || ferma "nel clone ci sono file non salvati"
  git -C "$LA" log -1 --format=%B "$RAMO" | grep -q '^Dalla casa [0-9a-f]\{40\}$' || ferma "la copia non è pronta: prima senza --manda"
  git -C "$LA" push origin main:main
  git -C "$LA" push origin "$RAMO:$RAMO"
  echo "INVIATO: main $(git -C "$LA" rev-parse --short main) · $RAMO $(git -C "$LA" rev-parse --short "$RAMO")"; exit 0
fi

[ -z "$(git -C "$CASA" status --porcelain)" ] || ferma "la casa ha file non salvati"
SHA=$(git -C "$CASA" rev-parse HEAD)
[ -f "$CASA/casa/elenco.txt" ] || ferma "la prima cartella non è la casa del kit"
python3 -I -c 'import json,sys; d=json.load(open(sys.argv[1])); assert d["numero"] >= 106 and d["commit"]' "$CASA/casa/pubblicata.json" || ferma "serve il Kit 106 o dopo, già pubblicato"
git -C "$LA" rev-parse -q --verify HEAD >/dev/null && ferma "il clone ha già dei commit: rifallo da capo"
chi=(-c user.name="Claude" -c user.email="noreply@anthropic.com")

git -C "$LA" checkout -q -B main
cat > "$LA/README.md" <<'FINE'
# Kit Ynoy
Regole, skill e hook per Claude Code. I file del kit stanno nel ramo `claude/kit-ramo-definitivo` e li scrive un robot: qui non si modificano a mano.
FINE
printf '__pycache__/\n*.pyc\n' > "$LA/.gitignore"
git -C "$LA" add README.md .gitignore; git -C "$LA" "${chi[@]}" commit -q -m "Inizio"

git -C "$LA" checkout -q -B "$RAMO"
(cd "$CASA" && python3 -I tools/copia-pubblico.py --in "$LA") > /dev/null || ferma "copia-pubblico.py si è fermato"
cp "$CASA/$KP/VERSIONE" "$CASA/$KP/IMPRONTE.txt" "$LA/$KP/"
python3 -I - "$CASA/casa/pubblicata.json" "$LA/casa/pubblicata.json" <<'FINE'
import json, sys
d = json.load(open(sys.argv[1], encoding='utf-8')); d['commit'] = None
open(sys.argv[2], 'w', encoding='utf-8').write(json.dumps(d, ensure_ascii=False, indent=1) + '\n')
FINE
mkdir -p "$LA/.github/workflows"; cp "$CASA/casa/pubblico/pubblica-kit.yml" "$LA/.github/workflows/"

for v in archivio proposte sessioni .claude/settings.json .claude/settings.local.json CLAUDE.md casa/nomi-privati.txt "$KP/MANIFESTO.json"; do
  [ ! -e "$LA/$v" ] || ferma "nel clone c'è $v, che non deve esserci"
done
ALTRI=$(cd "$LA/docs" && find . -type f -not -path './kit-progetto/*' -not -name PREFERENZE-CLAUDE.md); [ -z "$ALTRI" ] || ferma "documenti in più: $ALTRI"
(cd "$LA" && python3 -I tools/test-kit-pulito.py --giro | tail -1) || ferma "pulizia non a zero"
git -C "$LA" add -A
git -C "$LA" "${chi[@]}" commit -q -m "File del kit" -m "Dalla casa $SHA"
(cd "$LA" && python3 -I tools/pubblica-kit.py stato --si-altrove) || ferma "il robot di là non partirebbe"
echo "PRONTO: $(git -C "$LA" ls-files | wc -l) file, dalla casa ${SHA:0:7}. Non inviato: rilancia con --manda."
