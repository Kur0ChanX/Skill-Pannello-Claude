#!/bin/bash
# Prova in piccolo del passo 6: casa + kit-ynoy (cloni locali, push spenti) + ponte + un progetto fermo al Kit 108.
set -eo pipefail
export PYTHONDONTWRITEBYTECODE=1; unset KIT_URL RVC_KIT_URL
Q=$(cd "$(dirname "$0")"; pwd); D=$(cat "$Q/../p6-dove"); R=claude/kit-ramo-definitivo; W=$(mktemp -d "$Q/giro-XXXX"); PORTA=18763
id() { git -C "$1" config user.name prova; git -C "$1" config user.email prova@example.com; }
git clone -q "$D/casa" "$W/casa"; id "$W/casa"
git clone -q -b $R https://github.com/Kur0ChanX/kit-ynoy "$W/la"; git -C "$W/la" remote set-url --push origin no-push; id "$W/la"
cd "$W/casa"; echo "1 · copia: $(python3 -I tools/copia-pubblico.py --in "$W/la" | tail -1 | cut -c1-400)"
cd "$W/la"; git add -A; git commit -q -m "File del kit" -m "Dalla casa $(git -C "$W/casa" rev-parse HEAD)"
N=$(python3 -I tools/pubblica-kit.py prepara --data 22/12/2026 --si-altrove); git add -A; git commit -q -m "Kit $N"
python3 -I tools/pubblica-kit.py puntatore "$(git rev-parse HEAD)"; git add -A; git commit -q -m "Kit $N · puntatore"
cd "$W/casa"; echo "2 · $(python3 -I "$Q/ponte.py" --pubblico "$W/la" --scrivi | tr '\n' ' ')"
# Il ponte tocca file che vogliono il sì di Mario: qui, SOLO per la prova, un sì vero di oggi preso dall'archivio.
{ echo "Sì di Mario 22/12/2026 10:24: «sì, tutte e tre le correzioni»"; printf -- '- %s\n' docs/kit-progetto/VERSIONE docs/kit-progetto/MANIFESTO.json docs/kit-progetto/IMPRONTE.txt docs/kit-progetto/REGOLE.md casa/pubblicata.json; } > proposte/approvate/2026-12-22-prova-ponte.md
git add -A; git commit -q -m "prova: sì del ponte"
U=$(python3 -I tools/copia-pubblico.py --in "$W/la" --da-dove); set +e
echo "3 · dopo il ponte il robot dice: $(python3 -I tools/pubblica-kit.py stato --da "$U" | head -1)"
python3 -I tools/copia-pubblico.py --in "$W/la" >/dev/null; echo "    e la copia esce $? (3 = di là non cambia niente)"; set -e
git clone -q "$D/casa" "$W/c108"; git -C "$W/c108" checkout -q 1171bbede957
(cd "$W/c108" && python3 -I tools/manifesto-kit.py --progetto-finto "$W/prog" | tail -1)
cd "$W/prog"; [ -d .git ] || git init -q -b main; id .; git add -A; git commit -q -m "progetto al 108" || true
cat docs/kit-progetto/VERSIONE; grep -o 'Kur0ChanX/[A-Za-z-]*' tools/scarica-kit.py | sort -u | tr '\n' ' '; echo
python3 -I "$Q/casa-finta.py" $PORTA 12 vecchio="$W/casa" nuovo="$W/la" &
sleep 1; set +e
echo "4 · il progetto guarda l'indirizzo vecchio"; KIT_URL=http://127.0.0.1:$PORTA/vecchio python3 -I tools/installa-kit.py --serve
KIT_URL=http://127.0.0.1:$PORTA/vecchio python3 -I tools/installa-kit.py | tail -6 | cut -c1-300
cat docs/kit-progetto/VERSIONE; echo "    indirizzo adesso: $(grep -o 'Kur0ChanX/[A-Za-z-]*' tools/scarica-kit.py | sort -u | tr '\n' ' ')"
echo "5 · dalla rete vera, con l'indirizzo che ha adesso: $(python3 -I tools/scarica-kit.py --versione)"
echo "$W"; wait
