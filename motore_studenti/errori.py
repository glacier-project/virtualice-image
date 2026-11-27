"""Python's errors explained in Italian for the students: one place for avvia_comanda.py (comanda.py), avvia_ascolta.py
(ascolta.py) and fabbrica.py (the class check).

    python3 motore_studenti/errori.py      # self-check
"""
import re

# per file: where the indentation goes wrong most, what a missing name usually is
CONSIGLI = {
    "comanda": ("controlla che sia allineata come le righe vicine", "scritto giusto? maiuscole e minuscole contano"),
    "ascolta": ("dentro il for servono 4 spazi in più", "scritto giusto? va creato prima del for?"),
}


def un_uguale(errore):
    """`if x = 1:` (one = in a condition): Python does not always suggest == there."""
    riga = (getattr(errore, "text", None) or "").strip()
    return riga.startswith(("if ", "elif ", "while ")) and re.search(r"(?<![=!<>])=(?!=)", riga) is not None


def riga(errore):
    """(line, its text) to show for a SyntaxError. An empty block is reported by Python at the line AFTER it
    (the next def...): point at the line that opens it instead."""
    vuoto = re.search(r"expected an indented block after .* on line (\d+)", str(errore))
    if vuoto:
        numero = int(vuoto.group(1))
        try:
            return numero, open(errore.filename, encoding="utf-8").read().splitlines()[numero - 1]
        except (OSError, IndexError, TypeError):
            return numero, None
    return errore.lineno, errore.text


def _nome(testo):
    return testo.split("'")[1] if testo.count("'") >= 2 else testo


def spiega(errore, file="ascolta"):
    spazi, nome_mancante = CONSIGLI[file]
    testo = str(errore)
    if isinstance(errore, IndentationError) and "expected an indented block after" in testo:
        return ("blocco vuoto: dopo questa riga, che finisce con  :  , ci vuole almeno una riga rientrata"
                + (" (in una funzione da completare lascia  return None)" if file == "comanda" else ""))
    if isinstance(errore, IndentationError):
        return f"gli spazi all'inizio della riga non tornano ({spazi})"
    if isinstance(errore, SyntaxError):
        if "Maybe you meant '=='" in testo or un_uguale(errore):
            return "per confrontare servono due uguali  ==  (un solo  =  mette dentro)"
        if "was never closed" in testo:
            return "una parentesi aperta non viene mai chiusa"
        if "unmatched" in testo or "does not match opening" in testo:
            return "c'è una parentesi chiusa di troppo (o di un tipo diverso da quella aperta)"
        if "forgot a comma" in testo:
            return "manca una virgola tra due valori"
        if "expected ':'" in testo:
            return "mancano i due punti  :  alla fine della riga (dopo if, else, for, def, class...)"
        if "unterminated string" in testo or "unterminated triple" in testo:
            return "un testo tra virgolette non viene chiuso (manca la seconda  \"  )"
        if "outside loop" in testo or "not properly in loop" in testo:
            return "break o continue fuori da un ciclo for"
        if "outside function" in testo:
            return "return fuori da una funzione (gli spazi all'inizio della riga sono giusti?)"
        if "invalid decimal literal" in testo:
            return "un numero scritto male (i decimali vogliono il punto: 12.5)"
        if "invalid character" in testo:
            return "un carattere che Python non conosce (virgolette “ ” copiate da Word? usa  \"  )"
        return "scritto male (una parentesi, i due punti o un carattere di troppo o mancante?)"
    if isinstance(errore, NameError):
        return f"il nome  {_nome(testo)}  non esiste ({nome_mancante})"
    if isinstance(errore, ZeroDivisionError):
        return "una divisione per zero"
    if isinstance(errore, TypeError) and "positional argument" in testo and file == "comanda":
        return "la funzione riceve un numero diverso di valori: non cambiare i parametri nella riga  def"
    if isinstance(errore, TypeError) and "positional argument" in testo:
        return "un metodo senza  self  come primo parametro? (def aggiorna(self, e):)  oppure le parentesi sbagliate in una chiamata"
    if isinstance(errore, TypeError) and "not subscriptable" in testo:
        tipo = {"bool": "True/False", "int": "un numero", "float": "un numero", "NoneType": "None"}.get(_nome(testo), _nome(testo))
        consiglio = (": per alcuni eventi e.valore è un numero o True/False. Prima controlla e.cosa, per esempio "
                     "if e.cosa == \"pallet\" and e.valore[0] == 9:") if file == "ascolta" else ""
        return f"usi le parentesi quadre [ ] su qualcosa che non è una lista (qui è {tipo}){consiglio}"
    if isinstance(errore, TypeError):
        return "stai mescolando cose diverse (un numero con un testo? None? una lista?): " + testo
    if isinstance(errore, AttributeError) and ("can't set attribute" in testo or "has no setter" in testo):
        return "non puoi cambiare un evento (e.valore = ...): metti il valore in una tua variabile"
    if isinstance(errore, AttributeError) and "object has no attribute" in testo:
        return (f"l'oggetto non ha l'attributo  {testo.split(chr(39))[-2]}  (scritto giusto? per gli oggetti Macchina: "
                f"in __init__ c'è  self.{testo.split(chr(39))[-2]} = ... ?)")
    if isinstance(errore, (IndexError, KeyError)):
        return "chiedi un elemento che non c'è: " + testo
    if isinstance(errore, ModuleNotFoundError):
        return f"import di un modulo che non esiste:  {_nome(testo)}"
    if isinstance(errore, RecursionError):
        return "una funzione che chiama sé stessa all'infinito"
    if isinstance(errore, MemoryError):
        return "troppa memoria (una lista enorme?)"
    return f"{type(errore).__name__}: {testo}"


if __name__ == "__main__":
    def errore_di(codice):
        try:
            exec(compile(codice, "x.py", "exec"), {})
        except BaseException as e:   # noqa: BLE001
            return e
    casi = {"if x = 1:\n    pass": "due uguali", "print((1)": "mai chiusa", "print(1))": "chiusa di troppo",
            "if True\n    pass": "due punti", 'print("ciao)': "non viene chiuso", "break": "fuori da un ciclo",
            "x = 5a": "numero scritto male", "  x = 1": "spazi", "print(pippo)": "pippo", "1/0": "divisione",
            "import nonexistent_xyz": "nonexistent_xyz", "[1][5]": "non c'è", "1 + 'a'": "mescolando",
            "import collections\nE = collections.namedtuple('E', 'v')\nE(1).v = 2": "cambiare un evento",
            "class M:\n    pass\nM().lavori": "self.lavori", "print(“x”)": "Word", "(1 2)": "virgola"}
    for codice, atteso in casi.items():
        e = errore_di(codice)
        assert atteso in spiega(e), (codice, spiega(e))
    assert "maiuscole" in spiega(errore_di("print(pippo)"), "comanda")
    assert "parametri" in spiega(errore_di("def f(a):\n    pass\nf(1, 2)"), "comanda")
    assert "self" in spiega(errore_di("def f(a):\n    pass\nf(1, 2)"))
    vuota = errore_di("def f():\n    # niente\ndef g():\n    pass")
    assert "blocco vuoto" in spiega(vuota, "comanda") and riga(vuota)[0] == 1
    assert "e.cosa" in spiega(errore_di("True[0]")) and "True/False" in spiega(errore_di("True[0]"), "comanda")
    print("ERRORI OK")
