#!/usr/bin/env python3
"""Legge a fondo un video YouTube con Gemini (audio + immagini) e salva la scheda.

Uso:
  leggi_video.py --controlla                 c'è una chiave Gemini che funziona?
  leggi_video.py LINK                        lettura completa: trascrizione.md + scheda.md
  leggi_video.py LINK --durata 37:08         idem, con la durata (se non la trova su YouTube)
  leggi_video.py LINK --solo-scheda          rifà solo la scheda dalla trascrizione salvata
  leggi_video.py LINK --chiedi "domanda" --da 12:30 --a 14:00
                                             zoom su un momento (es. una slide o del codice)
  leggi_video.py LINK --da-trascrizione FILE --fonte URL
                                             senza Gemini: salva una trascrizione pubblica
  leggi_video.py LINK --prova                mostra la richiesta senza inviarla

Chiave: variabile GEMINI_API_KEY, GOOGLE_API_KEY o KeyGemini, oppure segreto di rete del
proxy per generativelanguage.googleapis.com con intestazione x-goog-api-key. Mai stampata.

File in <cartella>/<id>/: trascrizione.md, scheda.md, fonte.json, approfondimenti.md.
Uscita: 0 ok · 1 comando sbagliato · 2 chiave mancante o non valida · 3 tetto o quota finiti · 4 altro errore.
"""
import argparse
import datetime
import http.client
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request

API = "https://generativelanguage.googleapis.com/v1beta"
OEMBED = "https://www.youtube.com/oembed?format=json&url=https://www.youtube.com/watch?v="
QUI = os.path.dirname(os.path.abspath(__file__))
FORMATO = os.path.join(QUI, "..", "references", "formato-scheda.md")
MODELLI = "gemini-helium,gemini-3.8-flash"  # livello Flash: Elio, poi la riserva (limite del giorno suo)
# Livello Pro (oggi Neon e Carbon): pensa troppo e finisce subito le richieste. Lite: lavora male. Mai nessuno dei due.
VIETATI = re.compile(r"lite|(^|[-_.])pro([-_.]|$)|neon|carbon", re.I)
FINE = "[FINE VIDEO]"
VARIABILI = ("GEMINI_API_KEY", "GOOGLE_API_KEY", "KeyGemini")  # dove cercare la chiave, in ordine


class ChiaveMancante(Exception):
    pass


class TettoRaggiunto(Exception):
    pass


class ErroreApi(Exception):
    def __init__(self, stato, testo):
        super().__init__(f"{stato}: {testo[:300]}")
        self.stato, self.testo = stato, testo


class Sovraccarico(ErroreApi):
    """Google ha risposto errore del server (5xx) o la rete è caduta a ogni tentativo."""


# ---------- tempi e link ----------

def video_id(link):
    if re.fullmatch(r"[A-Za-z0-9_-]{11}", link):
        return link
    m = re.search(r"(?:[?&]v=|youtu\.be/|/shorts/|/embed/|/live/|/v/)([A-Za-z0-9_-]{11})", link)
    if not m:
        raise SystemExit(f"Non trovo l'ID del video in: {link}")
    return m.group(1)


def secondi(t):
    """'12:30' o '1:02:03' o '750' -> secondi."""
    pezzi = [int(x) for x in str(t).strip().split(":")]
    s = 0
    for p in pezzi:
        s = s * 60 + p
    return s


def orario(s):
    s = int(s)
    h, m, x = s // 3600, s % 3600 // 60, s % 60
    return f"{h}:{m:02d}:{x:02d}" if h else f"{m:02d}:{x:02d}"


TEMPO = re.compile(r"^\[(\d{1,2}(?::\d{2}){1,2})\]", re.M)


def correggi_tempi(testo, inizio):
    """Se il modello ha contato i tempi dall'inizio del pezzo e non del video, li sposta."""
    tempi = [secondi(t) for t in TEMPO.findall(testo)]
    if inizio <= 0 or not tempi or tempi[0] >= inizio - 30:
        return testo
    return TEMPO.sub(lambda m: f"[{orario(secondi(m.group(1)) + inizio)}]", testo)


# ---------- rete ----------

def _intestazioni():
    chiave = next((os.environ[n].strip() for n in VARIABILI if os.environ.get(n, "").strip()), None)
    # Senza chiave nell'ambiente: segnaposto, che il proxy della sessione cloud
    # sostituisce col segreto salvato. Se il segreto non c'è, Google risponde «chiave non valida».
    return {"Content-Type": "application/json", "x-goog-api-key": chiave or "segnaposto-del-proxy"}


