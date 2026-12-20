#!/usr/bin/env python3
"""Scrive il documento «prima e dopo» di K15: il «prima» dal repo vero, il «dopo» dalla copia di lavoro (mai a mano)."""
import sys
VERO, COPIA, USCITA = sys.argv[1], sys.argv[2], sys.argv[3]
def leggi(base, p): return open(f"{base}/{p}", encoding="utf-8").read()
def riga(t, inizio):
    r = [x for x in t.splitlines() if x.startswith(inizio)]
    assert len(r) == 1, (inizio, len(r)); return r[0]
def fra(t, a, b): return t[t.index(a):t.index(b)].rstrip("\n")
def cita(s): return "\n".join("> " + x if x else ">" for x in s.splitlines())
R, S, N = "docs/kit-progetto/REGOLE.md", ".claude/skills/chat-parallela/SKILL.md", ".claude/skills/nuova-regola/SKILL.md"
rv, rc, sc, nv, nc = leggi(VERO, R), leggi(COPIA, R), leggi(COPIA, S), leggi(VERO, N), leggi(COPIA, N)
tok = lambda t: round(len(t) / 2.1)
pezzi = []
def pezzo(titolo, prima, dopo, nota=""):
    pezzi.append(f"### {titolo}\n\n**Prima**\n\n{cita(prima) if prima else '> (non c’era)'}\n\n**Dopo**\n\n{cita(dopo)}\n" + (f"\n{nota}\n" if nota else ""))
out = [f"""# Le regole dicono la strada nuova del kit · testo da approvare

Scritto il 20/12/2026. **Niente è applicato**: il testo è provato in una copia e aspetta il sì di Mario.
Il «prima» e il «dopo» qui sotto li ha copiati un programma dai file veri, non sono riscritti a mano.

## In breve: cosa cambia per te

1. **Una correzione «verde» del kit chiesta da un'altra chat la faccio senza chiederti.** «Verde» oggi vuol dire una cosa sola: una prova nuova (un controllo in più, che non cambia niente di quello che c'è). Tutto il resto aspetta ancora il tuo sì. L'idea l'avevi già approvata il 18/12.
2. **Spariscono i passi della chiave del kit.** Il kit ora arriva dalla sua casa pubblica, senza chiave.
3. **Nuovo, non te l'avevo ancora detto: il tetto di lunghezza delle regole non lo alzo più da solo.** Dal 12/11 lo alzavo del minimo e te lo dicevo dopo: è salito 13 volte in 5 settimane, da 6.100 a 7.320 token (storia in `kit-check.py`, riga 28). Ora il tetto sta dentro un programma di controllo, e il 18/12 hai deciso che ogni cambio a quei programmi vuole il tuo sì. Le due regole si contraddicevano: vale la più sicura. In pratica non ti arriva nessuna domanda in più: una regola nuova vuole già il tuo sì, e nello stesso sì ti dico di quanto sale il tetto.
4. **Da un progetto il kit non si tocca più.** La chat del progetto scrive solo una proposta; il lavoro si fa nella casa del kit. Così un cliente non paga mai il lavoro sul kit.

## 1 · Regole di lavoro (`REGOLE.md`): 2 righe

Peso: da {tok(rv)} a {tok(rc)} token stimati (tetto 7.320).
"""]
pezzo("Riga «Le chat si parlano da sole»", riga(rv, "- **Le chat si parlano da sole**"), riga(rc, "- **Le chat si parlano da sole**"))
pezzo("Riga «Chiavi e password»", riga(rv, "- Chiavi e password mai in chat"), riga(rc, "- Chiavi e password mai in chat"))
out += pezzi; pezzi = []
out.append("## 2 · Skill «chat-parallela»: una sezione nuova\n\nA cosa serve: dice a ogni chat come si manda una correzione al kit da un progetto.\n")
pezzo("Sezione «Proposta per il kit»", "", fra(sc, "## Proposta per il kit", "## Altri rami"),
      "«Postina» = una chat piccola che fa una cosa sola: porta la proposta nella casa del kit e si chiude. La paga il progetto, per questo deve costare poco: dopo il tuo sì ne apro una di prova e ti dico quanti token ha speso.")
def coda(t):
    r = riga(t, "- **Le chat si parlano da sole** (C565")
    return "…" + r[r.index("Richiesta di FARE qualcosa"):]
