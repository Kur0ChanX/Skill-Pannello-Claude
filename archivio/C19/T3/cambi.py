#!/usr/bin/env python3
"""T3: applica i cambi di testo (sostituzioni esatte) a copie dei file e scrive i «dopo».
Ogni PRIMA deve comparire UNA volta sola nel file di base, sennò si ferma (prova che il PRIMA è parola per parola).
Uso: python3 -I cambi.py <radice repo> <cartella di uscita>
"""
import os
import sys

RADICE, USCITA = sys.argv[1], sys.argv[2]
UN = 'archivio/C17/rapporti/13-K4-unioni/'
REG_OGGI, REG_UNITA, REG_ALT = 'docs/kit-progetto/REGOLE.md', UN + 'REGOLE-unita.md', UN + 'REGOLE-unita-senza-il-blocco-sessioni.md'
CONS_OGGI, CONS_UNITA = '.claude/skills/consegne/SKILL.md', UN + 'consegne-SKILL-unita.md'
TRE_REGOLE = (REG_OGGI, REG_UNITA, REG_ALT)

# (codice, file o tupla di file, PRIMA, DOPO, 'no' | 'si')
C = []

# ---- 9 del gruppo 2 ----
# A · P2 dove scrive un aiutante
C.append(('A1', '.claude/skills/chat-parallela/SKILL.md',
 "- Nel brief di ogni aiutante: «rapporti e file nello scratchpad, mai nel progetto»; li copio io nel progetto e li salvo in un commit solo, prima del messaggio finale. Sennò",
 "- Nel brief di ogni aiutante la cartella del rapporto: di norma lo scratchpad; una cartella del progetto (es. `archivio/<C>/rapporti/`) solo se il rapporto deve restare dopo un riassunto o un riavvio. L'aiutante non fa mai commit: i file nuovi nel progetto li salvo io in un commit solo, prima del messaggio finale. Sennò",
 'no'))
C.append(('A2', '.claude/agents/analista.md',
 "Regole fisse: file e rapporti solo nella cartella del brief (scratchpad), mai commit nel progetto;",
 "Regole fisse: file e rapporti solo nella cartella del brief (lo scratchpad o, se il brief lo dice, una cartella del progetto), mai commit nel progetto;",
 'no'))
C.append(('A3', '.claude/agents/cercatore.md',
 "- File e rapporti solo nella cartella indicata dal brief (lo scratchpad); mai scrivere, salvare o fare commit nel progetto.",
 "- File e rapporti solo nella cartella indicata dal brief (lo scratchpad o, se il brief lo dice, una cartella del progetto); fuori da quella mai scrivere nel progetto; mai salvare né fare commit.",
 'no'))
C.append(('A4', '.claude/skills/fable-opus/SKILL.md',
 "Ognuno scrive SUBITO il suo rapporto in `archivio/<C>/rapporti/NN-<tema>.md` e mi risponde in 3 righe.",
 "Ognuno scrive SUBITO il suo rapporto in `archivio/<C>/rapporti/NN-<tema>.md` (cartella scritta nel brief; il commit lo faccio io: skill `chat-parallela` «Aiutanti») e mi risponde in 3 righe.",
 'no'))
# B · P4 tetti
C.append(('B1', '.claude/skills/nuova-regola/SKILL.md',
 "- Tetti (li controlla `tools/fai-kit.py`): `CLAUDE.md` ~1.000 token, `REGOLE.md` ~6.740 token, `PREFERENZE-CHAT.txt` 2.520 caratteri. Regola valida che deve restare sempre caricata e non ci sta nemmeno coi «Due livelli» (riga sotto): alzo il tetto del minimo (`fai-kit.py` e `kit-check.py`)",
 "- Tetti: quelli di `CLAUDE.md` e `REGOLE.md` stanno solo in `TETTI` dell'hook `kit-check.py` (un posto solo: qui niente numeri); `PREFERENZE-CHAT.txt` 2.520 caratteri (`tools/fai-kit.py`, dove c'è). Regola valida che deve restare sempre caricata e non ci sta nemmeno coi «Due livelli» (riga sotto): alzo il tetto del minimo (`kit-check.py`, e `fai-kit.py` dove c'è)",
 'no'))
C.append(('B2', '.claude/hooks/kit-check.py',
 "e se i tetti sono superati (CLAUDE.md ~1.000 token,\nREGOLE.md ~6.475, stimati dai caratteri).",
 "e se i tetti sono superati (numeri in TETTI qui\nsotto, token stimati dai caratteri).",
 'no'))
