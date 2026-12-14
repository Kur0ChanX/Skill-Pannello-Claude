#!/usr/bin/env python3
"""C9 P6 · ricetta della skill `domande` nuova. Uso: python3 -I costruisci.py

Legge `prima/SKILL.md` (copia della skill del 14/12, impronta sotto) e scrive `dopo/SKILL.md` e `dopo/fogli/*.md`.
Le righe vecchie si SPOSTANO per numero, parola per parola: qui dentro è scritto solo il testo nuovo (N…).
Regola del taglio: nel cuore resta ciò che serve SENZA un comando di `tools/kit.py` (giudicare, leggere la risposta,
fermarsi) o per sceglierlo; nei fogli ciò che serve solo mentre scrivo la cosa per cui ho appena lanciato il comando.
I fogli li stampa `kit.py` (riga «quando:» in testa), una volta per tratto. Prova: python3 -I prova-niente-perso.py
"""
import hashlib, os, sys

QUI = os.path.dirname(os.path.abspath(__file__))
IMPRONTA = "c090053bdd740a46"
K = "python3 -I tools/kit.py"

testo = open(os.path.join(QUI, "prima", "SKILL.md"), encoding="utf-8").read()
if hashlib.sha256(testo.encode()).hexdigest()[:16] != IMPRONTA:
    sys.exit("La skill di partenza è cambiata: i numeri di riga non valgono più. Fermati: «❓ Per Fable».")
R = [None] + testo.split("\n")  # R[n] = riga n del file di prima


def righe(*numeri):
    return [R[n] for n in numeri]


def da(a, b):
    return [R[n] for n in range(a, b + 1)]


N1 = (f"**I riti li fa il codice** (C9): numero della scheda, riga in «Aspetta Mario», commit e push li fa `{K}` "
      "(`domanda`, `risposta`, `promessa`, `stato`), che stampa anche le regole di quel momento, una volta per tratto: "
      "sono i fogli in `fogli/`, accanto a questo file. Qui restano le regole che servono senza un comando. "
      f"Foglio che non ricordo: `{K} foglio <nome>`. Progetto senza `kit.py`: `fogli/a-mano.md`.")
N2 = ("- **Prima di scrivere** un messaggio con ❓, 👉 o 🔎 (E244, C469 M13; sennò gli hook fanno riscrivere e Mario legge "
      f"due volte), due passi: 1 · insieme, `{K} domanda --tipo domanda|decisiva|passo|controllo --riga \"<cosa deve fare "
      "Mario, una riga>\"` (numero, riga di oggi col suo «📮 B<n>», commit e push; stampa i campi già pronti della scheda, "
      "il titolo con « ❓N», il testo della notifica, il blocco «⚠️ Aspettano te» e i fogli di quel tipo) e la foto "
      "caricata nella pagina; 2 · insieme: scheda, titolo, notifica. Poi scrivo, ogni domanda col suo «📌 Di cosa "
      f"parliamo». Domanda rifatta: `{K} domanda --rifai B<n>`. Promessa: `{K} promessa`. Le domande senza risposta si "
      "ricordano, mai in loop.")
N_TEL = ("- **A misura di telefono** (C9; è una misura, non un blocco): con ❓ o 👉 il resto del messaggio sta in circa 400 "
         "caratteri e i dettagli arrivano dopo la risposta di Mario; le prime righe del `✅ FATTO` dicono il risultato "
         "per lui (cosa vede, cosa cambia), prima della cronaca. Se sforo, `spreco-token.py` lo ricorda al turno dopo, "
         "una volta al giorno.")
N3 = ("- **Un passo a mano alla volta, chiesto quando è stabile** (C9): lo chiedo solo quando la cosa da fare non cambia "
      "più (testo da incollare definitivo, pagina controllata) e ne tengo aperto uno per catena: un passo nuovo "
      "sostituisce il vecchio o aspetta. Il dettaglio (link, pulsanti, riquadri, rimandi fissi) lo stampa "
      "`kit.py domanda --tipo passo`: `fogli/passo.md`.")
N_DEC = ("- Riga in «Aspetta Mario» di una 🛑: la scrive `kit.py domanda --tipo decisiva` (formato: `fogli/a-mano.md`); "
         "`titolo-giallo.py` ferma il turno se il messaggio ha una 🛑 e la riga di oggi no.")
N_CON = ("- Forma del blocco nel messaggio, riga e cosa cambia per titolo e «Aspettano te»: li stampa "
         "`kit.py domanda --tipo controllo` (`fogli/controllo.md`).")
N4 = ("- Ogni cosa che aspetta Mario (domanda, foto da approvare, passo a mano, guida, impostazione, idea, cosa da "
      "inserire, conferma) diventa SUBITO una riga nella sezione «## 0. Aspetta Mario», in cima a `docs/DA-FARE.md`, "
      "prima del messaggio finale: la scrive `kit.py domanda` (data, segno e nome della catena, «📮 B<n>», commit e "
      "push); foto: il percorso in `archivio/` dentro la riga. Formato della riga: `fogli/a-mano.md`.")
N_SCH = ("- Numero, riga e campi meccanici li scrive `kit.py domanda`; come riempio il resto (campi, «si capisce da "
         "sola», passi, foto) è nel foglio che stampa: `fogli/scrivere.md`. Risposta di Mario (dalla pagina: «📮 Risposta "
         f"di Mario dalla pagina «Da fare»»; in chat: «B249: 1»): `{K} risposta B<n> --scelta N` toglie la riga e stampa "
         "come chiudere la scheda (`fogli/risposta.md`). Schede vecchie della 📌 Bacheca: `fogli/bacheca-vecchia.md`.")
