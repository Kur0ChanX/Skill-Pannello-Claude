#!/usr/bin/env python3
"""L'hook che aggiorna il kit nel progetto, da solo (C17 K13, GD 29). Come si ferma: docs/kit-progetto/LEGGIMI-AGGIORNA.md.

Due righe in .claude/settings.json:
- UserPromptSubmit, `kit-aggiorna.py`: la VOCE. Mai rete, mai scritture nel repo: se c'è `.git/kit-aggiorna/da-dire.txt` lo
  dà alla chat (additionalContext) e lo toglie. Ogni errore: silenzio, uscita 0.
- Stop, `kit-aggiorna.py --lavora` (async, timeout 600): il LAVORO. Al massimo ogni 2 ore chiede a
  `tools/installa-kit.py --serve` se la casa ha un kit nuovo; se sì lancia `tools/installa-kit.py`, poi le prove del kit
  (i `tools/test-*.py` di INSTALLATO.txt), poi UN commit locale dei soli file di `.git/kit-prima/SCRITTI.txt`.
  File da unire → commit di DA-UNIRE.txt e INSTALLATO.txt, e una domanda per la chat.
  Ha scritto e le prove sono rosse → rimette il kit di prima
  (`--annulla --perche …`): quel kit qui resta fermo fino al kit dopo (riga in ESITO-KIT.txt).
  Tempo finito = non provato, non rosso (computer lento, C14): rimette il kit di prima senza fermarlo
  (`--annulla --riprova`) e riprova al controllo dopo; alla terza volta si ferma come sopra.
  Lavoro morto a metà = il contenitore si è spento a chat ferma, non un kit guasto (C24-zw, RVC 24/12): rimette il kit di
  prima e riprova subito, senza dirlo; alla terza volta si ferma come sopra.
  Non ha scritto (guasto di installa, casa che non risponde, kit rotto) → conta un tentativo: a 2 quel kit qui si ferma.
Nella casa (c'è `casa/elenco.txt`), con `docs/kit-progetto/KIT-FERMO.txt` o senza `.git`: esce subito, in silenzio.
MAI: push, cambio di ramo, `git add` di un file che non ha scritto installa-kit.py, rete diversa dalla casa e da
`origin`, scritture fuori dai file del kit e dal suo stato. Stato (mai nel repo, sparisce col contenitore) in
`.git/kit-aggiorna/`: stato.json (controllo, riprove, tentativi, aspetta, detti), lucchetto, lucchetto-di (il processo), in-corso, da-dire.txt, rosse.txt.
Prove rosse: rifatte una volta sul kit nuovo; verdi la seconda = installato, e l'avviso le nomina (C24-zy).
Tempo: 540 secondi in tutto, e un tetto per pezzo (TETTI); rimettere e chiudere hanno un tempo loro; a 600 muore comunque.
Il LAVORO si stacca dal processo che lo lancia (un figlio con una sessione sua) e l'hook torna subito: un hook «async»
muore quando Claude Code esce (prova dal vivo (d) del 20/12, `claude -p`), e un lavoro morto a metà ferma quel kit.
Solo per la prova: --fonte URL, --adesso SECONDI, --tetti a=b,…, --attaccato (lavora qui, senza staccarsi).
Prova: python3 -I tools/test-kit-aggiorna.py
"""
import filecmp
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import time

KP = "docs/kit-progetto"
VERSIONE, INSTALLATO, DA_UNIRE, ESITO_KIT, FERMO = (f"{KP}/VERSIONE", f"{KP}/INSTALLATO.txt", f"{KP}/DA-UNIRE.txt",
                                                    f"{KP}/ESITO-KIT.txt", f"{KP}/KIT-FERMO.txt")
DUE_ORE, LUCCHETTO_VIVO, GIORNO = 7200, 900, 86400
LENTE_MAX = 3  # volte che lo stesso kit può finire il tempo, o morire a metà, prima di fermarsi qui
TETTI = {"totale": 540, "attesa": 30, "serve": 20, "versione": 10, "fetch": 30, "installa": 120, "prove": 400, "una": 240,
         "rilancio": 60, "commit": 5,
         "insieme": max(2, min(4, os.cpu_count() or 2))}  # C24-zy: 82 prove a due alla volta 222 s a computer libero, a quattro 138
RE_ESITO = re.compile(r"^ESITO (\S+) kit=(\S+) impronta=(\S+) scritti=(\d+) tolti=(\d+) da-unire=(\d+)$")
RE_KIT = re.compile(r"Kit (\d+) ·")
RE_IMPRONTA = re.compile(r"· impronta ([0-9a-f]{8})\b")
NOMI = ("OWNER", "NOME-REPO", "REPO", "RAMO", "PROGETTO", "ICONA", "ALTRI", "INDIRIZZO-ANTEPRIMA")  # nei modelli, fra «<» e «>»
SEGNAPOSTO = re.compile("<(?:" + "|".join(NOMI) + ")>")
RE_PROVA = re.compile(r"tools/test-[\w.-]+\.py")
A_METÀ = ("MERGE_HEAD", "CHERRY_PICK_HEAD", "REVERT_HEAD", "rebase-merge", "rebase-apply", "index.lock")
ATTENZIONE = "Dillo a Mario in «⚠️ ATTENZIONE»."


