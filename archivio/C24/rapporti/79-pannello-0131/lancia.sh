#!/usr/bin/env bash
# lancia.sh <cartella del pannello> <cartella di lavoro> <uscita> [prova]: copia il pannello, ci mette ponte e prova, lancia il banco.
P=$(cd "$(dirname "$0")" && pwd); prova=${4:-destinatario.test.tsx}
mkdir -p "$2" && cp -r "$1/." "$2/" && cp "$P/ponte.tsx" "$P/$prova" "$2/hooks/" || exit 9
sed -i 's#\./register\.tsx#./ponte.tsx#' "$2/hooks/hooks.json"
{ cmp "$1/hooks/register.tsx" "$2/hooks/register.tsx" && echo "register.tsx provato = quello della cartella, $(sha256sum < "$2/hooks/register.tsx" | cut -c1-16)"
HOME=$P/casa TMPDIR=$P/tmp timeout 100 claude plugin test "$2" </dev/null 2>&1 | sed 's/\x1b\[[0-9;]*m//g'; echo "uscita ${PIPESTATUS[0]}"; } > "$3" 2>&1
