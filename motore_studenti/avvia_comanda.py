"""Applies the students' studenti/comanda.py and studenti/ricetta.yml to the line, at every start of the
frost-ext container (before script/wait_unity.py): values, functions and recipe checked, explained in Italian in
the container log, then written to the run configuration Frost reads at start (ice-frost-ext/resources/linea.yml),
the scheduler's files (ice-frost-ext/resources/motore/ricetta_*, by ice-frost-ext/script/ricetta.py) and the
Kairos parking poses and paths (ros_bridge/kairos_waypoints.json). Always starts from the pristine copies in
originali/ (made at build).

Never stops the line: whatever is wrong in comanda.py (an error, exit(), a loop that never ends) or in the recipe,
the normal value (the normal recipe) is used and the reason printed.

The check runs in a child process killed after UCCIDI_DOPO seconds (see there).
--guarda: runs on next to the line and checks both files again every time one is saved (studenti/ is mounted from
the PC), printing the same lines but writing nothing: the students see at once what the factory understood; the
values count from the next ICE Teach start.
    VIRTUALICE_APP=<copy of /app> python3 motore_studenti/avvia_comanda.py [--guarda]     # outside the container
"""
import collections
import importlib.util
import json
import math
import os
import shutil
import signal
import subprocess
import sys
import threading
import time
import traceback
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
from errori import riga, spiega  # noqa: E402
import controlla_ricetta  # noqa: E402
import esercizi_ricetta  # noqa: E402

APP = Path(os.environ.get("VIRTUALICE_APP", Path(__file__).resolve().parents[1]))
ORIGINALI = APP / "originali"
CONFIG = APP / "ice-frost-ext" / "resources" / "linea.yml"
MOTORE = APP / "ice-frost-ext" / "resources" / "motore"   # the scheduler's files, from the recipe
PARCHEGGI = APP / "ros_bridge" / "kairos_waypoints.json"
COMANDA = APP / "studenti" / "comanda.py"
RICETTA = APP / "studenti" / "ricetta.yml"
# what this writes, and the pristine copy of each in ORIGINALI (same name)
SCRITTI = (CONFIG, PARCHEGGI, MOTORE / "ricetta_compiti.yml", MOTORE / "ricetta_piano.json")

sys.path.insert(0, str(APP / "ice-frost-ext" / "script"))
import ricetta  # noqa: E402

# name: (minimum, maximum, normal value)
LIMITI = {"VELOCITA_NASTRO": (0.25, 5, 1), "VELOCITA_KAIROS": (0.25, 2, 1)}


INTERCHANGES = ("EM", "LD", "IC", "HB", "FA")   # the conveyor model's interchanges; not in linea.yml: 7000 ms
SECONDI_MAX = 10   # comanda.py and its functions together: more is a loop that never ends
# SIGALRM stops Python code only: C code (sum(range(10**12))) or a thread comanda.py starts outlive it. So the
# check runs in a child process (--salva / --prova), killed a little after SECONDI_MAX.
UCCIDI_DOPO = SECONDI_MAX + 5


class Lento(BaseException):
    """comanda.py takes too long. BaseException: the checks' own `except Exception` let it through."""


def _sveglia(*_):
    raise Lento()


def scrivi(testo=""):
    print(testo, flush=True)


def riga_nel_file(errore, funzione=None):
    """Line of comanda.py where an exception was raised; else the `def` line of funzione (the call itself
    failed, e.g. a parameter added or removed), or "?"."""
    righe = [f.lineno for f in traceback.extract_tb(errore.__traceback__) if f.filename == str(COMANDA)]
    return righe[-1] if righe else getattr(getattr(funzione, "__code__", None), "co_firstlineno", "?")


def carica():
    """The students' module, or None (problem printed)."""
    if not COMANDA.is_file():
        scrivi("  ✗ non trovo comanda.py (rinominato o cancellato?): rimettilo nella cartella studenti")
        scrivi("    → la fabbrica usa TUTTI i valori normali.")
        return None
    spec = importlib.util.spec_from_file_location("comanda", COMANDA)
    modulo = importlib.util.module_from_spec(spec)
    try:
        spec.loader.exec_module(modulo)
        return modulo
    except SyntaxError as e:
        numero, testo = riga(e)
        scrivi(f"  ✗ comanda.py, riga {numero}: {spiega(e, 'comanda')}")
        if testo:
            scrivi(f"      {testo.rstrip()}")
    except SystemExit:
        scrivi("  ✗ comanda.py chiama exit(): così si ferma tutto, toglilo")
    except Exception as e:
        scrivi(f"  ✗ comanda.py, riga {riga_nel_file(e)}: {spiega(e, 'comanda')}")
    scrivi("    → la fabbrica usa TUTTI i valori normali. Correggi e salva.")
    return None


