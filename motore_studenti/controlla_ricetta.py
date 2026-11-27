"""Checks the students' recipe (studenti/ricetta.yml) before the line runs it and says, in Italian, the FIRST
thing that is wrong (they are beginners: one problem at a time). If it is right, avvia_comanda.py has it
translated for the scheduler by ice-frost-ext/script/ricetta.py.

    passi = leggi(percorso)          # the recipe {step name: {key: value}}; Sbagliata if it cannot be read
    controlla(passi, config)         # Sbagliata with the first problem; config: the line's linea.yml
    prima = aspetta(passi)           # step name -> every step it waits for, directly or not

    python3 motore_studenti/controlla_ricetta.py      # self-check (also of the normal recipe)
"""
import graphlib
import sys
from collections import namedtuple
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "ice-frost-ext" / "script"))
import ricetta  # noqa: E402  ice-frost-ext/script/ricetta.py: the bays

BAIE = tuple(ricetta.BAYS)
CASSETTI = (1, 2, 3, 4, 5, 6, 8)             # the warehouse's trays (ice-frost vertical_warehouse.py)
PEZZI = (0, 1, 2, 3, 10, 11, 12, 13, 14)     # pallet content codes ICE Teach draws (0: empty)
ROBOT = ("kairos_a", "kairos_b")

# The keys of a step. Exactly one of MACCHINA: each step makes one machine work.
MACCHINA = ("cassetto", "rimetti_cassetto", "pallet") + ROBOT
PAROLE = MACCHINA + ("dopo", "vai_a", "pezzi")


class Sbagliata(Exception):
    """What is wrong with the recipe, for the students."""


# --- reading -----------------------------------------------------------------------------------------------------

class _Lettore(yaml.SafeLoader):
    """Plain YAML keeps only the last of two steps with the same name, silently: here it is an error."""

    def construct_mapping(self, node, deep=False):
        nomi = [str(self.construct_object(k, deep=deep)) for k, _v in node.value]
        doppi = sorted({n for n in nomi if nomi.count(n) > 1})
        if doppi:
            raise Sbagliata(f"c'è due volte un passo (o una parola) con lo stesso nome: {', '.join(doppi)}")
        return super().construct_mapping(node, deep)


def leggi(percorso):
    try:
        testo = open(percorso, encoding="utf-8").read()
    except FileNotFoundError:
        raise Sbagliata("non c'è più (rinominata o cancellata?): rimettila nella cartella studenti")
    except UnicodeDecodeError:
        raise Sbagliata("non è un file di testo normale: salvala come UTF-8")

    # an exercise line turned on but not completed: for YAML ? is syntax, so say it before reading
    for numero, riga in enumerate(testo.splitlines(), 1):
        if "???" in riga.split("#")[0]:
            raise Sbagliata(f"riga {numero}: ci sono ancora dei ??? da completare")

    try:
        passi = yaml.load(testo, Loader=_Lettore)
    except yaml.YAMLError as e:
        segno = getattr(e, "problem_mark", None) or getattr(e, "context_mark", None)
        dove = f"riga {segno.line + 1} (o quella prima): " if segno else ""
        if "\t" in testo:
            raise Sbagliata(f"{dove}c'è un TAB: usa gli spazi")
        raise Sbagliata(f"{dove}la riga non è scritta bene: controlla le parentesi {{ }} e [ ], le virgole e "
                        "lo spazio dopo i due punti")
    if not isinstance(passi, dict) or not passi:
        raise Sbagliata("non ci sono passi (uno per riga:  NOME_DEL_PASSO: {parola: valore, ...})")
    return passi


# --- one step ------------------------------------------------------------------------------------------------------

def _intero(x):
    return isinstance(x, int) and not isinstance(x, bool)   # for Python True is an int too


def _lista_di(x, va_bene):
    return isinstance(x, list) and all(va_bene(elemento) for elemento in x)


def _forse(parola, parole):
    """ " (forse volevi scrivere X?)" when parola differs from a known one in upper/lower case only."""
    simile = next((p for p in parole if str(p).lower() == str(parola).lower()), None)
    return f" (forse volevi scrivere {simile}? maiuscole e minuscole contano)" if simile else ""