pezzo("Riga «Le chat si parlano da sole» della skill: l'ultima frase prende la stessa eccezione", coda(leggi(VERO, S)), coda(sc))
out += pezzi; pezzi = []
out.append("## 3 · Skill «nuova-regola»: 8 punti\n\nA cosa serve: è la procedura che seguo quando dai o cambi una regola. Nominava programmi che in questa casa non esistono più (`fai-kit.py`, `fai-pacchetto.py`, `docs/PER-IL-KIT.md`).\n")
pezzo("3.1 · Descrizione della skill (sempre caricata)", riga(nv, "description:"), riga(nc, "description:"))
pezzo("3.2 · Tabella, riga «vieta un comando o un indirizzo»", riga(nv, "| vieta un comando o un indirizzo"), riga(nc, "| vieta un comando o un indirizzo"))
pezzo("3.3 · Tabella, riga «è una procedura a passi»", riga(nv, "| è una procedura a passi"), riga(nc, "| è una procedura a passi"))
pezzo("3.4 · Riga «Tetti» (è il punto 3 di «In breve»)", riga(nv, "- Tetti:"), riga(nc, "- Tetti:"))
pezzo("3.5 · Riga «Due livelli»", riga(nv, "- **Due livelli**"), riga(nc, "- **Due livelli**"),
      "Cambia solo la frase su chi controlla i rimandi: prima `fai-kit.py`, ora la prova nuova del punto 4.")
pezzo("3.6 · Sezione 3 «Versione e kit», intera", fra(nv, "## 3. Versione e kit", "## 4. Pulizia"), fra(nc, "## 3. Versione e kit", "## 4. Pulizia"))
pezzo("3.7 · Titolo della sezione 4", riga(nv, "## 4. Pulizia"), riga(nc, "## 4. Pulizia"))
pezzo("3.8 · Sezione 5 «A Mario»: le due righe sulla spedizione agli altri progetti diventano una",
      fra(nv, "- La domanda «La mando anche agli altri progetti?»", "## Lezioni dal diario"), fra(nc, "- Una regola del kit arriva a tutti i progetti", "## Lezioni dal diario"),
      "Per te: sparisce la domanda «la mando anche agli altri progetti?». Ogni progetto prende il kit nuovo da solo.")
out += pezzi
out.append('''## 4 · In più: una prova nuova

`tools/test-rimandi-regole.py`. Le regole dicono il «cosa» e rimandano il «come» a una procedura («→ skill …»). Se quella procedura nel kit non c'è, la regola resta zoppa e nessuno se ne accorge. Prima lo controllava un programma che col trasloco è sparito: la prova nuova rimette quel controllo. Oggi è verde: le 11 procedure nominate dalle regole ci sono tutte.

## Prove fatte (in una copia, niente è applicato)

- Giro intero delle prove con il testo nuovo: 80 prove, 80 verdi, 0 rosse (misura del 20/12).
- Il controllo del kit all'avvio non dà avvisi sul peso delle regole.
- Ricerca di doppioni e conflitti fra le regole: trovato e chiuso quello del tetto (punto 3 di «In breve»: non è una scelta, la decide il cancello che hai già approvato); trovato e chiuso anche «un sì girato da un'altra chat vale come tuo»: per un cambio importante del kit il sì si chiede in una chat della casa.
- Le differenze esatte, riga per riga: `testo-nuovo.patch`, in questa cartella.

## Dopo il tuo sì

1. Applico il testo, col file del sì, e rifaccio il giro intero prima di salvare su GitHub.
2. Apro UNA sessione «postina» di prova dalla casa sulla casa e ti dico quanti token ha speso. Sopra 100 mila token (soglia mia), o se un controllo la blocca, ti propongo un «modo postina» più leggero.

## Fuori da questo testo (passi a parte)

- Le Preferenze di claude.ai nominano ancora la fonte vecchia e la chiave: le aggiorno a parte, con un testo da incollare.
- Gli avvisi di 4 programmi di controllo e altri 5 file nominano ancora la strada vecchia: passo a parte, te li mostro in una tabella.
''')
open(USCITA, "w", encoding="utf-8").write("\n".join(out))
print("scritto", USCITA, len("\n".join(out)), "caratteri")
