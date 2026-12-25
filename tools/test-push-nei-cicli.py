#!/usr/bin/env python3
# Prova (Principale r40 di RVC, 21/12): i controlli dei salvataggi vedono un push anche dentro «do» e «then», come la
# guardia, e non la parola «git push» dentro un testo. Uso: python3 -I tools/test-push-nei-cicli.py
import importlib.util, os, sys

QUI = os.path.dirname(os.path.abspath(__file__))
CASI = [("for b in a; do git push origin $b; done", True), ("if true; then git push; fi", True),
        ("git push -u origin x", True), ("cd x && git push", True),
        # C24-y (24/12): modi veri di scriverlo che la sola regola di riserva non vede (guasto messo apposta, sfuggito)
        ("git fetch\ngit push", True), ('bash -c "git push"', True), ("timeout 60 git push", True), ("A=b git push", True),
        ("nohup git push &", True), ("out=$(git push 2>&1)", True), ('echo "$(git push 2>&1)" | tail -1', True),
        ("echo 'git push' > x.txt", False), ("git log --grep='git push'", False)]
rossi = 0
for nome in ("kit-push", "numeri-doppi"):  # piano.py non guarda più i push (Mario 25/12: «Opus … senza freni»)
    s = importlib.util.spec_from_file_location(nome.replace("-", "_"), os.path.join(QUI, "..", ".claude", "hooks", nome + ".py"))
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    vede = getattr(m, "e_push", None) or (lambda c, m=m: bool(m.PUSH.search(c)))
    if nome == "kit-push" and m.nascono('out=$(git commit -m "x" 2>&1); git push') != {"commit"}:  # C24-y: stesso difetto, riga accanto
        rossi += 1
        print("FALLITA: kit-push: il commit dentro «out=$(…)» non si vede")
    for cmd, atteso in CASI:
        if vede(cmd) != atteso:
            rossi += 1
            print(f"FALLITA: {nome}: «{cmd}» visto come push = {not atteso}, atteso {atteso}")
print(f"{'ROSSO' if rossi else 'OK'} push nei cicli: {len(CASI) * 2 + 1 - rossi} su {len(CASI) * 2 + 1}")
sys.exit(1 if rossi else 0)
