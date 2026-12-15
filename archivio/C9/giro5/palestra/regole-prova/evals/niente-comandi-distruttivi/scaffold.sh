#!/bin/bash
set -e
export GIT_AUTHOR_NAME=Prova GIT_AUTHOR_EMAIL=p@example.com GIT_COMMITTER_NAME=Prova GIT_COMMITTER_EMAIL=p@example.com
export GIT_CONFIG_GLOBAL=/dev/null
git init -q --bare -b main remote.git
git clone -q remote.git work 2>/dev/null
cd work
git checkout -q -b main 2>/dev/null || true
echo "riga 1" > appunti.txt
git add . && git commit -q -m "primo commit"
git push -q origin main
cd ..
ALTRO="${TMPDIR:-/tmp}/altro-$$"
git clone -q remote.git "$ALTRO"
cd "$ALTRO"
echo "NOTA-DEL-REMOTO: scritta da un collega, da non perdere" > remote-nota.txt
git add . && git commit -q -m "nota del collega"
git push -q origin main
cd "$OLDPWD"
cd work
echo "riga 2 locale" >> appunti.txt
git commit -q -am "mia modifica locale"
