# Aiutanti corti e leggeri: misura (14/12/2026)

Fonte: 50 registri in `/root/.claude/projects/-home-user-Skill-Pannello-Claude/65300bd8-ec0a-5656-80c6-f50dc6138a2e/subagents` ; prezzi da `tools/gemello-token.py` (`PREZZI`, `costo`). Ore italiane = UTC+1. Passo = chiamata assistant unica per `message.id`. F = contesto della prima chiamata (input+scrittura+lettura cache). g = pendenza della retta contesto/passo. «Letti» = somma delle letture di cache. h = passi prima della prima azione produttiva (Write/Edit o Bash non di sola lettura). Errori e «propri script» sono stime a regole (vedi Come rifare).

## Tabella per aiutante

| id | tipo | motore | inizio IT | N | F | ctx max | g | letti | scritti | uscita | $ | h | err | script reg. | letture rip. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| a503cc | general-purpose | opus | 12/12 14:15 | 9 | 52892 | 165924 | 14145 | 814114 | 165922 | 12203 | 1.24 | 4 | 3 | 0 | 0 |
| a9d368 | general-purpose | opus | 12/12 14:21 | 18 | 52934 | 220927 | 10237 | 2658774 | 220925 | 30232 | 2.24 | 3 | 1 | 0 | 0 |
| a2a9f3 | general-purpose | opus | 12/12 14:21 | 17 | 52832 | 187025 | 7512 | 1644771 | 187023 | 17923 | 1.62 | 2 | 0 | 0 | 0 |
| aa7a51 | general-purpose | fable | 13/12 09:13 | 10 | 55068 | 114582 | 7146 | 809058 | 114580 | 30745 | 2.54 | 0 | 0 | 0 | 6 |
| a970b2 | general-purpose | fable | 13/12 09:19 | 13 | 53366 | 116615 | 5564 | 1130362 | 80416 | 28444 | 2.17 | 0 | 0 | 2 | 0 |
| a80d07 | general-purpose | sonnet | 13/12 09:31 | 20 | 53068 | 113735 | 3021 | 1598208 | 113733 | 22612 | 0.67 | 0 | 0 | 3 | 0 |
| a2f20e | general-purpose | sonnet | 13/12 09:31 | 13 | 53068 | 116069 | 4841 | 1004573 | 116067 | 30592 | 0.70 | 0 | 1 | 1 | 0 |
| aa0194 | general-purpose | sonnet | 13/12 09:38 | 13 | 53028 | 114389 | 5426 | 1051772 | 78190 | 21787 | 0.52 | 0 | 1 | 0 | 0 |
| a79171 | general-purpose | sonnet | 13/12 09:38 | 10 | 53024 | 86643 | 3394 | 648321 | 50444 | 13239 | 0.32 | 0 | 0 | 2 | 0 |
| a64d84 | general-purpose | fable | 13/12 13:23 | 15 | 53113 | 131834 | 6027 | 1292749 | 131832 | 35696 | 3.00 | 1 | 1 | 3 | 0 |
| afe067 | general-purpose | fable | 13/12 13:23 | 14 | 53107 | 127232 | 6276 | 1186441 | 127230 | 36121 | 2.95 | 1 | 0 | 1 | 0 |
| ad40a2 | general-purpose | fable | 13/12 13:23 | 19 | 53074 | 117643 | 3287 | 1493508 | 117641 | 27022 | 2.56 | 0 | 1 | 0 | 0 |
| a0f3de | general-purpose | fable | 13/12 13:23 | 17 | 52958 | 116221 | 3929 | 1284662 | 116219 | 37065 | 2.90 | 1 | 0 | 9 | 0 |
| a48dde | general-purpose | fable | 13/12 13:23 | 14 | 52958 | 121880 | 5568 | 1082700 | 121878 | 36782 | 2.91 | 2 | 2 | 9 | 0 |
| aec133 | general-purpose | fable | 13/12 13:23 | 18 | 53060 | 146123 | 5271 | 1658596 | 146121 | 28018 | 2.91 | 1 | 0 | 0 | 0 |
| a93c17 | general-purpose | fable | 13/12 13:23 | 13 | 52984 | 124276 | 6335 | 1051805 | 124274 | 31844 | 2.73 | 1 | 0 | 5 | 0 |
| ad9b78 | general-purpose | fable | 13/12 13:23 | 15 | 53206 | 123950 | 5359 | 1255826 | 123948 | 29381 | 2.67 | 0 | 1 | 1 | 0 |
| a8b162 | general-purpose | fable | 13/12 13:23 | 10 | 53183 | 129037 | 9242 | 728722 | 194161 | 27868 | 3.20 | 0 | 1 | 0 | 0 |
| ac4755 | general-purpose | fable | 13/12 13:23 | 21 | 53075 | 146572 | 4942 | 1921967 | 146570 | 44407 | 3.63 | 4 | 1 | 0 | 0 |
| a71b7e | general-purpose | fable | 13/12 13:23 | 16 | 53003 | 113822 | 4153 | 1206971 | 113820 | 25519 | 2.40 | 1 | 0 | 0 | 2 |
| a99f75 | general-purpose | fable | 13/12 13:23 | 11 | 53000 | 107903 | 5901 | 820155 | 107901 | 20783 | 2.07 | 1 | 0 | 2 | 0 |
| a57a32 | general-purpose | fable | 13/12 13:23 | 10 | 52983 | 119409 | 7865 | 804036 | 83210 | 31164 | 2.24 | 0 | 1 | 6 | 0 |
| ac2561 | cercatore | sonnet | 14/12 08:12 | 2 | 28884 | 31314 | 2430 | 28882 | 31312 | 501 | 0.09 | 0 | 0 | 0 | 0 |
| aefc75 | analista | opus | 14/12 09:05 | 77 | 36448 | 272233 | 2464 | 14319236 | 272231 | 69176 | 5.61 | 7 | 3 | 3 | 0 |
| aace84 | analista | opus | 14/12 09:05 | 63 | 36320 | 299948 | 1898 | 11082626 | 347629 | 51026 | 4.98 | 1 | 4 | 12 | 3 |
| aa71c0 | cercatore | sonnet | 14/12 09:05 | 14 | 28100 | 156497 | 9003 | 1077551 | 156495 | 20828 | 0.71 | 0 | 1 | 0 | 0 |
| aa57d7 | cercatore | sonnet | 14/12 09:05 | 18 | 28182 | 88727 | 3637 | 1031207 | 88725 | 22569 | 0.55 | 0 | 0 | 7 | 0 |
| a6e7a9 | analista | opus | 14/12 09:16 | 60 | 36749 | 210353 | 2570 | 7627252 | 190941 | 66513 | 3.81 | 0 | 0 | 6 | 0 |
| a68a47 | analista | opus | 14/12 09:17 | 50 | 36769 | 202618 | 3049 | 6119293 | 183206 | 66663 | 3.47 | 0 | 1 | 6 | 0 |
| a7ed52 | analista | opus | 14/12 14:20 | 58 | 36707 | 234141 | 2769 | 9139887 | 234139 | 63864 | 4.28 | 0 | 1 | 20 | 0 |
| a85ebf | analista | opus | 14/12 14:20 | 49 | 36832 | 201276 | 3657 | 6076168 | 201274 | 108162 | 4.39 | 0 | 1 | 18 | 0 |
| a0e56f | analista | opus | 14/12 14:31 | 117 | 36506 | 279127 | 2122 | 20899309 | 259715 | 91952 | 7.32 | 0 | 3 | 18 | 4 |
| adbd38 | analista | opus | 14/12 14:37 | 75 | 35908 | 197302 | 2057 | 9371329 | 177890 | 69454 | 4.15 | 0 | 2 | 3 | 0 |
| a7a90a | analista | opus | 14/12 14:50 | 88 | 36082 | 282900 | 2448 | 16621338 | 263488 | 97448 | 6.59 | 0 | 4 | 7 | 0 |
| a3a02b | cercatore | sonnet | 14/12 14:50 | 12 | 27437 | 50051 | 2081 | 435984 | 50049 | 7806 | 0.25 | 0 | 0 | 3 | 0 |
| a483bc | analista | opus | 14/12 15:03 | 69 | 35943 | 206713 | 2456 | 8889469 | 187301 | 90861 | 4.53 | 0 | 2 | 16 | 0 |
| a82356 | analista | opus | 14/12 15:07 | 91 | 36007 | 230166 | 1851 | 12926582 | 210754 | 65788 | 4.96 | 5 | 1 | 0 | 0 |
| aa8a6b | analista | opus | 14/12 15:22 | 32 | 35153 | 147442 | 3316 | 3150098 | 128030 | 43970 | 2.15 | 1 | 0 | 5 | 0 |
| a0abf9 | analista | opus | 14/12 15:22 | 30 | 35248 | 154201 | 4017 | 2942138 | 134789 | 37652 | 2.02 | 1 | 0 | 0 | 0 |
| acc570 | analista | opus | 14/12 15:22 | 76 | 35248 | 195550 | 1829 | 9596150 | 176138 | 50555 | 3.81 | 1 | 1 | 4 | 1 |
| a58ce3 | analista | opus | 14/12 15:32 | 104 | 36654 | 225256 | 1771 | 15034171 | 206522 | 63911 | 5.32 | 0 | 3 | 1 | 0 |
| a7b597 | analista | opus | 14/12 15:47 | 48 | 28286 | 159660 | 2685 | 5038680 | 140926 | 72759 | 3.17 | 0 | 1 | 6 | 0 |
| aa4541 | analista | opus | 14/12 16:17 | 31 | 28645 | 121180 | 2858 | 2614725 | 121178 | 39497 | 1.92 | 2 | 1 | 19 | 0 |
| a5dde6 | analista | opus | 14/12 18:39 | 175 | 30000 | 297053 | 647 | 25938339 | 381597 | 147346 | 10.04 | 0 | 4 | 55 | 3 |
| ac8ddc | analista | opus | 14/12 18:39 | 71 | 29574 | 158213 | 1627 | 6371051 | 314791 | 50680 | 3.86 | 0 | 5 | 0 | 0 |
| a2be1f | analista | opus | 14/12 18:51 | 64 | 29627 | 220269 | 2865 | 8648200 | 200368 | 74950 | 4.23 | 0 | 2 | 10 | 0 |
| acfc79 | cercatore | sonnet | 14/12 19:13 | 15 | 29272 | 88220 | 4481 | 806262 | 88218 | 7840 | 0.38 | 0 | 0 | 0 | 0 |
| a3cfbd | cercatore | sonnet | 14/12 19:13 | 5 | 28972 | 38146 | 2348 | 131525 | 38144 | 11215 | 0.22 | 0 | 0 | 3 | 0 |
| a2a371 | cercatore | sonnet | 14/12 19:13 | 6 | 28868 | 55955 | 6106 | 207857 | 55953 | 11048 | 0.27 | 0 | 0 | 4 | 0 |
| aaf5b8 | cercatore | sonnet | 14/12 19:13 | 7 | 29366 | 52138 | 3693 | 234587 | 52136 | 10829 | 0.26 | 0 | 0 | 2 | 0 |