def numero(valore):
    """A real number: not True/False, not nan or inf (they would reach the line as nonsense)."""
    if not isinstance(valore, (int, float)) or isinstance(valore, bool):
        return False
    try:
        return math.isfinite(valore) and abs(valore) < 1e15
    except OverflowError:   # an int too big for a float
        return False


def variabile(modulo, nome):
    minimo, massimo, normale = LIMITI[nome]
    valore = getattr(modulo, nome, normale)
    # any int or float but nan is a number here: too big (1e20) or inf is out of the limits, not "not a number"
    if not (isinstance(valore, (int, float)) and not isinstance(valore, bool) and valore == valore):
        consiglio = "  (hai usato la virgola? i decimali vogliono il punto: 12.5)" if isinstance(valore, tuple) else ""
        scrivi(f"  ✗ {nome} deve essere un numero, hai scritto {valore!r}{consiglio}: uso {normale}")
        return normale
    if valore < minimo or valore > massimo:
        limite = minimo if valore < minimo else massimo
        scritto = valore if abs(valore) < 1e15 else "un numero enorme"   # Python cannot even print 10**5000
        scrivi(f"  ! {nome} = {scritto} è fuori dai limiti ({minimo} - {massimo}): uso {limite}")
        return limite
    return valore


def prova(modulo, nome, casi, normale, positivo=True):
    """The students' function if it passes the cases, else the normal one (reason printed). Also after the cases
    the line never gets a wrong value from it: where it does not give a number (> 0 with positivo), the normal
    function's (reason printed once)."""
    funzione = getattr(modulo, nome, None)
    if not callable(funzione):
        scrivi(f"  ✗ {nome}: la funzione non c'è più (cancellata o rinominata?): uso quella della fabbrica")
        return normale
    for i, (ingressi, atteso) in enumerate(casi):
        chiamata = f"{nome}({', '.join(map(repr, ingressi))})"
        try:
            risultato = funzione(*ingressi)
        except Exception as e:
            scrivi(f"  ✗ {chiamata}, riga {riga_nel_file(e, funzione)}: {spiega(e, 'comanda')}: uso quella della fabbrica")
            return normale
        if risultato is None and i == 0:
            scrivi(f"  … {nome}: non ancora completata (restituisce None: manca return? print non basta): "
                   "uso quella della fabbrica")
            return normale
        if risultato is None:   # right for the first cases, then no return for this one
            scrivi(f"  ✗ {chiamata} non restituisce niente (None): manca un return per questo caso? "
                   "uso quella della fabbrica")
            return normale
        if not numero(risultato) or abs(risultato - atteso) > 0.001 * max(1, abs(atteso)):
            scrivi(f"  ✗ {chiamata} dovrebbe dare {atteso}, dà {risultato!r}: uso quella della fabbrica")
            return normale
    scrivi(f"  ✔ {nome}: giusta! La fabbrica usa la TUA funzione")
    detto = []

    def sicura(*ingressi):
        try:
            r = funzione(*ingressi)
            problema = None if numero(r) and (r > 0 or not positivo) else f"dà {r!r}"
        except Exception as e:
            problema = f"riga {riga_nel_file(e, funzione)}: {spiega(e, 'comanda')}"
        if problema is None:
            return r
        if not detto:
            detto.append(1)
            scrivi(f"  ✗ {nome}({', '.join(map(repr, ingressi))}) {problema}: lì uso quella della fabbrica")
        return normale(*ingressi)
    return sicura


