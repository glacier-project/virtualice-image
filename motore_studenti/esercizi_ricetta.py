"""The exercises 9.1-9.8 of studenti/ricetta.yml: what each asks, checked on the students' recipe (already found
right by controlla_ricetta.py). One line each in the frost-ext log: ✔ done, … not yet, ✗ done wrong.

    controlla(passi, prima)    # passi: the recipe {step: {...}}; prima: controlla_ricetta.aspetta(passi)
    python3 motore_studenti/esercizi_ricetta.py      # self-check
"""


def _passi(passi, **uguale):
    """Names of the steps with these values (vai_a: carico when missing, like the recipe)."""
    def valore(passo, chiave):
        return passo.get(chiave, "carico" if chiave == "vai_a" and "pallet" in passo else None)
    return [n for n, p in passi.items() if all(valore(p, k) == v for k, v in uguale.items())]


def _missioni(passi, robot):
    """[(step, index in the step, mission)] of a robot."""
    return [(n, i, m) for n, p in passi.items() for i, m in enumerate(p.get(robot, []))]


def _dopo(a, b, prima):
    """Mission a ((step, index, name)) comes after mission b: later in the same step, or its step waits for b's."""
    return (a[0] == b[0] and a[1] > b[1]) or b[0] in prima[a[0]]


def _missione_dopo(passi, prima, robot, nome, dopo_di):
    """None if the robot never does mission nome; True if it does it after one of the missions dopo_di (a list:
    (step, index, name)), or there is none to come after; else False."""
    fatte = [m for m in _missioni(passi, robot) if m[2] == nome]
    if not fatte:
        return None
    return not dopo_di or any(_dopo(m, d, prima) for m in fatte for d in dopo_di)


