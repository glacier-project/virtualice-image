# La linea di produzione

All'Università di Verona c'è una piccola fabbrica vera, il **laboratorio ICE**: un nastro trasportatore, un
magazzino, dei robot e delle macchine che lavorano dei pezzi. Questa cartella ne contiene una **copia nel
computer**: un programma che finge di essere la fabbrica. Ogni macchina ha qui un suo **modello**, un pezzo di
programma che si comporta come la macchina vera (quanto ci mette, cosa risponde). Questa copia si chiama
**simulazione**.

ICE Teach mostra la simulazione in 3D, come se guardassi il laboratorio. I tuoi file `studenti/comanda.py` e
`studenti/ascolta.py` la comandano e la ascoltano.

Questa cartella non la modifichi: si legge, per capire come funziona la fabbrica.

## Cosa produce la fabbrica

Il prodotto è fatto di tre pezzi:

| Codice | Pezzo |
|---|---|
| 10 | la **scheda** elettronica |
| 11 | il **coperchio sopra** |
| 12 | il **coperchio sotto** |

Nel laboratorio vero le altre macchine fanno il resto: collaudo della scheda, montaggio tra i coperchi,
avvitatura, incisione, controllo qualità. In questa versione la fabbrica fa solo **l'inizio**: il robot Kairos A
prende i tre pezzi dal magazzino, li posa sui pallet alla baia di carico e torna al suo parcheggio. Poi la
produzione è finita: ci vogliono circa 6 minuti.

## Le macchine

| Nel programma | Nei tuoi eventi (`e.macchina`) | Che cosa è | Lavora? |
|---|---|---|---|
| `conveyor` | `"nastro"` | il nastro trasportatore: porta i pallet in giro per la fabbrica | sì |
| `warehouse` | `"magazzino"` | il magazzino verticale: un armadio di cassetti con dentro i pezzi | sì |
| `kairos_a` | `"kairos_a"` | robot mobile A: un carrello con un braccio robotico | sì |
| `kairos_b` | `"kairos_b"` | robot mobile B | no, resta parcheggiato |
| `cell1` | `"cella1"` | collaudo della scheda | no |
| `cell2` | `"cella2"` | fresatura e incisione | no |
| `cell4` | `"cella4"` | un robot che monta i pezzi | no |
| `cell5` | `"cella5"` | controllo qualità con una telecamera | no |
| `etensil` | `"avvitatore"` | l'avvitatore elettrico | no |

Le macchine con "no" sono accese ma ferme: la ricetta di questa versione non le usa.

## Le parole da sapere

| Parola | Che cosa vuol dire |
|---|---|
| **pallet** | un vassoio che viaggia sul nastro e porta i pezzi. Ognuno ha un numero (1, 2, ... 10) |
| **tratto** | un pezzo di nastro. Il nastro ne ha 8; un pallet passa da un tratto all'altro |
| **baia** | un posto dove un pallet esce dal nastro per essere caricato o lavorato. La **baia di carico** è quella dove il robot posa i pezzi |
| **cassetto** | un ripiano del magazzino. Il magazzino lo porta fuori, nella sua baia, e il robot ci prende i pezzi |
| **missione** | un lavoro del robot Kairos, con un nome in inglese: `gotoWarehouse` (vai al magazzino), `pickBoardFromWarehouse` (prendi la scheda dal magazzino), `placeBoardToPallet` (posa la scheda sul pallet)... |
| **ricetta** | l'elenco dei lavori da fare e in che ordine: `resources/ricetta.yml` |
| **passo** | una riga della ricetta, per esempio `VAI_AL_MAGAZZINO` |
| **caporeparto** | la parte del programma che esegue la ricetta: dice a ogni macchina cosa fare e aspetta che abbia finito (nel programma si chiama `scheduler`) |
| **evento** | un messaggio che dice che una macchina ha cambiato qualcosa: lo ricevi in `ascolta.py` |
| **Kafka** | una bacheca di messaggi: la fabbrica ci appende i suoi eventi, ICE Teach e `ascolta.py` li leggono |

## Come va una produzione

Con i valori normali, in secondi dall'inizio:

| Secondo | Passo della ricetta | Che cosa succede |
|---|---|---|
| 3 | `PRENOTA_PALLET` | il nastro tiene da parte i pallet 9 e 7 |
| 24 | `VAI_AL_MAGAZZINO` | Kairos A arriva al magazzino |
| 29 | `ESTRAI_CASSETTO` | il magazzino porta fuori il cassetto 8, quello con i pezzi |
| 128 | `PRENDI_PEZZI` | Kairos A ha preso i due coperchi e la scheda |
| 151 | `VAI_ALLA_BAIA` | Kairos A arriva alla baia di carico |
| 164 | `P9_ALLA_BAIA` | il pallet 9 arriva alla baia di carico |
| 182 | `CARICA_SCHEDA` | la scheda è sul pallet 9 |
| 248 | `P7_ALLA_BAIA` | il pallet 7 arriva alla baia di carico |
| 264 | `P9_IN_LINEA` | il pallet 9 arriva alla cella 1 (era ripartito dopo la scheda, lasciando la baia al 7) |
| 336 | `CARICA_COPERCHI` | i due coperchi sono sul pallet 7 |
| 355 | `AL_PARCHEGGIO` | Kairos A è tornato al parcheggio (`PARCHEGGIO_KAIROS_A` di `comanda.py`): fine |

Alcuni passi vanno **insieme**: mentre Kairos A va al magazzino, il nastro prenota i pallet e il magazzino porta
fuori il cassetto. Un passo parte solo quando sono finiti i passi scritti nel suo `dopo` (guarda la ricetta).

Se in `comanda.py` cambi le velocità o le durate, questi secondi cambiano: è il modo per vedere l'effetto del
tuo codice.

## I file

| File | Che cosa c'è | |
|---|---|---|
| `resources/ricetta.yml` | la ricetta: i passi e il loro ordine | **da leggere** |
| `resources/linea.yml` | le macchine e i loro tempi, misurati sulla fabbrica vera | **da leggere** |
| `src/Linea.lf` | il programma della linea: l'elenco delle macchine e come sono collegate | **da leggere** (in fondo al file) |
| `src/motore/`, `resources/motore/`, `script/`, `test/`, `Dockerfile` | il motore: manda la fabbrica a ICE Teach e ad `ascolta.py`, prepara i file per il caporeparto | non serve per capire la linea |

I modelli delle macchine sono nella cartella `ice-frost`, accanto a questa. Sono scritti in **Lingua Franca**,
un linguaggio per programmi in cui tante parti lavorano insieme e si mandano messaggi.
