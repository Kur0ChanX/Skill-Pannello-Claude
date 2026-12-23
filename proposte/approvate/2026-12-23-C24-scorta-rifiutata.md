# C24 F1b: prima dell'uscita, corretto un difetto della correzione C21 («la scorta non arriva su GitHub») approvata con B446 (stesso Kit 125), trovato dalla rilettura indipendente.
# Una scorta rifiutata da GitHub per un file (troppo grande, o con una chiave) restava rifiutata per sempre anche dopo aver tolto il file, perché ogni scorta nuova si portava dietro quella rifiutata. Ora la catena riparte dall'ultima scorta arrivata: tolto il file, la scorta dopo arriva e l'avviso finisce. Mario, 23/12 16:12: correzioni dalla radice.
Sì di Mario 23/12/2026 15:47: «b 446 1»
- .claude/hooks/scorta.py
- tools/test-scorta-chiavi.py
- tools/test-giro-arrivi.py
