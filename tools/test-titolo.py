#!/usr/bin/env python3
# Prova di tools/titolo.py (C19 T1 D3): stampa UNA riga, il titolo intero giusto per set_session_title, col « ❓N» contato
# da `segno_domande` di .claude/hooks/titolo-giallo.py (la stessa del controllo dello Stop).
# Uso: python3 -I tools/test-titolo.py
import json, os, re, shutil, subprocess, sys, tempfile

QUI = os.path.dirname(os.path.abspath(__file__))
ATTREZZO = os.path.join(QUI, "titolo.py")
TMP = tempfile.mkdtemp()
CASA = os.path.join(TMP, "casa")  # HOME finta: niente registri veri in ~/.claude/projects
ok_n = 0


def controlla(cond, nome, extra=""):
    global ok_n
    if not cond:
        print("FALLITA:", nome, "·", extra)
        sys.exit(1)
    ok_n += 1


def progetto(nome, righe, riassunti=None):
    p = os.path.join(TMP, nome)
    os.makedirs(os.path.join(p, "docs"), exist_ok=True)
    with open(os.path.join(p, "docs", "DA-FARE.md"), "w", encoding="utf-8") as f:
        f.write("# Da fare\n\n## 0. Aspetta Mario\n" + "".join(f"- {r}\n" for r in righe) + "\n## 1. Claude da solo\n")
    if riassunti:
        os.makedirs(os.path.join(p, ".claude", "riassunti"), exist_ok=True)
        for file, dati in riassunti.items():
            with open(os.path.join(p, ".claude", "riassunti", file), "w", encoding="utf-8") as f:
                json.dump(dati, f)
    return p


def registro(nome, voci):
    r = os.path.join(TMP, nome + ".jsonl")
    with open(r, "w", encoding="utf-8") as f:
        for v in voci:
            f.write(json.dumps(v, ensure_ascii=False) + "\n")
    return r


def titolo(t, sessione="s"):
    return {"type": "assistant", "message": {"role": "assistant", "content": [
        {"type": "tool_use", "id": "t", "name": "mcp__claude-code-remote__set_session_title", "input": {"session_id": sessione, "title": t}}]}}


def detto(testo):
    return {"type": "assistant", "message": {"role": "assistant", "content": [{"type": "text", "text": testo}]}}


def utente(testo):
    return {"type": "user", "message": {"role": "user", "content": testo}}


CHIESTA = detto("✅ FATTO\n- cosa\n───\n❓ DOMANDE\n1. 📌 Di cosa parliamo: x\n   - 1 · a · 2 · b")


def lancia(*argomenti, sid="cse_PROVA1234567"):
    amb = {k: v for k, v in os.environ.items() if k not in ("CLAUDE_PROJECT_DIR", "CLAUDE_CODE_REMOTE_SESSION_ID")}
    amb.update(HOME=CASA, CLAUDE_CODE_REMOTE_SESSION_ID=sid)
    r = subprocess.run([sys.executable, "-I", ATTREZZO, *argomenti], capture_output=True, text=True, timeout=30, env=amb)
    return r.returncode, r.stdout, r.stderr


KIT = progetto("kit", ["19/12 · 📒 Casa del Kit r7 · 📮 B350 · scegli la strada",
                       "19/12 · 📒 Casa del Kit r8 · 👉 apri il link",
                       "19/12 · 🔎 · 📒 Casa del Kit r8 · guarda la pagina",
                       "19/12 · 📒 Officina r8 · altra catena",
                       "19/12 · 🟡 Principale 467 · domanda della 467",
                       "19/12 · 🟡 Principale 466 · domanda della 466"])
VUOTO = progetto("vuoto", [])
REG = registro("r8", [utente("a"), CHIESTA, titolo("📗 🧩 Casa del Kit r8 ❓1 · lavoro"), utente("b")])

c, out, err = lancia("📒", "aspetta Mario", "--registro", REG, "--progetto", KIT)
controlla(c == 0 and out == "🧩 🟡 Casa del Kit r8 ❓2 · aspetta Mario\n",
          "registro r8, righe r7 e r8 (🔎 e altra catena no): ❓2, una riga sola", repr(out) + err)
c, out, err = lancia("📗", "piano del kit", "--registro", REG, "--progetto", VUOTO)
controlla(c == 0 and out == "🧩 🟢 Casa del Kit r8 · piano del kit\n", "nessuna riga: N = 0, niente « ❓»", repr(out) + err)
c, out, err = lancia("🟢", "nuovo lavoro", "--titolo", "🟢 🧩 Principale 467 ❓5 · vecchio", "--progetto", KIT, "--ho-chiesto")
controlla(c == 0 and out == "🧩 🟢 Principale 467 ❓1 · nuovo lavoro\n",
          "--titolo a numero semplice: solo la riga della 467 (non la 466), ❓5 corretto in ❓1", repr(out) + err)
