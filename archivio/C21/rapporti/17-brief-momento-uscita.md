# Brief · C21 momento 17 «uscita del kit» (esecutore Opus · tetto rigido 120 mila token)

## Obiettivo
Un pezzo nuovo del giro del kit che rifà a macchina, senza rete, l'uscita di un kit dall'inizio alla fine. Dalla mappa di C21: «17. uscita del kit: file del sì, classe del cambio, numero, impronte, copia pubblica».

## Dove lavori
SOLO in una copia: `git clone -q /home/user/Skill-Pannello-Claude /tmp/claude-0/s/221577547265/scratchpad/w-uscita/copia`. Nel repo vero non scrivi niente. Niente push, niente rete, niente GitHub.

## Da leggere prima (a pezzi, con `grep -n`)
- Forma di un momento: `tools/giro-momento-pr.py` (213 righe) e la sua prova `tools/test-giro-pr.py` (52 righe). Un momento che usa il kit VERO: `tools/giro-momento-nascita.py`.
- Come si aggancia: in `tools/giro-notte.py` cerca `momento_a_parte(`; il momento PR è entrato col commit `83d069b1` (`git show 83d069b1 --stat`, e il diff di `giro-notte.py`).
- Il percorso vero dell'uscita: `.github/workflows/pubblica-kit.yml` (passi «Stato» e «Numero, due commit del robot, un push»), `tools/pubblica-kit.py` (`stato`, `prepara`, `puntatore`), `tools/classe-cambio.py`, `.claude/hooks/kit-push.py` (il cancello al push: il file del sì nello stesso push), `tools/manifesto-kit.py`, `tools/copia-pubblico.py`, `tools/uscita-kit.py`, `proposte/LEGGIMI.md` («Il file del sì», regole 1-5).

## I casi (lista di partenza: vale il codice, non questa lista)
Tutto in una casa finta fatta dal kit vero di adesso, in una cartella temporanea con origine finta.
1. Cambio di soli documenti → non è un cambio del kit: il cancello lo lascia passare senza file del sì.
2. Cambio rosso (un hook toccato) senza file del sì → il cancello al push lo ferma e dice cosa manca.
3. Lo stesso cambio col file del sì NUOVO nello stesso push, scritto nel formato giusto → passa.
4. File del sì vecchio (aggiunto in un push di prima) → non vale.
5. File del sì scritto male (riga 1 sbagliata, oppure il file cambiato non è fra le sue righe) → non copre.
6. `pubblica-kit.py stato` con un cambio da pubblicare → lo dice; `prepara` → numero = precedente + 1; `VERSIONE`, `MANIFESTO.json`, `IMPRONTE.txt` e la prima riga di `REGOLE.md` d'accordo fra loro; le impronte ricalcolate sui file veri sono quelle scritte.
7. Un secondo `stato` subito dopo → niente da pubblicare (un'uscita non si ripete).
8. Copia pubblica (`copia-pubblico.py`): ha quello che il codice garantisce e non ha quello che deve restare in casa (leggi il codice: scrivi il caso su ciò che fa davvero).
9. Un file del kit cambiato a mano dopo `prepara` → le impronte lo scoprono.

## Regole
- Prima leggi il codice vero. Se fa diversamente dalla mia lista, vale il codice: adatta il caso e scrivilo nel rapporto.
- Un caso scopre un difetto vero? NON correggerlo: il momento lo segna come guasto aperto (nel modello cerca `APERTI`) e lo scrivi nel rapporto con comando e uscita.
- Nessun caso «verde per forza». Per almeno 3 casi rompi una riga del codice vero nella copia, guarda che il momento se ne accorge, poi rimetti il file com'era (`git checkout -- <file>`).
- Da consegnare: `tools/giro-momento-uscita.py`; `tools/test-giro-uscita.py` (come `test-giro-pr.py`); in `tools/giro-notte.py` la riga che lo carica, col nome giusto della mappa perché non risulti «scoperto»; in `casa/fuori-dal-kit.txt` le due righe nuove, in ordine alfabetico.
- Prove, UNA ALLA VOLTA: `tools/test-giro-uscita.py`, `tools/test-giro-notte.py`, `tools/test-kit-pulito.py`, `tools/test-uscita-kit.py`, `tools/test-file-snelli.py`. MAI `tools/tutte-le-prove.py`: il giro completo lo lancio io, uno alla volta.
- Dopo un commit locale nella copia: `python3 -I tools/classe-cambio.py HEAD~1 HEAD` deve dire «niente del kit». Se dice altro, fermati e scrivilo.
- Il momento dura meno di 60 secondi. Solo cartelle temporanee, pulite alla fine dal programma stesso; niente scritto fuori.
- Nei comandi della shell: niente push, niente cancellazioni ricorsive, niente comandi che fermano processi. Dentro il codice Python le cartelle temporanee si puliscono come fa il modello.
- Ore nei file: mai a stima (`TZ=Europe/Rome date`).

## Consegna
- `git diff` della copia in `/tmp/claude-0/s/221577547265/scratchpad/w-uscita/uscita.patch`: deve entrare con `git -C /home/user/Skill-Pannello-Claude apply --check`.
- Rapporto corto (al massimo 40 righe) in `/tmp/claude-0/s/221577547265/scratchpad/w-uscita/rapporto.md`: tabella dei casi (caso · cosa prova · esito), scostamenti dalla mia lista col perché, difetti veri trovati, prove girate con l'esito testuale, i 3 casi rotti apposta, cosa NON hai provato, quanto dura il momento.
- Il tuo messaggio finale è il rapporto, senza altro.

## Tetto
120 mila token, rigido. Se si avvicina: prima i casi 2, 3, 6, 7 (il cuore), poi gli altri. Consegna quello che c'è e scrivi cosa manca.
