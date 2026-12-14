#!/usr/bin/env python3
"""Numeri della pagina «Da fare per Mario» (tutti i progetti, tutti e due gli account) · SOLI NUMERI (C9).
Uso: python3 -I misura-pagina.py <cartella con le schede salvate da ArtifactData (out_dir)> [aaaa-mm-gg di oggi]
Legge i file JSON delle schede e stampa conteggi e tempi per progetto. Non stampa mai titoli, contesti, risposte né nomi."""
import collections
import datetime
import glob
import json
import os
import statistics
import sys

OGGI = datetime.datetime.fromisoformat((sys.argv[2] if len(sys.argv) > 2 else datetime.date.today().isoformat()) + "T23:59:59+00:00")


def quando(s):
    try:
        return datetime.datetime.fromisoformat(str(s).replace("Z", "+00:00"))
    except ValueError:
        return None


def ident(c):
    """La chat di una scheda: di solito un oggetto con «id», nelle schede vecchie una scritta."""
    return c.get("id") if isinstance(c, dict) else (c or None)


def med(v):
    return round(statistics.median(v), 1) if v else None


def quota(v, p):
    v = sorted(v)
    return round(v[min(len(v) - 1, int(len(v) * p))], 1) if v else None


schede = {}
for f in glob.glob(os.path.join(sys.argv[1], "**", "*.json"), recursive=True):
    with open(f, encoding="utf-8") as h:
        schede[os.path.basename(f)[:-5]] = json.load(h)
per = collections.defaultdict(list)
for nome, d in schede.items():
    per[nome.split("--")[0]].append(d)
esito = {"schede": len(schede), "progetti": {}}
for progetto, lista in sorted(per.items(), key=lambda x: -len(x[1])):
    C = collections.Counter
    stati, tipi, da, nate_sett, toccate_giorno = C(), C(), C(), C(), C()
    eta_aperte, giorni_risposta, contesto, chat_ora, chat_nate = [], [], [], set(), set()
    decisive_aperte = 0
    for d in lista:
        stati[d.get("stato")] += 1
        tipi[d.get("tipo")] += 1
        n, a = quando(d.get("nata")), quando(d.get("aggiornata"))
        r = d.get("risposta")
        if n:
            nate_sett[n.strftime("%G-s%V")] += 1
        if a:
            toccate_giorno[a.strftime("%m-%d")] += 1
        contesto.append(len(d.get("contesto") or "") + len(d.get("domanda") or ""))
        chat_ora.add(ident(d.get("chat")))
        chat_nate.add(ident(d.get("chat_nata")))
        if d.get("stato") == "aperta" and n:
            eta_aperte.append((OGGI - n).total_seconds() / 86400)
            decisive_aperte += d.get("tipo") == "decisiva"
        if isinstance(r, dict):
            da[str(r.get("da"))] += 1
            fine = quando(r.get("quando")) or a
            if n and fine and fine >= n:
                giorni_risposta.append((fine - n).total_seconds() / 86400)
    esito["progetti"][progetto] = {
        "schede": len(lista), "stati": dict(stati), "tipi": dict(tipi),
        "prima_nata": min((d.get("nata") or "9")[:10] for d in lista), "ultima_nata": max((d.get("nata") or "0")[:10] for d in lista),
        "nate_per_settimana": dict(sorted(nate_sett.items())),
        "aperte": {"quante": len(eta_aperte), "decisive": decisive_aperte, "eta_giorni_mediana": med(eta_aperte),
                   "oltre_7_giorni": sum(e > 7 for e in eta_aperte), "oltre_30_giorni": sum(e > 30 for e in eta_aperte)},
        "risposte": {"quante": len(giorni_risposta), "da": dict(da), "giorni_mediana": med(giorni_risposta),
                     "giorni_al_90": quota(giorni_risposta, 0.9), "entro_un_giorno": sum(g <= 1 for g in giorni_risposta)},
        "con_foto": sum(bool(d.get("foto")) for d in lista), "con_passi": sum(bool(d.get("passi")) for d in lista),
        "caratteri_scheda_mediana": med(contesto), "chat_che_le_tengono": len(chat_ora - {None}),
        "chat_che_le_hanno_scritte": len(chat_nate - {None}),
        "ultimi_giorni_toccate": dict(sorted(toccate_giorno.items())[-6:])}
print(json.dumps(esito, ensure_ascii=False, separators=(",", ":")))
