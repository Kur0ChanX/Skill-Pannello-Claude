# K27 punti della pulizia (178)
Fonte: /tmp/claude-0/s/221577547265/scratchpad/pulito-giro.txt (ultima riga «178 punti · 178 fuori eccezione»). Righe lette coi `sed -n`. casa/host-permessi.txt e casa/pulito-eccezioni.txt hanno 1 riga ciascuna (solo il commento): nessun host e nessuna eccezione ancora.

## In una riga
50 punti «segreto 8» sono il parametro Python `key=` (non dati). 55 «personale 1»: 43 su example.com/example.invalid/prova.invalid, 11 su esempio.it (dominio NON riservato, risolve in DNS), 1 è `git@github.com:` (indirizzo SSH, non posta). Segreti, chiavi, telefoni, IBAN, CF: tutti finti dentro prove o espressioni regolari. I 55 siti: soprattutto servizi pubblici; 1 host che sembra vero (hotel).

## (a) Siti: 55 punti
| Host | Punti | File (righe) | Fatto |
|---|---|---|---|
| claude.ai | 28 | test-avvio-check 6, CAMBIO-ACCOUNT.md 4, test-ponte-riassunto 4, test-scorta 3, test-artifact-salva 2, domande/SKILL.md 2 (26,63), 1 ciascuno: test-registro, test-lavoro:244, consegne.py, PREFERENZE-CLAUDE.md, consegne/SKILL.md.modello, nuova-regola/SKILL.md, hooks/avvio-check.py:954 | servizio pubblico. Percorsi: /artifact/VKEQ… (9 righe), /code/session_AAA111, ABC123, ZZZ999 (finti), /code, /settings/general, /connect-github |
| github.com | 6 | test-controlla-nuova-sessione 11,45,78; test-giri-fermi:258; test-consegne:548; CAMBIO-ACCOUNT.md:33 | servizio pubblico; repo Esempio-Owner/Progetto, altro/progetto, finto/progetto, Ditta/bottega (finti); :78 è Kur0ChanX/Skill-Pannello-Claude (il repo stesso); CAMBIO-ACCOUNT:33 è /apps/claude/installations |
| app.pc000.hotelcinquestelle.cloud | 3 | casa/modelli/tools/test-guardia.py.modello:54,55,110 | ALTRO: sembra un indirizzo vero di un hotel, percorso /receptionMobile/UIDL/; nella prova è un comando da bloccare (deny) |
| app.blacksmith.sh | 3 | test-guardia.py.modello:192,193,194 | servizio pubblico (Blacksmith); percorso org/codesmith/repo/pr/75 |
| atlante.esempio.test | 2 | test-domande-chiare.py:225,226 | riservato (.test) |
| esempio.test | 1 | test-domande-chiare.py:199 | riservato (.test) |
| the-site.example.com | 1 | test-lingua-check.py:63 | riservato (example.com) |
| esempio.com | 1 | test-guardia.py.modello:309 | NON riservato (lo è example.com); non so se registrato |
| raw.githubusercontent.com | 2 | riquadro-sessioni.py:31, scarica-kit.py:22 | pubblico; contiene Kur0ChanX/Skill-Pannello-Claude |
| www.githubstatus.com | 1 | giri-fermi.py:42 | pubblico |
| search.parallel.ai | 1 | CAMBIO-ACCOUNT.md:20 | pubblico (MCP) |
| mcp.context7.com | 1 | .mcp.json:5 | pubblico (MCP) |
| script.google.com | 1 | test-scorta.py:203 | pubblico; id finto, vedi (b) |
| firebase.google.com | 1 | test-guardia.py.modello:111 | pubblico (/docs) |
| api.cloudflare.com | 1 | test-guardia.py.modello:60 | pubblico |
| «…» | 1 | hooks/controlla-nuova-sessione.py:74 | rumore: testo «https://…/Owner/Nome» in una docstring |
| «x» | 1 | test-lavoro.py:247 | rumore: «https://x/session_BBB222» finto |
Somma: 28+6+3+3+2+1+1+1+2+1+1+1+1+1+1+1+1 = 55 (15 host veri + 2 rumore).

## (b) Gruppi per file
Modelli in `.claude/hooks/scorta.py` righe 280-300. SEGRETI: 1 chiave privata PEM; 2 URL script.google(usercontent).com; 3 `AIza`+20; 4 `sk|pk|rk-`+16; 5 `gh[pousr]_`/`github_pat_`+20; 6 `xox[abprs]-`; 7 `AKIA`+16; 8 `key|token|secret|password|pass|pwd|auth|sig|signature=valore`. PERSONALI: 1 email; 2 cellulari italiani; 3 fissi +39; 4 IBAN italiano; 5 codice fiscale.

