# Tutorial · `ricetta.yml`: che cosa fa la fabbrica, e in che ordine

La ricetta è l'elenco dei lavori. Ogni riga è un **passo**:

    NOME_DEL_PASSO: {parola: valore, parola: valore}

Un passo parte quando sono finiti tutti i passi scritti nel suo `dopo`; i passi senza `dopo` partono subito, tutti
insieme. Le parole che puoi usare sono spiegate in cima a `ricetta.yml`.

Il risultato lo leggi nei Logs di **`frost-ext`**, sotto `Lezione 9 · la ricetta`. Ogni volta che salvi compare
`✎ ricetta.yml salvata: la ricontrollo (...)`. Come per `comanda.py`, la fabbrica usa la ricetta nuova **dalla
prossima volta che apri ICE Teach**.

Se la ricetta ha un errore, la fabbrica usa la **ricetta normale** e il log spiega che cosa non va.

---

## Parte A · Prendi confidenza

### Prova 1 · Leggi la ricetta

**Cosa fai**: apri `ricetta.yml`. Sotto il riquadro iniziale ogni riga è un passo: il nome, poi tra `{ }` che cosa
fa e chi aspetta (`dopo`).

**Cosa vedi**: nel log `✔ ricetta.yml: giusta, 11 passi. La fabbrica usa la TUA ricetta`, e sotto gli 8 esercizi,
tutti con `…`.

**Domanda 1**: quale passo aspetta sia `VAI_AL_MAGAZZINO` sia `ESTRAI_CASSETTO`? Perché deve aspettarli tutti e due?

### Prova 2 · Uno spazio che manca

**Cosa fai**: nella riga di `ESTRAI_CASSETTO` togli lo spazio dopo i due punti: `{cassetto:8}`. Salva.

**Cosa vedi**:

    ✗ ricetta.yml, ESTRAI_CASSETTO: non conosco la parola 'cassetto:8'. Conosco: cassetto, rimetti_cassetto, ...
    → la fabbrica usa la ricetta normale. Correggi e salva. (...)

**Domanda 2**: con questo errore la fabbrica si ferma? Che cosa fa?

### Prova 3 · Una fabbrica bloccata

**Cosa fai**: metti un `#` all'inizio della riga di `P9_IN_LINEA`: diventa un commento, e il passo non c'è più.
Salva.

**Cosa vedi**: `✗ ricetta.yml, il pallet 9 (passo P9_ALLA_BAIA) resta nella baia carico e il pallet 7 (passo
P7_ALLA_BAIA) non potrebbe mai entrarci: la fabbrica si bloccherebbe. ...`

