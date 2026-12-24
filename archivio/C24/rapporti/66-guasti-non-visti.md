# C24-y · Guasti messi apposta che le prove non vedono · 24/12

Misura su `pac-q` prima di 94fa4dc0: 104 messi, 82 visti. Righe riferite a quel commit.

| Programma | Riga | Guasto | Riga originale |
|---|---|---|---|
| .claude/hooks/kit-aggiorna.py | 367 | condizione rovesciata | `self.righe` |
| .claude/hooks/kit-aggiorna.py | 81 | risposta vuota | `return os.path.lexists(a) == os.path.lexists(b)` |
| .claude/hooks/kit-push.py | 161 | passo saltato | `sys.exit(0)` |
| .claude/hooks/kit-push.py | 136 | confronto rovesciato | `len(rossi) > 3` |
| .claude/hooks/kit-push.py | 106 | risposta vuota | `return []` |
| .claude/hooks/kit-push.py | 127 | e/o scambiati | `ramo and ramo != 'HEAD'` |
| .claude/hooks/kit-push.py | 91 | condizione rovesciata | `os.path.isfile(indice)` |
| tools/scarica-kit.py | 81 | e/o scambiati | `not os.path.isdir(cartella) or os.listdir(cartella)` |
| tools/scarica-kit.py | 126 | passo saltato | `os.rmdir(cartella)` |
| tools/scarica-kit.py | 68 | condizione rovesciata | `r.returncode == 0 and r.stdout.strip()` |
| tools/scarica-kit.py | 128 | passo saltato | `print(f"Scaricato il Kit {p['numero']} (commit {base[:12]}): {len(presi) - 3} file cambiati in {cartella}")` |
| tools/scarica-kit.py | 68 | e/o scambiati | `r.returncode == 0 and r.stdout.strip()` |
| tools/scarica-kit.py | 86 | passo saltato | `print(NON_PRONTO)` |
| tools/pulisci-scorte.py | 175 | e/o scambiati | `rc == 0 and gitdir` |
| tools/pulisci-scorte.py | 198 | confronto rovesciato | `rifiutati >= 3` |
| tools/pulisci-scorte.py | 294 | condizione rovesciata | `len(tenute) > 10 and not a.elenco` |
| tools/pulisci-scorte.py | 122 | condizione rovesciata | `unite` |
| tools/installa-kit.py | 665 | e/o scambiati | `len(argv) >= 3 and argv[1] == "--perche"` |
| tools/installa-kit.py | 627 | e/o scambiati | `str(e) or type(e).__name__` |
| .claude/hooks/cancello-fatto.py | 199 | e/o scambiati | `b.get('type') == 'text' and b.get('text', '').strip()` |
| .claude/hooks/guardia.py | 127 | confronto rovesciato | `r.returncode == 0` |
| .claude/hooks/scorta.py | 116 | condizione rovesciata | `len(celle) < 5` |