| Gruppo | Punti | Che cos'è | Tipo di file |
|---|---|---|---|
| segreto 8 `key=` | 50 | nome di parametro: `sorted/max/min(..., key=lambda…)`, `key=os.path.getmtime`, `key=numero_voce`. Letti: key=la… 40, os… 6, nu… 2, fl… 1, pr… 1. Non è un dato | programmi (sotto) |
| personale 1 | 55 | indirizzi di prova: example.com 36, esempio.it 11, example.invalid 6, prova.invalid 1, `git@github.com` 1 (test-consegne:548). Parte locale: «prova», «p», «nome», «finto», «noreply», «prova.finta»; una sola con nome e cognome (test-scorta:223) | tutti `tools/test-*.py` (prove) |
| segreto 2 | 1 | test-scorta.py:203 URL Apps Script con id «AKfycbFINTO0123…»: finto | prova |
| segreto 3 AIza | 3 | test-scorta.py:204, 413; test-archivio-messaggi.py:245: «AIzaSyFINT…», «AIzaSyA123…»: inventati | prova |
| segreto 4 + chiave sk-ant- | 1+1 | test-scorta.py:205 «sk-ant-api0…» inventato | prova |
| segreto 5 + chiave ghp_ | 2+3 | test-scorta.py:204 «ghp_FINT…», :467 «ghp_ABCD…» inventati; :477 è solo il testo cercato `"ghp_…" not in risp` | prova |
| chiave github_pat_ | 1 | .claude/hooks/scorta.py:285: parte del modello `gh[pousr]_\|github_pat_` (espressione regolare) | programma |
| personale 2 | 2 | test-scorta.py:223 «+39 335 123 4567», «3351234567»: finale 1234567 | prova |
| personale 3 | 1 | test-scorta.py:223 «+39 06 1234567»: finto | prova |
| personale 4 IBAN | 2 | test-scorta.py:224 «IT60X0542…» e con spazi; ha zeri e 123456; non so se è l'IBAN d'esempio pubblico | prova |
| personale 5 CF | 1 | test-scorta.py:224 «RSSM…» (forma da esempio); non so se corrisponde a una persona | prova |

Personale 1 per file (tutti prove): test-scorta 14 (13 example.com + 1 esempio.it), test-avvio-check 9 (example.com), test-archivio-messaggi 8 (example.com), test-registro 2, test-pulisci-scorte 2, test-piano 2, test-lavoro 2 (45, 244), test-kit-push 2, test-consegne-push 2 (52, 131), 1 ciascuno: test-unisci-json, test-tutte-le-prove:161, test-scorta-registro, test-scorta-indice, test-quotepath:56, test-pagella, test-ora-futura, test-file-vecchi:47, test-file-nuovi:49, test-domanda:42, test-consegne:548, test-cancello-fatto:155. Esempio: `git config user.email prova@esempio.it` (scritto con la chiocciola nel file).

Segreto 8 per file: cerca-chat.py 7 (50,281,600,635,636,656,820), registro.py 6 (414,669,1202,1223,1239,1275), hooks/avvio-check.py 5 (136,689,740,994,1147), giri-fermi.py 4 (200,224,228,249), archivio-messaggi.py 4 (112,118,125,175), gemello-token.py 3 (90,836,913), hooks/scorta.py 3 (205,524,715), pacco.py 2, consegne.py 2, spreco-token.py 2, promesse.py 2; 1 ciascuno: tutte-le-prove.py:141, titolo.py:40, taglia-foto.py:32, pulizia-kit.py:84, consegne_scheda.py:118, confronta-foto.py:88, casa/modelli/tools/scegli-giro.py.modello:56, ponte-riassunto.py:783, foto-chieste.py:115, file-snelli.py:138. Nessuna guida né file `.modello` di prova tra i segreti 8 (solo scegli-giro.py.modello, un programma).

## (c) Da guardare per primi
| File:riga | Perché |
|---|---|
| casa/modelli/tools/test-guardia.py.modello:54, 55, 110 | host app.pc000.hotelcinquestelle.cloud: nome di un'azienda/hotel, percorso /receptionMobile/…; non sembra inventato; file pubblico |
| tools/test-scorta.py:223 | indirizzo con nome e cognome plausibili (mario.rossi) su esempio.it |
| 11 punti su esempio.it: test-cancello-fatto:155, test-consegne-push:52 e 131, test-domanda:42, test-file-nuovi:49, test-file-vecchi:47, test-lavoro:45 e 244, test-quotepath:56, test-scorta:223, test-tutte-le-prove:161 | dominio esempio.it non riservato: `getent hosts esempio.it` dà 104.21.57.62 e 172.67.189.93 (esiste). Locali finti («prova», «noreply») tranne test-scorta:223 |
| test-guardia.py.modello:309 | esempio.com non riservato; non verificato se registrato |
| tools/test-scorta.py:224 | IBAN e codice fiscale con forma valida: non so se di persone vere |
| riquadro-sessioni.py:31, scarica-kit.py:22, test-controlla-nuova-sessione.py:78 | «Kur0ChanX»: nome utente GitHub, proprietario del repo pubblico |
| avvio-check.py:954, domande/SKILL.md:26 e 63, test-avvio-check.py:219,224,230,244,248,363 | id claude.ai/artifact/VKEQ… (stesso id in 9 righe): non è marcato finto; non so se la pagina è pubblica |
Telefoni interi veri: nessuno (tutti finiscono in 1234567). Nome e cognome: solo mario.rossi (test-scorta:223).

## Cosa non ho guardato
- Per i 55 personale 1 ho letto le righe solo dei domini esempio.it e del github; gli altri li ho classificati dal dominio nell'uscita del giro.
- Per i 50 `key=` ho letto la riga di ognuno (testo attorno a `key=`), non il contesto.
- Non ho verificato in DNS example.com ed esempio.com. Non ho aperto la pagina artifact VKEQ….
- Non ho rilanciato il giro e non ho toccato altri file.
