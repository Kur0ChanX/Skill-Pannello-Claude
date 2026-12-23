# C24 · Programmi del kit che leggono testo «alla lettera» (misura del 23/12, dopo il difetto D8)

Metodo: con `ast`, ogni chiamata con `text=True` e senza `errors=` nei programmi di `casa/elenco.txt` (hook e strumenti, prove escluse). Sono 52. Un byte non UTF-8 in ciò che leggono le fa cadere (UnicodeDecodeError), e quasi sempre il programma tace.

NON si corregge a tappeto con `errors='replace'`: dove il testo letto viene RISCRITTO (es. `tools/pulisci-scorte.py:223`, «il file deve restare uguale byte per byte») il «�» rovinerebbe il file; lì cadere è la cosa sicura, o si legge a byte. Va guardata una per una: prima gli 8 aiuti comuni («git ?» e «altro» senza comando: servono molte chiamate), poi chi legge contenuto scritto da altri (show, log, gh api). Le 21 «python» lanciano programmi nostri, le 7 «rev-parse» e simili leggono solo sigle.

Conto per comando e righe da guardare (`file:riga · comando · parole`):

```
52 {'python': 21, 'altro': 10, 'rev-parse': 7, 'git ?': 6, 'show': 2, 'log': 2, 'config': 2, 'remote': 1, 'ls-tree': 1}
.claude/hooks/avvio-check.py:803 · altro · node nuove
.claude/hooks/avvio-check.py:1169 · altro · node --titoli
.claude/hooks/controlla-js.py:61 · altro · node --check
.claude/hooks/controlla-js.py:77 · altro · --no-warn-ignored --format json
.claude/hooks/guardia.py:86 · altro · gh api --jq .body // "" repos/ / /pulls/ owner repo pullNumber
.claude/hooks/guardia.py:100 · altro · gh api --jq .head.ref // "" repos/ / /pulls/ owner repo pullNumber
.claude/hooks/guardia.py:112 · altro · gh api --jq .commit.message // "" repos/ / /commits/ owner repo 
.claude/hooks/promesse.py:144 · show · git show HEAD~1:
tools/archivio-messaggi.py:37 · git ? · git
tools/fine-turno.py:49 · git ? · git -C
tools/giri-fermi.py:48 · altro · 
tools/giri-fermi.py:186 · log · git log -1 --format=%B
tools/numero-scheda.py:103 · git ? · git -C
tools/pulisci-scorte.py:55 · git ? · git
tools/pulisci-scorte.py:223 · show · git show :
tools/pulizia-kit.py:20 · git ? · git
tools/registro.py:76 · altro · 
tools/richieste.py:68 · git ? · git -C
tools/riproponi.py:234 · log · git -C log --format=%h %ad %s --date=format:%d/%m %H:%M -n 5 --since= - -  00:00 02d 02d
tools/scegli-giro.py:53 · altro · gh api
```
