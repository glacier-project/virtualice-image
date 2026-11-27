# Tutorial · `ascolta.py`: ascoltare la fabbrica

`ascolta.py` riceve gli **eventi** della fabbrica, uno alla volta, nel ciclo `for e in ascolta():`. Ogni evento ha
quattro parti: `e.secondi` (quando), `e.macchina` (chi), `e.cosa` (che cosa è cambiato), `e.valore` (il valore). La
spiegazione completa è in cima ad `ascolta.py`.

Il risultato lo leggi nei Logs di **`ascolta`**. Ogni volta che salvi compare
`✎ ascolta.py salvato: riparto e rileggo la produzione dall'inizio`: non serve riaprire ICE Teach.

Per vedere gli eventi serve una produzione: apri ICE Teach almeno una volta.

---

## Parte A · Prendi confidenza

### Prova 1 · La tua prima print

**Cosa fai**: in `ascolta.py`, subito sotto la riga `print("In ascolto della fabbrica: apri ICE Teach...")`,
aggiungi una riga **senza spazi davanti**:

    print("Ciao, sono Anna")

(metti il tuo nome). Salva.

**Cosa vedi**: `Ciao, sono Anna` sotto `In ascolto della fabbrica: apri ICE Teach...`

**Domanda 1**: la tua riga è **prima** del ciclo `for`. Quante volte viene stampata: una volta sola o una volta per
ogni evento?

### Prova 2 · Tutti gli eventi

**Cosa fai**: dentro il ciclo `for`, subito sotto la riga `for e in ascolta():`, aggiungi una riga con **4 spazi
davanti**:

        print(e)

Salva.

**Cosa vedi**: tante righe come
`Evento(secondi=41.5, macchina='kairos_a', cosa='occupato', valore=True)`

**Domanda 2**: trova nel log il primo evento con `cosa='missione'`. Quale macchina è, e come si chiama la missione?

Quando hai finito **togli** `print(e)`: stampa troppo.

### Prova 3 · Solo il magazzino

**Cosa fai**: al posto di `print(e)` scrivi queste due righe (4 spazi davanti alla prima, 8 alla seconda):

        if e.macchina == "magazzino":
            print(e.secondi, e.cosa, e.valore)

Salva.

**Cosa vedi**: solo gli eventi del magazzino. Sono pochi, per esempio `28.9 cassetto 8`: alla baia arriva il
cassetto 8. Più tardi `cassetto 0`: il cassetto è tornato a posto.

**Domanda 3**: che cosa cambia se scrivi `"Magazzino"` con la M maiuscola? Prova.

### Prova 4 · Rompi apposta, poi ripara

Tre errori da fare apposta, uno alla volta. Ogni volta leggi il log, poi correggi.

a) Al posto del tuo `print("Ciao, sono Anna")` scrivi `print(pippo)`. Il log dice:

    ✗ ascolta.py, riga ...: il nome  pippo  non esiste (scritto giusto? va creato prima del for?)

b) Scrivi `print("Ciao)` (manca una virgoletta). Il log dice:

    ✗ ascolta.py, riga ...: un testo tra virgolette non viene chiuso (manca la seconda  "  )

c) Nel ciclo `for`, togli 4 spazi davanti a `print(e.secondi, e.macchina, "inizia", e.valore)`. Il log dice:

    ✗ ascolta.py, riga ...: gli spazi all'inizio della riga non tornano (dentro il for servono 4 spazi in più)

**Domanda 4**: nel caso a), perché `print("pippo")` funziona e `print(pippo)` no?

---

## Parte B · Gli esercizi

Qui il log non dice `✔`: il risultato è **quello che stampi**. Controlla che sia sensato, confrontandolo con gli
esempi. Solo la classe `Macchina` (7.1 e 7.2) viene controllata dalla fabbrica, sotto `Lezione 7 · la classe
Macchina`.

Le righe nuove dentro il `for` hanno **4 spazi** davanti, quelle dentro un `if` 8.

### Esercizio 5.2 · Il pallet 9

**Che cosa chiede**: stampare in che tratto entra il pallet 9.

**Passi**
1. Un `if` con due domande insieme: l'evento è un `"pallet"`? Il pallet è il 9 (`e.valore[0] == 9`)?
   Unisci le due domande con `and`.
2. Dentro l'`if`, stampa i secondi e il tratto (`e.valore[1]`).

**Cosa vedi**: per esempio `11.5 pallet 9 nel tratto 6`, se scrivi `print(e.secondi, "pallet 9 nel tratto",
e.valore[1])`.

**Se dimentichi la prima domanda** (`e.cosa == "pallet"`): per molti eventi `e.valore` non è una lista, ma un numero
o `True`/`False`, e `e.valore[0]` non si può fare. Il log dice
`✗ ascolta.py, riga ...: usi le parentesi quadre [ ] su qualcosa che non è una lista (qui è True/False): ...`.
Prima di quell'errore, però, avrai visto righe strane come `1.0 pallet 9 nel tratto 2`: erano eventi `"contenuto"`
del pallet 9, non viaggi!

### Esercizio 6.1 · Contare le missioni

**Che cosa chiede**: contare le missioni di Kairos A.

**Passi**
1. La variabile `missioni_kairos` c'è già, **prima** del `for`: parte da 0.
2. Dentro il `for`, un `if`: la macchina è `"kairos_a"`, la cosa è `"missione"` e il valore non è `""`.
3. Dentro l'`if`: `missioni_kairos = missioni_kairos + 1` e poi stampala.

