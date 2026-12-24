# Guasti messi apposta nei programmi mai misurati (C24-y, brief 80) · 24/12

Misura fatta il 24/12/2026 dalle 17:18 alle 17:34 UTC, su cloni del commit 3e4c5c64 (ramo `claude/kit-ramo-definitivo`), strumento `66-guasti.py`, seme `c24y2`. «Visto» = la prova del programma esce diversa da zero col guasto dentro. Prima e dopo ogni programma la prova sana era verde.

- «Da misurare»: 38 programmi di `casa/elenco.txt` che non erano negli esiti di prima; 1 non ha prova, 37 misurati. In più `avvio-check.py` (chiesto dal brief, 4 guasti).
- Ogni guasto è stato provato SOLO con la prova che porta il nome del programma (o con quelle che lo nominano, dove è scritto «la nomina»). Un guasto sfuggito qui può essere visto da un'altra prova del kit: vedi in fondo.
- I secondi sono quelli della prova sana lanciata una volta senza guasti e senza altre misure accanto (per `avvio-check.py`: con altre misure accanto).

**Totale**: 38 programmi misurati, 239 guasti messi, 196 visti, 43 sfuggiti.

## Per programma

| Programma | Righe | Prova | Messi | Visti | Sfuggiti | Secondi della prova sana |
|---|---|---|---|---|---|---|
| tools/gemello-token.py | 959 | test-gemello-token | 10 | 5 | 5 | 0.1 |
| tools/cerca-regola.py | 72 | test-cerca-regola | 6 | 2 | 4 | 0.1 |
| tools/confronta-foto.py | 244 | test-confronta-foto | 6 | 2 | 4 | 1.3 |
| .claude/hooks/file-nuovi.py | 107 | test-file-nuovi | 6 | 3 | 3 | 0.9 |
| .claude/hooks/foto-chieste.py | 378 | test-foto-chieste | 6 | 3 | 3 | 2.4 |
| .claude/hooks/controlla-nuova-sessione.py | 165 | test-controlla-nuova-sessione | 6 | 4 | 2 | 0.6 |
| .claude/hooks/fermo-fable.py | 150 | test-fermo-fable | 6 | 4 | 2 | 0.2 |
| .claude/hooks/file-vecchi.py | 253 | test-file-vecchi | 6 | 4 | 2 | 1.1 |
| .claude/hooks/numeri-doppi.py | 101 | test-numeri-doppi | 6 | 4 | 2 | 0.3 |
| tools/prevolo.py | 364 | test-prevolo | 6 | 4 | 2 | 5.9 |
| .claude/hooks/domanda_codice.py | 140 | test-domanda-codice + test-giro-domande (la nomina) | 3 | 2 | 1 | 97.5 |
| .claude/hooks/giri-fermi.py | 108 | test-giri-fermi | 6 | 5 | 1 | 0.9 |
| .claude/hooks/nastro-check.py | 156 | test-nastro-check | 6 | 5 | 1 | 0.6 |
| .claude/hooks/regole-prove.py | 147 | test-regole-prove | 6 | 5 | 1 | 0.5 |
| .claude/hooks/riquadro-sessioni.py | 212 | test-riquadro-sessioni | 6 | 5 | 1 | 1.2 |
| .claude/hooks/soglia-riassunto.py | 191 | test-soglia-riassunto | 6 | 5 | 1 | 0.9 |
| .claude/hooks/titolo-forma.py | 255 | test-titolo-forma | 6 | 5 | 1 | 2.0 |
| .claude/hooks/turno-breve.py | 115 | test-turno-breve | 6 | 5 | 1 | 0.9 |
| tools/giri-fermi.py | 439 | test-giri-fermi | 10 | 9 | 1 | 0.9 |
| tools/numero-scheda.py | 187 | test-numero-scheda | 6 | 5 | 1 | 1.8 |
| tools/registro.py | 1715 | test-registro | 10 | 9 | 1 | 7.7 |
| tools/scegli-giro.py | 267 | test-scegli-giro | 6 | 5 | 1 | 0.3 |
| tools/titolo.py | 100 | test-titolo | 6 | 5 | 1 | 0.5 |
| tools/unisci-json.py | 113 | test-unisci-json | 6 | 5 | 1 | 0.4 |
| .claude/hooks/artifact-salva.py | 90 | test-artifact-salva | 6 | 6 | 0 | 0.3 |
| .claude/hooks/avvio-check.py | 1598 | test-avvio-check | 4 | 4 | 0 | 29.1 |
| .claude/hooks/chiave-ambiente.py | 74 | test-chiave-ambiente | 6 | 6 | 0 | 0.2 |
| .claude/hooks/controlla-js.py | 102 | test-controlla-js | 6 | 6 | 0 | 0.7 |
| .claude/hooks/file-snelli.py | 165 | test-file-snelli | 6 | 6 | 0 | 0.8 |
| .claude/hooks/foto-check.py | 269 | test-foto-check | 6 | 6 | 0 | 2.8 |
| .claude/hooks/ora-futura.py | 153 | test-ora-futura | 6 | 6 | 0 | 1.2 |
| .claude/hooks/piano.py | 620 | test-piano | 10 | 10 | 0 | 4.5 |
| .claude/hooks/workflow-mario.py | 134 | test-workflow-mario | 6 | 6 | 0 | 0.6 |
| .claude/hooks/workflow-motore.py | 272 | test-workflow-motore | 6 | 6 | 0 | 0.5 |
| tools/controlli-rotti.py | 71 | test-controlli-rotti | 6 | 6 | 0 | 0.5 |
| tools/pacco.py | 302 | test-pacco | 6 | 6 | 0 | 0.6 |
| tools/pulizia-kit.py | 96 | test-nuova-regola (la nomina) | 6 | 6 | 0 | 0.2 |
| tools/tutte-le-prove.py | 339 | test-tutte-le-prove | 6 | 6 | 0 | 12.8 |