def problema_del_passo(passo, nomi, pallet, missioni):
    """What is wrong with one step (a text), or None. nomi: all the step names; pallet: the pallet numbers;
    missioni: robot -> its mission names."""
    if not isinstance(passo, dict):
        return "il passo è vuoto o non è  {parola: valore, ...}"

    for parola in passo:
        if parola not in PAROLE:
            return f"non conosco la parola {parola!r}{_forse(parola, PAROLE)}. Conosco: {', '.join(PAROLE)}"

    macchine = [parola for parola in MACCHINA if parola in passo]
    if len(macchine) != 1:
        return (f"ogni passo fa lavorare UNA macchina: scrivi uno solo tra {', '.join(MACCHINA)}"
                + (f" (qui ce ne sono {len(macchine)}: {', '.join(macchine)})" if macchine else ""))

    for parola in ("cassetto", "rimetti_cassetto"):
        if parola in passo and not (_intero(passo[parola]) and passo[parola] in CASSETTI):
            return f"{parola} vuole il numero di un cassetto: {', '.join(map(str, CASSETTI))} (il 7 non c'è)"

    if "pallet" in passo and not (_intero(passo["pallet"]) and passo["pallet"] in pallet):
        return f"pallet vuole il numero di un pallet, da {min(pallet)} a {max(pallet)}"

    if "vai_a" in passo:
        if "pallet" not in passo:
            return "vai_a va insieme a pallet: quale pallet ci va?"
        if passo["vai_a"] not in BAIE:
            return f"non conosco la baia {passo['vai_a']!r}{_forse(passo['vai_a'], BAIE)}. Conosco: {', '.join(BAIE)}"

    for robot in ROBOT:
        if robot in passo:
            lista = passo[robot]
            if not (lista and _lista_di(lista, lambda m: isinstance(m, str))):
                return f"{robot} vuole una lista di missioni tra [ ], per esempio [gotoWarehouse]"
            for missione in lista:
                if missione not in missioni[robot]:
                    return (f"{robot} non conosce la missione {missione!r}{_forse(missione, missioni[robot])}. "
                            f"Conosce: {', '.join(sorted(missioni[robot]))}")

    def pezzo_giusto(p):   # [pallet, place 1-3, part code]
        return _lista_di(p, _intero) and len(p) == 3 and p[0] in pallet and p[1] in (1, 2, 3) and p[2] in PEZZI
    if not _lista_di(passo.get("pezzi", []), pezzo_giusto):
        return ("pezzi vuole una lista di [pallet, posto 1-3, pezzo], per esempio [[9, 1, 10]]; "
                f"i pezzi: {', '.join(map(str, PEZZI))}")

    dopo = passo.get("dopo", [])
    if not isinstance(dopo, list):
        return "dopo vuole una lista di passi tra [ ], per esempio [VAI_AL_MAGAZZINO]"
    for nome in dopo:
        if not isinstance(nome, str):
            return ("dopo vuole solo nomi di passi tra [ ], per esempio [VAI_AL_MAGAZZINO] (è rimasto un ?, "
                    "o ci sono parentesi di troppo?)")
        if nome not in nomi:
            return f"dopo: il passo {nome!r} non esiste{_forse(nome, nomi)}"
    return None


# --- the order of the steps ----------------------------------------------------------------------------------------

def aspetta(passi):
    """step name -> every step it waits for, directly or through others. graphlib.CycleError on a circle."""
    prima = {}
    ordine = graphlib.TopologicalSorter({nome: passo.get("dopo", []) for nome, passo in passi.items()})
    for nome in ordine.static_order():   # a step after all the steps it waits for
        prima[nome] = set()
        for p in passi[nome].get("dopo", []):
            prima[nome] |= {p} | prima[p]
    return prima


# Something that stays where there is room for one only: a pallet in a bay, a tray in the warehouse's bay.
#   posto   where: "baia carico", ..., "baia del magazzino"
#   chi     what: "il pallet 9", "il cassetto 8"
#   arriva  the step that brings it there
#   va_via  the later steps that take it away (another bay for the pallet, rimetti_cassetto for the tray)
#   come    how to take it away, for the message
Sosta = namedtuple("Sosta", "posto chi arriva va_via come")


def soste(passi, prima):
    tutte = []
    for nome, passo in passi.items():
        if "pallet" in passo:
            p, baia = passo["pallet"], passo.get("vai_a", "carico")
            via = [n for n, altro in passi.items()
                   if altro.get("pallet") == p and altro.get("vai_a", "carico") != baia and nome in prima[n]]
            tutte.append(Sosta(f"baia {baia}", f"il pallet {p}", nome, via,
                               f"mandalo in un'altra baia (pallet: {p}, vai_a: ...)"))
        if "cassetto" in passo:
            c = passo["cassetto"]
            via = [n for n, altro in passi.items() if altro.get("rimetti_cassetto") == c and nome in prima[n]]
            tutte.append(Sosta("baia del magazzino", f"il cassetto {c}", nome, via,
                               f"rimettilo a posto (rimetti_cassetto: {c})"))
    return tutte


