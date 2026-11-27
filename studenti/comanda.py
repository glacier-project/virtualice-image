# =====================================================================================
#  LA TUA FABBRICA
#
#  Qui comandi la fabbrica virtuale: cambi dei numeri e completi delle funzioni.
#  Dove vedi  ← COMPLETA  tocca a te: 8 esercizi (3.1-3.4, 4.1-4.2, 8.1-8.2).
#  Passo per passo: tutorial/tutorial_comanda.md
#
#  Per provare:  salva (Ctrl+S). Subito, nel log, vedi cosa ha capito la fabbrica:
#      Docker Desktop → Containers → virtualice-image → frost-ext → Logs
#      ✔ giusto  ✗ sbagliato (con la riga)  … da completare  ! fuori dai limiti  ℹ avviso
#  La fabbrica usa i nuovi valori dalla prossima volta che apri ICE Teach.
#
#  Regole d'oro di Python:
#    - i decimali si scrivono con il PUNTO:  12.5   (non 12,5)
#    - dopo  #  c'è un commento: Python lo ignora
#    - gli spazi all'inizio della riga contano: non toglierli e non aggiungerli a caso
# =====================================================================================


# -------------------------------------------------------------------------------------
#  LEZIONE 2 · Le variabili: comandare la fabbrica con dei numeri
# -------------------------------------------------------------------------------------

# Velocità del nastro trasportatore.
#   1 = normale,  2 = due volte più veloce,  0.5 = metà velocità   (da 0.25 a 5)
VELOCITA_NASTRO = 1

# Velocità dei robot mobili Kairos A e B (spostamenti e braccio).
#   1 = normale   (da 0.25 a 2)
VELOCITA_KAIROS = 1


# -------------------------------------------------------------------------------------
#  LEZIONE 3 · Le funzioni: fare i calcoli per le macchine
# -------------------------------------------------------------------------------------

# Una funzione riceve dei valori (i parametri, tra parentesi) e restituisce un
# risultato con  return.  Finché restituisce  None  la fabbrica usa il suo calcolo.

# 3.1  Il tempo per fare un tratto di nastro, alla velocità scelta.
#      Esempio: tempo normale 20 secondi, velocità 2   →   10 secondi
def tempo_con_velocita(tempo_normale, velocita):
    return None   # ← COMPLETA


# 3.2  La fabbrica misura i tempi del nastro in millisecondi (1 secondo = 1000 ms).
#      Esempio: 12.7 secondi   →   12700 millisecondi
def secondi_in_millisecondi(secondi):
    return None   # ← COMPLETA


# 3.3  Quanto dura una missione di un robot Kairos.
#      robot:          "kairos_a" o "kairos_b"
#      missione:       il nome della missione, per esempio "gotoWarehouse" (vai al magazzino)
#      durata_normale: i secondi che dura di solito (già con VELOCITA_KAIROS)
#      Le missioni che iniziano con "pick" (prendere un pezzo) sono delicate: durano il
#      DOPPIO. Tutte le altre durano come al solito.
#      Esempio: ("kairos_a", "pickBoardFromWarehouse", 20)  →  40
#               ("kairos_a", "gotoWarehouse", 20)           →  20
#      Aiuto: missione.startswith("pick") è vero se il nome inizia con "pick".
def durata_missione(robot, missione, durata_normale):
    return None   # ← COMPLETA


# 3.4  Ogni tratto del nastro può andare alla sua velocità.
#      tratto:         il numero del tratto, da 1 a 8
#      tempo_normale:  i secondi che un pallet ci mette a percorrerlo (già con VELOCITA_NASTRO)
#      Il tratto 2 è uno dei più lunghi: i pallet lo percorrono in METÀ tempo. Gli altri
#      tratti come al solito.
#      Esempio: (2, 20)  →  10          (1, 12.7)  →  12.7
#      Guarda in ICE Teach: dove corrono i pallet?
def tempo_tratto(tratto, tempo_normale):
    return None   # ← COMPLETA


# -------------------------------------------------------------------------------------
#  LEZIONE 4 · Le coordinate: muovere i robot nel laboratorio
# -------------------------------------------------------------------------------------

# Il pavimento del laboratorio è un piano con due assi, x e y, in metri.
# Alcuni punti dove vanno i robot (x, y):
#   magazzino            ( 2.93, -2.18)
#   baia di carico       ( 4.61, -2.10)

# Dove parcheggiano i Kairos: (x in metri, y in metri, angolo in gradi).
# L'angolo dice verso dove guarda il robot.
PARCHEGGIO_KAIROS_A = (2.28, -3.46, 92)
PARCHEGGIO_KAIROS_B = (1.21, -3.49, 86)

# 4.1  Il robot vuole l'angolo in radianti, non in gradi.
#      radianti = gradi × π ÷ 180     (π vale circa 3.1416)
#      Esempio: 180 gradi   →   3.1416 radianti
def gradi_in_radianti(gradi):
    return None   # ← COMPLETA


# 4.2  Il percorso del robot. Quando un Kairos va da un punto a un altro, dove si trova
#      durante il viaggio?
#      partenza, arrivo:  punti (x, y)      partenza[0] è la x, partenza[1] la y
#      frazione:          0 = alla partenza,  0.5 = a metà strada,  1 = all'arrivo
#      Restituisci il punto (x, y) dove si trova il robot.
#      Esempio: da (0, 0) a (4, 2), frazione 0.5   →   (2, 1)
#      Aiuto:   x = partenza[0] + (arrivo[0] - partenza[0]) * frazione   (e lo stesso per y)
#      Finché restituisce None il robot va dritto. Con la frazione 0 e 1 il punto deve
#      essere proprio la partenza e l'arrivo: in mezzo puoi fargli fare anche una curva!
def posizione(partenza, arrivo, frazione):
    return None   # ← COMPLETA


# -------------------------------------------------------------------------------------
#  LEZIONE 8 · I dizionari: dove partono i pallet     (prima fai le lezioni 5-7 in ascolta.py)
# -------------------------------------------------------------------------------------

# Un DIZIONARIO collega delle CHIAVI a dei VALORI:   {chiave: valore, chiave: valore, ...}
# Qui la chiave è il numero del pallet e il valore il tratto del nastro dove parte.
# Esempio:  {4: 1, ...}  il pallet 4 parte nel tratto 1.
#
# Regole: ci sono tutti i pallet da 1 a 10, una volta sola; partono nei tratti 1 2 3 6 7 8
# (il 4 e il 5 sono troppo corti); al massimo 3 pallet nello stesso tratto.
#
# 8.1  Il pallet 9 parte nel tratto 3. Spostalo nel tratto 8.                ← COMPLETA
#      Arriva alla baia di carico prima o dopo? Misuralo con ascolta.py (8.3).
# 8.2  Fai una fila: 3 pallet nel tratto 1. Ora ce n'è uno solo: spostane    ← COMPLETA
#      altri 2 da altri tratti.
#      Poi prova con 4 e leggi che cosa risponde il log.
PALLET_INIZIALI = {4: 1, 7: 2, 6: 2, 9: 3, 10: 6, 5: 6, 8: 7, 2: 7, 3: 8, 1: 8}