## Dopo le prove nuove (24/12 12:20, patch 70)
Prima dei 22: 2 già visti col Kit 127 (`uguali`, merge a metà). Con la patch 70 ne vedono altri 9 (l'ultimo, `rosse.txt`, solo provato verde: manca rimetterci il guasto).
Restano 11, lasciati apposta: 6 senza effetto (stesso risultato col guasto: kit-push 161 e 106, scarica-kit 126, pulisci-scorte 175 e 122, cancello-fatto 199); 3 solo di aspetto (kit-push 136, installa-kit 627, pulisci-scorte 318); 2 casi limite senza danno visto (kit-push 127: ramo staccato; scarica-kit 68: git che risponde vuoto).

## Gruppi 2 e 3 (24/12, finiti alle 12:28): 194 guasti, 158 visti subito
| Programma | Riga | Guasto | Pezzo | Ora |
|---|---|---|---|---|
| tools/richieste.py | 254 | e/o scambiati | `nuovo and esito == 'fatta'` | lasciato |
| tools/richieste.py | 419 | e/o scambiati | `r.startswith(inizio) and not rel.endswith('/' + nome)` | fermato (patch 70) |
| tools/richieste.py | 445 | condizione rovesciata | `resto` | fermato (patch 70) |
| .claude/hooks/promesse.py | 307 | passo saltato | `s.loader.exec_module(m)` | lasciato |
| .claude/hooks/promesse.py | 308 | e/o scambiati | `dati.get('session_id') or ''` | lasciato |
| tools/lavoro.py | 175 | confronto rovesciato | `'PUNTO ESATTO' in r` | lasciato |
| tools/lavoro.py | 289 | passo saltato | `esci('qui non c\'è un repo git')` | lasciato |
| tools/lavoro.py | 319 | confronto rovesciato | `n == "1"` | lasciato |
| tools/archivio-messaggi.py | 211 | condizione rovesciata | `cresciute` | lasciato |
| tools/archivio-messaggi.py | 127 | confronto rovesciato | `m is not None` | fermato (patch 70) |
| tools/archivio-messaggi.py | 174 | passo saltato | `file_della_storia()` | lasciato |
| tools/fine-turno.py | 277 | e/o scambiati | `detti or lavora` | lasciato |
| .claude/hooks/domande-chiare.py | 623 | passo saltato | `g.write(f'{os.path.basename(__file__)} · {type(guasto).__name__}: {guasto}\n')` | lasciato |
| .claude/hooks/uscite-corte.py | 51 | e/o scambiati | `len(testi) != 1 or len(blocchi) != 1` | lasciato |
| .claude/hooks/notifiche-lette.py | 29 | e/o scambiati | `not m or "scheduled trigger" not in m.group(1)` | fermato (patch 70) |
| .claude/hooks/notifiche-lette.py | 46 | e/o scambiati | `STRUMENTO in riga and '"tool_use"' in riga and '"assistant"' in riga` | lasciato |
| .claude/hooks/nota-turno.py | 108 | condizione rovesciata | `isinstance(c, str)` | lasciato |
| .claude/hooks/nota-turno.py | 67 | condizione rovesciata | `len(corto) <= LUNGA` | lasciato |
| .claude/hooks/nota-turno.py | 93 | passo saltato | `f.seek(max(0, os.path.getsize(registro) - CODA))` | lasciato |
| tools/riproponi.py | 275 | confronto rovesciato | `numero(r).lstrip('B') in re.findall(r'\d+', arg.solo)` | fermato (patch 70) |
| tools/riproponi.py | 105 | condizione rovesciata | `ruolo == 'importante'` | fermato (patch 70) |
| .claude/hooks/lingua-check.py | 88 | e/o scambiati | `not isinstance(finale, str) or not finale.strip()` | lasciato |
| .claude/hooks/lingua-check.py | 108 | passo saltato | `sys.exit(0)` | lasciato |
| .claude/hooks/lingua-check.py | 93 | e/o scambiati | `dati.get('session_id') or ''` | lasciato |
| .claude/hooks/aiutanti.py | 115 | passo saltato | `g.write(f'{os.path.basename(__file__)} · {type(guasto).__name__}: {guasto}\n')` | lasciato |
| .claude/hooks/aiutanti.py | 70 | e/o scambiati | `i.get('description') or ''` | lasciato |
| .claude/hooks/aiutanti.py | 76 | e/o scambiati | `tipo or "?"` | lasciato |
| tools/domanda.py | 284 | risposta vuota | `return 0 if r.returncode == 0 and nuovo else 1` | lasciato |
| tools/cerca-chat.py | 846 | passo saltato | `visti.add(pezzo)` | lasciato |
| tools/cerca-chat.py | 739 | condizione rovesciata | `k in ('Mario', 'io') or k.startswith('chiamata ')` | lasciato |
| tools/cerca-chat.py | 68 | condizione rovesciata | `contenuto['type'] == 'image'` | lasciato |
| tools/cerca-chat.py | 594 | condizione rovesciata | `cmd[j] == '\\'` | lasciato |
| tools/cerca-chat.py | 581 | e/o scambiati | `c == '<' and not cmd.startswith('<<<', i)` | lasciato |
| .claude/hooks/kit-check.py | 120 | condizione rovesciata | `len(altri) > 1` | lasciato |
| .claude/hooks/kit-check.py | 120 | confronto rovesciato | `len(altri) > 1` | lasciato |
| .claude/hooks/kit-check.py | 213 | condizione rovesciata | `os.path.isfile(os.path.join(base, "casa", "elenco.txt"))` | fermato (patch 70) |

## Gruppo 4 (24/12, finito alle 12:34): 47 guasti, 35 visti subito
| Programma | Riga | Guasto | Pezzo | Ora |
|---|---|---|---|---|
| .claude/hooks/da-solo.py | 227 | e/o scambiati | `not q or q[1] < da or not ('"user"' in r or '"assistant"' in r or "queued_command" in r)` | lasciato |
| .claude/hooks/da-solo.py | 718 | passo saltato | `strumenti.append(nome)` | lasciato |
| .claude/hooks/da-solo.py | 408 | risposta vuota | `return bool(r)` | lasciato |
| .claude/hooks/da-solo.py | 415 | e/o scambiati | `s and acceso(s, adesso()) and not s.get("in_attesa")` | lasciato |
| tools/classe-cambio.py | 158 | passo saltato | `r.pop()` | lasciato |
| tools/classe-cambio.py | 438 | condizione rovesciata | `dettaglio` | lasciato |
| tools/pubblica-kit.py | 303 | e/o scambiati | `resto[0] == '--da' and len(resto) > 1` | lasciato |
| tools/pubblica-kit.py | 183 | risposta vuota | `return f'ferma: manifesto: {motivo.strip()[:200]}', 1` | lasciato |
| .claude/hooks/spreco-token.py | 897 | confronto rovesciato | `'avvio pesante' in str(a)` | lasciato |
| .claude/hooks/spreco-token.py | 924 | e/o scambiati | `sum(len(sessioni.get((acc, d)) or ()) for d in giorni if d < ieri) or len(prima)` | lasciato |
| .claude/hooks/spreco-token.py | 146 | passo saltato | `f.seek(max(0, os.path.getsize(percorso) - 4_000_000))` | lasciato |
| .claude/hooks/ponte-riassunto.py | 862 | e/o scambiati | `r['attachment'].get('prompt') or ''` | prova nuova (patch 70), guasto da rimettere |

**Totale dei quattro gruppi**: 345 guasti messi, 275 visti subito, 70 sfuggiti; di questi 18 ora fermati e 1 con la prova nuova da confermare. `avvio-check.py` mai misurato coi guasti (prove da 131 s).
