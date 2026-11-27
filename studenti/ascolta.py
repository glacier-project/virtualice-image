# =====================================================================================
#  ASCOLTA LA FABBRICA
#
#  Ogni volta che una macchina cambia qualcosa arriva un EVENTO.  Ogni evento ha 4 parti:
#
#     e.secondi    quando è successo: secondi dall'inizio della produzione
#     e.macchina   chi:   "nastro"  "magazzino"  "kairos_a"  "kairos_b"
#                         (kairos_b lavora solo se lo metti nella ricetta: lezione 9)
#     e.cosa       cosa:  "occupato"   vero/falso (True/False): la macchina sta lavorando?
#                                      (per il magazzino: c'è un cassetto fuori?)
#                         "missione"   il nome del lavoro che inizia ("" quando finisce)
#                         "esito"      il lavoro è andato bene? True/False
#                         "posizione"  dove si trova un Kairos: [x, y] in metri
#                         "pallet"     un pallet entra in un tratto del nastro: [pallet, tratto]
#                         "contenuto"  cosa c'è su un pallet: [pallet, posto, codice]
#                                      codici: 10 scheda, 11 e 12 coperchi, 0 niente
#                         "cassetto"   il cassetto del magazzino nella baia (0: nessuno)
#     e.valore     il valore (un numero, un testo, True/False o una lista)
#
#  Dove vedi  ← COMPLETA  tocca a te: 10 esercizi (5.2, 6.1, 7.1-7.3, 7.5, 8.3-8.6).
#  Passo per passo: tutorial/tutorial_ascolta.md
#
#  Per provare:  salva (Ctrl+S). Il programma riparte da solo e rilegge la produzione
#  dall'inizio: non serve riaprire ICE Teach. Quello che stampi lo leggi in:
#      Docker Desktop → Containers → virtualice-image → ascolta → Logs
# =====================================================================================

import math

from fabbrica import ascolta


# -------------------------------------------------------------------------------------
#  LEZIONE 7 · Gli oggetti: una classe per le macchine
# -------------------------------------------------------------------------------------

# Una CLASSE è uno stampo. Dice cosa RICORDA ogni macchina (gli attributi: self.nome,
# self.lavori...) e cosa SA FARE (i metodi: le funzioni scritte dentro la classe).
# Con lo stampo crei tanti OGGETTI, uno per macchina:  Macchina("kairos_a")
# Dentro i metodi, self è l'oggetto stesso: self.lavori sono i lavori di QUESTA macchina.
# (Anche  e  è un oggetto: e.secondi e e.macchina sono i suoi attributi.)
# Appena salvi, il log dice se la classe funziona: ✔ ✗ …

class Macchina:

    # __init__ prepara un oggetto nuovo. Già pronto.
    def __init__(self, nome):
        self.nome = nome
        self.lavori = 0            # quanti lavori ha iniziato
        self.secondi_lavoro = 0    # per quanti secondi ha lavorato, in tutto
        self.inizio = 0            # quando è iniziato il lavoro di adesso

    # 7.1  aggiorna riceve OGNI evento, ma guarda solo i suoi.
    #      Quando un lavoro finisce (valore False) aggiungi a self.secondi_lavoro
    #      quanto è durato: e.secondi - self.inizio                        ← COMPLETA
    def aggiorna(self, e):
        if e.macchina != self.nome or e.cosa != "occupato":
            return                  # non è per me: esco subito
        if e.valore == True:        # inizia un lavoro
            self.lavori = self.lavori + 1
            self.inizio = e.secondi

    # 7.2  Che percentuale del tempo ha lavorato la macchina, da 0 a 100?
    #      Esempio: 40 secondi di lavoro, adesso è il secondo 100   →   40
    #      Attento: se adesso è 0 restituisci 0 (non si divide per zero!)  ← COMPLETA
    def percentuale(self, adesso):
        return None


# -------------------------------------------------------------------------------------
#  Le variabili che servono PRIMA del ciclo (contatori e memorie)
# -------------------------------------------------------------------------------------
missioni_kairos = 0     # 6.1

# 7.3  Un oggetto per ogni macchina da tenere d'occhio. Aggiungi alla lista
#      il magazzino.                                                     ← COMPLETA
#      Aiuto: macchine = [Macchina("kairos_a"), Macchina(...)]
macchine = [Macchina("kairos_a")]
ultimo_rapporto = 0     # 7.5

viaggio_9 = []          # 8.3  i tratti dove passa il pallet 9, in ordine: una LISTA
inizio_missione = {}    # 8.4  macchina → quando è iniziata la sua missione: un DIZIONARIO
metri_kairos_a = 0      # 8.5  quanti metri ha fatto Kairos A
ultimo_punto = None     # 8.5  dov'era Kairos A l'ultima volta: [x, y]  (None: ancora nessun punto)
pallet_pieni = {}       # 8.6  pallet → i 3 pezzi che porta, per esempio {9: [10, 0, 0]}


