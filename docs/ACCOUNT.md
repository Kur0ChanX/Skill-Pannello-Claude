# Account del progetto

Rubrica: un servizio per riga. Mai password né chiavi: le chiavi per un sito col modulo sicuro (`request_credential`), mai nelle variabili dell'ambiente (REGOLE «Prova o non è successo»); le password restano nel servizio.

| Servizio | Account | A cosa serve | Dove si cambia |
|---|---|---|---|

## Fuori dal progetto
Ogni cosa aggiunta a un account, un computer, un ambiente nel cloud o un altro servizio: una riga, scritta quando la si mette (skill `nuova-funzione`, riga «Si toglie in un colpo»).

| Cosa | Dove (un posto solo) | Come si toglie | Provato il |
|---|---|---|---|
| Guardia dell'ambiente: `~/.claude/guardia-sempre.sh` e la sua riga in `~/.claude/settings.json` | Script d'avvio di ogni ambiente nel cloud | Mario toglie quelle righe dallo script; una chat accesa la tiene finché non riparte | Mai tolta: è in uso |
| Kit pubblico | Repo `Kur0ChanX/kit-ynoy`: lo scrive `manda-kit.yml` col segreto `KIT_PUBBLICO_TOKEN` | Si spegne `manda-kit.yml`; repo e segreto li toglie Mario su GitHub | Mai tolto: è in uso |
| Pagine «Il kit» e «Stato Avanzamento Progetti» | Artifact dell'account di Mario | `delete_artifact`, con la sua conferma | Mai tolte: sono in uso |
| Chiave vecchia per `raw.githubusercontent.com` | Ambiente Disneyland, «Network secrets» | Solo Mario, a mano (B488) | Aspetta Mario |
| Pannello «Sessioni» (tolto) | Era in quattro posti: account, kit, script d'avvio di RVC, chat aperte | I primi tre sono puliti; le chat di RVC col kit nuovo; il portatile da guardare (B506) | 25 e 26/12 |
