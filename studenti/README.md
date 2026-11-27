# La fabbrica virtuale

All'Università di Verona c'è una piccola fabbrica vera, il **laboratorio ICE**: un nastro trasportatore, un
magazzino, dei robot e delle macchine che lavorano dei pezzi. Questo progetto ne contiene una **copia nel
computer**, una **simulazione**: un programma che finge di essere la fabbrica. **ICE Teach** la mostra in 3D, come
se guardassi il laboratorio.

Tu la programmi in Python. **Lavori solo in questa cartella**, `studenti`.

## 1. I tuoi tre file

| File | Che cosa fai | Lezioni |
|---|---|---|
| `comanda.py` | decidi **come** lavorano le macchine: velocità, durate, parcheggi e percorsi dei robot, dove partono i pallet | 2, 3, 4, 8 |
| `ascolta.py` | **ascolti** la fabbrica mentre lavora: stampi, conti, misuri | 5, 6, 7, 8 |
| `ricetta.yml` | decidi **che cosa** fa la fabbrica e **in che ordine** | 9 |

Dove vedi `← COMPLETA` tocca a te. In ogni file ci sono almeno 8 esercizi.

**Comincia dai tutorial**: [tutorial/README.md](tutorial/README.md). Ti portano passo per passo in tutti gli
esercizi, nell'ordine giusto.

## 2. Come si lavora

1. Apri ICE Teach: la fabbrica parte da sola. All'inizio aspetta ICE Teach, poi lavora per circa 6 minuti.
2. Cambi un file e lo **salvi** (Ctrl+S).
3. Leggi la risposta nei **Logs**: Docker Desktop → Containers → `virtualice-image` → il container → Logs.
   - `comanda.py` e `ricetta.yml`: Logs di **`frost-ext`**. La fabbrica controlla il file appena salvi, ma usa i
     valori nuovi **dalla prossima volta che apri ICE Teach**.
   - `ascolta.py`: Logs di **`ascolta`**. Appena salvi riparte da solo e rilegge la produzione dall'inizio.

I simboli all'inizio delle righe del log:

| Simbolo | Vuol dire |
|---|---|
| `✔` | giusto: la fabbrica usa quello che hai scritto |
| `…` | ancora da completare |
| `✗` | sbagliato: il log dice perché, e in che riga |
| `!` | fuori dai limiti: la fabbrica usa il limite |
| `ℹ` | un avviso |

**Non puoi rompere la fabbrica.** Se sbagli, parte lo stesso con i valori normali (o con la ricetta
normale), e il log ti dice dov'è l'errore.

## 3. La fabbrica

### Che cosa produce

Il prodotto è fatto di tre pezzi:

| Codice | Pezzo |
|---|---|
| 10 | la **scheda** elettronica |
| 11 | il **coperchio sopra** |
| 12 | il **coperchio sotto** |

Con la ricetta normale la fabbrica fa l'inizio della produzione:
1. il robot Kairos A prende i tre pezzi dal magazzino;
2. li posa sui pallet alla baia di carico;
3. torna al suo parcheggio.

Con la tua ricetta puoi fare di più.

### Le macchine

| Nel log e in `ascolta.py` | Che cosa è | Lavora? |
|---|---|---|
| `"nastro"` | il nastro trasportatore: porta i pallet in giro per la fabbrica | sì |
| `"magazzino"` | il magazzino verticale: un armadio di cassetti con dentro i pezzi | sì |
| `"kairos_a"` | robot mobile A: un carrello con un braccio robotico | sì |
| `"kairos_b"` | robot mobile B | solo se lo metti nella ricetta |
| `"cella1"`, `"cella2"`, `"cella4"`, `"cella5"` | collaudo, fresatura, montaggio, controllo qualità | no, ma i pallet possono andare nelle loro baie |
| `"avvitatore"` | l'avvitatore elettrico | no |

### Le parole da sapere

