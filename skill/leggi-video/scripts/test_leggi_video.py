"""Prove di leggi_video.py con un Gemini finto (nessuna rete). Lancia: python3 test_leggi_video.py"""
import argparse
import contextlib
import http.client
import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import leggi_video as lv  # noqa: E402

META = {"titolo": "Video di prova", "canale": "Canale"}


def sse(testo, fine="STOP", entrata=1000):
    d = {"candidates": [{"content": {"parts": [{"text": "pensiero", "thought": True}, {"text": testo}]},
                         "finishReason": fine}],
         "usageMetadata": {"promptTokenCount": entrata, "candidatesTokenCount": 50}}
    return [b": commento\n", b"data: " + json.dumps(d).encode() + b"\n", b"\n"]


class Finto:
    """Risponde in ordine con le risposte date; un'eccezione nella lista viene lanciata."""

    def __init__(self, *risposte):
        self.risposte, self.chiamate = list(risposte), []

    def __call__(self, url, corpo=None, timeout=900):
        self.chiamate.append((url, corpo))
        r = self.risposte.pop(0)
        if isinstance(r, Exception):
            raise r
        return contextlib.nullcontext(r)


def gemini(finto, modelli="m1,m2", max_richieste=20):
    g = lv.Gemini(modelli, max_richieste, dormi=lambda s: g.attese.append(s), apri=finto)
    g.attese = []
    return g


def opz(**k):
    base = dict(minuti_pezzo=30, fps=1.0, max_pezzi=8, pausa=30)
    base.update(k)
    return argparse.Namespace(**base)