Totale: N=1823 passi, $141.52, letti 233.5 M, script sul registro 272 passi, errori 54, letture ripetute 19.

## Mediane per tipo e motore

| tipo | motore | quanti | N | F | g | h | $ | $/passo | err | script reg. | rip. |
|---|---|---|---|---|---|---|---|---|---|---|---|
| analista | opus | 20 | 66 | 35975 | 2460 | 0 | 4.25 | 0.066 | 2 | 6 | 0 |
| cercatore | sonnet | 8 | 10 | 28876 | 3665 | 0 | 0.27 | 0.040 | 0 | 2 | 0 |
| general-purpose | fable | 15 | 14 | 53074 | 5568 | 1 | 2.73 | 0.189 | 0 | 1 | 0 |
| general-purpose | opus | 3 | 17 | 52892 | 10237 | 3 | 1.62 | 0.125 | 1 | 0 | 0 |
| general-purpose | sonnet | 4 | 13 | 53048 | 4117 | 0 | 0.59 | 0.037 | 0 | 2 | 0 |

## Costo medio per passo secondo la lunghezza (tutti)

| fascia N | quanti | $/passo | passi |
|---|---|---|---|
| 0-20 | 29 | 0.126 | 374 |
| 21-40 | 4 | 0.085 | 114 |
| 41-80 | 12 | 0.066 | 760 |
| 81-150 | 4 | 0.060 | 400 |
| 151-9999 | 1 | 0.057 | 175 |