**Cosa vedi**: `missioni di kairos_a: 1`, poi `2`, ... Con la ricetta normale alla fine sono 9.

### Esercizio 7.1 · `aggiorna`

**Che cosa chiede**: quando un lavoro finisce (l'evento `"occupato"` con valore `False`), aggiungere a
`self.secondi_lavoro` quanto è durato.

**Passi**
1. In fondo ad `aggiorna`, sotto l'`if e.valore == True:` e il suo blocco, scrivi `else:` (stesso rientro dell'`if`).
2. Dentro l'`else`: `self.secondi_lavoro = self.secondi_lavoro + e.secondi - self.inizio`

**Quando è giusto**: `✔ 7.1 aggiorna: giusto!`

### Esercizio 7.2 · `percentuale`

**Che cosa chiede**: che percentuale del tempo ha lavorato la macchina. 40 secondi di lavoro, adesso è il secondo 100
→ 40.

**Passi**
1. Prima il caso speciale: `if adesso == 0:` → `return 0`.
2. Poi la formula: secondi di lavoro diviso adesso, per 100.

**Quando è giusto**: `✔ 7.2 percentuale: giusta!`. Se dimentichi il punto 1 il log dice
`✗ 7.2 percentuale(0): una divisione per zero. Se adesso è 0 restituisci 0`.

### Esercizio 7.3 · Anche il magazzino

**Che cosa chiede**: tenere d'occhio anche il magazzino.

**Passi**: nella lista `macchine` aggiungi `Macchina("magazzino")`, separato da una virgola.

### Esercizio 7.5 · Il rapporto

**Che cosa chiede**: ogni 60 secondi, per ogni macchina della lista, stampare nome, lavori e percentuale.

**Passi**: segui l'aiuto nel file. Dentro il `print` usa `m.nome`, `m.lavori` e `round(m.percentuale(e.secondi))`.

**Cosa vedi**: ogni minuto due righe, una per macchina, per esempio `kairos_a 2 lavori 37 %`. Chi lavora di più è il
collo di bottiglia.

### Esercizio 8.3 · Il viaggio del pallet 9 (una lista)

**Che cosa chiede**: ricordare tutti i tratti dove passa il pallet 9, in ordine.

**Passi**
1. La lista `viaggio_9 = []` c'è già, prima del `for`.
2. Con lo stesso `if` dell'esercizio 5.2: `viaggio_9.append(e.valore[1])` e poi `print(viaggio_9)`.

**Cosa vedi**: `[3]`, poi `[3, 6]`, poi `[3, 6, 7]`... Il pallet scende dal tratto 3 al 6: finché non ha una baia
dove andare, gira sul nastro passando dalle scorciatoie tra i due nastri.

### Esercizio 8.4 · Quanto dura ogni missione (un dizionario)

**Che cosa chiede**: per ogni missione, quanti secondi è durata.

**Passi**
1. Il dizionario `inizio_missione = {}` c'è già.
2. Quando una missione **inizia** (`e.cosa == "missione"` e `e.valore != ""`): `inizio_missione[e.macchina] = e.secondi`
3. Quando **finisce** (`e.valore == ""`): stampa `e.macchina` e `e.secondi - inizio_missione[e.macchina]`.

**Cosa vedi**: per esempio `kairos_a 22.3` per `gotoWarehouse`. Se in `comanda.py` hai fatto l'esercizio 3.3, le
missioni `pick` durano il doppio: controlla!

### Esercizio 8.5 · Quanti metri fa Kairos A

**Che cosa chiede**: sommare la strada fatta da Kairos A.

**Passi**
1. Quando arriva una `"posizione"` di `"kairos_a"`:
2. se `ultimo_punto` non è `None`, aggiungi a `metri_kairos_a` la distanza `math.dist(ultimo_punto, e.valore)`;
3. in ogni caso, poi, `ultimo_punto = e.valore`.
4. Quando Kairos A finisce una missione, stampa `round(metri_kairos_a, 1)`.

**Cosa vedi**: i metri crescono missione dopo missione: alla fine sono circa 5.7. Con la curva dell'esercizio 4.2,
di più.

### Esercizio 8.6 · Che cosa c'è sui pallet

**Che cosa chiede**: per ogni pallet, la lista dei suoi 3 pezzi.

**Passi**: segui l'aiuto nel file, poi `print(pallet_pieni)`.

**Cosa vedi**: all'inizio alcuni pallet portano già un pezzo (`{1: [0, 2, 0], ...}`: un mattoncino al posto 2).
Alla fine il pallet 9 ha `[10, 0, 0]` (la scheda) e il 7 `[0, 11, 12]` (i due coperchi).

---

## Risposte della parte A

1. Una volta sola: solo le righe con gli spazi davanti, sotto il `for`, si ripetono per ogni evento.
2. Di solito `kairos_a`, con la missione `gotoWarehouse` (va al magazzino). Il primo passo della ricetta è proprio
   quello.
3. Non stampa più niente: `"Magazzino"` e `"magazzino"` sono due testi diversi, e nessun evento ha `macchina`
   uguale a `"Magazzino"`.
4. Tra virgolette `"pippo"` è un **testo**, e Python lo stampa così com'è. Senza virgolette `pippo` è il **nome di
   una variabile**, e una variabile con quel nome non esiste.