| Parola | Che cosa vuol dire |
|---|---|
| **pallet** | un vassoio che viaggia sul nastro e porta i pezzi. Sono 10, ognuno con il suo numero |
| **tratto** | un pezzo di nastro. Il nastro ne ha 8. Un pallet che non ha una baia dove andare gira sul nastro senza fermarsi |
| **baia** | un posto dove un pallet esce dal nastro per essere caricato o lavorato: `carico` (dove il robot posa i pezzi), `cella1`, `cella2`, `cella4`, `controllo` (la telecamera fa una foto al pallet). In una baia sta **un pallet alla volta** |
| **cassetto** | un ripiano del magazzino. Il magazzino lo porta fuori, nella sua baia, e il robot ci prende i pezzi. Fuori sta **un cassetto alla volta** |
| **missione** | un lavoro di un robot Kairos, con un nome in inglese: `gotoWarehouse` (vai al magazzino), `pickBoardFromWarehouse` (prendi la scheda dal magazzino)... |
| **ricetta** | l'elenco dei lavori e il loro ordine: `ricetta.yml` |
| **passo** | una riga della ricetta, per esempio `VAI_AL_MAGAZZINO` |
| **evento** | un messaggio che dice che una macchina ha cambiato qualcosa: lo ricevi in `ascolta.py` |

### Come va una produzione

Con i valori normali e la ricetta normale, in secondi dall'inizio:

| Secondo | Passo della ricetta | Che cosa succede |
|---|---|---|
| 24 | `VAI_AL_MAGAZZINO` | Kairos A arriva al magazzino |
| 29 | `ESTRAI_CASSETTO` | il magazzino porta fuori il cassetto 8, quello con i pezzi |
| 128 | `PRENDI_PEZZI` | Kairos A ha preso i due coperchi e la scheda |
| 139 | `RIMETTI_CASSETTO` | il magazzino ha rimesso a posto il cassetto 8 |
| 151 | `VAI_ALLA_BAIA` | Kairos A arriva alla baia di carico |
| 164 | `P9_ALLA_BAIA` | il pallet 9 arriva alla baia di carico |
| 182 | `CARICA_SCHEDA` | la scheda è sul pallet 9 |
| 248 | `P7_ALLA_BAIA` | il pallet 7 arriva alla baia di carico |
| 264 | `P9_IN_LINEA` | il pallet 9 arriva alla cella 1: era ripartito dopo la scheda, per lasciare la baia al 7 |
| 336 | `CARICA_COPERCHI` | i due coperchi sono sul pallet 7 |
| 355 | `AL_PARCHEGGIO` | Kairos A è tornato al parcheggio: fine |

Alcuni passi vanno **insieme**: mentre Kairos A va al magazzino, il magazzino porta fuori il cassetto. Un passo
parte quando sono finiti i passi scritti nel suo `dopo`.

Quando cambi `comanda.py` o `ricetta.yml` questi secondi cambiano: con `ascolta.py` misuri di quanto.

## 4. Che cosa non toccare

Tutto quello che non è uno dei tuoi tre file fa funzionare la fabbrica: se lo cambi, la fabbrica può non partire
più, oppure ICE Teach non la vede.

| Dove | Che cosa fa |
|---|---|
| `motore_studenti/` | legge i tuoi tre file, li controlla e spiega gli errori in italiano |
| `ice-frost-ext/` | la fabbrica simulata. Se sei curioso puoi **leggere** `resources/linea.yml` (le macchine e i loro tempi, misurati sulla fabbrica vera) e `src/Linea.lf` (l'elenco delle macchine) |
| `ice-frost/` | i modelli delle macchine, scritti in Lingua Franca |
| `ros_bridge/` | come si muovono i robot Kairos |
| `kafka/`, `utils/` | come la fabbrica vera scrive i suoi dati: ICE Teach li vuole proprio così |
| `docker-compose.yml`, `Dockerfile`, `README.md` fuori da qui | come partono i programmi; istruzioni per chi sviluppa |