def chiama(funzione, nome, ingressi, normale, minimo, massimo, problemi, troppo_poco=""):
    """funzione(*ingressi) of the students, for one value of the line: a number between minimo and massimo, else
    the limit (too little / too much) or normale (an error). The problem is added to problemi: (symbol, text),
    "!" a value moved to a limit, "✗" an error."""
    chiamata = f"{nome}({', '.join(repr(round(x, 1) if isinstance(x, float) else x) for x in ingressi)})"
    try:
        r = funzione(*ingressi)
    except Exception as e:
        problemi.add(("✗", f"{nome}, riga {riga_nel_file(e, funzione)}: {spiega(e, 'comanda')}"))
        return normale
    if not numero(r):
        problemi.add(("✗", f"{chiamata} dà {r!r}: serve un numero di secondi"
                           + ("  (manca return? print non basta)" if r is None else "")))
        return normale
    if r < minimo:
        problemi.add(("!", f"{chiamata} = {r}: troppo poco{troppo_poco}: uso il minimo, {round(minimo, 1)}"))
        return minimo
    if r > massimo:
        problemi.add(("!", f"{chiamata} = {r}: troppo, uso il massimo, {round(massimo, 1)} secondi"))
        return massimo
    return r


def primo_problema(problemi):
    """One line for a function called for many values: its worst problem (errors first), if any."""
    if problemi:
        simbolo, testo = min(problemi, key=lambda p: (p[0] != "✗", p[1]))
        altri = len(problemi) - 1
        scrivi(f"  {simbolo} {testo}" + {0: "", 1: " (e un altro caso)"}.get(altri, f" (e altri {altri} casi)"))


def missioni(durata_missione, durate, velocita, con_velocita):
    """Kairos mission durations through durata_missione (the students', checked by prova(), or the normal one).
    A Kairos goes at most twice as fast as normal, speed and durata_missione together."""
    problemi, nuove = set(), {}
    for robot, per_missione in durate.items():
        nuove[robot] = {}
        for missione, durata in per_missione.items():
            valori = []
            for d in durata if isinstance(durata, list) else [durata]:
                normale = max(con_velocita(d, velocita), d / 2)
                valori.append(round(chiama(durata_missione, "durata_missione", (robot, missione, normale), normale,
                                           d / 2, max(normale, 600), problemi,
                                           ", un Kairos va al massimo il doppio del normale"), 2))
            nuove[robot][missione] = valori if isinstance(durata, list) else valori[0]
    primo_problema(problemi)
    return nuove


def tratti(tempo_tratto, tempi):
    """The conveyor segments' times through tempo_tratto (the students', checked by prova(), or the normal one):
    {segment number: seconds} -> the same, between 1 and 120 s."""
    problemi = set()
    nuovi = {n: chiama(tempo_tratto, "tempo_tratto", (n, normale), normale, 1, 120, problemi)
             for n, normale in tempi.items()}
    primo_problema(problemi)
    return nuovi


def parcheggio(modulo, nome, normale, radianti):
    valore = getattr(modulo, nome, normale)
    if not (isinstance(valore, (tuple, list)) and len(valore) == 3 and all(numero(v) for v in valore)):
        consiglio = ("  (hai usato la virgola nei decimali? 2.28 vuole il punto)"
                     if isinstance(valore, (tuple, list)) and len(valore) > 3 else "")
        scrivi(f"  ✗ {nome} deve essere (x, y, angolo), tre numeri tra parentesi{consiglio}: uso {normale}")
        valore = normale
    x, y, gradi = valore
    if not (-20 <= x <= 20 and -20 <= y <= 20):
        scrivi(f"  ! {nome}: ({x}, {y}) è fuori dal laboratorio: uso {normale}")
        x, y, gradi = normale
    return [round(x, 3), round(y, 3), round(radianti(gradi), 4)]


PASSI_PERCORSO = 40   # a path is the students' posizione() at 41 fractions: 0, 0.025, ... 1


def chiave(punto):
    """A place as ros_bridge looks it up (ros_bridge.path_key)."""
    return f"{punto[0]:.2f},{punto[1]:.2f}"


