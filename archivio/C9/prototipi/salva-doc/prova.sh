set -u
B=/tmp/claude-0/s/232122482971/scratchpad/c9/giudice24/e1; P=/root/.claude/stop-hook-git-check.sh
chmod -R u+w $B/o.git $B/w $B/w2 2>/dev/null; mv $B/o.git $B/vecchio-$$-o 2>/dev/null; mv $B/w $B/vecchio-$$-w 2>/dev/null; mv $B/w2 $B/vecchio-$$-w2 2>/dev/null
git init -q --bare $B/o.git && git clone -q $B/o.git $B/w 2>/dev/null && cd $B/w && git checkout -q -b lavoro
mkdir -p docs archivio tools && echo uno > docs/a.md && echo 'print(1)' > tools/x.py && git add -A && git commit -q -m base && git push -q -u origin lavoro
piatt(){ (cd $B/w && echo '{"stop_hook_active":false}' | bash $P 2>&1; echo "uscita $?") | tr '\n' ' ' | cut -c1-150; echo; }
salva(){ python3 -I $B/salva-doc.py $B/w; }
echo "A controprova (senza salvataggio): doc cambiato"; echo due >> docs/a.md; piatt
echo "B salvataggio poi piattaforma"; salva; piatt
echo "  firma e autore dell'ultimo commit: $(git cat-file commit HEAD | sed '/^$/q' | grep -c '^gpgsig') riga gpgsig · $(git log -1 --format=%ce) · $(git log -1 --format=%s)"
echo "C file nuovo in archivio"; echo r > archivio/r.md; piatt; salva; piatt
echo "D doc + codice cambiati"; echo tre >> docs/a.md; echo 'print(2)' >> tools/x.py; salva; echo "  nel commit: $(git show --name-only --format= HEAD | tr '\n' ' ')"; piatt
echo "E codice già in stage + doc"; git add tools/x.py; echo quattro >> docs/a.md; salva; echo "  nel commit: $(git show --name-only --format= HEAD | tr '\n' ' ') · ancora in stage: $(git diff --cached --name-only | tr '\n' ' ')"
git commit -q -m codice && git push -q origin lavoro
echo "H foto nuova in archivio (non si salva da sola)"; printf 'x' > archivio/foto.jpg; salva; piatt; git add archivio/foto.jpg && git commit -q -m foto && git push -q origin lavoro
echo "K docs/kit-progetto (pacchetto del kit: non si salva da solo)"; mkdir -p docs/kit-progetto && echo r > docs/kit-progetto/REGOLE.md; salva; git add -A && git commit -q -m kit && git push -q origin lavoro
echo "G due chat: l'altra manda prima"; git clone -q -b lavoro $B/o.git $B/w2 && (cd $B/w2 && echo altra >> docs/b.md && git add -A && git commit -q -m altra && git push -q origin lavoro)
echo cinque >> docs/a.md; salva; piatt; echo "  merge a metà? $(test -e .git/MERGE_HEAD && echo SI || echo no) · stato: $(cat .git/salva-doc.json | cut -c1-80)"
git pull -q --no-rebase --no-edit origin lavoro && git push -q origin lavoro; piatt
echo "F senza rete (remoto che non risponde)"; git remote set-url origin $B/non-esiste.git; echo sei >> docs/a.md; salva; piatt; git remote set-url origin $B/o.git; git push -q origin lavoro; piatt
echo "I merge a metà"; touch .git/MERGE_HEAD; echo sette >> docs/a.md; salva; mv .git/MERGE_HEAD .git/MERGE_HEAD.via; salva
echo "T tempo di un salvataggio (remoto locale)"; echo otto >> docs/a.md; ( time -p salva ) 2>&1 | tr '\n' ' '; echo
