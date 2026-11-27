"""The events of the factory for studenti/ascolta.py: the students' Kafka topic "fabbrica" (written by
ice-frost-ext/src/motore/semplice.py) as simple events, in a plain for loop:

    for e in ascolta():
        print(e.secondi, e.macchina, e.cosa, e.valore)

Kafka runs on its own thread; ascolta() just hands the events over. Every start reads the production run from
its beginning: the first start is the run's start; after an edit of ascolta.py (avvia_ascolta.py starts again) the
events already happened are read again, at once, then the new ones as they come.
Before the first event it checks the students' class Macchina (lesson 7), if ascolta.py has one.
"""
import asyncio
import collections
import json
import logging
import os
import queue
import sys
import threading
import time
import traceback

logging.getLogger("aiokafka").setLevel(logging.CRITICAL)   # its retries are not for the students

Evento = collections.namedtuple("Evento", "secondi macchina cosa valore")

TOPIC = "fabbrica"   # one partition (ice-frost-ext/script/wait_unity.py): the events in order
# start of this production run: the container is (re)started with the line at every ICE Teach start; kept
# across avvia_ascolta.py's own restarts (environment), so they read the run again from its beginning
INIZIO_MS = int(os.environ.setdefault("ASCOLTA_INIZIO_MS", str(int(time.time() * 1000))))


async def _leggi(coda):
    from aiokafka import AIOKafkaConsumer, TopicPartition
    tp = TopicPartition(TOPIC, 0)
    prossimo = None   # offset of the next event to hand over: after a reconnection, go on from there
    while True:
        consumer = AIOKafkaConsumer(
            bootstrap_servers=os.environ.get("KAFKA_BOOTSTRAP_SERVERS", "127.0.0.1:9093"),
            security_protocol="SASL_PLAINTEXT", sasl_mechanism="SCRAM-SHA-512",
            sasl_plain_username=os.environ.get("KAFKA_CLIENT_USER", ""),
            sasl_plain_password=os.environ.get("KAFKA_CLIENT_PASSWORD", ""),
            group_id=None)   # no group: never mistaken for ICE Teach
        try:
            await consumer.start()
            consumer.assign([tp])
            if prossimo is not None:   # reconnected: the events before are already handed over
                consumer.seek(tp, prossimo)
            else:
                # the first message of this run (timestamps: when the line published it); None: none yet
                primo = (await consumer.offsets_for_times({tp: INIZIO_MS}))[tp]
                if primo is None:
                    await consumer.seek_to_end(tp)
                else:
                    consumer.seek(tp, primo.offset)
            async for m in consumer:
                prossimo = m.offset + 1
                try:
                    d = json.loads(m.value)
                    e = Evento(d["secondi"], d["macchina"], d["cosa"], d["valore"])
                except (ValueError, KeyError, TypeError):
                    continue
                coda.put(e)
        except Exception:   # Kafka or the topic not there yet: again
            await asyncio.sleep(3)
        finally:
            try:
                await consumer.stop()
            except Exception:
                pass


def ascolta():
    """The events of the factory, one at a time, as they happen."""
    # when ascolta.py's own code started running (the class check, then each event); None: waiting for an event
    fuori = [time.monotonic()]
    threading.Thread(target=_cane_da_guardia, args=(fuori,), daemon=True, name="guardia").start()
    controlla_macchina(sys._getframe(1).f_globals)   # the globals of ascolta.py
    fuori[0] = None
    coda = queue.Queue()
    threading.Thread(target=lambda: asyncio.run(_leggi(coda)), daemon=True, name="kafka").start()

    def eventi():
        while True:
            e = coda.get()
            fuori[0] = time.monotonic()
            yield e
            fuori[0] = None
    return eventi()


_fermo = threading.Event()   # ascolta.py has ended (an error, a break...): nothing to watch any more


def ferma():
    """Called by avvia_ascolta.py when ascolta.py has ended: its own message is enough, no "stuck" warning."""
    _fermo.set()


def _cane_da_guardia(fuori):
    """ascolta.py stuck (a while that never ends, a sleep): otherwise the log just goes silent."""
    detto = False
    while not _fermo.is_set():
        time.sleep(2)
        if _fermo.is_set():
            return
        preso = fuori[0]
        if preso is None:
            detto = False
        elif time.monotonic() - preso > 10 and not detto:
            print("⚠ ascolta.py è fermo da più di 10 secondi: un ciclo che non finisce mai (while)? un time.sleep? "
                  "Correggi e salva.", flush=True)
            detto = True


# --- lesson 7: the students' class Macchina, tried on a few made-up events ---------------------------------

PROVE = [Evento(10, "kairos_a", "occupato", True), Evento(15, "magazzino", "occupato", True),
         Evento(30, "kairos_a", "missione", "gotoWarehouse"), Evento(40, "kairos_a", "occupato", False),
         Evento(70, "kairos_a", "occupato", True), Evento(80, "kairos_a", "occupato", False)]


def controlla_macchina(globali):
    Macchina = globali.get("Macchina")
    if not isinstance(Macchina, type):
        return
    print("Lezione 7 · la classe Macchina")
    file = globali.get("__file__", "")
    try:
        m = Macchina("kairos_a")
        for e in PROVE:
            m.aggiorna(e)
        lavori, secondi = getattr(m, "lavori", None), getattr(m, "secondi_lavoro", None)
        if lavori != 2:
            print(f"  ✗ 7.1 il kairos_a lavora 2 volte, ma lavori vale {lavori!r}")
        elif secondi == 0:
            print("  … 7.1 aggiorna: non ancora completato (secondi_lavoro resta 0)")
        elif secondi != 40:
            print(f"  ✗ 7.1 il kairos_a lavora 30 + 10 = 40 secondi, ma secondi_lavoro vale {secondi!r}")
        else:
            print("  ✔ 7.1 aggiorna: giusto!")
        m.secondi_lavoro = 40   # 7.2 on its own, whatever 7.1 did
        p = m.percentuale(100)
        if p is None:
            print("  … 7.2 percentuale: non ancora completata (restituisce None: manca return? print non basta)")
        elif not isinstance(p, (int, float)) or abs(p - 40) > 0.01:
            print(f"  ✗ 7.2 40 secondi di lavoro su 100 sono il 40 per cento, ma percentuale(100) dà {p!r}")
        elif m.percentuale(0) != 0:
            print("  ✗ 7.2 percentuale(0) deve dare 0 (all'inizio non è passato tempo)")
        else:
            print("  ✔ 7.2 percentuale: giusta!")
    except ZeroDivisionError:
        print("  ✗ 7.2 percentuale(0): una divisione per zero. Se adesso è 0 restituisci 0")
    except Exception as e:
        righe = [f.lineno for f in traceback.extract_tb(e.__traceback__) if f.filename == file]
        if isinstance(e, NameError):
            nome = str(e).split("'")[1] if "'" in str(e) else e
            perche = f"il nome  {nome}  non esiste (dentro la classe si scrive  self.{nome})"
        else:
            from errori import spiega   # motore_studenti/: avvia_ascolta.py's folder, on sys.path
            perche = spiega(e)
        print(f"  ✗ la classe Macchina, riga {righe[-1] if righe else '?'}: {perche}")
    print()