# C · P5 passo 💎 e aiutante Fable (motori: sì)
C.append(('C1', '.claude/skills/fable-opus/SKILL.md',
 "Resta aperto solo un 💎 che dipende da un passo lasciato a Opus (la «coda di Fable»).",
 "Resta aperto solo un 💎 che dipende da un passo lasciato a Opus (la «coda di Fable»). Un 💎 lo esegue la chat su Fable, non un aiutante Fable lanciato da una chat su Opus: `piano.py` guarda il motore della chat e nega quel push. Serve Fable per un 💎 e la chat è su Opus: a Mario «1 · rimetti Fable · 2 · scrivimi «tutto con Opus»».",
 'si'))
# D · P8 spreco e ordine di Mario
C.append(('D1', TRE_REGOLE,
 "una riga a Mario in «⚠️ ATTENZIONE» e cambio subito modo di lavorare.",
 "una riga a Mario in «⚠️ ATTENZIONE» e cambio subito modo di lavorare, salvo un ordine scritto di Mario che lo copre: lo dico e continuo.",
 'no'))
# E · P9 coda del file del lavoro
C.append(('E1', TRE_REGOLE,
 "con le parole intere di Mario e le scelte in corsa, scritte subito; Da fare,",
 "con le parole intere di Mario e le scelte in corsa, scritte subito; il prossimo passo IN CODA (dopo un riassunto il ponte mostra solo la coda); Da fare,",
 'no'))
# F · comandi mai usati
C.append(('F1', TRE_REGOLE,
 "- Comandi di Mario: «rapido» = solo il risultato; «piano» = prima il piano, niente codice; «spiegami» = passo passo coi termini; «ferma» = mi fermo e dico dove sono.\n",
 "",
 'no'))
# G · rimandi a domande: NON si fa (nessun cambio)
# H · CLAUDE.md:6 elenco delle skill
C.append(('H1', 'CLAUDE.md',
 "- Il resto quando serve: skill del kit (`consegne` 🔒, `chat-parallela`, `cambio-account` 🔒, `pr`, `nuova-regola`, `ricerca-aggiornata`). Servizi esterni:",
 "- Servizi esterni:",
 'no'))
# I · E37 (motori: sì)
C.append(('I1', 'docs/ERRORI.md',
 "Difesa: Fable solo per pensare e per i passi delicati; a Opus solo passi blindati da Fable.",
 "Difesa: Fable per pensare e per i passi delicati; il resto a Opus, salvo «Resta a Fable» (skill `fable-opus`) o una scelta di Mario scritta nel piano; a Opus solo passi blindati da Fable.",
 'si'))

# ---- fuori dai 9 ----
# P1 · schede della pagina (permessi: sì)
C.append(('J1', (REG_UNITA, REG_ALT),
 "- Ogni domanda: scheda nella pagina «Da fare per Mario»; in chat",
 "- Ogni domanda: scheda nella pagina «Da fare per Mario» (salvo `\"pagina_da_fare\": \"altro account\"` in `progetto.json`); in chat",
 'si'))
C.append(('J1o', REG_OGGI,
 "- Ogni domanda: scheda nella pagina «Da fare per Mario»; in chat",
 "- Ogni domanda: scheda nella pagina «Da fare per Mario» (salvo `\"pagina_da_fare\": \"altro account\"` in `progetto.json`); in chat",
 'si'))
C.append(('J2', 'docs/kit-progetto/PREFERENZE-CHAT.txt',
 "- Domande nuove: schede nella pagina «Da fare»; in chat",
 "- Domande nuove: schede nella pagina «Da fare» (dove c'è); in chat",
 'si'))
C.append(('J3', '.claude/skills/domande/SKILL.md',
 "Ogni riga di «## 0. Aspetta Mario» (domanda, 🛑, passo a mano, controllo 🔎) ha la sua scheda nella pagina «Da fare per Mario»",
 "Con `\"pagina_da_fare\": \"altro account\"` in `.claude/progetto.json` questa sezione non vale: niente scheda e niente «📮» (la pagina qui non si scrive). Sennò ogni riga di «## 0. Aspetta Mario» (domanda, 🛑, passo a mano, controllo 🔎) ha la sua scheda nella pagina «Da fare per Mario»",
 'si'))
# P3a · ❓N nelle righe non bloccate di domande
C.append(('K1', '.claude/skills/domande/SKILL.md',
 "commit e push, titolo con « ❓N», notifica;",
 "commit e push, titolo da `python3 -I tools/titolo.py \"<segno>\" \"<cosa fa>\" --ho-chiesto` (il « ❓N» lo conta lui), notifica;",
 'no'))
