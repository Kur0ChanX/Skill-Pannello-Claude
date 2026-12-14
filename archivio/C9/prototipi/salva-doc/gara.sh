B=/tmp/claude-0/s/232122482971/scratchpad/c9/giudice24/e1; cd $B/w
giro(){ # $1 = ritenti, $2 = lettori, $3 = scrittore finto (0/1)
  rm -f $B/stop; ok=0; ko=0; sk=0
  for i in $(seq $2); do ( while [ ! -e $B/stop ]; do git status --porcelain >/dev/null 2>&1; git diff --name-only >/dev/null 2>&1; done ) & done
  if [ "$3" = 1 ]; then ( n=0; f=0; while [ ! -e $B/stop ]; do echo "print($RANDOM)" >> tools/x.py; if git add tools/x.py 2>/dev/null && git commit -q --only -m codice -- tools/x.py 2>/dev/null; then n=$((n+1)); else f=$((f+1)); fi; done; echo "$n $f" > $B/scrittore.txt ) & fi
  for i in $(seq 60); do echo "riga $i $1" >> docs/a.md; r=$(python3 -I $B/salva-doc.py $B/w $1); case "$r" in salvato*|push*) ok=$((ok+1));; salto*) sk=$((sk+1));; *) ko=$((ko+1)); echo "   $r" >> $B/falliti.txt;; esac; done
  touch $B/stop; wait
  echo "ritenti=$1 lettori=$2 scrittore=$3 → salvati $ok · saltati $sk · falliti $ko $( [ "$3" = 1 ] && echo "· scrittore finto (commit riusciti, falliti): $(cat $B/scrittore.txt)")"
}
: > $B/falliti.txt
giro 1 6 0; giro 3 6 0; giro 1 0 1; giro 3 0 1
sort $B/falliti.txt | uniq -c | cut -c1-170 | head -5
git status --porcelain | head -3; git log --oneline | wc -l