def percorsi(modulo, parcheggi):
    """The Kairos paths through the students' posizione(partenza, arrivo, frazione), for every trip a robot can
    make (between its parking and the ends of its missions): {robot: {"x,y|x,y": [[x, y], ...]}} for
    ros_bridge. None (the robots go straight) if posizione is missing, not done yet or wrong."""
    funzione = getattr(modulo, "posizione", None)
    if not callable(funzione):
        scrivi("  ✗ posizione: la funzione non c'è più (cancellata o rinominata?): i robot vanno dritti")
        return None
    tutti = {}
    for robot in ("kairos_a", "kairos_b"):
        luoghi = {chiave(p): (p[0], p[1]) for p in parcheggi[robot].values()}   # parking and mission ends
        tutti[robot] = {}
        for partenza in luoghi.values():
            for arrivo in luoghi.values():
                if partenza == arrivo:
                    continue
                punti = []
                for i in range(PASSI_PERCORSO + 1):
                    frazione = i / PASSI_PERCORSO
                    chiamata = f"posizione({partenza}, {arrivo}, {frazione})"
                    try:
                        r = funzione(partenza, arrivo, frazione)
                    except Exception as e:
                        scrivi(f"  ✗ {chiamata}, riga {riga_nel_file(e, funzione)}: {spiega(e, 'comanda')}: "
                               "i robot vanno dritti")
                        return None
                    if r is None:
                        scrivi("  … posizione: non ancora completata (restituisce None: manca return? print non "
                               "basta): i robot vanno dritti")
                        return None
                    if not (isinstance(r, (tuple, list)) and len(r) == 2 and all(numero(v) for v in r)):
                        scrivi(f"  ✗ {chiamata} dà {r!r}: serve un punto (x, y): i robot vanno dritti")
                        return None
                    if not (-20 <= r[0] <= 20 and -20 <= r[1] <= 20):
                        scrivi(f"  ! {chiamata} dà ({r[0]}, {r[1]}): è fuori dal laboratorio: i robot vanno dritti")
                        return None
                    punti.append([round(r[0], 3), round(r[1], 3)])
                salto = max(0.5, math.dist(partenza, arrivo) / 4)   # metres between two of the 41 points
                for i in range(PASSI_PERCORSO):
                    if math.dist(punti[i], punti[i + 1]) > salto:
                        scrivi(f"  ✗ posizione({partenza}, {arrivo}, ...): tra frazione {i / PASSI_PERCORSO} e "
                               f"{(i + 1) / PASSI_PERCORSO} il robot salta da {tuple(punti[i])} a {tuple(punti[i + 1])}: "
                               "deve muoversi un po' alla volta. I robot vanno dritti")
                        return None
                for frazione, punto, atteso, dove in ((0, punti[0], partenza, "alla partenza"),
                                                      (1, punti[-1], arrivo, "all'arrivo")):
                    if abs(punto[0] - atteso[0]) > 0.05 or abs(punto[1] - atteso[1]) > 0.05:
                        scrivi(f"  ✗ posizione({partenza}, {arrivo}, {frazione}) dà ({punto[0]}, {punto[1]}), ma con "
                               f"frazione {frazione} il robot è {dove}, {atteso}: i robot vanno dritti")
                        return None
                tutti[robot][f"{chiave(partenza)}|{chiave(arrivo)}"] = punti
    scrivi("  ✔ posizione: giusta! I Kairos seguono il TUO percorso")
    return tutti


TRATTI_INIZIALI = (1, 2, 3, 6, 7, 8)   # where the conveyor model places pallets at start (4 and 5 are short)
PER_TRATTO = 3                         # pallets in one segment at start: a segment has 4 places


def pallet_iniziali(modulo, normale):
    """[[segment, pallet], ...] for the conveyor's initial_pallets from the students' PALLET_INIZIALI
    {pallet: segment number}, in its order; normale if it is wrong (reason printed). The model wants every
    pallet 1-10 once."""
    valore = getattr(modulo, "PALLET_INIZIALI", None)
    problema = None
    if valore is None:
        return normale
    if not isinstance(valore, dict):
        problema = "deve essere un dizionario  {pallet: tratto, ...}  tra parentesi graffe"
    elif sorted(k for k in valore if numero(k)) != list(range(1, 11)) or len(valore) != 10:
        mancano = [p for p in range(1, 11) if p not in valore]
        problema = ("ci vogliono tutti i pallet da 1 a 10, una volta sola"
                    + (f": manca{'no' if len(mancano) > 1 else ''} {', '.join(map(str, mancano))}" if mancano else ""))
    else:
        for pallet, tratto in valore.items():
            if tratto not in TRATTI_INIZIALI or not numero(tratto):
                problema = (f"il pallet {pallet} è nel tratto {tratto!r}: i pallet partono nei tratti "
                            f"{', '.join(map(str, TRATTI_INIZIALI))} (il 4 e il 5 sono troppo corti)")
                break
            if list(valore.values()).count(tratto) > PER_TRATTO:
                problema = f"nel tratto {tratto} ci sono più di {PER_TRATTO} pallet: non ci stanno"
                break
    if problema:
        scrivi(f"  ✗ PALLET_INIZIALI {problema}: uso la partenza normale")
        return normale
    return [[f"Segment_{int(tratto)}", int(pallet)] for pallet, tratto in valore.items()]


