"""Runs the students' studenti/ascolta.py in the "ascolta" container, with its errors explained in Italian
(file line and what is wrong). The container is restarted with the line at every ICE Teach start; studenti/ is
mounted from the PC (docker-compose.yml), and once ascolta.py is saved again this process starts again by itself
(os.execv) and reads the production run from its beginning (fabbrica.py): no need to restart ICE Teach.
"""
import builtins
import functools
import os
import threading
import runpy
import sys
import time
import traceback
from pathlib import Path

HERE = Path(__file__).resolve().parent                        # /app/motore_studenti in the container
ASCOLTA = Path(os.environ.get("VIRTUALICE_APP", HERE.parent)) / "studenti" / "ascolta.py"
sys.path.insert(0, str(HERE))   # "from fabbrica import ascolta" in ascolta.py; errori
from errori import riga, spiega  # noqa: E402
builtins.print = functools.partial(builtins.print, flush=True)   # the log shows each line at once


def ultima_modifica():
    try:
        return ASCOLTA.stat().st_mtime
    except OSError:   # missing, or the editor is replacing it
        return None


def guarda():
    """Start again once ascolta.py is saved (polling: file events do not cross the Windows bind mount)."""
    prima, detto = ultima_modifica(), False
    while True:
        time.sleep(1)
        adesso = ultima_modifica()
        if adesso is None:
            time.sleep(2)
            if ultima_modifica() is None and not detto:
                print("⚠ non trovo più ascolta.py (rinominato o cancellato?): rimettilo nella cartella studenti")
                detto = True
            continue
        detto = False
        if adesso == prima:
            continue
        time.sleep(0.5)   # let the editor finish writing
        print("\n✎ ascolta.py salvato: riparto e rileggo la produzione dall'inizio\n")
        os.execv(sys.executable, [sys.executable, __file__])


def main():
    print("=" * 70)
    print(" ASCOLTA LA FABBRICA  (studenti/ascolta.py)")
    print("=" * 70)
    threading.Thread(target=guarda, daemon=True).start()
    try:
        runpy.run_path(str(ASCOLTA), run_name="__main__")
        print("ascolta.py è arrivato in fondo: sei uscito dal for (break?), non ascolta più.")
    except (SystemExit, KeyboardInterrupt):   # docker stops the container with SIGTERM, not this
        print("ascolta.py si è fermato da solo (exit), non ascolta più.")
    except SyntaxError as e:
        numero, testo = riga(e)
        print(f"✗ ascolta.py, riga {numero}: {spiega(e, 'ascolta')}")
        if testo:
            print(f"    {testo.rstrip()}")
    except Exception as e:
        righe = [f.lineno for f in traceback.extract_tb(e.__traceback__) if f.filename == str(ASCOLTA)]
        print(f"✗ ascolta.py, riga {righe[-1] if righe else '?'}: {spiega(e, 'ascolta')}")
    if "fabbrica" in sys.modules:   # its watchdog: ascolta.py is not stuck, it has ended
        sys.modules["fabbrica"].ferma()
    print("Correggi ascolta.py e salva: riparto da solo.")
    while True:   # stay up (guarda() restarts it): the message stays at the end of the log
        time.sleep(3600)


if __name__ == "__main__":
    main()
