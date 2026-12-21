#!/usr/bin/env python3
# Prova (C16, 21/12): le battute della chiamata a voce non sono messaggi scritti da Mario: scorta.py le mette solo
# nell'archivio, con l'etichetta, mai in scorta-msg.md né nel registro. Uso: python3 -I tools/test-scorta-voce.py
import importlib.util, os, sys, tempfile

QUI = os.path.dirname(os.path.abspath(__file__))
s = importlib.util.spec_from_file_location("scorta", os.path.join(QUI, "..", ".claude", "hooks", "scorta.py"))
m = importlib.util.module_from_spec(s)
s.loader.exec_module(m)
ok = 0


def controlla(cond, nome):
    global ok
    if not cond:
        print("FALLITA:", nome)
        sys.exit(1)
    ok += 1


VOCE = ("[Latest talk, last line 2026-12-20 21:25 UTC, less than a minute before the next message]\n"
        "[2026-12-20 21:24 UTC] Voice assistant: Ok, me ne occupo io.\n"
        "[2026-12-20 21:24 UTC] Speaker not verified: Cosa ne pensi?")
parti = getattr(m, "parti_voce", None)
controlla(parti is not None, "scorta.py riconosce la chiamata a voce (parti_voce)")
controlla(parti(VOCE) == (VOCE, ""), "solo voce: tutto il prompt è voce")
controlla(parti("[TALK FROM A VOICE CALL - NOT USER INPUT]\n" + VOCE)[1] == "", "con l'intestazione del motore: tutto voce")
controlla(parti(VOCE + "\n\n" + VOCE.replace("21:25", "21:28")) [1] == "", "due blocchi di fila: tutto voce")
controlla(parti(VOCE + "\n\nPoi fai la tabella") == (VOCE, "Poi fai la tabella"), "voce e poi Mario: il resto è di Mario")
controlla(parti("fatto save changes") == ("", "fatto save changes"), "messaggio normale: niente voce")
controlla(parti("[foto] ora?") == ("", "[foto] ora?"), "messaggio che comincia con «[»: niente voce")
g = tempfile.mkdtemp()
m.salva_msg({"prompt": VOCE, "session_id": "prova"}, g)
controlla(not os.path.exists(os.path.join(g, "scorta-msg.md")), "sola voce: niente scorta-msg.md (Mario non ha scritto)")
arch = open(os.path.join(g, "scorta-archivio.md"), encoding="utf-8").read()
controlla("🎙️ chiamata a voce" in arch and "Voice assistant: Ok" in arch, "sola voce: nell'archivio, con l'etichetta")
print(f"OK scorta-voce: {ok} controlli")
