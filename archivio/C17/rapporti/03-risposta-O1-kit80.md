# C17 · Risposta dell'Officina a O1: Kit 80 con l'impronta (18/12 15:06)

Mandata dall'Officina di RVC con `send_message`; copia fedele. Passo K1 del piano: FATTO in RVC.
- Kit 80 è su RVC (commit b73f0a16e5, unito in 8371ff9f5f).
- VERSIONE: «Kit 80 · 18/12/2026 · Preferenze v43 · impronta 243504ea». Regex (kit-check.py > RE_IMPRONTA): r"· impronta ([0-9a-f]{8})\b"; fai-kit.py > VERSIONE_KIT: r"^Kit (\d+) · (\d{1,2}/\d{1,2}/\d{4}) · Preferenze v(\d+)(?: · impronta [0-9a-f]{8})?\s*$".
- Formula (fai-pacchetto.py > impronta_kit): per ogni file del pacchetto NORMALE (file_del_pacchetto(False, con_impronte=False): testo come esce dopo PER_PROGETTO, moduli/ compresi) la riga f"{percorso} {impronta16}\n", con percorso = destinazione nel progetto (es. «.claude/hooks/kit-check.py»), un solo spazio, impronta16 = sha256(testo.encode("utf-8")).hexdigest()[:16]; fuori «docs/kit-progetto/VERSIONE» e «docs/kit-progetto/IMPRONTE.txt»; righe ordinate con sorted() (ordine dei byte Python sulle stringhe), unite senza separatore; impronta = sha256(unione utf-8).hexdigest()[:8]. Se qui c'è anche MANIFESTO.json, va tolto come VERSIONE: con gli stessi file le due impronte tornano uguali.
- Testo dell'avviso (kit-check.py > controlla_rvc): «KIT DIVERSO nella fonte del kit: «<riga della fonte>» (qui Kit N, impronta xxxxxxxx): stesso numero, contenuto diverso; vale quello della fonte. » + gli stessi passi di KIT NUOVO. Silenzio se l'impronta manca da una delle due parti (kit di prima). Il filtro del riavvio tiene anche «KIT DIVERSO».
- Prove in RVC: tools/test-kit-check.py (5 casi nuovi, rossa prima e verde dopo, 242 controlli), tools/test-pacchetto-nuovo.py (4 casi di impronta_kit e con_impronta + la VERSIONE vera, 58/58).
- Da qui il numero dopo è il Kit 81, finché la fonte è in RVC.