CONOSCIUTE = set(LIMITI) | {"PARCHEGGIO_KAIROS_A", "PARCHEGGIO_KAIROS_B", "PALLET_INIZIALI"}


def sconosciute(modulo):
    """Variables of comanda.py the factory does not use: a misspelt name changes nothing, silently."""
    for nome in sorted(vars(modulo)):
        valore = getattr(modulo, nome)
        if nome.startswith("_") or callable(valore) or type(valore).__name__ == "module" or nome in CONOSCIUTE:
            continue
        simile = next((c for c in CONOSCIUTE if c.lower() == nome.lower()), None)
        consiglio = f" (forse volevi scrivere {simile}? maiuscole e minuscole contano)" if simile else ""
        scrivi(f"  ℹ {nome}: la fabbrica non usa questa variabile{consiglio}")


def comanda(modulo, config, parcheggi):
    """Lessons 2, 3, 4 and 8: comanda.py into the run configuration (config, linea.yml) and the Kairos poses."""
    r = config["reactors"]
    scrivi("Lezione 2 · le variabili")
    sconosciute(modulo)
    nastro, kairos = variabile(modulo, "VELOCITA_NASTRO"), variabile(modulo, "VELOCITA_KAIROS")
    scrivi(f"  nastro ×{nastro}   Kairos ×{kairos}")

    scrivi("Lezione 3 · le funzioni")
    con_velocita = prova(modulo, "tempo_con_velocita", [((20, 2), 10), ((12.7, 1), 12.7), ((10, 0.5), 20)],
                         lambda tempo, velocita: tempo / velocita)
    in_ms = prova(modulo, "secondi_in_millisecondi", [((12.7,), 12700), ((1,), 1000), ((0.5,), 500)],
                  lambda secondi: secondi * 1000)
    durata = prova(modulo, "durata_missione", [(("kairos_a", "pickBoardFromWarehouse", 20), 40),
                                               (("kairos_a", "gotoWarehouse", 20), 20),
                                               (("kairos_b", "pickCovertopFromPallet", 15), 30),
                                               (("kairos_b", "home", 10), 10)],
                   lambda robot, missione, durata_normale: durata_normale)
    tempo_tratto = prova(modulo, "tempo_tratto", [((2, 20), 10), ((1, 12.7), 12.7), ((2, 10.1), 5.05), ((5, 6.9), 6.9)],
                         lambda tratto, tempo_normale: tempo_normale)
    durate = {robot: r[robot]["parameters"]["durations"] for robot in ("kairos_a", "kairos_b")}
    for robot, nuove in missioni(durata, durate, kairos, con_velocita).items():
        r[robot]["parameters"]["durations"] = nuove
    # the conveyor speed goes to the 8 segments (and tempo_tratto) and the 5 interchanges between the two belts
    # (the bays keep their own times): normal time in ms -> seconds -> new time -> ms
    nastro_parti = r["conveyor"]["reactors"]["conveyor_belt"]["reactors"]
    for scambio in INTERCHANGES:
        nastro_parti.setdefault(scambio, {}).setdefault("parameters", {}).setdefault("interchange_time", 7000)
    segmenti = {int(nome.split("_")[1]): parte["parameters"] for nome, parte in nastro_parti.items()
                if nome.startswith("Segment_")}
    secondi = tratti(tempo_tratto, {n: con_velocita(par["segment_time"] / 1000, nastro) for n, par in segmenti.items()})
    for n, par in segmenti.items():
        par["segment_time"] = max(1, int(round(in_ms(secondi[n]))))
    for scambio in INTERCHANGES:
        par = nastro_parti[scambio]["parameters"]
        par["interchange_time"] = max(1, int(round(in_ms(con_velocita(par["interchange_time"] / 1000, nastro)))))

    scrivi("Lezione 4 · le coordinate")
    radianti = prova(modulo, "gradi_in_radianti", [((180,), math.pi), ((90,), math.pi / 2), ((0,), 0)], math.radians,
                     positivo=False)
    for nome, robot in (("PARCHEGGIO_KAIROS_A", "kairos_a"), ("PARCHEGGIO_KAIROS_B", "kairos_b")):
        x, y, th = parcheggi[robot]["home"]
        posa = parcheggio(modulo, nome, (x, y, round(math.degrees(th))), radianti)
        parcheggi[robot]["initial"] = parcheggi[robot]["home"] = posa
        scrivi(f"  {robot} parcheggia in x={posa[0]} y={posa[1]}, angolo {posa[2]} radianti")
    strade = percorsi(modulo, parcheggi)   # after the parkings: they are places the robots go to
    if strade:
        parcheggi["percorsi"] = strade

    scrivi("Lezione 8 · i dizionari")
    controller = nastro_parti["controller"]["parameters"]
    controller["initial_pallets"] = pallet_iniziali(modulo, controller["initial_pallets"])
    per_tratto = {}
    for segmento, pallet in controller["initial_pallets"]:
        per_tratto.setdefault(int(segmento.split("_")[1]), []).append(pallet)
    scrivi("  pallet alla partenza: " + "   ".join(f"tratto {t}: {', '.join(map(str, ps))}"
                                                   for t, ps in sorted(per_tratto.items())))
    nel_tratto_1 = len(per_tratto.get(1, []))
    for numero, titolo, fatto, ancora in (
            ("8.1", "il pallet 9 nel tratto 8", 9 in per_tratto.get(8, []), "il pallet 9 non parte ancora lì"),
            ("8.2", "3 pallet nel tratto 1", nel_tratto_1 == 3,
             f"nel tratto 1 ce n'è {nel_tratto_1}" if nel_tratto_1 == 1 else f"nel tratto 1 ce ne sono {nel_tratto_1}")):
        scrivi(f"  ✔ {numero} {titolo}" if fatto else f"  … {numero} {titolo}: {ancora}")


