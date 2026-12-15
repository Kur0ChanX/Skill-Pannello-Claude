#!/bin/bash
# Lancia un motore NUOVO (Haiku, pochi turni) dentro un banco e salva il suo flusso di eventi.
# Uso: lancia-giro.sh <nome del banco> <file del prompt> <nome del giro>
set -u
B=/tmp/claude-0/s/232122482971/scratchpad/c3-vivo
P="$B/progetto-$1"; C="$B/config-$1"; giro="$3"
cd "$P" || exit 1
CLAUDE_CONFIG_DIR="$C" timeout 150 claude -p --model haiku --max-turns 4 --output-format stream-json --verbose \
  --allowedTools "Bash" < "$2" > "$B/flusso-$giro.jsonl" 2> "$B/errori-$giro.txt"
echo "uscita del motore: $? · righe del flusso: $(wc -l < "$B/flusso-$giro.jsonl") · byte di errori: $(wc -c < "$B/errori-$giro.txt")"
echo "--- segni lasciati dal lanciatore del kit"
find "$P/.git/kit" -type f 2>/dev/null | sed "s|$P/.git/kit/||" | sort