print("In ascolto della fabbrica: apri ICE Teach...")

# Il ciclo  for  ripete le righe rientrate (4 spazi) per OGNI evento che arriva.
for e in ascolta():

    # ---------------------------------------------------------------------------------
    #  LEZIONE 5 · il ciclo for, if e print
    # ---------------------------------------------------------------------------------

    # 5.1  Già pronto: stampa ogni lavoro che inizia, con chi lo fa.
    if e.cosa == "missione" and e.valore != "":
        print(e.secondi, e.macchina, "inizia", e.valore)

    # 5.2  Stampa in che tratto del nastro entra il pallet numero 9.        ← COMPLETA
    #      Aiuto: per "pallet" il valore è una lista [pallet, tratto]:
    #             e.valore[0] è il numero del pallet, e.valore[1] il tratto


    # ---------------------------------------------------------------------------------
    #  LEZIONE 6 · i contatori
    # ---------------------------------------------------------------------------------

    # 6.1  Conta le missioni del Kairos: ogni volta che "kairos_a"
    #      inizia una missione (valore diverso da "") aggiungi 1 a missioni_kairos
    #      e stampa quante sono finora.                                     ← COMPLETA
    #      Aiuto: missioni_kairos = missioni_kairos + 1


    # ---------------------------------------------------------------------------------
    #  LEZIONE 7 · gli oggetti al lavoro
    # ---------------------------------------------------------------------------------

    # 7.4  Già pronto: ogni evento va a tutte le macchine (ognuna prende solo i suoi).
    for m in macchine:
        m.aggiorna(e)

    # 7.5  Ogni 60 secondi stampa un rapporto: per ogni macchina della lista
    #      il nome, i lavori e la percentuale (arrotondata: round(...)).    ← COMPLETA
    #      Aiuto: if e.secondi - ultimo_rapporto >= 60:
    #                 ultimo_rapporto = e.secondi
    #                 for m in macchine:
    #                     print(...)
    #      La macchina che lavora di più rallenta tutte le altre: è il COLLO DI BOTTIGLIA.


    # ---------------------------------------------------------------------------------
    #  LEZIONE 8 · liste e dizionari   (8.1 e 8.2 sono in comanda.py)
    # ---------------------------------------------------------------------------------

    # 8.3  Una LISTA: il viaggio del pallet 9. Ogni volta che entra in un tratto, aggiungi
    #      il tratto in fondo alla lista viaggio_9 e stampala.               ← COMPLETA
    #      Aiuto: viaggio_9.append(e.valore[1])
    #      Esempio: [3]  poi  [3, 6]  poi  [3, 6, 7] ...
    #      Finché non ha una baia dove andare il pallet gira sul nastro: quanti giri fa?


    # 8.4  Un DIZIONARIO: quanto dura ogni missione. Quando una missione inizia (cosa "missione",
    #      valore diverso da "") ricorda quando:   inizio_missione[e.macchina] = e.secondi
    #      Quando finisce (valore uguale a "") stampa la macchina e quanti secondi è durata:
    #      e.secondi - inizio_missione[e.macchina]                           ← COMPLETA
    #      Così funziona per tutti e due i Kairos. Ancora meglio: stampa anche il NOME della
    #      missione (aiuto: un secondo dizionario, nome_missione).
    #      Poi cambia VELOCITA_KAIROS in comanda.py: le durate cambiano come ti aspetti?


    # 8.5  Quanti metri fa Kairos A? Quando arriva una "posizione" di "kairos_a", aggiungi a
    #      metri_kairos_a la distanza dall'ultimo punto, poi ricorda il punto nuovo.
    #      Aiuto: math.dist(ultimo_punto, e.valore) è la distanza tra due punti.
    #      Attento: la prima volta ultimo_punto è None, non c'è un punto prima.   ← COMPLETA
    #      Stampa i metri (arrotondati: round(metri_kairos_a, 1)) quando Kairos A finisce una
    #      missione. Se in comanda.py gli fai fare una curva (4.2), i metri crescono?


    # 8.6  Che cosa c'è su ogni pallet? Quando arriva un "contenuto" ([pallet, posto, codice])
    #      metti il codice nel posto giusto della lista di quel pallet, poi stampa
    #      pallet_pieni.                                                    ← COMPLETA
    #      Aiuto: pallet, posto, codice = e.valore
    #             if pallet not in pallet_pieni:
    #                 pallet_pieni[pallet] = [0, 0, 0]
    #             pallet_pieni[pallet][posto - 1] = codice      (il posto 1 è l'elemento 0!)
    #      Alla fine: quali pallet portano la scheda (10)?