def la_ricetta(config, salva):
    """Lesson 9: studenti/ricetta.yml checked (controlla_ricetta.py) and, if right, translated for the
    scheduler; else the normal recipe stays (the files in originali/)."""
    scrivi("Lezione 9 · la ricetta")
    try:
        passi = controlla_ricetta.leggi(RICETTA)
        controlla_ricetta.controlla(passi, config)
    except Exception as e:   # Sbagliata, or a case the check does not know: never comanda.py's values lost for it
        if not isinstance(e, controlla_ricetta.Sbagliata):
            traceback.print_exc()
            e = "non riesco a capirla (problema inatteso): controlla l'ultima riga che hai cambiato"
        scrivi(f"  ✗ ricetta.yml, {e}")
        scrivi("    → la fabbrica usa la ricetta normale. Correggi e salva. (Gli esercizi 9.1-9.8 li controllo "
               "quando la ricetta è giusta.)")
        return
    config["reactors"]["scheduler"]["parameters"]["task_mapping"] = ricetta.task_mapping(passi)
    if salva:
        ricetta.write_steps(passi, MOTORE)
        ricetta.write_plan(passi, MOTORE)
    scrivi(f"  ✔ ricetta.yml: giusta, {len(passi)} passi. La fabbrica usa la TUA ricetta")
    for simbolo, testo in esercizi_ricetta.controlla(passi, controlla_ricetta.aspetta(passi)):
        scrivi(f"  {simbolo} {testo}")


def applica(modulo, salva=True):
    """comanda.py (if it could be read: modulo) and the recipe into the files the line reads (salva)."""
    config = yaml.safe_load(open(ORIGINALI / "linea.yml"))
    parcheggi = json.load(open(ORIGINALI / "kairos_waypoints.json"))
    if modulo is not None:
        comanda(modulo, config, parcheggi)
    la_ricetta(config, salva)
    if salva:
        yaml.safe_dump(config, open(CONFIG, "w"), sort_keys=False)
        json.dump(parcheggi, open(PARCHEGGI, "w"), indent=1)


def originali():
    for file in SCRITTI:
        shutil.copy(ORIGINALI / file.name, file)


