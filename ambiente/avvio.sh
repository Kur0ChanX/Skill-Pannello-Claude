# Righe d'avvio da lanciare PRIMA della chat (zero token). ATTENZIONE (21/12): lo script d'avvio dell'ambiente visto
# il 15/12 (archivio/C10/foto-mario/mario-2026-12-15-script-avvio-ambiente.sh.txt) NON le scarica: mette solo il pannello
# Sessioni. Per usarle, lo script d'avvio deve scaricarle da qui (ramo main) e lanciarle; gli altri ambienti: non visti.
#
# Controllo del kit (Mario 03-04/12): se un progetto della chat non ha il kit Ynoy, UNA riga nelle istruzioni della chat
# (~/.claude/CLAUDE.md), così la chat lo dice a Mario e segue le regole di catena. Il kit NON si legge: si guarda solo
# se c'è. Nessuna riga dove il kit c'è, dove il progetto dice di non volerlo (file .senza-kit), o senza progetti.
radice=${RADICE_PROGETTI:-/home/user}
f="$HOME/.claude/CLAUDE.md"
segno='<!-- controllo-kit -->'
senza=""
for d in "$radice"/*/; do
  [ -d "${d}.git" ] || continue
  [ -d "${d}docs/kit-progetto" ] && continue
  [ -f "${d}.claude/hooks/avvio-check.py" ] && continue
  [ -f "${d}.senza-kit" ] && continue
  n=$(basename "$d")
  senza="${senza:+$senza, }$n"
done
[ -n "$senza" ] || exit 0
grep -qF "$segno" "$f" 2>/dev/null && exit 0
mkdir -p "$HOME/.claude"
printf '\n%s\n⚠️ Il progetto %s non ha il kit Ynoy (manca docs/kit-progetto/). Dillo a Mario nel primo messaggio e segui le sue Preferenze sul kit; intanto valgono le regole di catena: la chat si riassume da sola e continua, lo stato sta nel file del lavoro, aspetta Mario.\n' \
  "$segno" "$senza" >>"$f"
