# Ultima risposta di Claude (29/12/2026 14:12 ora italiana)

**A cosa serve la 470:** impedisce che una chat scriva per sbaglio sul **ramo principale** di questo progetto (`main`, la versione ufficiale su GitHub).

- **È già successo**: il 24/12 una chat ci ha rimesso sopra versioni vecchie.
- **Perché conta**: lì c'è un file che gli ambienti lanciano prima di ogni chat. Se si rovina, le chat possono partire male.
- **Cosa cambia**: su `main` si entra solo con una **PR** (una richiesta di modifica che si può guardare prima di accettarla). Per te nelle chat non cambia niente.

───
💡 PARERE
Falla, ma non è urgente: la causa del 24/12 l'ho già tolta, …
