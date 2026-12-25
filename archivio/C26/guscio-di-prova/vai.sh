#!/bin/bash
# uso: vai.sh <home> <prompt> [altre opzioni di claude]
B=/tmp/claude-0/s/221577547265/scratchpad/c26; H=$B/$1; P=$2; shift 2; mkdir -p "$H"; cd $B/prog
s=$(date +%s.%N)
env -i HOME="$H" PATH="$PATH" ANTHROPIC_BASE_URL=http://127.0.0.1:8099 ANTHROPIC_API_KEY=finta-finta KIT_FONTE="${KIT_FONTE:-http://127.0.0.1:8099}" DISABLE_TELEMETRY=1 DISABLE_AUTOUPDATER=1 DISABLE_ERROR_REPORTING=1 $EXTRA_ENV timeout 50 claude -p "$P" --model claude-haiku-4-5 --allowedTools Bash "$@" </dev/null 2>&1 | tail -c 1500
echo; echo "durata $(echo "$(date +%s.%N) - $s" | bc)"