def apri(url, corpo=None, timeout=900):
    dati = json.dumps(corpo).encode() if corpo is not None else None
    req = urllib.request.Request(url, data=dati, headers=_intestazioni(),
                                 method="POST" if dati else "GET")
    try:
        return urllib.request.urlopen(req, timeout=timeout)
    except urllib.error.HTTPError as e:
        raise ErroreApi(e.code, e.read().decode("utf-8", "replace")) from None


def leggi_sse(righe):
    """Legge la risposta a pezzi (server-sent events). -> (testo, uso, motivo_fine)."""
    testo, uso, fine = [], {}, None
    for r in righe:
        r = r.decode("utf-8", "replace").strip() if isinstance(r, bytes) else r.strip()
        if not r.startswith("data:"):
            continue
        pezzo = json.loads(r[5:].strip())
        blocco = pezzo.get("promptFeedback", {}).get("blockReason")
        if blocco:
            raise ErroreApi(200, f"richiesta bloccata da Google: {blocco}")
        for c in pezzo.get("candidates", [])[:1]:
            for p in c.get("content", {}).get("parts", []):
                if "text" in p and not p.get("thought"):
                    testo.append(p["text"])
            fine = c.get("finishReason") or fine
        uso = pezzo.get("usageMetadata", uso)
    return "".join(testo), uso, fine


def _chiave_rifiutata(e):
    return e.stato in (401, 403) or "API_KEY_INVALID" in e.testo or "API key not valid" in e.testo


class ComandoSbagliato(Exception):
    """Opzioni sbagliate o file che mancano: uscita 1, mai confusa con «chiave mancante» (2)."""


class Parser(argparse.ArgumentParser):
    def error(self, message):
        raise ComandoSbagliato(message)


def tempo(t):
    """Come secondi(), ma un tempo scritto male è un comando sbagliato, non un crash."""
    try:
        return secondi(t)
    except ValueError:
        raise ComandoSbagliato(f"tempo «{t}» non valido: scrivi MM:SS o H:MM:SS (es. 37:08)") from None


class Gemini:
    """Chiamate con tetto, attese sulla quota al minuto e cambio modello sulla quota del giorno."""

    def __init__(self, modelli, max_richieste, dormi=time.sleep, apri=apri):
        self.modelli = []
        for m in (m.strip() for m in modelli.split(",")):
            if VIETATI.search(m):  # solo livello Flash (la persona, 21/12)
                print(f"  {m}: escluso: solo modelli di livello Flash, mai Pro né Lite", file=sys.stderr)
            elif m:
                self.modelli.append(m)
        self.primo = self.modelli[0] if self.modelli else ""
        self.max_richieste, self.richieste = max_richieste, 0
        self.dormi, self.apri = dormi, apri
        self.pensiero = True  # thinkingLevel basso; tolto da solo se il modello non lo accetta
        self.uso = {"ingresso": 0, "uscita": 0}
        self.usati = []

    def genera(self, parti):
        while self.modelli:
            modello = self.modelli[0]
            try:
                testo, fine = self._prova(modello, parti)
                if modello not in self.usati:
                    self.usati.append(modello)
                return testo, fine, modello
            except Sovraccarico as e:
                if len(self.modelli) > 1:
                    print(f"  {modello}: Google sovraccarico; provo {self.modelli[1]}", file=sys.stderr)
                    self.modelli.pop(0)
                    continue
                raise
            except ErroreApi as e:
                if e.stato == 404 or (e.stato == 429 and _quota_del_giorno(e.testo)):
                    print(f"  {modello}: {'non disponibile' if e.stato == 404 else 'quota del giorno finita'};"
                          " provo il prossimo modello", file=sys.stderr)
                    self.modelli.pop(0)
                    continue
                raise
        raise TettoRaggiunto("nessun modello disponibile: quota del giorno finita (si azzera alle 9 italiane) "
                             "o nomi dei modelli da aggiornare (--modelli)")

    def _prova(self, modello, parti):
        url = f"{API}/models/{modello}:streamGenerateContent?alt=sse"
        # Anche le richieste fallite (400, 503) contano nel limite del giorno (~20 sul piano gratuito):
        # un 503 si riprova UNA volta sola, dopo 60 s.
        server, rete, ultimo = 0, 0, ""
        while True:
            if self.richieste >= self.max_richieste:
                raise TettoRaggiunto(f"tetto di {self.max_richieste} richieste raggiunto")
            self.richieste += 1
            corpo = {"contents": [{"role": "user", "parts": parti}]}
            if self.pensiero:
                corpo["generationConfig"] = {"thinkingConfig": {"thinkingLevel": "low"}}
            try:
                with self.apri(url, corpo) as r:
                    testo, uso, fine = leggi_sse(r)
                self.uso["ingresso"] += uso.get("promptTokenCount", 0)
                self.uso["uscita"] += uso.get("candidatesTokenCount", 0) + uso.get("thoughtsTokenCount", 0)
                if fine is None:  # il flusso si è chiuso prima della fine: testo a metà, non va salvato
                    raise ConnectionError("risposta interrotta prima della fine")
                return testo, fine
            except ErroreApi as e:
                if _chiave_rifiutata(e):
                    raise ChiaveMancante(e.testo[:200]) from None
                if e.stato == 400 and self.pensiero and "thinking" in e.testo.lower():
                    self.pensiero = False
                    continue
                if e.stato == 429 and not _quota_del_giorno(e.testo):
                    attesa = min(_attesa(e.testo), 120)
                    print(f"  quota al minuto piena: aspetto {attesa} s", file=sys.stderr)
                    self.dormi(attesa)
                    continue
                if e.stato not in (500, 502, 503, 504):
                    raise
                server += 1
                ultimo = f"{e.stato} «{_messaggio(e.testo)}»"
                if server >= 2:
                    break
                print(f"  {modello}: Google risponde {e.stato}; riprovo una volta fra 60 s", file=sys.stderr)
                self.dormi(60)
            except (urllib.error.URLError, TimeoutError, ConnectionError,
                    http.client.HTTPException, json.JSONDecodeError) as e:
                rete += 1
                ultimo = f"rete: {e}"
                if rete >= 3:
                    break
                print(f"  {ultimo}; riprovo", file=sys.stderr)
                self.dormi(20 * rete)
        raise Sovraccarico(503, f"{modello}: {max(server, rete)} tentativi falliti; ultimo errore: {ultimo}")