**Domanda 3**: perché il pallet 7 non potrebbe entrare? (Aiuto: [../README.md](../README.md), "Le parole da
sapere", baia.) Poi togli il `#`.

---

## Parte B · Gli esercizi

Gli esercizi vanno **in ordine**: ognuno parte dalla ricetta dell'esercizio prima. Sono in fondo a `ricetta.yml`.

Dopo ogni salvataggio il log scrive una riga per esercizio:
- `✔` fatto;
- `…` ancora da fare, con quello che manca;
- `✗` fatto, ma c'è qualcosa che non va, con il perché.

Dove trovi `???` li sostituisci tu. Per accendere una riga togli il `#` all'inizio. Togli solo il `#`: il nome del
passo deve partire dal bordo, senza spazi davanti. Se lasci un `???`, il log dice
`✗ ricetta.yml, riga 79: ci sono ancora dei ??? da completare` (con il numero della tua riga).

Dopo ogni esercizio apri ICE Teach e guarda la tua fabbrica.

### Esercizio 9.1 · Un altro cassetto

**Che cosa chiede**: Kairos A prende i pezzi dal cassetto 5 invece che dall'8.

**Passi**: il cassetto compare in **due** passi, quello che lo porta fuori e quello che lo rimette a posto. Cambialo
in tutti e due.

**Se ne cambi uno solo**: `✗ ricetta.yml, RIMETTI_CASSETTO: rimetti_cassetto: 8, ma il cassetto 8 non è fuori. ...`

**Quando è giusto**: `✔ 9.1 cassetto 5`

**Poi prova**: il cassetto 7. Che cosa risponde il log?

### Esercizio 9.2 · Più in fretta

**Che cosa chiede**: il pallet 9 va alla baia solo dopo `PRENDI_PEZZI`, ma non serve: può partire prima, mentre
Kairos A è ancora al magazzino.

**Passi**: da `P9_ALLA_BAIA` togli tutto il `dopo: [PRENDI_PEZZI]`, virgola compresa. Resta
`P9_ALLA_BAIA:     {pallet: 9, vai_a: carico}`: senza `dopo` il passo parte subito.

**Quando è giusto**: `✔ 9.2 il pallet 9 parte prima`

**Guarda**: con `ascolta.py` misura quando finisce la produzione, prima e dopo.

### Esercizio 9.3 · Il pallet 9 alla cella 2

**Che cosa chiede**: dopo la scheda, il pallet 9 va alla cella 2 invece che alla cella 1.

**Passi**: nel passo `P9_IN_LINEA` cambia la baia (`vai_a`).

**Quando è giusto**: `✔ 9.3 il pallet 9 alla cella 2`

### Esercizio 9.4 · Il controllo

**Che cosa chiede**: quando il pallet 7 ha i coperchi, va alla baia `controllo`. In ICE Teach la telecamera della
cella 5 gli fa una foto.

**Passi**
1. Trova la riga `#P7_AL_CONTROLLO:` e togli il `#`.
2. Primo `???`: quale passo mette i coperchi sul pallet 7? Quello va nel `dopo`.
3. Secondo `???`: il nome della baia.

**Se il `dopo` è sbagliato**: `✗ 9.4 il pallet 7 al controllo: ci va prima di avere i coperchi: nel dopo metti
CARICA_COPERCHI`

**Quando è giusto**: `✔ 9.4 il pallet 7 al controllo`

### Esercizio 9.5 · Kairos B si muove

**Che cosa chiede**: Kairos B va al controllo (missione `gotoCell5Bay`) quando il pallet 7 è arrivato.

**Passi**: togli il `#` da `#B_VA:`. Nel `dopo` va il passo che porta il pallet 7 al controllo; tra le missioni,
`gotoCell5Bay`.

**Quando è giusto**: `✔ 9.5 Kairos B va al controllo`

### Esercizio 9.6 · Kairos B toglie i coperchi

**Che cosa chiede**: Kairos B prende i due coperchi dal pallet 7. Dopo, ai posti 2 e 3 del pallet 7 non c'è più
niente (pezzo `0`).

**Passi**: togli il `#` da `#B_TOGLIE:`. Le due missioni sono `pickCovertopFromPallet` e `pickCoverbottomFromPallet`.
Nei `pezzi`, il pezzo che metti al posto dei coperchi è `0`.

**Se dimentichi i pezzi**: `✗ 9.6 Kairos B toglie i coperchi: sul pallet 7 restano: aggiungi a B_TOGLIE  pezzi:
[[7, 2, 0], [7, 3, 0]]`

**Quando è giusto**: `✔ 9.6 Kairos B toglie i coperchi`

### Esercizio 9.7 · Kairos B butta i coperchi

**Che cosa chiede**: Kairos B va al cestino (`gotoTrashBin`), butta i coperchi (`dropCoversToTrashBin`) e torna al
parcheggio (`home`).

**Passi**: questa volta la riga la scrivi tutta tu, sotto il commento dell'esercizio 9.7, partendo dal bordo.
Copia la forma di `B_TOGLIE`: il nome `B_BUTTA`, il `dopo` (dopo che ha tolto i coperchi), le tre missioni in
ordine. Qui i `pezzi` non servono.

**Se l'ordine è sbagliato**: `✗ 9.7 Kairos B butta i coperchi e torna a casa: l'ordine non va: prima prende i
coperchi, poi gotoTrashBin, dropCoversToTrashBin, home`

**Quando è giusto**: `✔ 9.7 Kairos B butta i coperchi e torna a casa`

### Esercizio 9.8 · Anche il pallet 9 al controllo

**Che cosa chiede**: anche il pallet 9 va al controllo. Ma nella baia c'è già il 7, e in una baia sta un pallet alla
volta.

**Passi**: scrivi due passi, sotto il commento dell'esercizio 9.8, partendo dal bordo.
1. `P7_TORNA`: il pallet 7 torna alla baia `carico`, quando Kairos B gli ha tolto i coperchi (`dopo: [B_TOGLIE]`).
2. `P9_AL_CONTROLLO`: il pallet 9 va al `controllo`, dopo `P7_TORNA` e dopo `P9_IN_LINEA`.

**Se dimentichi `P7_TORNA` nel `dopo` di `P9_AL_CONTROLLO`**: il pallet 9 potrebbe arrivare al controllo **prima**
del 7, e restarci per sempre. Il log dice: `✗ ricetta.yml, il pallet 9 (passo P9_AL_CONTROLLO) resta nella baia
controllo e il pallet 7 (passo P7_AL_CONTROLLO) non potrebbe mai entrarci: la fabbrica si bloccherebbe. ...`

**Quando è giusto**: `✔ 9.8 anche il pallet 9 al controllo`. Adesso tutti gli otto esercizi hanno `✔`: la tua
ricetta ha 17 passi.

---

## Risposte della parte A

1. `PRENDI_PEZZI`: Kairos A può prendere i pezzi solo quando è arrivato al magazzino **e** il cassetto è fuori.
   Se aspettasse solo uno dei due, potrebbe trovarsi davanti a un cassetto chiuso, o lontano dal cassetto.
2. No: la fabbrica parte con la **ricetta normale**, e il log dice quale passo correggere. Senza lo spazio,
   `cassetto:8` per la ricetta è una parola sola, che non conosce.
3. In una baia sta un pallet alla volta. Il 9 entra nella baia di carico e, senza `P9_IN_LINEA`, nessun passo lo
   manda via: il 7 aspetterebbe per sempre, e con lui tutta la fabbrica. Il controllo lo vede prima di partire.
