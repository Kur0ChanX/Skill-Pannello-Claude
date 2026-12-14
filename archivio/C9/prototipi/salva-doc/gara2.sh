B=/tmp/claude-0/s/232122482971/scratchpad/c9/giudice24/e1; cd $B/w
giro(){ # $1 ritenti, $2 lettori, $3 = valore di GIT_OPTIONAL_LOCKS per i lettori
  rm -f $B/stop; ok=0; ko=0
  for i in $(seq $2); do ( export GIT_OPTIONAL_LOCKS=$3; while [ ! -e $B/stop ]; do git status --porcelain >/dev/null 2>&1; git diff --name-only >/dev/null 2>&1; done ) & done
  for i in $(seq 60); do echo "riga $i $1 $3" >> docs/a.md; r=$(python3 -I $B/salva-doc.py $B/w $1); case "$r" in salvato*|push*) ok=$((ok+1));; *) ko=$((ko+1));; esac; done
  touch $B/stop; wait
  echo "ritenti=$1 lettori=$2 GIT_OPTIONAL_LOCKS=$3 → salvati $ok · falliti $ko"
}
giro 1 6 1; giro 1 6 0; giro 3 6 0
