# I tutorial, passo per passo

Tre tutorial, uno per ogni tuo file. Falli **in quest'ordine**: ognuno usa quello che hai imparato prima.

| Passo | Tutorial | File | Che cosa impari |
|---|---|---|---|
| 1 | [tutorial_comanda.md](tutorial_comanda.md), parte A e lezioni 2-4 | `comanda.py` | variabili, funzioni, `if`, coordinate |
| 2 | [tutorial_ascolta.md](tutorial_ascolta.md), parte A e lezioni 5-7 | `ascolta.py` | il ciclo `for`, `if`, `print`, i contatori, le classi |
| 3 | [tutorial_comanda.md](tutorial_comanda.md), lezione 8 | `comanda.py` | i dizionari |
| 4 | [tutorial_ascolta.md](tutorial_ascolta.md), lezione 8 | `ascolta.py` | le liste e i dizionari |
| 5 | [tutorial_ricetta.md](tutorial_ricetta.md) | `ricetta.yml` | l'ordine dei lavori, la fabbrica che si blocca, il secondo robot |

Prima di cominciare leggi [../README.md](../README.md): che cos'è la fabbrica e le parole che trovi qui (pallet,
tratto, baia, missione...).

## Come è fatto un tutorial

Ogni tutorial ha due parti.

- **Parte A · Prendi confidenza**: prove brevi, senza scrivere codice nuovo. Ogni prova dice **cosa fai**,
  **cosa vedi** nel log e fa una **domanda**. Le risposte sono in fondo al tutorial: guardale solo dopo averci
  provato. Alla fine di ogni prova **rimetti il file com'era**.
- **Parte B · Gli esercizi**: gli esercizi `← COMPLETA` del file, uno per uno, con i passi da fare e quello che il
  log scrive quando è giusto. Le soluzioni non ci sono: è il log a dirti se hai fatto giusto (`✔`).

## Prima di tutto: dove leggi le risposte

1. Apri ICE Teach e aspetta che la fabbrica parta.
2. Apri Docker Desktop → Containers → `virtualice-image`. Ci sono tre container: `kafka`, `frost-ext`, `ascolta`.
3. Clicca su `frost-ext`, poi su **Logs**. Vedi un riquadro che inizia con
   `LA TUA FABBRICA  (studenti/comanda.py e studenti/ricetta.yml)`: è quello che la fabbrica ha capito dei tuoi
   file.
4. Torna indietro e clicca su `ascolta`, poi su **Logs**: lì trovi quello che stampa il tuo `ascolta.py`.

Tieni i Logs aperti accanto al file che stai scrivendo: dopo ogni salvataggio guarda che cosa è cambiato.