def controlla(passi, prima):
    """[(symbol, text)]: one line per exercise."""
    righe = []

    def riga(numero, titolo, simbolo, perche=""):
        righe.append((simbolo, f"{numero} {titolo}" + (f": {perche}" if perche else "")))

    # 9.1 tray 5 instead of 8
    if _passi(passi, cassetto=5) and _passi(passi, rimetti_cassetto=5) and not _passi(passi, cassetto=8):
        riga("9.1", "cassetto 5", "✔")
    else:
        riga("9.1", "cassetto 5", "…", "Kairos A prende ancora i pezzi dal cassetto 8")

    # 9.2 pallet 9 to the load bay without waiting for Kairos A to take the parts
    prende = [n for n, _i, m in _missioni(passi, "kairos_a") if m == "pickBoardFromWarehouse"]
    p9 = _passi(passi, pallet=9, vai_a="carico")
    if p9 and not any(t in prima[n] for n in p9 for t in prende):
        riga("9.2", "il pallet 9 parte prima", "✔")
    else:
        riga("9.2", "il pallet 9 parte prima", "…", "aspetta ancora che Kairos A prenda i pezzi (PRENDI_PEZZI)")

    # 9.3 pallet 9 to cell 2
    if _passi(passi, pallet=9, vai_a="cella2"):
        riga("9.3", "il pallet 9 alla cella 2", "✔")
    else:
        riga("9.3", "il pallet 9 alla cella 2", "…", "il pallet 9 non va ancora alla cella 2")

    # 9.4 pallet 7 to the quality bay once it has the covers
    coperchi = [n for n, p in passi.items() for pezzo in p.get("pezzi", []) if pezzo[:1] == [7] and pezzo[2] in (11, 12)]
    p7 = _passi(passi, pallet=7, vai_a="controllo")
    if not p7:
        riga("9.4", "il pallet 7 al controllo", "…", "togli il # davanti a P7_AL_CONTROLLO e completa i ???")
    elif coperchi and not any(c in prima[n] for n in p7 for c in coperchi):
        riga("9.4", "il pallet 7 al controllo", "✗", "ci va prima di avere i coperchi: nel dopo metti CARICA_COPERCHI")
    else:
        riga("9.4", "il pallet 7 al controllo", "✔")

    # 9.5 Kairos B to the quality bay once pallet 7 is there
    va = [m for m in _missioni(passi, "kairos_b") if m[2] == "gotoCell5Bay"]
    if not va:
        riga("9.5", "Kairos B va al controllo", "…", "togli il # davanti a B_VA e completa i ???")
    elif p7 and not any(p in prima[m[0]] for m in va for p in p7):
        riga("9.5", "Kairos B va al controllo", "✗", "parte prima che ci sia il pallet 7: nel dopo metti P7_AL_CONTROLLO")
    else:
        riga("9.5", "Kairos B va al controllo", "✔")

    # 9.6 Kairos B takes the two covers off pallet 7, after getting there
    prese = [_missione_dopo(passi, prima, "kairos_b", m, va)
             for m in ("pickCovertopFromPallet", "pickCoverbottomFromPallet")]
    tolti = {tuple(pezzo) for n in _passi(passi) if "kairos_b" in passi[n] for pezzo in passi[n].get("pezzi", [])}
    if None in prese:
        riga("9.6", "Kairos B toglie i coperchi", "…", "togli il # davanti a B_TOGLIE e completa i ???")
    elif False in prese:
        riga("9.6", "Kairos B toglie i coperchi", "✗", "li prende prima di arrivare al controllo (gotoCell5Bay)")
    elif not {(7, 2, 0), (7, 3, 0)} <= tolti:
        riga("9.6", "Kairos B toglie i coperchi", "✗",
             "sul pallet 7 restano: aggiungi a B_TOGLIE  pezzi: [[7, 2, 0], [7, 3, 0]]")
    else:
        riga("9.6", "Kairos B toglie i coperchi", "✔")

    # 9.7 Kairos B throws the covers away and parks: in this order, after taking them
    prima_di = [m for m in _missioni(passi, "kairos_b") if m[2] in ("pickCovertopFromPallet", "pickCoverbottomFromPallet")]
    ordine = []
    for nome in ("gotoTrashBin", "dropCoversToTrashBin", "home"):
        ordine.append(_missione_dopo(passi, prima, "kairos_b", nome, prima_di))
        prima_di = [m for m in _missioni(passi, "kairos_b") if m[2] == nome]
    if None in ordine:
        riga("9.7", "Kairos B butta i coperchi e torna a casa", "…",
             "scrivi il passo B_BUTTA: gotoTrashBin, dropCoversToTrashBin, home")
    elif False in ordine:
        riga("9.7", "Kairos B butta i coperchi e torna a casa", "✗",
             "l'ordine non va: prima prende i coperchi, poi gotoTrashBin, dropCoversToTrashBin, home")
    else:
        riga("9.7", "Kairos B butta i coperchi e torna a casa", "✔")

    # 9.8 pallet 9 to the quality bay too, after its cell (the recipe check makes sure pallet 7 leaves it first)
    p9 = _passi(passi, pallet=9, vai_a="controllo")
    cella = _passi(passi, pallet=9, vai_a="cella2") + _passi(passi, pallet=9, vai_a="cella1")
    if not p9:
        riga("9.8", "anche il pallet 9 al controllo", "…", "manca il passo P9_AL_CONTROLLO")
    elif cella and not any(c in prima[n] for n in p9 for c in cella):
        riga("9.8", "anche il pallet 9 al controllo", "✗",
             f"ci va prima della cella: nel dopo di P9_AL_CONTROLLO metti anche {cella[0]}")
    else:
        riga("9.8", "anche il pallet 9 al controllo", "✔")
    return righe


