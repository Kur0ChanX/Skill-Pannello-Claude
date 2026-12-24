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

## Dopo le prove nuove (24/12 12:20, patch 67)
Prima dei 22: 2 già visti col Kit 127 (`uguali`, merge a metà). Con la patch 67 ne vedono altri 9 (l'ultimo, `rosse.txt`, solo provato verde: manca rimetterci il guasto).
Restano 11, lasciati apposta: 6 senza effetto (stesso risultato col guasto: kit-push 161 e 106, scarica-kit 126, pulisci-scorte 175 e 122, cancello-fatto 199); 3 solo di aspetto (kit-push 136, installa-kit 627, pulisci-scorte 318); 2 casi limite senza danno visto (kit-push 127: ramo staccato; scarica-kit 68: git che risponde vuoto).