def _messaggio(testo):
    """Solo la frase di Google, senza il JSON intorno."""
    try:
        return json.loads(testo)["error"]["message"]
    except (ValueError, KeyError, TypeError):
        return testo.strip()[:200]


def _quota_del_giorno(testo):
    return "PerDay" in testo or "per day" in testo.lower()


def _attesa(testo):
    m = re.search(r'"retryDelay"\s*:\s*"(\d+)', testo)
    return int(m.group(1)) + 2 if m else 60


# ---------- richieste ----------

def parte_video(vid, inizio=None, fine=None, fps=None):
    parte = {"fileData": {"fileUri": f"https://www.youtube.com/watch?v={vid}"}}
    meta = {}
    if inizio is not None:
        meta["startOffset"] = f"{int(inizio)}s"
    if fine is not None:
        meta["endOffset"] = f"{int(fine)}s"
    if fps:
        meta["fps"] = fps
    if meta:  # con videoMetadata serve STATIC, altrimenti Google risponde 400
        parte["videoMetadata"] = meta
        parte["mediaProcessing"] = "STATIC"
        # con mediaProcessing Google vuole anche il tipo di file (prova vera del 21/12/2026)
        parte["fileData"]["mimeType"] = "video/mp4"
    return parte


def prompt_pezzo(meta, inizio, fine, parafrasi=False):
    parlato = ("frase per frase, tradotto in italiano fedele (niente copia alla lettera)" if parafrasi
               else "parola per parola, nella lingua originale")
    return f"""Sei il lettore attento di un video YouTube per una persona che non può guardarlo.
Video: «{meta['titolo']}» di {meta['canale']}. Questo pezzo va da {orario(inizio)} a {orario(fine)}.

Scrivi TUTTO ciò che succede nel pezzo, in ordine di tempo, senza riassumere.

1. Parlato: {parlato}. Togli solo esitazioni e ripetizioni involontarie.
   Una riga ogni frase o due:  [MM:SS] Chi parla: testo
   Usa il nome se lo dice o compare in sovrimpressione, altrimenti «Voce 1», «Voce 2».
2. Schermo: ogni volta che si vede qualcosa di nuovo che conta, una riga
   [MM:SS] [SCHERMO] descrizione in italiano
   - slide: titolo e punti copiati alla lettera, nella lingua originale;
   - codice, terminale, file di configurazione: copiati alla lettera in un blocco ``` col linguaggio;
     dove non si legge scrivi [illeggibile];
   - schemi e grafici: forme, frecce, etichette e cosa collegano;
   - demo: cosa si clicca o si scrive, cosa appare, il risultato;
   - link, nomi di prodotti, numeri, prezzi e date mostrati.
   Non descrivere chi parla davanti alla telecamera se non cambia niente.
3. Suoni che contano (applausi, musica che segna un cambio): [MM:SS] [SUONO] ...

Regole:
- I tempi sono quelli del video intero: questo pezzo inizia a {orario(inizio)}. Formato MM:SS o H:MM:SS.
- Non inventare: se non senti o non leggi bene, scrivi [incerto].
- Nessuna introduzione o conclusione tua: solo le righe.
- Se il video finisce prima di {orario(fine)}, chiudi con la riga {FINE}"""