## Guasti sfuggiti

| Programma | Riga | Tipo | Riga originale (il pezzo guastato, max 160 caratteri) |
|---|---|---|---|
| tools/gemello-token.py | 945 | passo saltato | `print('(giorni di dati: %.2f; ipotesi di ognuno con --scenario <nome>)' % G['giorni'])` |
| tools/gemello-token.py | 887 | passo saltato | `print('fine turno respinti: %d · chiamate in più %d · %s $ · per hook %s' % (b['n'], b['chiamate'], usd(b['usd']), b['per_hook']))` |
| tools/gemello-token.py | 560 | risposta vuota | `return out` |
| tools/gemello-token.py | 639 | confronto rovesciato | `e['stop_reason'] == 'tool_use'` |
| tools/gemello-token.py | 838 | passo saltato | `a[2].add(e['chi'])` |
| tools/cerca-regola.py | 23 | condizione rovesciata | `os.path.isfile(p) and p not in visti` |
| tools/cerca-regola.py | 62 | passo saltato | `print(f"Nessuna regola con {', '.join(parole)}: la regola è nuova (controlla anche un sinonimo).")` |
| tools/cerca-regola.py | 55 | condizione rovesciata | `not m` |
| tools/cerca-regola.py | 61 | condizione rovesciata | `not trovate` |
| tools/confronta-foto.py | 224 | passo saltato | `out.paste(p1, (0, alto_testata))` |
| tools/confronta-foto.py | 237 | confronto rovesciato | `zone > 1` |
| tools/confronta-foto.py | 178 | e/o scambiati | `zona[0] >= zona[2] or zona[1] >= zona[3]` |
| tools/confronta-foto.py | 51 | condizione rovesciata | `a.size == b.size` |
| .claude/hooks/file-nuovi.py | 37 | condizione rovesciata | `not os.path.isabs(percorso)` |
| .claude/hooks/file-nuovi.py | 104 | passo saltato | `g.write(f'{os.path.basename(__file__)} · {type(guasto).__name__}: {guasto}\n')` |
| .claude/hooks/file-nuovi.py | 47 | risposta vuota | `return []` |
| .claude/hooks/foto-chieste.py | 237 | risposta vuota | `return {}` |
| .claude/hooks/foto-chieste.py | 114 | condizione rovesciata | `registri` |
| .claude/hooks/foto-chieste.py | 94 | e/o scambiati | `b.get('type') == 'tool_use' and b.get('name') == 'SendUserFile'` |
| .claude/hooks/controlla-nuova-sessione.py | 113 | e/o scambiati | `not impegno and SEGNO_SENZA_IMPEGNO in testo` |
| .claude/hooks/controlla-nuova-sessione.py | 100 | e/o scambiati | `rev or "vuoto"` |
| .claude/hooks/fermo-fable.py | 50 | passo saltato | `f.seek(max(0, os.path.getsize(f.name) - 300_000))` |
| .claude/hooks/fermo-fable.py | 93 | risposta vuota | `return trovato` |
| .claude/hooks/file-vecchi.py | 62 | risposta vuota | `return gruppi, copie` |
| .claude/hooks/file-vecchi.py | 67 | e/o scambiati | `copia and fonte` |
| .claude/hooks/numeri-doppi.py | 28 | passo saltato | `s.loader.exec_module(g)` |
| .claude/hooks/numeri-doppi.py | 64 | e/o scambiati | `v.get('cosa') or v['file']` |
| tools/prevolo.py | 132 | passo saltato | `shutil.copytree(os.path.join(progetto, rel), os.path.join(finta, rel))` |
| tools/prevolo.py | 316 | confronto rovesciato | `n in DENTRO` |
| .claude/hooks/domanda_codice.py | 121 | e/o scambiati | `come == 'risposta' and fine` |
| .claude/hooks/giri-fermi.py | 105 | passo saltato | `g.write(f'{os.path.basename(__file__)} · {type(guasto).__name__}: {guasto}\n')` |
| .claude/hooks/nastro-check.py | 111 | e/o scambiati | `dati.get('session_id') or ''` |
| .claude/hooks/regole-prove.py | 144 | passo saltato | `g.write(f'{os.path.basename(__file__)} · {type(guasto).__name__}: {guasto}\n')` |
| .claude/hooks/riquadro-sessioni.py | 197 | confronto rovesciato | `__name__ == "__main__"` |
| .claude/hooks/soglia-riassunto.py | 140 | risposta vuota | `return int((v.get("compactMetadata") or {}).get("postTokens") or 0)` |
| .claude/hooks/titolo-forma.py | 136 | e/o scambiati | `'·' in cosa or re.search(r'(?:#\|\bP)\d+\s*$', cosa)` |
| .claude/hooks/turno-breve.py | 29 | e/o scambiati | `os.environ.get('TURNO_TMP') or tempfile.gettempdir()` |
| tools/giri-fermi.py | 260 | confronto rovesciato | `v['stato'] != 'NON NATO'` |
| tools/numero-scheda.py | 61 | condizione rovesciata | `isinstance(dati, dict)` |
| tools/registro.py | 393 | condizione rovesciata | `ps and all(p.startswith(LETT_B) for p in ps)` |
| tools/scegli-giro.py | 265 | condizione rovesciata | `posto == 'locale' and sys.argv[1] in ('versione', 'urgenza')` |
| tools/titolo.py | 40 | risposta vuota | `return max(file, key=os.path.getmtime) if file else ''` |
| tools/unisci-json.py | 88 | passo saltato | `print(f"unisci-json: {p_a} e il loro non si leggono: lascio il nostro, da guardare (E325)", file=sys.stderr)` |