c, out, err = lancia("📕", "chiusa", "--registro", REG, "--progetto", KIT)
controlla(c == 0 and out == "🧩 🔴 Casa del Kit r8 · chiusa\n", "segno rosso (chiusa): mai « ❓»", repr(out) + err)
SENZA = registro("senza-domande", [utente("a"), titolo("📗 🧩 Casa del Kit r8 · lavoro"), utente("b")])
c, out, err = lancia("📗", "lavoro", "--registro", SENZA, "--progetto", KIT)
controlla(c == 0 and "🧩 🟢 Casa del Kit r8 ❓" in out, "B363: verde senza domande in chat: le righe contano lo stesso", repr(out) + err)
c, out, err = lancia("📒", "rispondi", "--registro", SENZA, "--progetto", KIT)
controlla(c == 0 and out == "🧩 🟡 Casa del Kit r8 ❓2 · rispondi\n", "giallo: la domanda arriva col messaggio, le righe contano", repr(out) + err)
c, out, err = lancia("📗", "lavoro", "--registro", SENZA, "--progetto", KIT, "--ho-chiesto")
controlla(c == 0 and out == "🧩 🟢 Casa del Kit r8 ❓2 · lavoro\n", "--ho-chiesto: le righe contano anche sul verde", repr(out) + err)
# Dopo il riassunto (r8 → r9) il numero lo dà il contatore della catena per QUESTA sessione.
R9 = progetto("r9", ["19/12 · 📒 Casa del Kit r8 · 👉 apri il link"],
              {"Casa-del-Kit.json": {"r": 9, "prossima": None, "sessioni": {"PROVA1234567": {"base": 1, "r": 9}}}})
c, out, err = lancia("📗", "lavoro", "--registro", REG, "--progetto", R9)
controlla(c == 0 and out == "🧩 🟢 Casa del Kit r9 ❓1 · lavoro\n", "contatore r9 della sessione: titolo r9, la riga r8 conta", repr(out) + err)
c, out, err = lancia("📗", "lavoro", "--registro", REG, "--progetto", R9, sid="cse_ALTRASESSIONE")
controlla(c == 0 and out == "🧩 🟢 Casa del Kit r8 ❓1 · lavoro\n", "contatore di un'altra sessione: resta il numero del titolo", repr(out) + err)
# Forma nuova (Mario 22/12/2026): la forma del colore e la sigla le sceglie il progetto
os.makedirs(os.path.join(R9, ".claude"), exist_ok=True)
with open(os.path.join(R9, ".claude", "progetto.json"), "w", encoding="utf-8") as f:
    json.dump({"titoli": {"forma": "libri", "sigla": "KIT"}}, f)
c, out, err = lancia("🟢", "lavoro", "--registro", REG, "--progetto", R9)
controlla(c == 0 and out == "🧩 📗 Casa del Kit r9 ❓1 · lavoro\n", "forma scelta dal progetto: libri", repr(out) + err)
c, out, err = lancia("📗", "lavoro", "--titolo", "🧩 🟢 KIT Main 5 · prima", "--progetto", R9)
controlla(c == 0 and out == "🧩 📗 KIT Main 5 · lavoro\n", "titolo già nuovo: sigla una volta sola", repr(out) + err)
# 22/12: la chat ha rinominato UN'ALTRA chat dopo il suo ultimo titolo → il mio titolo resta il mio
ALTRUI = registro("altrui", [utente("a"), titolo("🧩 🟢 Casa del Kit r8 · lavoro", "session_PROVA1234567"),
                             titolo("🧩 🟡 Skill r6 ❓1 · chiave", "session_ALTRA7654321"), utente("b")])
c, out, err = lancia("🟢", "lavoro", "--registro", ALTRUI, "--progetto", VUOTO)
controlla(c == 0 and out == "🧩 🟢 Casa del Kit r8 · lavoro\n", "titolo dato a un'altra chat: non è il mio", repr(out) + err)
VUOTO_REG = registro("nessun-titolo", [utente("a"), detto("ciao")])
c, out, err = lancia("📗", "lavoro", "--registro", VUOTO_REG, "--progetto", KIT)
controlla(c != 0 and out == "" and "--titolo" in err, "nessun titolo nel registro: errore che chiede --titolo", repr(out) + err)
c, out, err = lancia("📗", "lavoro", "--titolo", "Regola nuova", "--progetto", KIT)
controlla(c != 0 and out == "" and "forma" in err, "titolo senza catena: errore, niente titolo inventato", repr(out) + err)
c, out, err = lancia("📗", "", "--registro", REG, "--progetto", KIT)
controlla(c != 0 and out == "", "«cosa fa» vuoto: errore", repr(out) + err)
c, out, err = lancia("📗", "lavoro", "--progetto", KIT)
controlla(c != 0 and out == "" and "--titolo" in err, "nessun registro (HOME vuota) e niente --titolo: errore", repr(out) + err)
# C24-y: come si lancia davvero, senza --registro né --titolo: trova da sé il registro più nuovo del progetto
posto = os.path.join(CASA, ".claude", "projects", re.sub(r"[^A-Za-z0-9]", "-", os.path.abspath(KIT)))
os.makedirs(posto)
shutil.copy(REG, posto)
c, out, err = lancia("📒", "aspetta Mario", "--progetto", KIT)
controlla(c == 0 and out == "🧩 🟡 Casa del Kit r8 ❓2 · aspetta Mario\n", "registro trovato da solo", repr(out) + err)

print(f"ok {ok_n} controlli · ERRORI: 0")