def controlla(salva):
    """Check comanda.py and the recipe and (salva) write the run configuration: never raises, never longer
    than SECONDI_MAX."""
    if salva:   # first the normal factory: if this process dies halfway (out of memory...), the line runs with it
        originali()
    signal.signal(signal.SIGALRM, _sveglia)
    signal.alarm(SECONDI_MAX)
    try:
        applica(carica(), salva)
        return
    except Lento:
        problema = f"comanda.py ci mette più di {SECONDI_MAX} secondi: un ciclo che non si ferma mai?"
    except SystemExit:
        problema = "una funzione di comanda.py chiama exit(): così si ferma tutto, toglilo"
    except Exception:
        traceback.print_exc()
        problema = "problema inatteso"
    finally:
        signal.alarm(0)
    scrivi(f"  ✗ {problema}")
    scrivi("    → la fabbrica usa TUTTI i valori normali e la ricetta normale. Correggi e salva.")
    if salva:
        originali()   # applica() may have written half of it


def ultime_modifiche():
    """When comanda.py and ricetta.yml were last saved (None: missing, or the editor is replacing it)."""
    tempi = []
    for file in (COMANDA, RICETTA):
        try:
            tempi.append(file.stat().st_mtime)
        except OSError:
            tempi.append(None)
    return tempi


MAX_RIGHE = 300   # lines of the check passed on to the log: a print in an endless loop must not flood it


def in_disparte(salva):
    """controlla(salva) in a child process, killed after UCCIDI_DOPO seconds. Its output goes to the log, at most
    MAX_RIGHE lines (then the last few)."""
    figlio = subprocess.Popen([sys.executable, __file__, "--salva" if salva else "--prova"], stdout=subprocess.PIPE,
                              stderr=subprocess.STDOUT, text=True, errors="replace")
    righe, ultime = [0], collections.deque(maxlen=5)

    def passa():
        for linea in figlio.stdout:
            righe[0] += 1
            if righe[0] <= MAX_RIGHE:
                print(linea, end="", flush=True)
            else:
                ultime.append(linea)

    lettore = threading.Thread(target=passa, daemon=True)
    lettore.start()
    problema = None
    try:
        figlio.wait(timeout=UCCIDI_DOPO)
    except subprocess.TimeoutExpired:
        figlio.kill()
        figlio.wait()
        problema = f"comanda.py ci mette più di {SECONDI_MAX} secondi: un ciclo che non si ferma mai?"
    lettore.join(timeout=5)
    if righe[0] > MAX_RIGHE:
        scrivi(f"  ✗ comanda.py ha stampato {righe[0]} righe: ne mostro {MAX_RIGHE} e le ultime. "
               "Una print dentro un ciclo che non finisce?")
        print("".join(ultime).rstrip("\n"), flush=True)   # the last one may be cut halfway
    if problema is None and figlio.returncode != 0:   # killed: out of memory (a list that grows for ever?)...
        problema = "comanda.py si è fermato di colpo: troppa memoria? (una lista che cresce senza fine?)"
    if problema:
        scrivi(f"  ✗ {problema}")
        scrivi("    → la fabbrica usa TUTTI i valori normali e la ricetta normale. Correggi e salva.")
        if salva:
            originali()   # the child may have been killed halfway through writing


def guarda():
    prima = ultime_modifiche()
    while True:
        time.sleep(1)
        adesso = ultime_modifiche()
        # missing: said by carica() / la_ricetta() at the next save
        salvati = [i for i in (0, 1) if adesso[i] is not None and adesso[i] != prima[i]]
        prima = adesso
        if not salvati:
            continue
        time.sleep(0.5)   # let the editor finish writing
        prima = ultime_modifiche()
        scrivi()
        if 0 in salvati:
            scrivi("✎ comanda.py salvato: lo ricontrollo (i valori valgono dalla prossima apertura di ICE Teach)")
        if 1 in salvati:
            scrivi("✎ ricetta.yml salvata: la ricontrollo (vale dalla prossima apertura di ICE Teach)")
        in_disparte(salva=False)
        scrivi("=" * 70)


def main():
    if "--guarda" in sys.argv[1:]:
        guarda()
    elif "--salva" in sys.argv[1:] or "--prova" in sys.argv[1:]:   # the child of in_disparte()
        controlla(salva="--salva" in sys.argv[1:])
    else:
        scrivi("=" * 70)
        scrivi(" LA TUA FABBRICA  (studenti/comanda.py e studenti/ricetta.yml)")
        scrivi("=" * 70)
        in_disparte(salva=True)
        scrivi("=" * 70)


if __name__ == "__main__":
    main()
