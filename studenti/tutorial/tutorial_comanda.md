# Tutorial · `comanda.py`: comandare la fabbrica

In `comanda.py` decidi **come** lavorano le macchine. Il risultato lo leggi nei Logs di **`frost-ext`**. Ogni volta
che salvi compare `✎ comanda.py salvato: lo ricontrollo (...)` e sotto il nuovo controllo.

Ricorda: la fabbrica controlla subito, ma usa i valori nuovi **dalla prossima volta che apri ICE Teach**.

---

## Parte A · Prendi confidenza (lezione 2: le variabili)

### Prova 1 · I simboli del log

**Cosa fai**: apri i Logs di `frost-ext` e trova la parte `Lezione 3 · le funzioni`.

**Cosa vedi**: righe che iniziano con `…`.

**Domanda 1**: che cosa vuol dire `…`? E gli altri simboli, `✔ ✗ ! ℹ`? (Aiuto: la spiegazione è in cima a
`comanda.py`.)

### Prova 2 · Cambia un numero

**Cosa fai**: in `comanda.py` scrivi `VELOCITA_NASTRO = 2` e salva.

**Cosa vedi**: `nastro ×2   Kairos ×1`

**Domanda 2**: chiudi e riapri ICE Teach. Il nastro va più veloce o più lento di prima? Perché la modifica non si
vede subito, appena salvi? (Aiuto: leggi la riga del log che compare quando salvi.)

### Prova 3 · Esagera

**Cosa fai**: scrivi `VELOCITA_NASTRO = 10` e salva.

**Cosa vedi**: `! VELOCITA_NASTRO = 10 è fuori dai limiti (0.25 - 5): uso 5`

**Domanda 3**: e con `VELOCITA_NASTRO = 0.1`, che valore usa la fabbrica? Prova a indovinare, poi controlla nel log.

### Prova 4 · Virgola o punto?

**Cosa fai**: scrivi `VELOCITA_NASTRO = 1,5` e salva.

**Cosa vedi**: `✗ VELOCITA_NASTRO deve essere un numero, hai scritto (1, 5)  (hai usato la virgola? ...): uso 1`

**Domanda 4**: correggi la riga perché il log dica `nastro ×1.5`. Che cosa hai cambiato?

### Prova 5 · Maiuscole e minuscole

**Cosa fai**: scrivi `Velocita_Nastro = 2` (con le minuscole) e salva.

**Cosa vedi**: `ℹ Velocita_Nastro: la fabbrica non usa questa variabile (forse volevi scrivere VELOCITA_NASTRO? ...)`

**Domanda 5**: in quella prova il nastro va a velocità 2? Guarda la riga `nastro ×...`.

### Prova 6 · Gli spazi all'inizio della riga

**Cosa fai**: metti uno spazio **prima** di `VELOCITA_NASTRO = 1`, così: ` VELOCITA_NASTRO = 1`. Salva.

**Cosa vedi**:

    ✗ comanda.py, riga 26: gli spazi all'inizio della riga non tornano (...)
           VELOCITA_NASTRO = 1
    → la fabbrica usa TUTTI i valori normali. Correggi e salva.

**Domanda 6**: con questo errore la fabbrica usa almeno la tua `VELOCITA_KAIROS`? Che cosa vuol dire
"TUTTI i valori normali"?

### Prova 7 · Il parcheggio del robot

**Cosa fai**: cambia l'angolo del parcheggio del Kairos A: `PARCHEGGIO_KAIROS_A = (2.28, -3.46, 180)`. Salva.

**Cosa vedi**: `kairos_a parcheggia in x=2.28 y=-3.46, angolo 3.1416 radianti`

**Domanda 7**: adesso prova `PARCHEGGIO_KAIROS_A = (50, -3.46, 92)`. Che cosa risponde la fabbrica? Perché?

---

## Parte B · Gli esercizi

Per ogni esercizio:
1. trova la funzione in `comanda.py`;
2. al posto di `None`, dopo `return`, scrivi il calcolo;
3. salva e guarda il log.