C.append(('K2', '.claude/skills/domande/SKILL.md',
 "finché Mario risponde: nessuna si perde; il titolo della sessione che l'ha FATTA la mostra con « ❓N» (E289: il «❔» bianco non si vede; skill `consegne` fase 6; le righe ereditate no, B48).",
 "finché Mario risponde: nessuna si perde (il « ❓N» del titolo: skill `consegne` fase 6).",
 'no'))
C.append(('K3', '.claude/skills/domande/SKILL.md',
 "- Aspetta Mario (E291 E289): la riga porta la chat che ha EREDITATO la domanda, dove leggerla e dove rispondere; « ❓N» solo nel titolo della sessione che ha fatto la domanda (sopra).",
 "- Aspetta Mario (E291): la riga porta la chat che ha EREDITATO la domanda, dove leggerla e dove rispondere.",
 'no'))
# P3b · ❓N nelle righe 🔒 (sì)
C.append(('L1', REG_UNITA,
 "r<N> = versione della chat (→ skill `consegne` fase 6); nome fisso della catena, segno con la sua forma, colore = cosa fa adesso (→ skill `consegne` fase 6); « ❓N» dopo la versione = domande di QUESTA sessione ancora aperte, mai un promemoria né un controllo 🔎 (B48, C544). Il resto (numero, 3 parole) → skill `consegne` (fase 6 e «Avvio»).",
 "r<N> = versione della chat; nome fisso della catena, segno con la sua forma, colore = cosa fa adesso; « ❓N» dopo la versione = domande di QUESTA sessione ancora aperte, mai un promemoria né un controllo 🔎 (B48, C544). Il resto (3 parole, colori, conto del « ❓N») → skill `consegne` (fase 6 e «Avvio»).",
 'si'))
C.append(('L1o', (REG_OGGI, REG_ALT),
 "colore = cosa fa adesso (→ skill `consegne` fase 6); « ❓N» dopo il numero = domande di QUESTA sessione ancora aperte, mai un promemoria né un controllo 🔎 (B48, C544). Il resto (numero, 3 parole) → skill `consegne` (fase 6 e «Avvio»).",
 "colore = cosa fa adesso; « ❓N» dopo il numero = domande di QUESTA sessione ancora aperte, mai un promemoria né un controllo 🔎 (B48, C544). Il resto (numero, 3 parole, colori, conto del « ❓N») → skill `consegne` (fase 6 e «Avvio»).",
 'si'))
C.append(('L2', (CONS_OGGI, CONS_UNITA),
 "- Titoli: numero subito dopo il nome, mai in fondo; cosa fa al massimo 3 parole (`titolo_breve` di `tools/consegne.py`). Domande di QUESTA sessione che aspettano Mario: « ❓N» (N risposte attese) dopo il numero, su verde e giallo; chiusa: niente «❓» (B48).",
 "- Titoli: fase 6 (forma, colore, « ❓N»); il titolo intero lo stampa `python3 -I tools/titolo.py \"<segno>\" \"<cosa fa>\"`.",
 'si'))
C.append(('L3', (CONS_OGGI, CONS_UNITA),
 "e `titolo-giallo.py` (a fine turno dà il titolo giusto da mettere: un solo strumento, zero letture).",
 "e `titolo-giallo.py` (a fine turno dà il titolo giusto da mettere: un solo strumento, zero letture); prima, il titolo intero lo stampa `python3 -I tools/titolo.py \"<segno>\" \"<cosa fa>\"` (stesso conto).",
 'si'))
C.append(('L4', (CONS_OGGI, CONS_UNITA),
 "su ogni colore, verde compreso; niente quando Mario ha risposto",
 "su verde e giallo, mai su rosso e nero; niente quando Mario ha risposto",
 'si'))
# P6 · avviso della scorta (testo di un controllo)
C.append(('M1', '.claude/hooks/ponte-riassunto.py',
 "'non ha; prima un commit del lavoro in corso, poi il merge normale e git push; con un conflitto fermati e dillo)')",
 "'non ha; prima finisci e prova il pezzo in corso, poi commit, merge normale e git push: mai un commit apposta di '\n                'lavoro a metà; con un conflitto fermati e dillo)')",
 'no'))