def prompt_scheda(meta, vid, metodo, trascrizione):
    formato = _testo(FORMATO)
    oggi = datetime.date.today().strftime("%d/%m/%Y")
    return f"""Qui sotto c'è la lettura completa di un video YouTube: parlato e righe [SCHERMO].
Scrivi la SCHEDA del video in italiano semplice, per un principiante, seguendo esattamente il formato.
Usa solo ciò che c'è nella lettura. Ogni idea, dato o passo ha il suo [MM:SS].
Dati del video: titolo «{meta['titolo']}», canale {meta['canale']}, id {vid}, letto il {oggi} con {metodo}.

=== FORMATO ===
{formato}

=== LETTURA DEL VIDEO ===
{trascrizione}"""


# ---------- file ----------

def _testo(percorso):
    with open(percorso, encoding="utf-8") as f:
        return f.read()


def metadati(vid):
    try:
        with urllib.request.urlopen(OEMBED + vid, timeout=30) as r:
            d = json.load(r)
        return {"titolo": d.get("title", vid), "canale": d.get("author_name", "?")}
    except Exception as e:  # video privato, rimosso o rete giù: si va avanti col solo ID
        print(f"  titolo non trovato ({e}); uso l'ID", file=sys.stderr)
        return {"titolo": vid, "canale": "?"}


def durata_youtube(vid):
    """Durata in secondi dalla pagina pubblica del video; None se non si trova (rete chiusa, pagina diversa)."""
    try:
        req = urllib.request.Request(f"https://www.youtube.com/watch?v={vid}",
                                     headers={"User-Agent": "Mozilla/5.0", "Accept-Language": "it"})
        with urllib.request.urlopen(req, timeout=30) as r:
            pagina = r.read(5_000_000).decode("utf-8", "replace")
        m = re.search(r'"lengthSeconds"\s*:\s*"(\d+)"', pagina)
        if m:
            return int(m.group(1))
        motivo = "non è nella pagina"
    except Exception as e:  # noqa: BLE001 - è solo un aiuto: senza durata si legge lo stesso
        motivo = str(e)[:100]
    print(f"  durata non trovata ({motivo}): se la sai, rilancia con --durata MM:SS", file=sys.stderr)
    return None


def carica_stato(cartella, vid, meta):
    f = os.path.join(cartella, "fonte.json")
    if os.path.exists(f):
        return json.loads(_testo(f))
    return stato_nuovo(vid, meta)


def stato_nuovo(vid, meta):
    return {"id": vid, "link": f"https://youtu.be/{vid}", **meta, "metodo": None,
            "immagini": None, "letto_il": None, "pezzi": [], "fino_a": 0, "completo": False,
            "tagliato": False, "modelli": [], "token": {"ingresso": 0, "uscita": 0}, "note": []}


def salva_stato(cartella, stato):
    f = os.path.join(cartella, "fonte.json")
    with open(f + ".tmp", "w", encoding="utf-8") as fh:
        json.dump(stato, fh, ensure_ascii=False, indent=2)
    os.replace(f + ".tmp", f)  # tutto o niente: se si interrompe a metà, il file vecchio resta intero


def aggiorna_indice(base, stato):
    f = os.path.join(base, "INDICE.md")
    righe = _testo(f).splitlines() if os.path.exists(f) else [
        "# Video letti", "", "| Video | Canale | Letto il | Immagini |", "|---|---|---|---|"]
    nuova = (f"| [{stato['titolo']}]({stato['id']}/scheda.md) · {stato['id']} | {stato['canale']} | "
             f"{stato['letto_il']} | {'sì' if stato['immagini'] else 'no'} |")
    righe = [r for r in righe if f"· {stato['id']} |" not in r] + [nuova]
    with open(f, "w", encoding="utf-8") as fh:
        fh.write("\n".join(righe) + "\n")


def _somma_uso(stato, g):
    for k in ("ingresso", "uscita"):
        stato["token"][k] += g.uso[k]
        g.uso[k] = 0
    stato["modelli"] = sorted(set(stato["modelli"]) | set(g.usati))


