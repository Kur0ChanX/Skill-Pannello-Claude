Ho preparato il **passo 5**, la chiave che collega i due progetti.

✅ **FATTO**
- **Le tre correzioni sono pronte:** tutte le prove sono verdi.
- **Ho provato il passaggio al kit pubblico** in una copia, senza inviare niente. Passano solo i 7 file delle correzioni. Manca solo la chiave vera, che puoi creare solo tu.

───
👉 **DA FARE TU** · B407
**A cosa serve:** dà a questo progetto il permesso di scrivere in `kit-ynoy`. Così il kit nuovo ci arriva da solo.

La chiave si chiama **token** (una password lunga fatta per i programmi, non per le persone). Non mandarmela mai in chat: la copi da una pagina di GitHub e la incolli in un'altra. Entra con l'account `Kur0ChanX`.

**Parte 1 · Crea la chiave**
1. Apri questa pagina, ho già riempito io quasi tutto: https://github.com/settings/personal-access-tokens/new?name=Casa+del+Kit&description=Manda+il+kit+al+progetto+pubblico&target_name=Kur0ChanX&expires_in=366&contents=write
2. In **Repository access** scegli **Only select repositories**.
3. In **Selected repositories** scegli solo **kit-ynoy**.
4. In **Permissions** controlla che ci sia **Contents** con «Read and write». Non aggiungere altro.
5. Premi **Generate token** e copia la chiave. Fallo subito: GitHub la mostra una volta sola.

**Parte 2 · Mettila al sicuro**

6. Apri https://github.com/Kur0ChanX/Skill-Pannello-Claude/settings/secrets/actions/new
7. In **Name** incolla questo:
```
KIT_PUBBLICO_TOKEN
```
8. In **Secret** incolla la chiave e premi **Add secret**.

Poi scrivimi «fatto», o a che numero sei fermo. Dopo resta solo l'interruttore, che è l'ultima cosa del passo 5.

I nomi dei pulsanti vengono dalle guide ufficiali di GitHub (copie del 16 e del 19 dicembre 2026). Le due pagine sono dietro il tuo accesso e non le ho potute aprire: se vedi qualcosa di diverso, mandami una foto **senza la chiave**.

───
💡 **PARERE**
La chiave apre solo `kit-ynoy`, quindi anche se la perdi i tuoi altri progetti restano al sicuro. L'ho messa con scadenza a 366 giorni, il massimo con una data: è più prudente di una chiave eterna. Il rinnovo di dicembre 2027 è già nella lista delle cose da fare.

⚙️ Motore: Opus 5.6, resta com'è
