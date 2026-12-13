# 14 · Sforzo: banco di prova sui messaggi veri di Mario

STATO: BOZZA (ripresa dopo un aiutante fermato dal limite). Qui sotto solo ciò che è già misurato; matrice e trovate arrivano nell'aggiornamento.

Cartella delle misure: `/tmp/claude-0/s/232122482971/scratchpad/c6/14-sforzo-banco/` (sotto: `$B`).

## 1. Misure già fatte

| Cosa | Numero | Comando |
|---|---|---|
| Righe del registro della chat | 4439 (12/12 08:36 → 13/12 07:07) | `python3 -I $B/00_struttura.py` |
| Record `assistant` | 899 | idem |
| Esiti di strumenti (record `user` non di Mario) | 481 | `python3 -I $B/01_user.py` |
| Voci in `docs/MESSAGGI-MARIO.md` | 40 (3 della chat w2Hs, 37 della 8Y5h) | `python3 -I $B/05_archivi.py` |
| Voci in `archivio/messaggi-mario/2026-12.md` | 52 (15 w2Hs, 37 8Y5h) | idem |
| Prove della mod nella copia | 43 verdi, 0 rosse | `cd $B/sforzo && timeout 300 claude plugin test .` |
| Riassunti automatici nel registro | 4, tutti a ~300k token | `python3 -I $B/02_effort.py` |

## 2-4. Da scrivere
Insieme d'oro, matrice scelto/giusto, sbagli gravi e cambi provati: in corso.