# ---------- lavori ----------

def leggi_video(vid, meta, cartella, opz, g, durata_video=None):
    stato = carica_stato(cartella, vid, meta)
    if stato.get("metodo") and stato["metodo"] != "gemini":
        # C'era una lettura dalla trascrizione pubblica: la tengo a parte e riparto da zero con Gemini.
        for nome in ("trascrizione", "scheda"):
            vecchio = os.path.join(cartella, f"{nome}.md")
            if os.path.exists(vecchio):
                os.replace(vecchio, os.path.join(cartella, f"{nome}-pubblica.md"))
        print("  c'era la lettura dalla trascrizione pubblica: spostata in trascrizione-pubblica.md e "
              "scheda-pubblica.md; ora leggo con Gemini da capo", file=sys.stderr)
        stato = stato_nuovo(vid, meta)
    stato.update(metodo="gemini", immagini=True, fps=opz.fps, tagliato=False)
    stato["note"] = [n for n in stato["note"] if not n.startswith("fermato al tetto")]
    letti = 0  # pezzi letti in QUESTO avvio: il tetto vale per avvio, rilanciare riprende
    if durata_video:
        stato["durata"] = durata_video
    fine_video = stato.get("durata")  # se si sa, nessuna richiesta oltre la fine del video
    trasc = os.path.join(cartella, "trascrizione.md")
    if not stato["pezzi"]:
        with open(trasc, "w", encoding="utf-8") as f:
            f.write(f"# {meta['titolo']}\n{meta['canale']} · https://youtu.be/{vid} · "
                    f"lettura con Gemini: parlato in lingua originale + [SCHERMO]\n")
    inizio, durata = stato["fino_a"], opz.minuti_pezzo * 60
    while not stato["completo"]:
        if fine_video and inizio >= fine_video:
            stato["completo"] = True
            break
        if letti >= opz.max_pezzi:
            stato["tagliato"] = True
            stato["note"].append(f"fermato al tetto di {opz.max_pezzi} pezzi, a {orario(inizio)}")
            break
        fine = inizio + durata
        if fine_video:
            fine = min(fine, fine_video)
        print(f"  leggo da {orario(inizio)}: pezzo di {durata // 60} min o fino alla fine del video …", file=sys.stderr)
        parafrasi = stato.get("parafrasi", False)
        parti = [parte_video(vid, inizio, fine, opz.fps), {"text": prompt_pezzo(meta, inizio, fine, parafrasi)}]
        try:
            testo, motivo, modello = g.genera(parti)
        except ErroreApi as e:
            # Durata ignota: un 400 dopo il primo pezzo di solito vuol dire «inizio oltre la fine».
            # Durata nota: non chiediamo mai oltre la fine, quindi un 400 è un errore vero.
            if e.stato == 400 and inizio > 0 and not fine_video:
                stato["completo"] = True
                stato["note"].append(f"fine presa da un errore di Google a {orario(inizio)} (durata non nota): "
                                     f"se il video è più lungo, manca la parte finale ({_messaggio(e.testo)[:120]})")
                break
            raise
        if modello != g.primo and not any(f"letto con {modello}" in n for n in stato["note"]):
            stato["note"].append(f"da {orario(inizio)} letto con {modello}, il modello di riserva "
                                 f"({g.primo} finito o sovraccarico)")
        if motivo == "MAX_TOKENS" and fine - inizio > 300:  # risposta tagliata: pezzo a metà
            durata = max(300, (fine - inizio) // 2)
            print(f"  risposta troppo lunga: rifaccio con pezzi da {durata // 60} min", file=sys.stderr)
            continue
        if motivo == "RECITATION" and not parafrasi:  # Google blocca la copia alla lettera
            stato["parafrasi"] = True
            stato["note"].append(f"da {orario(inizio)} parlato in italiano fedele: Google ha bloccato la copia alla lettera")
            continue
        if motivo != "STOP":
            stato["note"].append(f"pezzo {orario(inizio)}: risposta chiusa da Google ({motivo}), forse incompleta")
        testo = correggi_tempi(testo, inizio)
        finito = FINE in testo or bool(fine_video and fine >= fine_video)
        testo = testo.replace(FINE, "").strip()
        if not testo:  # niente da salvare
            if inizio > 0 and motivo == "STOP" and not fine_video:
                stato["completo"] = True
                stato["note"].append(f"risposta vuota a {orario(inizio)}: presa come fine del video (durata non nota)")
                break
            raise ErroreApi(200, f"risposta vuota da Google per il pezzo da {orario(inizio)} ({motivo}): "
                                 "lettura NON finita, rilancia per riprendere")
        with open(trasc, "a", encoding="utf-8") as f:
            f.write(f"\n<!-- pezzo {len(stato['pezzi']) + 1}: {orario(inizio)}–{orario(fine)} · {modello} -->\n"
                    f"{testo}\n")
        stato["pezzi"].append({"da": inizio, "a": fine, "modello": modello, "fine": motivo})
        stato["fino_a"] = inizio = fine
        stato["completo"] = finito
        letti += 1
        _somma_uso(stato, g)
        salva_stato(cartella, stato)  # dopo ogni pezzo: se si interrompe, si riprende da qui
        if not finito:
            g.dormi(opz.pausa)
    stato["letto_il"] = datetime.date.today().strftime("%d/%m/%Y")
    _somma_uso(stato, g)
    salva_stato(cartella, stato)
    return stato


def fai_scheda(vid, meta, cartella, g):
    stato = carica_stato(cartella, vid, meta)
    trasc = _testo(os.path.join(cartella, "trascrizione.md"))
    metodo = "Gemini (audio + immagini)" if stato.get("immagini") else "trascrizione pubblica (senza immagini)"
    if stato.get("tagliato"):
        metodo += f", letto solo fino a {orario(stato['fino_a'])} (tetto)"
    if stato.get("note"):
        metodo += ". Note sulla lettura, da riportare nella scheda: " + "; ".join(stato["note"])
    print("  scrivo la scheda …", file=sys.stderr)
    testo, motivo, _ = g.genera([{"text": prompt_scheda(meta, vid, metodo, trasc)}])
    if motivo != "STOP" or not testo.strip():
        raise ErroreApi(200, f"scheda NON scritta: risposta {motivo or 'senza fine'} "
                             f"({len(testo.strip())} caratteri). La scheda di prima resta; rilancia con --solo-scheda")
    f = os.path.join(cartella, "scheda.md")
    with open(f + ".tmp", "w", encoding="utf-8") as fh:
        fh.write(testo.strip() + "\n")
    os.replace(f + ".tmp", f)
    _somma_uso(stato, g)
    salva_stato(cartella, stato)


def chiedi(vid, meta, cartella, opz, g):
    da, a = tempo(opz.da or 0), tempo(opz.a) if opz.a else None
    fine_video = tempo(opz.durata) if opz.durata else carica_stato(cartella, vid, meta).get("durata")
    if fine_video and (a is None or a > fine_video):  # mai oltre la fine del video
        a = fine_video
    parti = [parte_video(vid, da, a, opz.fps_zoom),
             {"text": f"Video «{meta['titolo']}». Guarda e ascolta questo pezzo con attenzione "
                      f"(tempi del video intero, formato MM:SS) e rispondi in italiano, "
                      f"copiando alla lettera testo e codice che si vedono. Se non si vede o non si "
                      f"sente bene, dillo.\n\nDomanda: {opz.chiedi}"}]
    testo, _, modello = g.genera(parti)
    stato = carica_stato(cartella, vid, meta)
    _somma_uso(stato, g)
    salva_stato(cartella, stato)
    with open(os.path.join(cartella, "approfondimenti.md"), "a", encoding="utf-8") as f:
        f.write(f"\n## {orario(da)}–{orario(a) if a else 'fine'} · {opz.chiedi}\n_{modello}_\n\n{testo.strip()}\n")
    print(testo)


def da_trascrizione(vid, meta, cartella, opz):
    testo = _testo(opz.da_trascrizione)
    stato = carica_stato(cartella, vid, meta)
    if stato.get("metodo") == "gemini" and stato["pezzi"]:
        # Non cancello la lettura Gemini (anche a metà): la trascrizione pubblica va accanto.
        with open(os.path.join(cartella, "trascrizione-pubblica.md"), "w", encoding="utf-8") as f:
            f.write(f"# {meta['titolo']}\ntrascrizione pubblica da {opz.fonte}: SOLO PARLATO\n\n{testo.strip()}\n")
        stato["note"].append(f"trascrizione pubblica salvata a parte (trascrizione-pubblica.md), da {opz.fonte}")
        salva_stato(cartella, stato)
        print(f"C'è già una lettura Gemini fino a {orario(stato['fino_a'])}"
              f"{'' if stato['completo'] else ' (a metà)'}: la trascrizione pubblica è in "
              "trascrizione-pubblica.md. Per la scheda usa le due insieme.", file=sys.stderr)
        return stato
    with open(os.path.join(cartella, "trascrizione.md"), "w", encoding="utf-8") as f:
        f.write(f"# {meta['titolo']}\n{meta['canale']} · https://youtu.be/{vid} · "
                f"trascrizione pubblica da {opz.fonte}: SOLO PARLATO, niente immagini\n\n{testo.strip()}\n")
    stato = stato_nuovo(vid, meta)
    tempi = len(TEMPO.findall(testo))
    stato.update(metodo=f"trascrizione pubblica: {opz.fonte}", immagini=False, completo=True,
                 letto_il=datetime.date.today().strftime("%d/%m/%Y"))
    stato["note"] = ["solo parlato: slide, codice e demo non visti",
                     f"{tempi} tempi [MM:SS] nella trascrizione: i minuti citati sono precisi solo quanto la fonte"]
    stato["note"] += opz.nota or []
    salva_stato(cartella, stato)
    return stato


def diagnosi(vid, modello, da=0, dormi=time.sleep, durata=None):
    """Prove piccole per capire un errore ripetuto, una cosa alla volta, con il tempo di ogni risposta:
    testo semplice → 2 minuti di video col motore classico → stessi 2 minuti col motore nuovo
    (Interactions API) → 10 minuti col motore classico."""
    domanda = {"text": "Descrivi in una riga cosa si vede e cosa si dice."}
    fine2, fine10 = da + 120, da + 600
    if durata:  # mai oltre la fine del video: un 400 lì farebbe sbagliare la diagnosi
        if da + 60 > durata:
            da = max(0, durata - 600)
            fine2, fine10 = da + 120, da + 600
        fine2, fine10 = min(fine2, durata), min(fine10, durata)
    video_nuovo = {"type": "video", "uri": f"https://www.youtube.com/watch?v={vid}", "mime_type": "video/mp4",
                   "processing": {"type": "static", "start_offset": f"{da}s", "end_offset": f"{fine2}s",
                                  "fps": 1}}
    classico = f"{API}/models/{modello}:generateContent"
    prove = [
        ("testo semplice", classico, {"contents": [{"role": "user", "parts": [{"text": "Rispondi solo: ok"}]}]}),
        ("video 2 min, motore classico", classico,
         {"contents": [{"role": "user", "parts": [parte_video(vid, da, fine2, 1.0), domanda]}]}),
        ("video 2 min, motore nuovo", f"{API}/interactions",
         {"model": modello, "store": False, "input": [video_nuovo, {"type": "text", **domanda}]}),
        (f"video {(fine10 - da) // 60} min, motore classico", classico,
         {"contents": [{"role": "user", "parts": [parte_video(vid, da, fine10, 1.0), domanda]}]}),
    ]
    print(f"Diagnosi su {modello}, video da {orario(da)}:")
    for nome, url, corpo in prove:
        inizio = time.monotonic()
        try:
            with apri(url, corpo, timeout=600) as r:
                r.read()
            esito = "ok"
        except ErroreApi as e:
            esito = f"errore {e.stato} «{_messaggio(e.testo)}»"
        except (urllib.error.URLError, TimeoutError, ConnectionError) as e:
            esito = f"rete o tempo scaduto: {e}"
        print(f"  {nome}: {esito} — risposta in {time.monotonic() - inizio:.0f} s")
        dormi(10)
    return 0


def main(argv=None):
    p = Parser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("link", nargs="?")
    p.add_argument("--cartella", default="studi-video")
    p.add_argument("--modelli", default=MODELLI)
    p.add_argument("--minuti-pezzo", type=int, default=30)
    p.add_argument("--fps", type=float, default=1.0)
    p.add_argument("--fps-zoom", type=float, default=2.0)
    p.add_argument("--durata", help="durata del video (MM:SS o H:MM:SS); se manca la cerco su YouTube")
    p.add_argument("--max-pezzi", type=int, default=8, help="tetto: 8 pezzi da 30 min = 4 ore")
    p.add_argument("--max-richieste", type=int, default=14, help="tetto di richieste per avvio")
    p.add_argument("--pausa", type=int, default=30, help="secondi tra un pezzo e l'altro")
    p.add_argument("--controlla", action="store_true")
    p.add_argument("--solo-scheda", action="store_true")
    p.add_argument("--chiedi")
    p.add_argument("--da")
    p.add_argument("--a")
    p.add_argument("--da-trascrizione")
    p.add_argument("--fonte", default="sito pubblico", help="indirizzo della pagina da cui viene la trascrizione")
    p.add_argument("--nota", action="append", help="nota da salvare in fonte.json (si può ripetere)")
    p.add_argument("--prova", action="store_true")
    p.add_argument("--diagnosi", action="store_true",
                   help="4 prove piccole per capire un errore che si ripete (usa --da per il punto del video)")
    try:
        opz = p.parse_args(argv)
    except ComandoSbagliato as e:
        print(f"COMANDO SBAGLIATO: {e}", file=sys.stderr)
        return 1
    g = Gemini(opz.modelli, opz.max_richieste)

    try:
        if not g.modelli:
            raise ComandoSbagliato("nessun modello valido in --modelli (solo livello Flash)")
        if opz.controlla:
            modello = g.modelli[0]
            try:
                with apri(f"{API}/models/{modello}", timeout=30) as r:
                    json.load(r)
            except ErroreApi as e:
                if _chiave_rifiutata(e):
                    raise ChiaveMancante(e.testo[:200]) from None
                raise
            print(f"Chiave valida, modello {modello} trovato. Questo controllo non genera niente (costa 0 "
                  "richieste): Google può rispondere lo stesso 503. Per saperlo: --diagnosi (4 richieste).")
            return 0
        if not opz.link:
            p.error("serve il link del video")
        vid = video_id(opz.link)
        if opz.prova:
            parti = [parte_video(vid, 0, opz.minuti_pezzo * 60, opz.fps), {"text": "…prompt…"}]
            print(json.dumps({"contents": [{"role": "user", "parts": parti}]}, indent=2, ensure_ascii=False))
            return 0
        if opz.diagnosi:
            return diagnosi(vid, g.modelli[0], tempo(opz.da) if opz.da else 0,
                            durata=tempo(opz.durata) if opz.durata else None)
        meta = metadati(vid)
        cartella = os.path.join(opz.cartella, vid)
        os.makedirs(cartella, exist_ok=True)
        if opz.da_trascrizione:
            stato = da_trascrizione(vid, meta, cartella, opz)
            if stato.get("metodo") == "gemini":  # lettura Gemini tenuta: la pubblica è accanto
                return 0
            aggiorna_indice(opz.cartella, stato)
            print(f"Salvata in {cartella}/trascrizione.md. Ora scrivi tu scheda.md (formato-scheda.md).")
            return 0
        if opz.chiedi:
            chiedi(vid, meta, cartella, opz, g)
            return 0
        if not opz.solo_scheda:
            durata = (tempo(opz.durata) if opz.durata
                      else carica_stato(cartella, vid, meta).get("durata") or durata_youtube(vid))
            stato = leggi_video(vid, meta, cartella, opz, g, durata)
            if not stato["completo"] and not stato["tagliato"]:
                print("Lettura a metà: rilancia lo stesso comando per riprendere.", file=sys.stderr)
                return 4
        if not os.path.exists(os.path.join(cartella, "trascrizione.md")):
            raise ComandoSbagliato(f"in {cartella} non c'è trascrizione.md: prima leggi il video (senza --solo-scheda)")
        fai_scheda(vid, meta, cartella, g)
        stato = carica_stato(cartella, vid, meta)
        aggiorna_indice(opz.cartella, stato)
        print(f"Fatto: {cartella}/scheda.md e trascrizione.md · letti {orario(stato['fino_a'])}"
              f"{' (TAGLIATO dal tetto)' if stato['tagliato'] else ''} · modelli {', '.join(stato['modelli'])}"
              f" · token {stato['token']['ingresso']} in / {stato['token']['uscita']} out · richieste {g.richieste}")
        for n in stato["note"]:
            print(f"  nota: {n}", file=sys.stderr)
        return 0
    except ComandoSbagliato as e:
        print(f"COMANDO SBAGLIATO: {e}", file=sys.stderr)
        return 1
    except ChiaveMancante as e:
        print("CHIAVE GEMINI mancante o non valida. In cloud: segreto di rete per "
              "generativelanguage.googleapis.com (intestazione x-goog-api-key). "
              f"Oppure variabile GEMINI_API_KEY o KeyGemini. Dettaglio: {e}", file=sys.stderr)
        return 2
    except TettoRaggiunto as e:
        print(f"FERMATO: {e}. Quello già letto è salvato; rilancia per riprendere.", file=sys.stderr)
        return 3
    except ErroreApi as e:
        print(f"ERRORE Gemini {e}", file=sys.stderr)
        if isinstance(e, Sovraccarico):
            print("Google è sovraccarico. Quello già letto è salvato: "
                  "rilancia tra qualche minuto e riprende da dove si è fermato.", file=sys.stderr)
        return 4


if __name__ == "__main__":
    sys.exit(main())