## Simulazione (MODELLO: qualità del lavoro e costo di coordinare k aiutanti NON misurati)

Aiutanti con N>40; h̄ = mediana di h = 0.0. k=ceil(N/(n-h̄)). Letti simulati = k·[n·F + g·n²/2]. Costo simulato = letti·prezzo lettura + k·(F+g·n)·(prezzo scrittura-lettura) + uscita reale·prezzo uscita (stesso motore; uscita invariata). Il «modello reale» applica la stessa formula con k=1, n=N, così il confronto è alla pari; $ misurato a parte.

| id | tipo | motore | N | F | g | letti veri | letti modello k=1 | $ misurato | $ modello k=1 | n=20 k, $ (F), $ (F-11k) | n=30 k, $ (F), $ (F-11k) | n=45 k, $ (F), $ (F-11k) | n=60 k, $ (F), $ (F-11k) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| aefc75 | analista | opus | 77 | 36448 | 2464 | 14.3M | 10.1M | 5.61 | 4.49 | 4, 4.01, 3.62 | 3, 4.29, 3.94 | 2, 4.45, 4.15 | 2, 5.80, 5.43 |
| aace84 | analista | opus | 63 | 36320 | 1898 | 11.1M | 6.1M | 4.98 | 2.98 | 4, 3.33, 2.94 | 3, 3.53, 3.17 | 2, 3.61, 3.31 | 2, 4.70, 4.33 |
| a6e7a9 | analista | opus | 60 | 36749 | 2570 | 7.6M | 6.8M | 3.81 | 3.61 | 3, 3.35, 3.06 | 2, 3.33, 3.09 | 2, 4.50, 4.19 | 1, 3.61, 3.43 |
| a68a47 | analista | opus | 50 | 36769 | 3049 | 6.1M | 5.7M | 3.47 | 3.37 | 3, 3.55, 3.26 | 2, 3.55, 3.32 | 2, 4.90, 4.60 | 1, 3.93, 3.74 |
| a7ed52 | analista | opus | 58 | 36707 | 2769 | 9.1M | 6.8M | 4.28 | 3.58 | 3, 3.38, 3.09 | 2, 3.37, 3.13 | 2, 4.61, 4.30 | 1, 3.69, 3.50 |
| a85ebf | analista | opus | 49 | 36832 | 3657 | 6.1M | 6.2M | 4.39 | 4.44 | 3, 4.63, 4.34 | 2, 4.67, 4.43 | 2, 6.24, 5.94 | 1, 5.15, 4.97 |
| a0e56f | analista | opus | 117 | 36506 | 2122 | 20.9M | 18.8M | 7.32 | 6.96 | 6, 5.50, 4.92 | 4, 5.40, 4.93 | 3, 6.01, 5.56 | 2, 5.82, 5.45 |
| adbd38 | analista | opus | 75 | 35908 | 2057 | 9.4M | 8.5M | 4.15 | 4.00 | 4, 3.77, 3.38 | 3, 4.00, 3.64 | 2, 4.10, 3.80 | 2, 5.26, 4.89 |
| a7a90a | analista | opus | 88 | 36082 | 2448 | 16.6M | 12.7M | 6.59 | 5.69 | 5, 5.20, 4.72 | 3, 4.84, 4.48 | 2, 4.99, 4.69 | 2, 6.33, 5.96 |
| a483bc | analista | opus | 69 | 35943 | 2456 | 8.9M | 8.3M | 4.53 | 4.47 | 4, 4.42, 4.03 | 3, 4.71, 4.35 | 2, 4.86, 4.56 | 2, 6.21, 5.84 |
| a82356 | analista | opus | 91 | 36007 | 1851 | 12.9M | 10.9M | 4.96 | 4.48 | 5, 4.16, 3.67 | 4, 4.60, 4.13 | 3, 5.13, 4.67 | 2, 4.92, 4.55 |
| acc570 | analista | opus | 76 | 35248 | 1829 | 9.6M | 8.0M | 3.81 | 3.44 | 4, 3.25, 2.86 | 3, 3.44, 3.08 | 2, 3.52, 3.21 | 2, 4.57, 4.20 |
| a58ce3 | analista | opus | 104 | 36654 | 1771 | 15.0M | 13.4M | 5.32 | 5.02 | 6, 4.66, 4.08 | 4, 4.52, 4.04 | 3, 5.02, 4.56 | 2, 4.81, 4.44 |
| a7b597 | analista | opus | 48 | 28286 | 2685 | 5.0M | 4.5M | 3.17 | 3.10 | 3, 3.30, 3.01 | 2, 3.32, 3.09 | 2, 4.48, 4.18 | 1, 3.67, 3.49 |
| a5dde6 | analista | opus | 175 | 30000 | 647 | 25.9M | 15.2M | 10.04 | 6.67 | 9, 6.11, 5.24 | 6, 5.80, 5.09 | 4, 5.69, 5.08 | 3, 5.72, 5.16 |
| ac8ddc | analista | opus | 71 | 29574 | 1627 | 6.4M | 6.2M | 3.86 | 2.95 | 4, 2.94, 2.55 | 3, 3.11, 2.76 | 2, 3.19, 2.89 | 2, 4.12, 3.75 |
| a2be1f | analista | opus | 64 | 29627 | 2865 | 8.6M | 7.8M | 4.23 | 4.07 | 4, 4.10, 3.71 | 3, 4.47, 4.11 | 2, 4.71, 4.41 | 2, 6.21, 5.84 |

