# PROVA (C17, 22/12/2026), non accesa in nessun ambiente. Righe per lo script d'avvio: se un progetto non ha il kit, le regole
# del kit pubblicato vanno in ~/.claude/CLAUDE.md prima che la chat parta. Senza chiavi. Mai un errore: al massimo non fa niente.
radice=${RADICE_PROGETTI:-/home/user}; f="$HOME/.claude/CLAUDE.md"; segno='<!-- regole-kit -->'
casa=${KIT_CASA:-https://raw.githubusercontent.com/Kur0ChanX/Skill-Pannello-Claude}; ramo=claude/kit-ramo-definitivo
senza=""
for d in "$radice"/*/; do
  [ -d "${d}.git" ] && [ ! -d "${d}docs/kit-progetto" ] && [ ! -f "${d}.senza-kit" ] && senza=1
done
[ -n "$senza" ] || exit 0
grep -qF "$segno" "$f" 2>/dev/null && exit 0
t=$(mktemp -d) || exit 0
prendi() { curl -fsS --max-time 8 "$casa/$1" -o "$2" 2>/dev/null; }
prendi "$ramo/casa/pubblicata.json" "$t/p.json" || exit 0
c=$(grep -oE '"commit": *"[0-9a-f]{40}"' "$t/p.json" | grep -oE '[0-9a-f]{40}') && [ -n "$c" ] || exit 0
prendi "$c/docs/kit-progetto/REGOLE.md" "$t/r.md" && prendi "$c/docs/kit-progetto/MANIFESTO.json" "$t/m.json" || exit 0
python3 -I - "$t" <<'EOF' || exit 0
import hashlib, json, sys
t = sys.argv[1]
v = [x for x in json.load(open(t + '/m.json', encoding='utf-8'))['file'] if x['percorso'] == 'docs/kit-progetto/REGOLE.md']
sys.exit(0 if v and hashlib.sha256(open(t + '/r.md', 'rb').read()).hexdigest() == v[0]['sha256'] else 1)
EOF
mkdir -p "$HOME/.claude"; { printf '\n%s\n' "$segno"; cat "$t/r.md"; } >>"$f"