## Visti solo per tempo scaduto (150 s)

Nessuno.

## Programmi senza prova

- tools/taglia-foto.py · 61 righe

## Programmi saltati o non finiti

Nessuno.

## Copie sporcate da un guasto (dopo il programma la prova sana non era verde, o restavano file cambiati)

Nessuna.

## Punto 5 · guasto rimesso in `ponte-riassunto.py`

«e/o scambiati» su `r['attachment'].get('prompt') or ''` (riga 866 oggi, 862 nel rapporto 66). Senza guasto la prova è verde; col guasto è ROSSA in 92 s, due volte su due. L'unica riga rossa (`log/ponte-rosso.txt`, riga 97): `ERR  C24-y: messaggi in coda dell'utente fra gli arrivati, non quelli di altre chat: []`. Quindi oggi la prova lo VEDE. Riga separata in `ponte-fuori.jsonl` (non è contata nei totali qui sopra). Lo stesso esito era già in `esiti/m5-ponte.jsonl` (24/12 12:08).

## In più (non chiesto): i guasti sfuggiti e le altre prove

- `tools/cerca-regola.py`: i 4 sfuggiti a `test-cerca-regola` sono visti TUTTI E 4 da `test-nuova-regola` (`extra-cerca-regola.jsonl`). Nei totali qui sopra restano contati come sfuggiti.
- Per gli altri programmi con guasti sfuggiti: rimettere i guasti con le altre prove è «non provato». Le altre prove che li nominano (`grep` del nome del file):
  - .claude/hooks/controlla-nuova-sessione.py: nessuna
  - .claude/hooks/domanda_codice.py: nessuna
  - .claude/hooks/fermo-fable.py: test-giro-motore, test-piano
  - .claude/hooks/file-nuovi.py: test-quotepath
  - .claude/hooks/file-vecchi.py: nessuna
  - .claude/hooks/foto-chieste.py: test-giro-foto
  - .claude/hooks/giri-fermi.py: test-robot-kit
  - .claude/hooks/nastro-check.py: test-giro-pr, test-giro-uscita
  - .claude/hooks/numeri-doppi.py: test-giro-parallele, test-giro-pr
  - .claude/hooks/regole-prove.py: nessuna
  - .claude/hooks/riquadro-sessioni.py: test-controlli-rotti, test-giro-pannello, test-pubblicata
  - .claude/hooks/soglia-riassunto.py: test-controlli-rotti, test-kit-check
  - .claude/hooks/titolo-forma.py: test-controlli-rotti, test-fine-turno, test-giro-titoli, test-nome-main
  - .claude/hooks/turno-breve.py: nessuna
  - tools/confronta-foto.py: test-giro-foto
  - tools/gemello-token.py: test-pagella, test-registro, test-spreco-token
  - tools/giri-fermi.py: test-robot-kit
  - tools/numero-scheda.py: test-domanda
  - tools/prevolo.py: test-domanda
  - tools/registro.py: test-aiutanti, test-avvio-check, test-cambio-anno, test-cerca-chat, test-gemello-token, test-pagella, test-ponte-riassunto, test-scorta-registro
  - tools/scegli-giro.py: test-giro-pr
  - tools/titolo.py: test-domanda, test-giro-titoli, test-unisci-json
  - tools/unisci-json.py: test-avvio-check

## Differenze trovate rispetto al brief

- `avvio-check.py` non era «mai misurato»: negli esiti di prima ci sono 12 guasti (`esiti/b5-1…4.jsonl`, 12:13-12:15), 9 visti e 3 sfuggiti (righe 166, 702 e 724). Qui 4 guasti nuovi.
- La sua prova sana qui dura 29 s, non 131 s (perché: non provato).