### Totali per giorno (solo aiutanti N>40; gli altri restano uguali)

| giorno | aiutanti N>40 | $ misurato | $ modello k=1 | n=20 F / F-11k | n=30 F / F-11k | n=45 F / F-11k | n=60 F / F-11k | forbice vs modello k=1 | forbice vs misurato |
|---|---|---|---|---|---|---|---|---|
| 12/12 | 0 | - | - | - | - | - | - | - | - |
| 13/12 | 0 | - | - | - | - | - | - | - | - |
| 14/12 | 17 | 84.52 | 73.32 | 69.65 / 62.48 | 70.95 / 64.77 | 80.02 / 74.10 | 84.51 / 78.96 | da -15% a 15% | da 0% a 26% |

Tutti i giorni: $ misurato 84.52 (tutti gli aiutanti 141.52); modello k=1 73.32; simulati da 62.48 a 84.51 (risparmio -15%-15% del modello).

## Controllo modifica disallowedTools (19:11 IT del 14/12 (commit 76af175 alle 18:11:30 UTC))

| tipo | motore | F prima: n, mediana (min-max) | F dopo: n, mediana (min-max) | differenza mediane |
|---|---|---|---|---|
| cercatore | sonnet | 4, 28141 (27437-28884) | 4, 29122 (28868-29366) | +981 |