def blocca(sosta, altro, prima):
    """Whether sosta can keep the step altro (bringing something else to the same place) waiting for ever."""
    if altro in prima[sosta.arriva]:
        return False   # altro comes first: sosta waits for it, not the other way round
    if sosta.posto == "baia del magazzino":
        # altro waits holding the warehouse, so the tray is freed only by a put-back step that comes before altro
        return not any(v in prima[altro] for v in sosta.va_via)
    # a pallet leaves by itself, unless every step sending it away waits for altro too
    return all(altro in prima[v] for v in sosta.va_via)


# --- the whole recipe ----------------------------------------------------------------------------------------------

def controlla(passi, config):
    """Raises Sbagliata with the first problem of the recipe. config: the line's configuration (linea.yml)."""
    macchine = config["reactors"]
    nastro = macchine["conveyor"]["reactors"]["conveyor_belt"]["reactors"]["controller"]["parameters"]
    pallet = {numero for _tratto, numero in nastro["initial_pallets"]}
    missioni = {robot: set(macchine[robot]["parameters"]["durations"]) for robot in ROBOT}

    # 1. every step on its own
    for nome, passo in passi.items():
        if not (isinstance(nome, str) and nome.replace("_", "").isalnum() and nome.isascii()):
            raise Sbagliata(f"{nome}: il nome di un passo ha solo lettere, numeri e _ (niente spazi né accenti)")
        problema = problema_del_passo(passo, passi, pallet, missioni)
        if problema:
            raise Sbagliata(f"{nome}: {problema}")

    # 2. no circles: steps waiting for each other would never start
    try:
        prima = aspetta(passi)
    except graphlib.CycleError as e:
        raise Sbagliata(f"questi passi si aspettano in cerchio, non partirebbero mai: {' → '.join(reversed(e.args[1]))}")

    # 3. a tray is put back only when it is the one out: it came out before, and it was not put back already
    #    nor another one taken out after it (with step 4, trays come out one at a time, in the order of the steps)
    for nome, passo in passi.items():
        c = passo.get("rimetti_cassetto")
        if c is None:
            continue
        fuori = [p for p in prima[nome] if passi[p].get("cassetto") == c]
        if not fuori:
            raise Sbagliata(f"{nome}: rimetti_cassetto: {c}, ma il cassetto {c} non è fuori. Prima un passo con  "
                            f"cassetto: {c}, scritto nel  dopo  di {nome}")
        ultimo = max(fuori, key=lambda f: len(prima[f]))   # the last time it came out
        dopo_di_lui = sorted(p for p in prima[nome] if ultimo in prima[p])   # between that and this step
        for p in dopo_di_lui:
            if passi[p].get("cassetto") not in (None, c):
                raise Sbagliata(f"{nome}: rimetti_cassetto: {c}, ma prima ({p}) è uscito il cassetto "
                                f"{passi[p]['cassetto']}: nella baia c'è quello. Rimetti a posto il cassetto "
                                f"{passi[p]['cassetto']}")
        for p in dopo_di_lui:
            if passi[p].get("rimetti_cassetto") == c:
                raise Sbagliata(f"{nome}: rimetti_cassetto: {c}, ma il cassetto {c} è già stato rimesso a posto "
                                f"({p})")

    # 4. never two things in a place for one: the second would wait for ever, and the whole line with it
    tutte = soste(passi, prima)
    for a in tutte:
        for b in tutte:
            if a.posto == b.posto and a.chi != b.chi and blocca(a, b.arriva, prima):
                rimedio = f"{a.come}, con un passo scritto nel  dopo  di {b.arriva}"
                if b.va_via:   # b leaves by itself: a can simply wait for that
                    rimedio = (f"scrivi {b.va_via[0]} nel  dopo  di {a.arriva} (così {a.chi} arriva quando "
                               f"{b.chi} se n'è andato), oppure {rimedio}")
                raise Sbagliata(f"{a.chi} (passo {a.arriva}) resta nella {a.posto} e {b.chi} (passo {b.arriva}) "
                                f"non potrebbe mai entrarci: la fabbrica si bloccherebbe. Per sistemarla: {rimedio}")