N_SCA = ("- Come si toglie una domanda superata e la scrematura di tutta la lista (una volta a settimana, avviso "
         f"«SCREMATURA» di `avvio-check.py`): `{K} foglio scadute`.")
N8 = ("- In fondo a ogni messaggio a Mario, dopo i blocchi fissi e un `───`: il blocco `⚠️ Aspettano te: N` **a turno** "
      "(Mario 12/11), stampato da `python3 -I .claude/hooks/avvio-check.py --aspettano <mia catena>` (lo stampa anche "
      "ogni comando di `kit.py`) e copiato così: posso solo accorciare le parole di una riga; niente righe = si salta; "
      "niente «?» e niente sigle nelle righe; senza riga vuota in mezzo. È un promemoria, non la domanda: la domanda "
      "intera solo quando Mario scrive (E179). Come sceglie le righe: `fogli/a-mano.md`.")
N10 = (f"- Prima di caricare: `{K} foglio drive` (formati del marchio, cartelle, niente doppioni, caricamento con la "
       "prova, cosa dico a Mario).")
N5 = ("- **Cosa riempio io**: `kit.py domanda` ha già scritto nel file JSON i campi meccanici (`formato`, `progetto`, "
      "`catena`, `chat`, `chat_nata`, `tipo`, `origine`, `nata`, `aggiornata`, `stato`, `libera`); io aggiungo `titolo`, "
      "`contesto`, `domanda`, `scelte`, `consiglio`, `foto`, `passi`, `priorita`, `blocca`, `minuti` e mando il file "
      "come dice la riga stampata dal comando.")
N3B = ("- **Si capisce da solo e non scade** (C9): il passo non cita «di prima» né «come ieri»; il testo che Mario copia "
       "nomina cose fisse (un titolo, un nome di file), mai i numeri di un elenco che può cambiare («i punti 3, 4 e 5»). "
       "Un passo aperto da 2 giorni: al primo messaggio del giorno chiedo una volta «vale ancora?».")
N_RIS = ("- Riga tolta che in fondo ha «scheda della pagina:» o una scheda vecchia della 📌 Bacheca: "
         f"`{K} foglio bacheca-vecchia`. Domanda superata, non risposta: `{K} foglio scadute`.")
NUOVE = [N1, N2, N_TEL, N3, N_DEC, N_CON, N4, N_SCH, N_SCA, N8, N10, N5, N3B, N_RIS]

cuore = (da(1, 8) + ["", N1, ""] + righe(10, 11) + [N2] + righe(13, 15) + [N_TEL, ""] + da(20, 22) + [""]
         + da(24, 26) + [N3] + righe(28) + [""] + da(30, 34) + [""] + da(36, 40) + [N_DEC, ""] + da(43, 46) + [N_CON]
         + righe(50, 51) + [""] + da(53, 54) + [""] + righe(56) + [N4] + da(58, 60) + [""] + da(62, 63) + [N_SCH]
         + righe(69, 71, 72) + [""] + da(75, 78) + [N_SCA] + righe(81) + [""] + da(83, 86) + [""] + da(88, 90) + [N8]
         + da(92, 93) + [""] + da(95, 96) + [N10, ""] + da(103, 115) + [""])


def foglio(quando, titolo, corpo):
    return [f"quando: {quando}", f"# {titolo} (foglio della skill `domande`: lo stampa `kit.py`)"] + corpo + [""]


FOGLI = {
    "scrivere": foglio("domanda decisiva passo controllo", "Come scrivo la domanda e la sua scheda",
                       ["## Nel messaggio"] + righe(14, 16, 17, 18) + ["## Nella scheda", N5] + da(65, 68)),
    "passo": foglio("passo", "Passi a mano · il dettaglio", righe(27) + [N3B]),
    "controllo": foglio("controllo", "Controlli 🔎 · forma e cosa cambia", righe(47, 49)),
    "risposta": foglio("risposta", "Mario ha risposto · chiudere la scheda", righe(70) + [N_RIS]),
    "scadute": foglio("superata", "Domande scadute · come si tolgono, scrematura", righe(79, 80)),
    "bacheca-vecchia": foglio("bacheca", "Schede vecchie della 📌 Bacheca", righe(73)),
    "drive": foglio("drive", "File su Drive · come si caricano", da(97, 101)),
    "a-mano": foglio("a-mano", "I riti a mano · formati che `kit.py` scrive da solo",
                     ["## Il rito"] + righe(12, 64) + ["## Le righe di «## 0. Aspetta Mario»"] + righe(57, 41, 48)
                     + ["## Come è fatto il blocco «⚠️ Aspettano te»"] + righe(91)),
}

if __name__ == "__main__":
    os.makedirs(os.path.join(QUI, "dopo", "fogli"), exist_ok=True)
    open(os.path.join(QUI, "dopo", "SKILL.md"), "w", encoding="utf-8").write("\n".join(cuore))
    for nome, corpo in FOGLI.items():
        open(os.path.join(QUI, "dopo", "fogli", nome + ".md"), "w", encoding="utf-8").write("\n".join(corpo))
    print("cuore", len("\n".join(cuore)), "caratteri ·", "fogli:",
          " ".join(f"{n} {len(chr(10).join(c))}" for n, c in FOGLI.items()))