def cartella_git(base):
    """La cartella .git senza lanciare git (la VOCE ha 5 secondi): cartella, o file «gitdir: …» di un worktree."""
    p = os.path.join(base, ".git")
    if os.path.isdir(p):
        return p
    try:
        with open(p, encoding="utf-8") as f:
            riga = f.read().strip()
    except OSError:
        return None
    if not riga.startswith("gitdir:"):
        return None
    g = os.path.normpath(os.path.join(base, riga[len("gitdir:"):].strip()))
    return g if os.path.isdir(g) else None


def leggi(*pezzi):
    try:
        with open(os.path.join(*pezzi), encoding="utf-8") as f:
            return f.read()
    except (OSError, UnicodeDecodeError):
        return None


def uguali(a, b):
    """Stesso contenuto al byte; due che non ci sono = uguali."""
    if not (os.path.isfile(a) and os.path.isfile(b)):
        return os.path.lexists(a) == os.path.lexists(b)
    return filecmp.cmp(a, b, shallow=False)


def numero_impronta(riga):
    m, i = RE_KIT.match((riga or "").strip()), RE_IMPRONTA.search(riga or "")
    return (int(m[1]) if m else None), (i[1] if i else None)


def voce(base):
    g = cartella_git(base)
    if not g or os.path.exists(os.path.join(base, "casa", "elenco.txt")):
        return
    p = os.path.join(g, "kit-aggiorna", "da-dire.txt")
    if not os.path.isfile(p):
        return
    os.replace(p, p + ".letto")  # prima lo sposto: una riga scritta dal LAVORO in questo istante non si perde
    testo = (leggi(p + ".letto") or "").strip()
    os.remove(p + ".letto")
    if testo:
        print(json.dumps({"hookSpecificOutput": {"hookEventName": "UserPromptSubmit", "additionalContext": testo}},
                         ensure_ascii=False))


# Le righe di una prova rossa. Le prove del kit non hanno una forma sola: RE_ROSSA sono i segni che usano a inizio riga
# (misura del 23/12/2026: le 82 prove lanciate coi programmi svuotati apposta), RE_BUONA le righe che dicono «questo va».
RE_ROSSA = re.compile(r"\s*(ERR\b|ERRORE\b|FALLIT|ROSS|KO\b|NO\b|✗|❌|[\w.]*(Error|Exception)\b)")
RE_BUONA = re.compile(r"\s*(ok\b|OK\b|✓|✅|verd[ei]\b)|.*\bVERD[EI]\b")


def riga_che_dice(righe):
    """→ la riga di un'uscita rossa che dice cosa non va ('' se è vuota), in tre gradini. 1) La prima con un segno noto a
    inizio riga, o la riga che chiude un errore di Python (le righe rientrate del suo «Traceback» non contano: sono codice).
    2) Senza: la prima che non è una riga «ok» e non è l'ultima, cioè una prova col segno suo (C24 F1b: test-foto-check
    scrive «NO  …» e in fondo «6 ROSSE (foto-check)», e all'avviso arrivava il conto). 3) Senza: l'ultima."""
    viste, dentro = [], False  # (riga, chiude un errore di Python)
    for r in righe:
        if not r.strip():
            continue
        if r.startswith("Traceback (most recent call last)"):
            dentro = True
        elif not (dentro and r[:1].isspace()):
            viste.append((r.strip(), dentro))
            dentro = False
    for r, errore in viste:
        if errore or RE_ROSSA.match(r):
            return r
    for r, _ in viste[:-1]:
        if not RE_BUONA.match(r):
            return r
    return viste[-1][0] if viste else ""


DEL_PROGETTO = "AVVISO (file del progetto, non del kit) · "  # riga di una prova verde: un file del progetto da sistemare (B455)
SALTA_GIRO = re.compile(r"\[(skip ci|ci skip|no ci|skip actions|actions skip)\]", re.I)  # come SALTA_CI della guardia
CONTROLLO_MAX = 120  # la riga rossa dentro ESITO-KIT.txt e nel messaggio del commit


def controllo_rosso(riga):
    """C24-m: la riga rossa per il motivo dell'annullo, in una riga sola e corta. Le cartelle provvisorie cambiano a ogni
    giro: via, sennò due chat scriverebbero in ESITO-KIT.txt righe diverse per lo stesso guasto."""
    riga = " ".join(re.sub(re.escape(tempfile.gettempdir()) + r"/[^\s'\"»)]*", "<provvisoria>", riga).split())
    return riga if len(riga) <= CONTROLLO_MAX else riga[:CONTROLLO_MAX - 1].rstrip() + "…"