if __name__ == "__main__":
    import tempfile

    app = Path(__file__).resolve().parents[1]
    config = yaml.safe_load((app / "ice-frost-ext" / "resources" / "linea.yml").read_text())
    normale = leggi(app / "studenti" / "ricetta.yml")
    controlla(normale, config)

    def problema(cambi, togli=()):
        passi = {nome: dict(passo) for nome, passo in normale.items() if nome not in togli}
        passi.update(cambi)
        try:
            controlla(passi, config)
        except Sbagliata as e:
            return str(e)
        return None

    # two pallets in the load bay: 9 never leaves
    assert "il pallet 9 (passo P9_ALLA_BAIA) resta nella baia carico" in problema({}, togli=["P9_IN_LINEA"])
    # pallet 9 may reach the quality bay first: wait for 7 to leave, the message says
    assert "scrivi P7_TORNA nel  dopo  di P9_AL_CONTROLLO" in problema({
        "P7_AL_CONTROLLO": {"dopo": ["CARICA_COPERCHI"], "pallet": 7, "vai_a": "controllo"},
        "P7_TORNA": {"dopo": ["P7_AL_CONTROLLO"], "pallet": 7, "vai_a": "carico"},
        "P9_AL_CONTROLLO": {"dopo": ["P9_IN_LINEA"], "pallet": 9, "vai_a": "controllo"}})
    # a second tray while the first is in the bay; fine once it is put back first
    assert "il cassetto 8" in problema({"ALTRO": {"dopo": ["PRENDI_PEZZI"], "cassetto": 5}})
    assert problema({"ALTRO": {"dopo": ["RIMETTI_CASSETTO"], "cassetto": 5}}) is None
    assert "non è fuori" in problema({"RIMETTI_CASSETTO": {"rimetti_cassetto": 8}})
    assert "cerchio" in problema({"VAI_AL_MAGAZZINO": {"dopo": ["AL_PARCHEGGIO"], "kairos_a": ["gotoWarehouse"]}})
    assert "forse volevi scrivere dopo" in problema({"X": {"Dopo": [], "cassetto": 1}})
    assert "UNA macchina" in problema({"X": {"cassetto": 1, "pallet": 9}})
    assert "il 7 non c'è" in problema({"ESTRAI_CASSETTO": {"cassetto": 7}})
    assert "gotoWarehouse" in problema({"X": {"kairos_a": ["gotowarehouse"]}})
    assert "controllo" in problema({"X": {"pallet": 1, "vai_a": "cella3"}})
    assert "parentesi di troppo" in problema({"RIMETTI_CASSETTO": {"dopo": [["PRENDI_PEZZI"]], "rimetti_cassetto": 8}})
    assert "non conosco la parola 'prenota'" in problema({"X": {"prenota": [9]}})
    # the wrong tray put back: tray 5 is in the bay
    assert "nella baia c'è quello" in problema({"ALTRO": {"dopo": ["RIMETTI_CASSETTO"], "cassetto": 5},
                                                "RIMETTI_ALTRO": {"dopo": ["ALTRO"], "rimetti_cassetto": 8}})
    assert problema({"ANCORA": {"dopo": ["RIMETTI_CASSETTO"], "cassetto": 8},   # the same tray twice: fine
                     "RIMETTI_ANCORA": {"dopo": ["ANCORA"], "rimetti_cassetto": 8}}) is None
    assert "già stato rimesso" in problema({"DI_NUOVO": {"dopo": ["RIMETTI_CASSETTO"], "rimetti_cassetto": 8}})
    # Kairos B empties pallet 7 at the quality bay, after Kairos A filled it
    assert problema({"P7_AL_CONTROLLO": {"dopo": ["CARICA_COPERCHI"], "pallet": 7, "vai_a": "controllo"},
                     "B_TOGLIE": {"dopo": ["P7_AL_CONTROLLO"], "kairos_b": ["gotoCell5Bay", "pickCovertopFromPallet"],
                                  "pezzi": [[7, 2, 0]]}}) is None
    # reading: ??? still there, a name twice
    prova = Path(tempfile.mkdtemp()) / "ricetta.yml"
    for testo, atteso in (("A: {dopo: [???], pallet: 7}\n", "riga 1: ci sono ancora dei ???"),
                          ("A: {pallet: 7}\nA: {pallet: 9}\n", "due volte")):
        prova.write_text(testo)
        try:
            leggi(prova)
            raise AssertionError(testo)
        except Sbagliata as e:
            assert atteso in str(e), e
    prova.unlink()
    prova.parent.rmdir()
    print("CONTROLLA RICETTA OK")