class Base(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp()
        self.cart = os.path.join(self.dir, "abcdefghijk")
        os.makedirs(self.cart)

    def scrivi(self, nome, testo):
        f = os.path.join(self.dir, nome)
        with open(f, "w", encoding="utf-8") as fh:
            fh.write(testo)
        return f

    def leggi(self, f):
        return lv._testo(os.path.join(self.cart, f))


class Pezzi(unittest.TestCase):
    def test_id(self):
        for link in ["https://youtu.be/19HDQ9HppOA?si=x", "https://www.youtube.com/watch?v=19HDQ9HppOA&t=5",
                     "https://youtube.com/shorts/19HDQ9HppOA", "https://m.youtube.com/live/19HDQ9HppOA",
                     "19HDQ9HppOA"]:
            self.assertEqual(lv.video_id(link), "19HDQ9HppOA", link)
        with self.assertRaises(SystemExit):
            lv.video_id("https://example.com/video")

    def test_tempi(self):
        self.assertEqual(lv.secondi("12:30"), 750)
        self.assertEqual(lv.secondi("1:02:03"), 3723)
        self.assertEqual(lv.orario(750), "12:30")
        self.assertEqual(lv.orario(3723), "1:02:03")

    def test_correggi_tempi(self):
        relativo = "[00:05] A: ciao\n[01:10] [SCHERMO] slide"
        self.assertEqual(lv.correggi_tempi(relativo, 1800), "[30:05] A: ciao\n[31:10] [SCHERMO] slide")
        assoluto = "[30:05] A: ciao"
        self.assertEqual(lv.correggi_tempi(assoluto, 1800), assoluto)

    def test_sse_salta_il_pensiero(self):
        testo, uso, fine = lv.leggi_sse(sse("[00:01] A: ciao"))
        self.assertEqual((testo, fine, uso["promptTokenCount"]), ("[00:01] A: ciao", "STOP", 1000))

    def test_parte_video(self):
        self.assertNotIn("mediaProcessing", lv.parte_video("x" * 11))
        p = lv.parte_video("x" * 11, 0, 1800, 1.0)
        self.assertEqual(p["mediaProcessing"], "STATIC")
        self.assertEqual(p["fileData"]["mimeType"], "video/mp4")
        self.assertEqual(p["videoMetadata"], {"startOffset": "0s", "endOffset": "1800s", "fps": 1.0})


class Lettura(Base):
    def test_due_pezzi_e_fine(self):
        f = Finto(sse("[00:10] A: uno\n[00:20] [SCHERMO] slide «Ciao»"),
                  sse("[00:05] A: due\n[FINE VIDEO]"))
        g = gemini(f)
        st = lv.leggi_video("abcdefghijk", META, self.cart, opz(), g)
        self.assertTrue(st["completo"])
        self.assertEqual(len(st["pezzi"]), 2)
        t = self.leggi("trascrizione.md")
        self.assertIn("[30:05] A: due", t)  # tempo relativo corretto
        self.assertNotIn("FINE VIDEO", t)
        self.assertEqual(g.attese, [30])  # pausa solo tra i pezzi
        self.assertEqual(st["token"]["ingresso"], 2000)
        corpo = f.chiamate[1][1]
        self.assertEqual(corpo["contents"][0]["parts"][0]["videoMetadata"]["startOffset"], "1800s")
        self.assertEqual(st["note"], [])  # tutto col primo modello: nessuna nota

    def test_riserva_segnata_nelle_note(self):
        f = Finto(sse("[00:10] A: uno"), lv.ErroreApi(429, "PerDay"), sse("[00:05] A: due\n[FINE VIDEO]"))
        st = lv.leggi_video("abcdefghijk", META, self.cart, opz(), gemini(f))
        self.assertTrue(st["completo"])
        self.assertEqual([p["modello"] for p in st["pezzi"]], ["m1", "m2"])
        self.assertEqual(len(st["note"]), 1)
        self.assertIn("da 30:00 letto con m2, il modello di riserva", st["note"][0])

    def test_fine_trovata_col_400(self):
        f = Finto(sse("[00:10] A: uno"), lv.ErroreApi(400, "start_offset beyond video duration"))
        st = lv.leggi_video("abcdefghijk", META, self.cart, opz(), gemini(f))
        self.assertTrue(st["completo"])
        self.assertEqual(len(st["pezzi"]), 1)

    def test_400_al_primo_pezzo_e_un_errore(self):
        f = Finto(lv.ErroreApi(400, "INVALID_ARGUMENT"))
        with self.assertRaises(lv.ErroreApi):
            lv.leggi_video("abcdefghijk", META, self.cart, opz(), gemini(f))

    def test_risposta_troppo_lunga_dimezza_il_pezzo(self):
        f = Finto(sse("tagliato", fine="MAX_TOKENS"), sse("[00:10] A: ok\n[FINE VIDEO]"))
        st = lv.leggi_video("abcdefghijk", META, self.cart, opz(), gemini(f))
        self.assertEqual(st["pezzi"][0]["a"], 900)
        self.assertNotIn("tagliato", self.leggi("trascrizione.md"))

    def test_copia_bloccata_passa_alla_parafrasi(self):
        f = Finto(sse("", fine="RECITATION"), sse("[00:10] A: frase tradotta\n[FINE VIDEO]"))
        st = lv.leggi_video("abcdefghijk", META, self.cart, opz(), gemini(f))
        self.assertTrue(st["parafrasi"])
        self.assertIn("tradotto in italiano", f.chiamate[1][1]["contents"][0]["parts"][1]["text"])

    def test_tetto_pezzi(self):
        f = Finto(sse("[00:10] A: uno"), sse("[00:10] A: due"))
        st = lv.leggi_video("abcdefghijk", META, self.cart, opz(max_pezzi=2), gemini(f))
        self.assertTrue(st["tagliato"])
        self.assertFalse(st["completo"])

    def test_ripresa_dopo_il_tetto(self):
        f = Finto(sse("[00:10] A: uno"))
        with self.assertRaises(lv.TettoRaggiunto):
            lv.leggi_video("abcdefghijk", META, self.cart, opz(), gemini(f, max_richieste=1))
        f2 = Finto(sse("[00:10] A: due\n[FINE VIDEO]"))
        st = lv.leggi_video("abcdefghijk", META, self.cart, opz(), gemini(f2))
        self.assertTrue(st["completo"])
        self.assertEqual([p["da"] for p in st["pezzi"]], [0, 1800])
        self.assertEqual(f2.chiamate[0][1]["contents"][0]["parts"][0]["videoMetadata"]["startOffset"], "1800s")
        t = self.leggi("trascrizione.md")
        self.assertEqual(t.count("# Video di prova"), 1)
        self.assertIn("A: uno", t)

    # Controllo dell'agente (21/12): la ripresa di domani legge 30:00-37:08 di un video di 2228 s.
    def video(self, f):
        return f[1]["contents"][0]["parts"][0]["videoMetadata"]

    def stato(self):
        return lv.carica_stato(self.cart, "abcdefghijk", META)

    def test_durata_nota_niente_richieste_oltre_la_fine(self):
        f = Finto(sse("[00:10] A: uno"), sse("[00:05] A: due"))  # il modello non scrive [FINE VIDEO]
        st = lv.leggi_video("abcdefghijk", META, self.cart, opz(), gemini(f), durata_video=2228)
        self.assertTrue(st["completo"])
        self.assertEqual(len(f.chiamate), 2)  # niente terza richiesta oltre la fine
        self.assertEqual(self.video(f.chiamate[1])["endOffset"], "2228s")
        self.assertEqual(st["fino_a"], 2228)
        self.assertFalse(os.path.exists(os.path.join(self.cart, "fonte.json.tmp")))  # salvataggio tutto-o-niente

    def test_ripresa_con_durata_salvata(self):
        f = Finto(sse("[00:10] A: uno"))
        with self.assertRaises(lv.TettoRaggiunto):
            lv.leggi_video("abcdefghijk", META, self.cart, opz(), gemini(f, max_richieste=1), durata_video=2228)
        f2 = Finto(sse("[00:05] A: due"))  # la durata viene da fonte.json
        st = lv.leggi_video("abcdefghijk", META, self.cart, opz(), gemini(f2))
        self.assertTrue(st["completo"])
        self.assertEqual(self.video(f2.chiamate[0]), {"startOffset": "1800s", "endOffset": "2228s", "fps": 1.0})

    def test_400_con_durata_nota_non_chiude_la_lettura(self):
        f = Finto(sse("[00:10] A: uno"), lv.ErroreApi(400, "INVALID_ARGUMENT"))
        with self.assertRaises(lv.ErroreApi):
            lv.leggi_video("abcdefghijk", META, self.cart, opz(), gemini(f), durata_video=2228)
        st = self.stato()
        self.assertFalse(st["completo"])
        self.assertEqual(st["fino_a"], 1800)  # si riprende da 30:00

    def test_400_senza_durata_lascia_una_nota(self):
        f = Finto(sse("[00:10] A: uno"), lv.ErroreApi(400, "start_offset beyond video duration"))
        st = lv.leggi_video("abcdefghijk", META, self.cart, opz(), gemini(f))
        self.assertTrue(st["completo"])
        self.assertIn("manca la parte finale", st["note"][0])

    def test_risposta_vuota_bloccata_non_chiude_la_lettura(self):
        f = Finto(sse("[00:10] A: uno"), sse("", fine="SAFETY"))
        with self.assertRaises(lv.ErroreApi) as e:
            lv.leggi_video("abcdefghijk", META, self.cart, opz(), gemini(f))
        self.assertIn("NON finita", str(e.exception))
        st = self.stato()
        self.assertFalse(st["completo"])
        self.assertEqual(st["fino_a"], 1800)

    def test_risposta_interrotta_si_riprova(self):
        f = Finto(sse("[00:10] A: mez", fine=None), http.client.IncompleteRead(b""),
                  sse("[00:10] A: uno intero\n[FINE VIDEO]"))
        g = gemini(f)
        st = lv.leggi_video("abcdefghijk", META, self.cart, opz(), g)
        self.assertEqual(len(st["pezzi"]), 1)
        t = self.leggi("trascrizione.md")
        self.assertIn("A: uno intero", t)
        self.assertNotIn("A: mez", t)  # il testo a metà non si salva
        self.assertEqual(g.attese, [20, 40])

    def test_pezzo_corto_tagliato_ha_la_nota(self):
        f = Finto(sse("[00:10] A: uno", fine="MAX_TOKENS"), sse("[00:05] A: due\n[FINE VIDEO]"))
        st = lv.leggi_video("abcdefghijk", META, self.cart, opz(minuti_pezzo=5), gemini(f))
        self.assertIn("MAX_TOKENS", st["note"][0])

    # Secondo controllo dell'aiutante (21/12 sera)
    def test_gemini_sopra_la_trascrizione_pubblica_la_tiene(self):
        lv.da_trascrizione("abcdefghijk", META, self.cart,
                           argparse.Namespace(da_trascrizione=self.scrivi("pub.txt", "[00:01] A: pubblico"),
                                              fonte="sito", nota=None))
        with open(os.path.join(self.cart, "scheda.md"), "w") as fh:
            fh.write("scheda vecchia")
        st = lv.leggi_video("abcdefghijk", META, self.cart, opz(), gemini(Finto(sse("[00:10] A: gemini"))),
                            durata_video=60)
        self.assertTrue(st["completo"])
        self.assertTrue(st["immagini"])
        self.assertIn("A: gemini", self.leggi("trascrizione.md"))
        self.assertIn("A: pubblico", self.leggi("trascrizione-pubblica.md"))
        self.assertEqual(self.leggi("scheda-pubblica.md"), "scheda vecchia")

    def test_trascrizione_pubblica_non_cancella_gemini_a_meta(self):
        f = Finto(sse("[00:10] A: gemini"))
        with self.assertRaises(lv.TettoRaggiunto):
            lv.leggi_video("abcdefghijk", META, self.cart, opz(), gemini(f, max_richieste=1), durata_video=2228)
        lv.da_trascrizione("abcdefghijk", META, self.cart,
                           argparse.Namespace(da_trascrizione=self.scrivi("pub.txt", "[00:01] A: pubblico"),
                                              fonte="sito", nota=None))
        self.assertIn("A: gemini", self.leggi("trascrizione.md"))
        self.assertIn("A: pubblico", self.leggi("trascrizione-pubblica.md"))
        st = self.stato()
        self.assertFalse(st["completo"])
        self.assertEqual(st["fino_a"], 1800)  # si riprende da 30:00

    def test_max_tokens_dimezza_la_finestra_vera(self):
        f = Finto(sse("[00:10] A: uno"), sse("x", fine="MAX_TOKENS"), sse("[00:05] A: due"), sse("[00:05] A: tre"))
        lv.leggi_video("abcdefghijk", META, self.cart, opz(), gemini(f), durata_video=2228)
        fini = [self.video(c)["endOffset"] for c in f.chiamate]
        self.assertEqual(fini, ["1800s", "2228s", "2100s", "2228s"])  # niente richieste uguali ripetute

    def test_tetto_per_avvio_e_ripresa(self):
        f = Finto(sse("[00:10] A: uno"))
        st = lv.leggi_video("abcdefghijk", META, self.cart, opz(max_pezzi=1), gemini(f), durata_video=2228)
        self.assertTrue(st["tagliato"])
        f2 = Finto(sse("[00:05] A: due"))
        st = lv.leggi_video("abcdefghijk", META, self.cart, opz(max_pezzi=1), gemini(f2), durata_video=2228)
        self.assertTrue(st["completo"])
        self.assertFalse(st["tagliato"])  # il tetto di prima non resta appiccicato
        self.assertFalse(any(n.startswith("fermato al tetto") for n in st["note"]))


class Quote(unittest.TestCase):
    def test_quota_al_minuto_aspetta(self):
        f = Finto(lv.ErroreApi(429, '{"retryDelay": "37s", "quotaId": "InputTokensPerModelPerMinute"}'),
                  sse("ok"))
        g = gemini(f)
        self.assertEqual(g.genera([{"text": "x"}])[0], "ok")
        self.assertEqual(g.attese, [39])

    def test_quota_del_giorno_cambia_modello(self):
        f = Finto(lv.ErroreApi(429, "GenerateRequestsPerDayPerProjectPerModel-FreeTier"), sse("ok"))
        testo, _, modello = gemini(f).genera([{"text": "x"}])
        self.assertEqual((testo, modello), ("ok", "m2"))
        self.assertIn("/models/m2:", f.chiamate[1][0])

    def test_quota_finita_ovunque(self):
        f = Finto(lv.ErroreApi(429, "PerDay"), lv.ErroreApi(429, "PerDay"))
        with self.assertRaises(lv.TettoRaggiunto):
            gemini(f).genera([{"text": "x"}])

    def test_chiave_non_valida(self):
        f = Finto(lv.ErroreApi(400, "API key not valid. Please pass a valid API key. API_KEY_INVALID"))
        with self.assertRaises(lv.ChiaveMancante):
            gemini(f).genera([{"text": "x"}])

    def test_pensiero_non_accettato(self):
        f = Finto(lv.ErroreApi(400, "Unknown field thinkingLevel"), sse("ok"))
        g = gemini(f)
        self.assertEqual(g.genera([{"text": "x"}])[0], "ok")
        self.assertIn("generationConfig", f.chiamate[0][1])
        self.assertNotIn("generationConfig", f.chiamate[1][1])

    def test_sovraccarico_cambia_modello(self):
        f = Finto(*[lv.ErroreApi(503, "overloaded")] * 2, sse("ok"))
        g = gemini(f)
        testo, _, modello = g.genera([{"text": "x"}])
        self.assertEqual((testo, modello), ("ok", "m2"))
        self.assertEqual(g.attese, [60])  # un solo nuovo tentativo: anche i 503 contano nel limite del giorno

    def test_sovraccarico_sull_ultimo_modello(self):
        google = '{"error": {"code": 503, "message": "High demand. Try later.", "status": "UNAVAILABLE"}}'
        f = Finto(*[lv.ErroreApi(503, google)] * 2)
        g = gemini(f, modelli="m1")
        with self.assertRaises(lv.ErroreApi) as e:
            g.genera([{"text": "x"}])
        self.assertEqual(g.richieste, 2)
        self.assertIn("m1: 2 tentativi", e.exception.testo)  # dice quale modello
        self.assertIn("«High demand. Try later.»", e.exception.testo)  # solo la frase di Google

    def test_rete_tre_tentativi(self):
        f = Finto(TimeoutError("t"), TimeoutError("t"), sse("ok"))
        g = gemini(f, modelli="m1")
        self.assertEqual(g.genera([{"text": "x"}])[0], "ok")
        self.assertEqual(g.attese, [20, 40])

    def test_lite_e_pro_esclusi(self):
        g = lv.Gemini("gemini-3.5-flash-lite,gemini-helium,Gemini-Lite-X,gemini-3.1-pro-preview,"
                      "gemini-4-neon,gemini-4-carbon,gemini-3.8-flash,gemini-prova", 5)
        self.assertEqual(g.modelli, ["gemini-helium", "gemini-3.8-flash", "gemini-prova"])

    def test_tetto_richieste(self):
        f = Finto(lv.ErroreApi(503, "busy"), lv.ErroreApi(503, "busy"))
        with self.assertRaises(lv.TettoRaggiunto):
            gemini(f, max_richieste=2).genera([{"text": "x"}])


class Diagnosi(unittest.TestCase):
    def test_quattro_prove_e_tempi(self):
        import io
        f = Finto(io.BytesIO(b"{}"), lv.ErroreApi(503, '{"error": {"message": "High demand."}}'),
                  io.BytesIO(b"{}"), TimeoutError("timed out"))
        vecchio, lv.apri = lv.apri, f
        uscita = io.StringIO()
        try:
            with contextlib.redirect_stdout(uscita):
                self.assertEqual(lv.diagnosi("abcdefghijk", "m1", 1800, dormi=lambda s: None), 0)
        finally:
            lv.apri = vecchio
        testo = uscita.getvalue()
        self.assertIn("testo semplice: ok", testo)
        self.assertIn("motore classico: errore 503 «High demand.»", testo)
        self.assertIn("motore nuovo: ok", testo)
        self.assertIn("rete o tempo scaduto", testo)
        self.assertIn("/interactions", f.chiamate[2][0])
        video = f.chiamate[2][1]["input"][0]
        self.assertEqual(video["processing"]["start_offset"], "1800s")
        self.assertEqual(f.chiamate[3][1]["contents"][0]["parts"][0]["videoMetadata"]["endOffset"], "2400s")


class FileFinali(Base):
    def test_scheda_e_indice(self):
        f = Finto(sse("[00:10] A: uno\n[FINE VIDEO]"), sse("# Video di prova\n## In breve\nTesto."))
        g = gemini(f)
        lv.leggi_video("abcdefghijk", META, self.cart, opz(), g)
        lv.fai_scheda("abcdefghijk", META, self.cart, g)
        self.assertIn("## In breve", self.leggi("scheda.md"))
        prompt = f.chiamate[1][1]["contents"][0]["parts"][0]["text"]
        self.assertIn("## Solo sullo schermo", prompt)  # il formato arriva dal file references
        self.assertIn("[00:10] A: uno", prompt)
        st = lv.carica_stato(self.cart, "abcdefghijk", META)
        lv.aggiorna_indice(self.dir, st)
        lv.aggiorna_indice(self.dir, st)  # due volte: una riga sola
        indice = lv._testo(os.path.join(self.dir, "INDICE.md"))
        self.assertEqual(indice.count("abcdefghijk |"), 1)

    def test_scheda_riporta_le_note(self):
        f = Finto(sse("[00:10] A: uno"), lv.ErroreApi(400, "fuori dal video"), sse("# Scheda"))
        g = gemini(f)
        lv.leggi_video("abcdefghijk", META, self.cart, opz(), g)
        lv.fai_scheda("abcdefghijk", META, self.cart, g)
        prompt = f.chiamate[2][1]["contents"][0]["parts"][0]["text"]
        self.assertIn("Note sulla lettura", prompt)
        self.assertIn("manca la parte finale", prompt)

    def test_scheda_vuota_non_cancella_quella_buona(self):
        f = Finto(sse("[00:10] A: uno\n[FINE VIDEO]"), sse("", fine="SAFETY"))
        g = gemini(f)
        lv.leggi_video("abcdefghijk", META, self.cart, opz(), g)
        with open(os.path.join(self.cart, "scheda.md"), "w") as fh:
            fh.write("scheda buona")
        with self.assertRaises(lv.ErroreApi):
            lv.fai_scheda("abcdefghijk", META, self.cart, g)
        self.assertEqual(self.leggi("scheda.md"), "scheda buona")

    def test_da_trascrizione(self):
        testo = os.path.join(self.dir, "t.txt")
        with open(testo, "w", encoding="utf-8") as fh:
            fh.write("Hello world")
        lv.metadati = lambda vid: META  # niente rete
        rc = lv.main(["abcdefghijk", "--cartella", self.dir, "--da-trascrizione", testo, "--fonte", "sito",
                      "--nota", "minuti approssimativi"])
        self.assertEqual(rc, 0)
        st = json.loads(lv._testo(os.path.join(self.cart, "fonte.json")))
        self.assertEqual((st["immagini"], st["completo"]), (False, True))
        self.assertIn("SOLO PARLATO", self.leggi("trascrizione.md"))
        self.assertIn("minuti approssimativi", st["note"])
        self.assertIn("solo parlato: slide, codice e demo non visti", st["note"])


class Comandi(unittest.TestCase):
    def esci(self, *argv):
        with open(os.devnull, "w") as nulla, contextlib.redirect_stderr(nulla), contextlib.redirect_stdout(nulla):
            return lv.main(list(argv))

    def test_comandi_sbagliati_escono_con_1(self):
        d = tempfile.mkdtemp()
        self.assertEqual(self.esci(), 1)  # manca il link
        self.assertEqual(self.esci("--opzione-che-non-esiste"), 1)
        self.assertEqual(self.esci("abcdefghijk", "--diagnosi", "--da", "3o:00"), 1)
        self.assertEqual(self.esci("--controlla", "--modelli", "gemini-pro"), 1)
        self.assertEqual(self.esci("abcdefghijk", "--solo-scheda", "--cartella", d), 1)

    def test_diagnosi_mai_oltre_la_fine(self):
        chiamate = []

        def finto(url, corpo=None, timeout=900):
            chiamate.append(corpo)
            return contextlib.nullcontext(__import__("io").BytesIO(b"{}"))
        vecchio, lv.apri = lv.apri, finto
        try:
            with open(os.devnull, "w") as nulla, contextlib.redirect_stdout(nulla):
                lv.diagnosi("abcdefghijk", "m1", da=1800, dormi=lambda s: None, durata=2228)
        finally:
            lv.apri = vecchio
        fini = [c["contents"][0]["parts"][0]["videoMetadata"]["endOffset"] for c in chiamate if "contents" in c
                and "videoMetadata" in c["contents"][0]["parts"][0]]
        self.assertEqual(fini, ["1920s", "2228s"])
        self.assertEqual(chiamate[2]["input"][0]["processing"]["end_offset"], "1920s")


class Controllo(unittest.TestCase):
    def test_controlla_senza_chiave_esce_con_2(self):
        vero = lv.apri
        lv.apri = Finto(lv.ErroreApi(400, "API key not valid. API_KEY_INVALID"))
        try:
            self.assertEqual(lv.main(["--controlla"]), 2)
        finally:
            lv.apri = vero


class Chiave(unittest.TestCase):
    def test_legge_keygemini(self):
        salvate = {n: os.environ.pop(n) for n in lv.VARIABILI if n in os.environ}
        try:
            self.assertEqual(lv._intestazioni()["x-goog-api-key"], "segnaposto-del-proxy")
            os.environ["KeyGemini"] = "  chiave-finta \n"
            self.assertEqual(lv._intestazioni()["x-goog-api-key"], "chiave-finta")
            os.environ["GEMINI_API_KEY"] = "prima"
            self.assertEqual(lv._intestazioni()["x-goog-api-key"], "prima")
        finally:
            for n in lv.VARIABILI:
                os.environ.pop(n, None)
            os.environ.update(salvate)


if __name__ == "__main__":
    unittest.main(verbosity=1)