class Lavoro:
    def __init__(self, base, git, adesso=None, fonte=None, tetti=None):
        self.base, self.git_dir, self.dir = base, git, os.path.join(git, "kit-aggiorna")
        self.righe = {}  # prova rossa → la riga che dice cosa non va
        self.del_progetto = []  # difetti di file del progetto detti dalle prove verdi (B455)
        self.inizio = time.monotonic()
        self.sfasa = (adesso - time.time()) if adesso is not None else 0
        self.env = {k: v for k, v in os.environ.items() if k not in ("KIT_URL", "RVC_KIT_URL")}
        if fonte:
            self.env["KIT_URL"] = fonte
        self.tetti = dict(TETTI, **(tetti or {}))
        try:
            self.stato = json.loads(leggi(self.dir, "stato.json") or "{}")
        except ValueError:
            self.stato = {}
        if not isinstance(self.stato, dict):
            self.stato = {}
        self.mio_lucchetto = self.scritto = False  # scritto: installa può aver toccato i file e nessuno li ha ancora salvati
        self.kit = None

    # ── stato, tempo, programmi ──
    def ora(self):
        return time.time() + self.sfasa

    def resta(self):
        return self.tetti["totale"] - (time.monotonic() - self.inizio)

    def salva(self):
        os.makedirs(self.dir, exist_ok=True)
        tmp = os.path.join(self.dir, "stato.json.tmp")
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(self.stato, f, ensure_ascii=False, sort_keys=True)
        os.replace(tmp, os.path.join(self.dir, "stato.json"))

    def segno(self, nome, testo=None):
        """testo = scrive il segno; None = lo toglie."""
        p = os.path.join(self.dir, nome)
        if testo is None:
            if os.path.exists(p):
                os.remove(p)
            return
        os.makedirs(self.dir, exist_ok=True)
        with open(p, "w", encoding="utf-8") as f:
            f.write(testo)

    def morto(self):
        """Chi ha messo il lucchetto non c'è più: si ripara subito, senza aspettare che il lucchetto scada (C24-t)."""
        chi = (leggi(self.dir, "lucchetto-di") or "").strip()
        return chi.isdigit() and os.path.isdir("/proc/self") and not os.path.isdir(f"/proc/{chi}")

    def dire(self, chiave, testo):
        """Una riga per la chat, una volta sola per chiave (kit) e per contenitore."""
        detti = self.stato.setdefault("detti", [])
        if chiave in detti:
            return
        detti.append(chiave)
        self.salva()
        with open(os.path.join(self.dir, "da-dire.txt"), "a", encoding="utf-8") as f:
            f.write(testo + "\n")

    def tentativo(self, kit, motivo):
        t = self.stato.setdefault("tentativi", {})
        t[kit] = {"n": int((t.get(kit) or {}).get("n", 0)) + 1, "motivo": motivo}
        self.salva()

    def lancia(self, comando, tetto, forza=False):
        """→ (uscita, testo); uscita None = tempo scaduto. forza: rimettere e chiudere non guardano il tempo totale."""
        tempo = self.tetti[tetto] if forza else min(self.tetti[tetto], self.resta())
        if tempo <= 0:
            return None, ""
        try:
            r = subprocess.run(comando, cwd=self.base, capture_output=True, text=True, errors="replace", timeout=tempo,
                               env=self.env)
        except subprocess.TimeoutExpired:
            return None, ""
        except OSError as e:
            return 127, str(e)
        return r.returncode, (r.stdout + r.stderr).strip()

    def py(self, programma, *arg, tetto, forza=False):
        return self.lancia([sys.executable, "-I", os.path.join("tools", programma), *arg], tetto, forza)

    def git(self, *arg, tetto="commit", forza=False):
        return self.lancia(["git", "-c", "core.quotepath=off", "--no-optional-locks", *arg], tetto, forza)

    def ramo(self):
        testa = (leggi(self.git_dir, "HEAD") or "").strip()
        return testa[len("ref: refs/heads/"):] if testa.startswith("ref: refs/heads/") else None

    def kit_fermo(self):
        """C29 (Mario 26/12 16:05): la domanda del kit si diceva una volta sola; persa quella, un progetto è rimasto indietro di 6
        versioni e nessuno l'ha saputo. Finché DA-UNIRE.txt c'è, dal giorno dopo la chat lo sente una volta al giorno."""
        nato = self.git("log", "-1", "--diff-filter=A", "--format=%ct", "--", DA_UNIRE)[1].strip()
        giorni = int((self.ora() - int(nato)) // GIORNO) if nato.isdigit() else 0
        if giorni < 1:
            return
        righe = [r.strip() for r in (leggi(self.base, DA_UNIRE) or "").splitlines() if r.strip() and not r.startswith("#")]
        suoi = [r.split(" · ")[0].strip() for r in righe if r.endswith("· sì di Mario")]
        self.dire(f"fermo:{nato}:{giorni}", (
            f"KIT FERMO DA {giorni} GIORN{'O' if giorni == 1 else 'I'}: questo progetto non riceve più le correzioni ({len(righe)} file in {DA_UNIRE}). "
            + (f"Aspettano il sì di Mario: {', '.join(suoi)}. Diglielo ADESSO, nel prossimo messaggio: cosa cambia in quei file, a parole "
               "semplici, e la domanda sì o no; e la riga in «## 0. Aspetta Mario» di docs/DA-FARE.md, se non c'è già. " if suoi else "")
            + ("Gli altri li unisci tu, oggi." if len(suoi) < len(righe) else "")).strip())

    def repo_a_posto(self):
        """Senza rete e senza lanciare git: ramo di lavoro, niente a metà, indice libero."""
        ramo, voluto = self.ramo(), (leggi(self.base, ".claude", "ramo-di-lavoro.txt") or "").strip()
        if ramo is None or (voluto and ramo != voluto):
            return False
        return not any(os.path.exists(os.path.join(self.git_dir, n)) for n in A_METÀ)

    def riprova(self, togli_ora):
        """Repo non a posto: niente ora (si riprova al turno dopo); alla quinta di fila l'ora si scrive e si riparte da 0."""
        n = int(self.stato.get("riprove", 0)) + 1
        if togli_ora:
            self.stato["controllo"] = None
        if n >= 5:
            self.stato["controllo"], n = self.ora(), 0
        self.stato["riprove"] = n
        self.salva()

    def segnaposto(self):
        """→ «file (segnaposto, segnaposto)» per i file di DA-UNIRE.txt che la chat ha chiuso ma non riempito; '' = niente."""
        if self.stato.get("aspetta") != "da unire" or os.path.exists(os.path.join(self.base, DA_UNIRE)):
            return ""
        fuori = []
        for p in self.stato.get("uniti") or []:
            trovati = sorted(set(SEGNAPOSTO.findall(leggi(self.base, p) or "")))
            if trovati:
                fuori.append(f"{p} ({', '.join(trovati)})")
        return ", ".join(fuori)

    def scritti(self):
        t = leggi(self.git_dir, "kit-prima", "SCRITTI.txt") or ""
        return [r[2:] for r in t.splitlines() if r[:2] in ("S ", "T ")]

    def annulla(self, perche, riprova=False):
        """Rimette i file dell'ultima scrittura e ferma quel kit qui (riga in ESITO-KIT.txt; con riprova nessuna riga: il kit
        resta da installare) → True se c'era da rimettere."""
        self.scritto = False
        if not os.path.isfile(os.path.join(self.git_dir, "kit-prima", "SCRITTI.txt")):
            return False
        come = ["--riprova"] if riprova else ["--perche", perche]
        allora, scritti = (leggi(self.git_dir, "kit-prima", "HEAD.txt") or "").strip(), self.scritti()
        uscita, testo = self.py("installa-kit.py", "--annulla", *come, tetto="serve", forza=True)
        if uscita != 0:
            return False
        restano = [r[len("RESTA · "):] for r in testo.splitlines() if r.startswith("RESTA · ")]
        if restano:  # toccati dalla chat mentre giravano le prove, e il cambio del kit non si stacca (C24-t)
            self.dire(f"restano:{self.kit}:{int(self.ora())}", "KIT tolto, ma questi file li avevi cambiati anche tu e restano come sono adesso: "
                      f"{', '.join(restano[:8])}. Guardali: il testo di prima è in git.")
        if allora:  # la chat ha salvato mentre giravano le prove: il kit tolto era finito nel suo commit, esce anche da lì
            uscita, testo = self.git("diff", "--name-only", allora, "HEAD", "--", *scritti, forza=True)
            finiti = [p for p in testo.splitlines() if p in scritti] if uscita == 0 else []
            if finiti:
                self.commit(finiti, f"Kit {(self.kit or '?').split(':')[0]} tolto dall'hook kit-aggiorna: rimessi i file di prima", forza=True)
        return True

    def butta_copie(self):
        """Via .git/kit-prima. Prima il nome, poi i file: chi muore qui non lascia copie a metà che sembrano buone (C24-t)."""
        copie = os.path.join(self.git_dir, "kit-prima")
        shutil.rmtree(copie + "-via", ignore_errors=True)
        try:
            os.replace(copie, copie + "-via")
        except OSError:
            return
        shutil.rmtree(copie + "-via", ignore_errors=True)

    def chiudi(self, tieni_copie=False):
        """(12) Via il segno e il lucchetto; le copie di installa restano solo se il commit non è riuscito."""
        self.scritto = False
        if not tieni_copie:
            self.butta_copie()
        self.segno("in-corso")
        if self.mio_lucchetto:
            self.segno("lucchetto")
            self.segno("lucchetto-di")

    def commit(self, percorsi, messaggio, forza=False):
        """git add e commit --only dei soli percorsi dati (3 tentativi) → sha corto, '' se non c'è niente, None se non riesce. Il messaggio
        può portare la riga di una prova: un «[skip ci]» lì dentro spegnerebbe i giri di GitHub del progetto (C24-s)."""
        messaggio = SALTA_GIRO.sub(r"(\1)", messaggio).replace("skip-checks:", "skip-checks")
        noti = set(self.git("ls-files", "--", *percorsi, forza=forza)[1].splitlines()) if percorsi else set()
        percorsi = [p for p in percorsi if p in noti or os.path.lexists(os.path.join(self.base, p))]  # tolto e mai salvato: via
        uscita, ignorati = self.git("check-ignore", "--", *percorsi, forza=forza) if percorsi else (1, "")
        percorsi = [p for p in percorsi if uscita != 0 or p not in ignorati.splitlines()]  # un file ignorato fermerebbe «add»
        if not percorsi:
            return ""
        for _ in range(3):
            # --all: così entra nell'indice anche un file TOLTO da installa (con «add» semplice un percorso sparito è un errore)
            if self.git("add", "--all", "--", *percorsi, forza=forza)[0] == 0:
                if self.git("diff", "--cached", "--quiet", "--", *percorsi, forza=forza)[0] == 0:
                    return ""
                if self.git("commit", "-q", "--only", "-m", messaggio, "--", *percorsi, forza=forza)[0] == 0:
                    return self.git("rev-parse", "--short", "HEAD", forza=forza)[1]
            time.sleep(1)
        return None

    def prove(self, nomi, tetto):
        """Le prove a gruppi di `insieme` → (rosse, fuori tempo). Chi passa il suo tetto, o resta fuori dal tetto di tutte,
        è «fuori tempo» (tempo finito = rossa)."""
        fine = time.monotonic() + max(0, min(self.tetti[tetto], self.resta()))
        coda, vive, rosse, lente = list(nomi), [], [], []
        # le prove rompono hook apposta: senza la cartella del progetto non sporcano il suo .git/hook-guasti.log (B385)
        ambiente = {k: v for k, v in self.env.items() if k != "CLAUDE_PROJECT_DIR"}
        while vive or (coda and time.monotonic() < fine):
            while coda and len(vive) < int(self.tetti["insieme"]) and time.monotonic() < fine:
                n = coda.pop(0)
                detto = tempfile.TemporaryFile()  # ciò che la prova scrive: se è rossa si dice la riga (E99)
                vive.append((n, subprocess.Popen([sys.executable, "-I", n], cwd=self.base, env=ambiente,
                                                 stdout=detto, stderr=subprocess.STDOUT), time.monotonic(), detto))
            time.sleep(0.05)
            for v in list(vive):
                n, p, t0, detto = v
                uscita = p.poll()
                if uscita is None and (time.monotonic() - t0 > self.tetti["una"] or time.monotonic() > fine):
                    p.kill()
                    p.wait()
                    lente.append(n)
                    vive.remove(v)
                elif uscita is not None:
                    vive.remove(v)
                    if uscita != 0:
                        rosse.append(n)
                        if tetto == "prove":  # non il rilancio col kit di prima
                            self.riga_rossa(n, detto)
                    elif tetto == "prove":  # B455: verde, ma un file del progetto ha un difetto: lo dice alla chat
                        detto.seek(0)
                        self.del_progetto += [" ".join(r[len(DEL_PROGETTO):].split())[:300] for r in
                                              detto.read().decode("utf-8", "replace").splitlines() if r.startswith(DEL_PROGETTO)]
        return rosse, lente + coda

    def riga_rossa(self, n, detto):
        """La prima riga che dice cosa non va, per l'avviso; le ultime 40 righe in .git/kit-aggiorna/rosse.txt."""
        detto.seek(0)
        righe = [r for r in detto.read().decode("utf-8", "replace").splitlines() if r.strip()]
        with open(os.path.join(self.dir, "rosse.txt"), "a" if self.righe else "w", encoding="utf-8") as f:
            f.write(f"── {n}\n" + "\n".join(righe[-40:]) + "\n")
        self.righe[os.path.basename(n)] = riga_che_dice(righe)[:200] or "esce senza dire niente"

    # ── il lavoro ──
    def lavora(self):
        b = self.base
        if os.path.exists(os.path.join(b, "casa", "elenco.txt")) or os.path.exists(os.path.join(b, FERMO)):  # (1)
            return
        try:
            if self.ora() - float(leggi(self.dir, "lucchetto") or 0) < LUCCHETTO_VIVO and not self.morto():
                return
        except ValueError:
            pass  # lucchetto illeggibile: vale come vecchio
        vecchio = leggi(self.dir, "in-corso")
        if vecchio is not None:  # (2) un lavoro morto a metà
            self.interrotto(vecchio.strip() or "?")
        controllo = self.stato.get("controllo")  # (3)
        chiuso_dalla_chat = self.stato.get("aspetta") == "da unire" and not os.path.exists(os.path.join(b, DA_UNIRE))
        if controllo and self.ora() - float(controllo) < DUE_ORE and not chiuso_dalla_chat:
            return
        restano = self.segnaposto()  # B379: prima della rete e senza spendere un tentativo
        if restano:
            self.dire(f"segnaposto:{restano}:{int(self.ora() // DUE_ORE)}", (
                f"KIT pronto, NON installato: nei file uniti restano segnaposto da riempire: {restano}. Metti i dati di questo "
                "progetto e salva: l'hook installa alla fine del turno."))
            return
        if not self.repo_a_posto():  # (4)
            return self.riprova(togli_ora=False)
        self.stato.update(riprove=0, controllo=self.ora(), aspetta=None)  # (5) l'ora PRIMA della rete
        self.salva()
        self.segno("lucchetto-di", str(os.getpid()))
        self.segno("lucchetto", str(self.ora()))
        self.mio_lucchetto = True
        time.sleep(max(0, min(self.tetti["attesa"], self.resta())))
        uscita, testo = self.py("installa-kit.py", "--serve", tetto="serve")  # (6)
        if uscita != 0:
            if uscita == 10 and "aspetta la chat" in testo:
                self.stato["aspetta"] = "da unire"
                self.salva()
                self.kit_fermo()
            return self.chiudi()
        uscita, testo = self.py("scarica-kit.py", "--versione", tetto="versione")
        n, imp = numero_impronta(testo.splitlines()[-1] if uscita == 0 and testo else "")
        if n is None:
            return self.chiudi()
        kit = f"{n}:{imp}"
        if not self.repo_a_posto():  # (7) in 30 secondi un altro hook può aver preso git
            self.riprova(togli_ora=True)
            return self.chiudi()
        ramo = self.ramo()
        self.git("fetch", "-q", "origin", ramo, tetto="fetch")
        uscita, testo = self.git("show", f"origin/{ramo}:{VERSIONE}")
        if uscita == 0 and numero_impronta(testo) == (n, imp):
            return self.chiudi()  # un'altra chat l'ha già installato: arriva col pull
        t = (self.stato.get("tentativi") or {}).get(kit) or {}
        if int(t.get("n", 0)) >= 2:  # (8)
            self.dire(f"tentativi:{kit}", f"Kit {n}: 2 tentativi falliti qui ({t.get('motivo', '?')}): fermo fino al kit "
                                          f"dopo. {ATTENZIONE}")
            return self.chiudi()
        self.butta_copie()  # copie vecchie: mai rimettere un kit di prima
        self.segno("in-corso", kit)  # (9)
        self.kit, self.scritto = kit, True
        uscita, testo = self.py("installa-kit.py", tetto="installa")
        righe = testo.splitlines()
        e = RE_ESITO.match(righe[-1]) if righe else None
        if uscita is None:
            return self.fallito(n, kit, tempo="installa")
        if e is None or uscita not in (0, 1, 3, 5, 6):
            if self.annulla("guasto del programma installa"):  # di solito installa ha già rimesso tutto da solo
                self.commit([ESITO_KIT], f"Kit {n} annullato dall'hook kit-aggiorna: guasto", forza=True)
            self.tentativo(kit, "guasto del programma installa")
            errore = next((r for r in righe if r.startswith("Guasto")), righe[-1] if righe else f"uscita {uscita}")
            self.dire(f"guasto:{kit}", f"KIT: guasto del programma installa ({errore[:200]}). {ATTENZIONE}")
            return self.chiudi()
        if e[2] != "-" and e[3] != "-":
            n, kit = e[2], f"{e[2]}:{e[3]}"
            self.kit = kit
        if uscita == 3:
            self.tentativo(kit, "la casa del kit non risponde")
            return self.chiudi()
        if uscita == 5:
            rotto = next((r for r in righe if r.startswith("KIT ROTTO")), "KIT ROTTO").split(". Niente scritto")[0]
            self.tentativo(kit, "kit rotto nella casa")
            self.dire(f"rotto:{kit}", f"{rotto.replace('KIT ROTTO:', 'KIT ROTTO nella casa:', 1)[:200]}. {ATTENZIONE}")
            return self.chiudi()
        if uscita == 6 or e[1] == "a-posto":  # dallo STATO, non dai conti: «installato» con 0 file ha cambiato VERSIONE
            return self.chiudi()
        scritti = self.scritti()
        if uscita == 1:
            self.scritto = False  # DA-UNIRE.txt e INSTALLATO.txt restano: non si rimettono
            self.commit(scritti, f"Kit {n} pronto, file da unire (hook kit-aggiorna)")
            self.stato["aspetta"] = "da unire"
            self.stato["uniti"] = [r.split(" · ")[0].strip() for r in (leggi(b, DA_UNIRE) or "").splitlines()
                                   if r.strip() and os.path.basename(r.split(" · ")[0].strip()) and not r.startswith("#")]
            self.salva()
            self.dire(f"domanda:{kit}", (
                f"KIT {n} pronto, NON installato: {e[6]} file vogliono te (elenco in {DA_UNIRE}: righe di questo progetto, "
                "modelli, divieti o guardia). Fai a Mario UNA domanda (skill domande): unirli ora o dopo. Col sì: unisci i "
                "file, togli le righe, per ultimo il file; quelli con « · sì di Mario» non li scrivi tu, basta togliere la "
                "riga, ma SOLO se Mario ha detto sì a quel cambio di guardia o permessi (toglierla vale come il suo sì); "
                "quelli con « · modello nuovo» li crei tu dal testo del kit (python3 -I tools/scarica-kit.py --leggi "
                f"casa/modelli/<percorso>.modello) e ne riempi i segnaposto ({', '.join(f'<{x}>' for x in NOMI)}): finché ne "
                "resta uno l'hook non installa. Il resto lo installa l'hook alla fine del turno."))
            return self.chiudi()
        # (10) le prove del kit, poi (11) il commit dei soli file scritti
        nomi = sorted(r.split("  ", 2)[2] for r in (leggi(b, INSTALLATO) or "").splitlines() if r.count("  ") >= 2)
        nomi = [p for p in nomi if RE_PROVA.fullmatch(p) and os.path.isfile(os.path.join(b, p))]
        rosse, lente = self.prove(nomi, "prove")
        if lente or self.resta() <= 0:
            return self.fallito(n, kit, tempo=", ".join(os.path.basename(p) for p in lente[:5]) or "tutto il lavoro")
        per_caso = {}  # C24-zy: rossa una volta e verde rifatta: non ferma il kit, ma si dice
        if rosse and self.resta() > 2 * self.tetti["rilancio"]:
            ancora, lente = self.prove(rosse, "rilancio")
            per_caso = {os.path.basename(p): self.righe.pop(os.path.basename(p), "") for p in rosse if p not in ancora + lente}
            rosse = ancora + lente
        if rosse:
            return self.fallito(n, kit, rosse=sorted(rosse))  # finiscono in ordine sparso
        casa = re.search(r"\(commit ([0-9a-f]{7,40})\)", testo)
        sha = self.commit(scritti, f"Kit {n} installato dall'hook kit-aggiorna" + (f" · casa {casa[1][:12]}" if casa else "")
                          + f" · impronta {e[3]}")
        self.scritto = False
        self.stato.pop("uniti", None)
        quanti = int(e[4]) + int(e[5])
        avvisi = [r[len("AVVISO · "):][:400] for r in righe if r.startswith("AVVISO · ")]  # avanzi e .gitattributes (C24-m)
        coda = " Da sapere: " + "; ".join(avvisi) + "." if avvisi else ""
        if self.del_progetto:  # B455 (Mario 24/12): il difetto del progetto non ferma il kit e non si nasconde
            coda += (" DA SISTEMARE in questo progetto (file suoi, il kit resta), poi una riga a Mario:"
                     + "".join(f"\n- {r}" for r in sorted(set(self.del_progetto))))
        if per_caso:
            coda += (" Rosse una volta e verdi rifatte subito, da dire alla casa del kit: "
                     + " · ".join(f"{p}: «{r}»" for p, r in sorted(per_caso.items())) + ".")
        if sha is None:
            self.dire(f"fatto:{kit}", f"KIT {n} installato da solo dall'hook ({quanti} file, prove del kit verdi), ma il commit "
                                      "locale non è riuscito (git occupato): i file sono scritti e NON salvati (elenco in "
                                      f".git/kit-prima/SCRITTI.txt). Salvali tu col prossimo commit. {ATTENZIONE}{coda}")
            return self.chiudi(tieni_copie=True)
        self.butta_copie()  # salvato: niente più da rimettere
        self.dire(f"fatto:{kit}", f"KIT {n} installato da solo dall'hook ({quanti} file, prove del kit verdi; commit locale "
                                  f"{sha}: parte col tuo prossimo push). A Mario una riga in «✅ FATTO».{coda}")
        self.chiudi()

    def interrotto(self, kit):
        """(2) Il segno c'è ancora: il lavoro di prima è morto a metà. File diversi da com'erano prima del kit → li rimette, anche se la
        chat li ha già messi in un commit (mezzo kit salvato, C24-t). Morto dopo il commit del kit → era finito: lo dice e basta.
        Le prime due volte quel kit non si ferma e si riprova adesso: l'ora del controllo si toglie (C24-zw)."""
        self.kit, scritti, n = kit, self.scritti(), kit.split(":")[0]
        if scritti and self.git("log", "-1", "--format=%s", "--", VERSIONE, forza=True)[1].startswith(f"Kit {n} installato dall'hook"):
            self.dire(f"fatto:{kit}", f"KIT {n} installato da solo dall'hook (prove del kit verdi; commit locale: parte col tuo prossimo "
                                      "push). A Mario una riga in «✅ FATTO».")
            return self.chiudi()
        prima, dopo = (os.path.join(self.git_dir, "kit-prima", x) for x in ("file", "dopo"))
        if leggi(dopo, VERSIONE) and leggi(self.base, VERSIONE) not in (leggi(prima, VERSIONE), leggi(dopo, VERSIONE)):
            return self.chiudi()  # intanto è arrivato un altro kit intero (un pull): quello di prima non si rimette sopra
        a_metà = any(not uguali(os.path.join(self.base, p), os.path.join(prima, p)) for p in scritti)
        interrotti = self.stato.setdefault("interrotti", {})
        volte = interrotti[kit] = int(interrotti.get(kit, 0)) + 1
        self.salva()
        if volte < LENTE_MAX and (not a_metà or self.annulla("", riprova=True)):
            self.stato.pop("controllo", None)
            self.salva()
            return self.chiudi()
        if a_metà and self.annulla(f"lavoro interrotto {volte} volte"):
            self.dire(f"interrotto:{kit}", (
                f"KIT {n} NON installato: il lavoro dell'hook si è interrotto {volte} volte (il contenitore si spegne a chat "
                f"ferma); rimesso il kit di prima, qui si aspetta il kit dopo (riga in {ESITO_KIT}: salvala col tuo prossimo "
                f"commit). {ATTENZIONE}"))
        self.tentativo(kit, f"lavoro interrotto {volte} volte")
        self.chiudi()

    def fallito(self, n, kit, rosse=(), tempo=None):
        """Prove rosse, o tempo finito per la terza volta: rimette il kit di prima, che qui resta fermo (ESITO-KIT.txt, in un
        commit locale). Tempo finito le prime due volte: rimette e basta, si riprova."""
        if tempo:
            lente = self.stato.setdefault("lente", {})
            volte = lente[kit] = int(lente.get(kit, 0)) + 1
            self.salva()
            if volte < LENTE_MAX and self.annulla("", riprova=True):
                self.dire(f"lento:{kit}:{volte}", (
                    f"KIT {n} non ancora installato: le prove non sono finite in tempo ({tempo}), di solito è il computer "
                    f"occupato. Rimesso il kit di prima; riprovo da solo fra circa 2 ore ({volte} di {LENTE_MAX}). A Mario niente."))
                return self.chiudi()
        motivo = f"tempo: {tempo}" if tempo else ", ".join(os.path.basename(p) for p in rosse)
        preciso = motivo  # con la riga rossa della prima prova: il nome del file da solo non dice cosa correggere (C24-m)
        prima = os.path.basename(rosse[0]) if rosse and not tempo else ""
        if self.righe.get(prima):
            preciso = ", ".join([f"{prima}: «{controllo_rosso(self.righe[prima])}»"] + [os.path.basename(p) for p in rosse[1:]])
        if self.annulla(preciso):
            perche = preciso if tempo else f"prove rosse ({preciso})"
            self.commit([ESITO_KIT], f"Kit {n} annullato dall'hook kit-aggiorna: {perche}"[:300], forza=True)
        coda = ""
        if tempo:
            self.tentativo(kit, "tempo finito")
        elif self.resta() < self.tetti["rilancio"]:
            coda = " Prove rosse non rilanciate: tempo."
        else:  # le sole rosse che col kit di prima ci sono ancora: di chi è la colpa
            anche, lente = self.prove([p for p in rosse if os.path.isfile(os.path.join(self.base, p))], "rilancio")
            if anche and not lente:
                coda = (f" {', '.join(os.path.basename(p) for p in anche)}: rosse anche col kit di prima: non è colpa del "
                        f"kit; corrette, togli la riga da {os.path.basename(ESITO_KIT)}.")
        if self.righe and not tempo:  # E99: senza la riga nessuno sa cosa correggere
            coda = (" Riga rossa: " + " · ".join(f"{n}: «{r}»" for n, r in list(self.righe.items())[:3])
                    + " (il resto: .git/kit-aggiorna/rosse.txt; mandala alla casa del kit)." + coda)
        cosa = f"tempo finito {LENTE_MAX} volte ({tempo})" if tempo else f"prove del kit rosse ({motivo})"
        self.dire(f"annullo:{kit}:{int(self.ora())}", f"KIT {n} NON installato: {cosa}; rimesso il kit di prima, qui si "
                                    f"aspetta il kit dopo. {ATTENZIONE}{coda}")
        self.chiudi()

    def guasto_mio(self):
        """Un errore dell'hook a metà: se installa aveva scritto, i file tornano com'erano; il segno e il lucchetto si tolgono."""
        try:
            kit = self.kit or "?"
            if self.scritto and self.annulla("errore dell'hook kit-aggiorna"):
                self.dire(f"errore:{kit}", (
                    f"KIT {kit.split(':')[0]} NON installato: errore dell'hook kit-aggiorna a metà; rimesso il kit di prima, "
                    f"qui si aspetta il kit dopo (riga in {ESITO_KIT}: salvala col tuo prossimo commit). {ATTENZIONE}"))
            if self.kit:
                self.tentativo(kit, "errore dell'hook kit-aggiorna")
        finally:
            self.chiudi()


def opzione(argv, nome):
    return argv[argv.index(nome) + 1] if nome in argv and argv.index(nome) + 1 < len(argv) else None


def main(argv):
    try:
        dati = json.load(sys.stdin) if not sys.stdin.isatty() else {}
    except Exception:  # noqa: BLE001
        dati = {}
    dati = dati if isinstance(dati, dict) else {}
    base = os.path.realpath(os.environ.get("CLAUDE_PROJECT_DIR") or dati.get("cwd") or os.getcwd())
    if "--lavora" not in argv:
        return voce(base)
    git = cartella_git(base)
    if not git:
        return
    if "--staccato" not in argv and "--attaccato" not in argv:
        try:  # il lavoro vero lo fa un figlio staccato; se non si riesce a staccarlo, si lavora qui come un hook normale
            subprocess.Popen([sys.executable, "-I", os.path.abspath(__file__), *argv, "--staccato"], cwd=base,
                             env=dict(os.environ, CLAUDE_PROJECT_DIR=base), stdin=subprocess.DEVNULL,
                             stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
            return
        except (OSError, ValueError):
            pass
    if hasattr(signal, "alarm"):
        signal.alarm(600)  # nessuno lo guarda più: oltre i 600 secondi dell'hook muore da solo
    adesso, tetti = opzione(argv, "--adesso"), opzione(argv, "--tetti")
    lavoro = Lavoro(base, git, float(adesso) if adesso else None, opzione(argv, "--fonte"),
                    {k: float(v) for k, v in (x.split("=", 1) for x in tetti.split(","))} if tetti else None)
    try:
        lavoro.lavora()
    except Exception:  # noqa: BLE001
        lavoro.guasto_mio()


if __name__ == "__main__":
    try:
        main(sys.argv[1:])
    except Exception as guasto:  # noqa: BLE001
        try:  # il guasto resta scritto: lo mostra tools/controlli-rotti.py (B385)
            with open(os.path.join(os.environ['CLAUDE_PROJECT_DIR'], '.git', 'hook-guasti.log'), 'a', encoding='utf-8') as g:
                g.write(f'{os.path.basename(__file__)} · {type(guasto).__name__}: {guasto}\n')
        except Exception:  # noqa: BLE001
            pass
    sys.exit(0)