All'inizio il log dice `… nome: non ancora completata`. Quando è giusto dice `✔ nome: giusta! La fabbrica usa la
TUA funzione`. Se dice `✗`, leggi il perché: c'è l'esempio che non torna, con il risultato che dovrebbe dare e
quello che dà.

### Esercizio 3.1 · Il tempo con la velocità

**Che cosa chiede**: quanti secondi ci vuole per un tratto di nastro, se il nastro va più veloce. Con velocità 2 ci
vuole la metà del tempo.

**Passi**
1. Prova a mano: tempo 20, velocità 2 → 10. Tempo 10, velocità 0.5 → 20. Che operazione è?
2. Scrivila dopo `return`, usando i nomi `tempo_normale` e `velocita`.

**Se sbagli**: per esempio con una moltiplicazione il log dice
`✗ tempo_con_velocita(20, 2) dovrebbe dare 10, dà 40: uso quella della fabbrica`

### Esercizio 3.2 · Da secondi a millisecondi

**Che cosa chiede**: 1 secondo sono 1000 millisecondi. 12.7 secondi → 12700.

**Passi**: una sola operazione, con il nome `secondi`.

**Se sbagli**: `✗ secondi_in_millisecondi(12.7) dovrebbe dare 12700, dà 0.0127: uso quella della fabbrica`
(hai diviso invece di moltiplicare).

### Esercizio 3.3 · Le missioni delicate

**Che cosa chiede**: le missioni che iniziano con `"pick"` (prendere un pezzo) durano il **doppio**, le altre
come al solito.

**Passi**
1. Scrivi un `if`: `if missione.startswith("pick"):`
2. Dentro l'`if` (4 spazi in più) restituisci la durata raddoppiata.
3. **Fuori** dall'`if` restituisci `durata_normale`: è il caso di tutte le altre missioni.

**Se sbagli**: se dimentichi il punto 3, il log dice
`✗ durata_missione('kairos_a', 'gotoWarehouse', 20) non restituisce niente (None): manca un return per questo caso? uso quella della fabbrica`

**Guarda**: con `ascolta.py` (lezione 8, esercizio 8.4) misuri quanto durano le missioni.

### Esercizio 3.4 · Il tratto veloce

**Che cosa chiede**: il tratto 2 è uno dei più lunghi; i pallet lo percorrono in **metà tempo**. Gli altri tratti come al
solito.

**Passi**: come in 3.3, ma la domanda dell'`if` è "il tratto è il 2?": `tratto == 2` (due `=`).

**Se sbagli**: se dimezzi tutti i tratti il log dice
`✗ tempo_tratto(1, 12.7) dovrebbe dare 12.7, dà 6.35: uso quella della fabbrica`

**Guarda**: in ICE Teach, dove corrono i pallet?

### Esercizio 4.1 · Da gradi a radianti

**Che cosa chiede**: il robot vuole l'angolo in radianti. `radianti = gradi × π ÷ 180` (π vale circa 3.1416).

**Passi**: scrivi la formula con il nome `gradi`.

**Se sbagli**: se dimentichi `÷ 180` il log dice
`✗ gradi_in_radianti(180) dovrebbe dare 3.141592653589793, dà 565.4879999999999: uso quella della fabbrica`

### Esercizio 4.2 · Il percorso del robot

**Che cosa chiede**: dove si trova un Kairos durante un viaggio. `frazione` 0 è la partenza, 1 è l'arrivo, 0.5 è a
metà strada. Da (0, 0) a (4, 2), frazione 0.5 → (2, 1).

**Passi**
1. Calcola la x: `partenza[0] + (arrivo[0] - partenza[0]) * frazione`
2. Fai lo stesso per la y, con `[1]`.
3. Restituisci il punto: `return (x, y)`

**Quando è giusto**: `✔ posizione: giusta! I Kairos seguono il TUO percorso`

**Se sbagli**: se restituisci sempre la partenza, il log dice
`✗ posizione((2.28, -3.46), (2.93, -2.18), 1) dà (2.28, -3.46), ma con frazione 1 il robot è all'arrivo, (2.93, -2.18): i robot vanno dritti`

**Per i più bravi**: con frazione 0 e 1 il punto deve essere la partenza e l'arrivo, ma in mezzo puoi fare una
curva, per esempio aggiungendo alla y qualcosa che a metà è grande e agli estremi è 0:
`frazione * (1 - frazione)`.

### Lezione 8 · I dizionari (dopo le lezioni 5-7 di `ascolta.py`)

`PALLET_INIZIALI` dice dove parte ogni pallet: `{pallet: tratto, ...}`. Qui non c'è una funzione da completare: cambi
il dizionario. Il log scrive dove partono i pallet:

    pallet alla partenza: tratto 1: 4   tratto 2: 7, 6   tratto 3: 9   tratto 6: 10, 5   tratto 7: 8, 2   tratto 8: 3, 1

### Esercizio 8.1 · Il pallet 9 nel tratto 8

**Passi**: nel dizionario trova `9: 3` (il pallet 9 nel tratto 3) e cambia il tratto.

**Quando è giusto**: `✔ 8.1 il pallet 9 nel tratto 8`

**Guarda**: il pallet 9 arriva alla baia di carico prima o dopo? Misuralo con `ascolta.py` (esercizio 8.3).

### Esercizio 8.2 · Una fila nel tratto 1

**Che cosa chiede**: 3 pallet nel tratto 1. Ci devono essere sempre tutti i pallet da 1 a 10: non aggiungerne,
**spostali** da altri tratti.

**Quando è giusto**: `✔ 8.2 3 pallet nel tratto 1`. Prima, il log ti dice quanti ce ne sono:
`… 8.2 3 pallet nel tratto 1: nel tratto 1 ce n'è 1`

**Poi prova**: mettine 4. Il log risponde
`✗ PALLET_INIZIALI nel tratto 1 ci sono più di 3 pallet: non ci stanno: uso la partenza normale`

---

## Risposte della parte A

1. `…` da completare (la funzione restituisce ancora `None`), `✔` giusto, `✗` sbagliato (con la riga),
   `!` fuori dai limiti, `ℹ` un avviso. All'inizio ci sono solo `…`: le funzioni sono ancora da scrivere.
2. Più veloce: il nastro va al doppio della velocità normale. Il log lo dice quando salvi: i valori valgono
   **dalla prossima apertura di ICE Teach**. Mentre la produzione è in corso, la fabbrica non cambia.
3. `0.25`: sotto il minimo la fabbrica usa il minimo (`! ... fuori dai limiti (0.25 - 5): uso 0.25`).
4. La virgola è diventata un punto: `VELOCITA_NASTRO = 1.5`. Con la virgola Python legge **due** numeri, `1` e `5`.
5. No: `nastro ×1`. `Velocita_Nastro` per Python è un'altra variabile, che la fabbrica non legge.
6. No. Con un errore Python non riesce a leggere il file, quindi la fabbrica non usa **niente** di quello che hai
   scritto in `comanda.py`: tutto torna come all'inizio.
7. `! PARCHEGGIO_KAIROS_A: (50, -3.46) è fuori dal laboratorio: uso (2.28, -3.46, 92)`. Il laboratorio è
   grande al massimo 20 metri da ogni parte: a 50 metri il robot uscirebbe dall'edificio.