if __name__ == "__main__":
    from pathlib import Path

    import yaml

    import controlla_ricetta
    app = Path(__file__).resolve().parents[1]
    config = yaml.safe_load((app / "ice-frost-ext" / "resources" / "linea.yml").read_text())

    def esito(testo):
        passi = yaml.safe_load(testo)
        controlla_ricetta.controlla(passi, config)
        return "".join(s for s, _t in controlla(passi, controlla_ricetta.aspetta(passi)))

    normale = (app / "studenti" / "ricetta.yml").read_text()
    assert esito(normale) == "…" * 8, esito(normale)

    SOLUZIONE = """
ESTRAI_CASSETTO:  {cassetto: 5}
VAI_AL_MAGAZZINO: {kairos_a: [gotoWarehouse]}
PRENDI_PEZZI:     {dopo: [VAI_AL_MAGAZZINO, ESTRAI_CASSETTO], kairos_a: [pickCovertopFromWarehouse, pickCoverbottomFromWarehouse, pickBoardFromWarehouse]}
RIMETTI_CASSETTO: {dopo: [PRENDI_PEZZI], rimetti_cassetto: 5}
VAI_ALLA_BAIA:    {dopo: [PRENDI_PEZZI], kairos_a: [gotoLoadUnloadBay]}
P9_ALLA_BAIA:     {pallet: 9, vai_a: carico}
CARICA_SCHEDA:    {dopo: [VAI_ALLA_BAIA, P9_ALLA_BAIA], kairos_a: [placeBoardToPallet], pezzi: [[9, 1, 10]]}
P9_IN_LINEA:      {dopo: [CARICA_SCHEDA], pallet: 9, vai_a: cella2}
P7_ALLA_BAIA:     {dopo: [CARICA_SCHEDA], pallet: 7, vai_a: carico}
CARICA_COPERCHI:  {dopo: [P7_ALLA_BAIA], kairos_a: [placeCovertopToPallet, placeCoverbottomToPallet], pezzi: [[7, 2, 11], [7, 3, 12]]}
AL_PARCHEGGIO:    {dopo: [CARICA_COPERCHI], kairos_a: [home]}
P7_AL_CONTROLLO:  {dopo: [CARICA_COPERCHI], pallet: 7, vai_a: controllo}
B_VA:             {dopo: [P7_AL_CONTROLLO], kairos_b: [gotoCell5Bay]}
B_TOGLIE:         {dopo: [B_VA], kairos_b: [pickCovertopFromPallet, pickCoverbottomFromPallet], pezzi: [[7, 2, 0], [7, 3, 0]]}
B_BUTTA:          {dopo: [B_TOGLIE], kairos_b: [gotoTrashBin, dropCoversToTrashBin, home]}
P7_TORNA:         {dopo: [B_TOGLIE], pallet: 7, vai_a: carico}
P9_AL_CONTROLLO:  {dopo: [P7_TORNA, P9_IN_LINEA], pallet: 9, vai_a: controllo}
"""
    assert esito(SOLUZIONE) == "✔" * 8, esito(SOLUZIONE)
    senza_98 = "".join(r for r in SOLUZIONE.splitlines(keepends=True) if not r.startswith(("P7_TORNA", "P9_AL_CONTROLLO")))
    assert esito(senza_98) == "✔" * 7 + "…"
    assert esito(senza_98.replace("B_VA:             {dopo: [P7_AL_CONTROLLO], ", "B_VA: {"))[4] == "✗"
    assert esito(SOLUZIONE.replace("P7_AL_CONTROLLO:  {dopo: [CARICA_COPERCHI]", "P7_AL_CONTROLLO:  {dopo: [P7_ALLA_BAIA]"))[3] == "✗"
    assert esito(SOLUZIONE.replace(", pezzi: [[7, 2, 0], [7, 3, 0]]", ""))[5] == "✗"
    assert esito(SOLUZIONE.replace("[gotoTrashBin, dropCoversToTrashBin, home]", "[dropCoversToTrashBin, gotoTrashBin, home]"))[6] == "✗"
    # B gets the covers in the same step as going there: fine
    unico = SOLUZIONE.replace("kairos_b: [gotoCell5Bay]}", "kairos_b: [gotoCell5Bay, pickCovertopFromPallet, pickCoverbottomFromPallet], pezzi: [[7, 2, 0], [7, 3, 0]]}")
    unico = unico.replace("B_TOGLIE:         {dopo: [B_VA], kairos_b: [pickCovertopFromPallet, pickCoverbottomFromPallet], pezzi: [[7, 2, 0], [7, 3, 0]]}\n", "")
    unico = unico.replace("[B_TOGLIE]", "[B_VA]")
    assert esito(unico) == "✔" * 8, esito(unico)
    assert esito(SOLUZIONE.replace("{dopo: [P7_TORNA, P9_IN_LINEA], pallet: 9", "{dopo: [P7_TORNA], pallet: 9"))[7] == "✗"
    print("ESERCIZI RICETTA OK")
