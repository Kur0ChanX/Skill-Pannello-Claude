# Compito 2 dell'aiutante fisso · le correzioni dei conflitti, con la prova (Kit 145) · 28/12/2026

Il tuo rapporto è stato controllato nel codice e tiene. Adesso prepara le correzioni nella tua copia (`scratchpad/aiutante-2/kit`), su un ramo locale `kit-145`. Niente invii, niente cambi in `/home/user/Skill-Pannello-Claude`.

## Metodo, per ogni punto
1. Prima la prova ROSSA: un caso nuovo nella prova che esiste già (`tools/test-<nome>.py`), lanciato sul codice di oggi: deve fallire per il motivo giusto.
2. Poi la correzione più piccola. Bilancio: righe tolte almeno quante quelle aggiunte, contando il codice e non le prove; dove non riesce, scrivi perché.
3. La stessa prova verde, più le prove dei file che importano quello toccato (`grep -ln`).
4. Un commit locale per punto, col numero del punto nel titolo.
Se la correzione ne rompe un'altra o serve più di una ventina di righe: fermati su quel punto, scrivi cosa hai capito, passa al prossimo.

## I punti, con la scelta già fatta
- **1 · push:** solo le parole di `.claude/skills/pr/SKILL.md:46` (push da solo nel suo comando, verifica in quello dopo). I divieti di `.claude/settings.json` NON si toccano.
- **2 · firma del diario:** non come nel rapporto (guardare sempre solo l'indice è troppo largo). Regola: se nell'indice c'è almeno un file e nessuno è fra quelli che le prove guardano, la firma passa e lo dice in una riga; se nell'indice c'è codice, o l'indice è vuoto (`git commit -a`), tutto come oggi. Prove: solo carte con codice cambiato fuori → passa; codice nell'indice → rifiuta come oggi; indice vuoto → come oggi.
- **3 · prevolo:** la tua, copiando la memoria del modo «da solo». Lancia anche `tools/test-prevolo.py`.
- **4 · titolo:** la tua.
- **5 · domanda:** `DOMAND[AE]` in `nota-turno.py`. Guarda se altri hook cercano solo il plurale.
- **6 · «Ora metti Opus»:** `fine-turno.py` lo tratta come una domanda che ferma la chat.
- **7 · testi della macchina:** un elenco solo, dove già sta il più completo; gli altri due lo leggono da lì. Attento agli hook lanciati da soli e in progetti dove l'altro file può mancare.
- **8 · ambiente:** togli il nome dello strumento dall'avviso di `kit-check.py`.
- **9 · «ATTENZIONE … tu niente»:** se la chat non deve fare niente, l'avviso all'avvio non serve. Trova da dove nasce e chi lo usa; toglilo se non lo legge nessuno, sennò dimmi chi.
- **10 · «da solo» propone un lavoro di un'altra chat (03:56):** solo la CAUSA, provata; correzione proposta, non fatta.

## Limiti
Al massimo 90 chiamate, ogni comando con `timeout 120`, mai `tools/tutte-le-prove.py` né `tools/test-giro-*.py` (il giro intero lo faccio io). Nessuna regola nuova, nessun hook nuovo.

## Consegna
`scratchpad/aiutante-2/kit-145.patch` (`git diff b175ca41..kit-145`) e `scratchpad/aiutante-2/rapporto-kit-145.md`, al massimo 60 righe: per ogni punto · file · prova rossa (cosa diceva) · prova verde · righe tolte e aggiunte · rischio. In fondo: cosa non hai provato. A me 5 righe.
