# Righe d'avvio prese dalla fonte pubblica (Kur0ChanX/strumenti-claude, ambiente/avvio.sh): girano PRIMA della chat,
# quindi zero token. Lo script d'avvio di ogni ambiente le scarica e le lancia: per cambiarle basta pubblicarle,
# senza ritoccare gli ambienti.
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