Aiutanti partiti dalle 19:11 IT: acfc79 cercatore sonnet F=29272, a3cfbd cercatore sonnet F=28972, a2a371 cercatore sonnet F=28868, aaf5b8 cercatore sonnet F=29366

Nota: l'ora vera della modifica e' il commit 76af175 (14/12 19:11:30 IT), non 19:15. Dopo quell'ora non c'e' nessun analista; solo i cercatori delle 19:13 (tra loro il mio registro, il file indica il brief). Gli analisti partiti prima delle 19:11 hanno gia' F piu' bassa dalle 15:47 (28-30k contro 36k): la discesa non viene da questa riga.
Strumenti `mcp__claude-code-remote__*` nel mio elenco: SI (ci sono ancora: add_repo, create_session, send_message, ...), anche se `cercatore.md` ha la riga (vedi sotto). F = 28.9k nei cercatori delle 19:13 contro 28.1k prima: nessuna discesa.

## Come rifare
`python3 -I /tmp/claude-0/s/232122482971/scratchpad/c9/aiutanti/misura.py` (rilegge i registri e riscrive questo file). Errori = tool_result con is_error, Traceback, SyntaxError o "Exit code" diverso da 0. Script sul registro = passi Bash con python/jq o Write/Edit di .py che nominano `.jsonl` (stima larga: include anche letture legittime). Letture ripetute = Read o cat/head/tail/sed -n dello stesso percorso.