# ---- NUOVI ----
C.append(('N1', '.claude/skills/fable-opus/SKILL.md',
 "5. **Aiutanti** (eccezione alla regola «Aiutanti col motore leggero», SOLO nel tempo 1):",
 "5. **Aiutanti Fable** (SOLO nel tempo 1: il caso «Fable solo col piano» della skill `chat-parallela` «Aiutanti»):",
 'no'))
C.append(('N2', 'CLAUDE.md',
 "Titoli `<segno> 🧩 <Nome> <numero> · <cosa fa>` (catene in `docs/CHI-FA-COSA.md`; REGOLE.md «Titoli»).",
 "Icona dei titoli 🧩 (forma: REGOLE.md «Titoli»; catene in `docs/CHI-FA-COSA.md`).",
 'no'))
C.append(('N3', REG_UNITA,
 "- **Consegne vere** (skill `consegne`, 8 fasi) solo quando la chat finisce (cambio account, catena chiusa, o lo chiede l'hook).",
 "- **Consegne vere** (skill `consegne`, 8 fasi) solo quando la chat finisce (i casi, tutti: skill `consegne` «Compattazione Ynoy»).",
 'si'))
C.append(('N3o', (REG_OGGI, REG_ALT),
 "Consegne solo quando l'hook le chiede (riassunto che non parte): finito",
 "Consegne solo quando l'hook le chiede (riassunto che non parte) o al cambio account: finito",
 'si'))
C.append(('N3c', CONS_UNITA,
 "Le 8 fasi qui sotto valgono SOLO per le consegne vere: cambio account, catena chiusa, ponte mancato due volte, quiz sotto 8, catena con `\"metodo\": \"consegne\"` in `.claude/riassunto.json`, progetto senza quel file, o quando lo chiede l'hook.",
 "Le 8 fasi qui sotto valgono SOLO per le consegne vere (i casi: «Consegne vere» nella sezione «Compattazione Ynoy» in fondo).",
 'si'))
C.append(('N4', '.claude/skills/nuova-funzione/SKILL.md',
 "Mario lo cambia con `/model` o dal menu dell'app, meglio in una chat nuova (a metà chat il motore nuovo rilegge tutto senza memoria veloce).",
 "Mario lo cambia con `/model` o dal menu dell'app, nella stessa chat dopo `/compact` (il motore nuovo rilegge tutto senza memoria veloce: skill `fable-opus` «Cambio di motore»).",
 'no'))
C.append(('N5', (REG_UNITA, REG_ALT),
 "poi le altre a turno fino a 3)",
 "poi le altre a turno fino a 3 in tutto)",
 'no'))
C.append(('N5o', REG_OGGI,
 "poi le altre a turno fino a 3)",
 "poi le altre a turno fino a 3 in tutto)",
 'no'))

C.append(('N6', TRE_REGOLE,
 "- Regola nuova sul modo di lavorare: → skill `nuova-regola`. Una regola che deve valere sempre diventa un hook.",
 "- Regola nuova sul modo di lavorare: → skill `nuova-regola`.",
 'no'))


def leggi(rel):
    with open(os.path.join(RADICE, rel), encoding='utf-8') as f:
        return f.read()


def nome_sicuro(rel):
    """Nei file «dopo» niente `.claude/` né `CLAUDE.md` veri: Claude Code li caricherebbe dalle cartelle annidate."""
    rel = rel.replace('.claude/', 'punto-claude/')
    return rel + '.txt' if os.path.basename(rel) == 'CLAUDE.md' else rel


def scrivi(rel, testo):
    p = os.path.join(USCITA, nome_sicuro(rel))
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, 'w', encoding='utf-8') as f:
        f.write(testo)


def main():
    file = {}
    for cod, dove, prima, dopo, tipo in C:
        for rel in (dove if isinstance(dove, tuple) else (dove,)):
            file.setdefault(rel, []).append((cod, prima, dopo, tipo))
    for rel, cambi in sorted(file.items()):
        base = leggi(rel)
        for giro in ('senza-si', 'con-si'):
            t = base
            for cod, prima, dopo, tipo in cambi:
                n = base.count(prima)
                if n != 1:
                    sys.exit(f'FERMO: {cod} in {rel}: il PRIMA compare {n} volte')
                if tipo == 'si' and giro == 'senza-si':
                    continue
                t = t.replace(prima, dopo)
            if t != base:
                scrivi(os.path.join(giro, rel), t)
        riga = lambda s: base[:base.index(s)].count('\n') + 1
        print(rel, '·', ', '.join(f"{c}{'(sì)' if ti == 'si' else ''}@{riga(p)}" for c, p, _, ti in cambi))


main()
