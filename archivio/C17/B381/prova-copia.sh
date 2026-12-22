#!/bin/bash
# prova vera della copia: casa clonata + repo vuoto; $1 = file dei nomi
set -u
S=/tmp/claude-0/s/221577547265/scratchpad; R=/home/user/Skill-Pannello-Claude
D=$(mktemp -d $S/pub-XXXX); echo "$D"
git init -q -b claude/kit-ramo-definitivo $D/la; git clone -q $R $D/casa; cp $R/tools/copia-pubblico.py $R/tools/manifesto-kit.py $D/casa/tools/; cp "$1" $D/casa/casa/nomi-privati.txt
cd $D/casa && python3 -I tools/copia-pubblico.py --in $D/la > $D/esito.txt; echo "uscita $?"; cut -c1-240 $D/esito.txt | head -${2:-6}
[ -d $D/la/tools ] || exit 0
for f in VERSIONE MANIFESTO.json IMPRONTE.txt; do cp docs/kit-progetto/$f $D/la/docs/kit-progetto/; done; cp casa/pubblicata.json $D/la/casa/
cd $D/la && git add -A && git -c user.name=p -c user.email=p@p.invalid commit -qm x
python3 -I tools/manifesto-kit.py --controlla 2>&1 | tail -4 | cut -c1-600
python3 -I tools/tutte-le-prove.py > $D/prove.txt 2>&1; tail -1 $D/prove.txt; grep "^ROSSA" $D/prove.txt | cut -c1-120
