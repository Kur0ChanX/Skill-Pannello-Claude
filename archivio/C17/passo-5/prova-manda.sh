set -eo pipefail
P=/tmp/claude-0/s/221577547265/scratchpad; R=claude/kit-ramo-definitivo; D=$(mktemp -d $P/manda-XXXX)
git clone -q -b $R https://github.com/Kur0ChanX/Skill-Pannello-Claude $D/casa; cd $D/casa
git clone -q -b $R https://github.com/Kur0ChanX/kit-ynoy la; git -C la remote set-url --push origin no-push
giro() { echo "### $1"; U=$(python3 -I tools/copia-pubblico.py --in la --da-dove); set +e; X=$(python3 -I tools/pubblica-kit.py stato --da "$U"); E=$?; set -e
  echo "ultima ${U:0:7} · esce $E · $(echo "$X" | head -2 | tr '\n' ' ' | cut -c1-200)"; }
giro "A · com'è adesso, senza le correzioni"
git apply proposte/in-attesa/2026-12-22-C14-tre-cure.patch; git add -A; git reset -q -- la; git -c user.name=prova -c user.email=prova@example.com commit -q -m "prova: tre cure"
giro "B · con le tre correzioni"
set +e; python3 -I tools/copia-pubblico.py --in la | tail -3 | cut -c1-240; echo "copia esce ${PIPESTATUS[0]}"; set -e
git -C la status --short | cut -c1-120
git -C la add -A; git -C la -c user.name=prova -c user.email=prova@example.com commit -q -m "File del kit" -m "Dalla casa $(git rev-parse HEAD)"
cd la; set +e; python3 -I tools/pubblica-kit.py stato --si-altrove | head -3 | cut -c1-240; echo "di là esce ${PIPESTATUS[0]}"
grep -nE "run:|python3" .github/workflows/pubblica-kit.yml | cut -c1-160 | head -20; echo "$D"
