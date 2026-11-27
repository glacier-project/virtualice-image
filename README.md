# VirtualICE: students' version

A simulated ICE production line that the ICE Teach 3D app (Unity) shows on the same PC. Everything runs in
Docker, on the PC alone: no network services, no lab network.

| Container | What it does |
|---|---|
| `kafka` | one Kafka broker: the data of the simulated machines. Port `127.0.0.1:9093` only (loopback: nothing listens on the network) |
| `frost-ext` | the simulated line (Frost, Lingua Franca): applies the students' `studenti/comanda.py` and `studenti/ricetta.yml`, creates the topics, waits for ICE Teach, then runs the recipe (the normal one: Kairos A loads the board and the covers on the line and parks, about 6 minutes) |
| `ascolta` | runs the students' `studenti/ascolta.py` on the students' topic `fabbrica` (simple events of every machine, in order) |

## The students' code

`studenti/` holds only what the students use: their three files, `README.md` and `tutorial/`. It is mounted from the
PC into both containers (read only): an edit counts without rebuilding anything. The engine that checks and runs
their files is `motore_studenti/`, outside it and built into the images (an edit there needs
`docker compose up -d --build`).

| File | Lessons | What it does | When an edit counts |
|---|---|---|---|
| `comanda.py` | 2-4, 8 | variables and functions that change the line: speeds, durations, time per conveyor segment, Kairos parking and paths; a dict of the pallets' starting segments (lesson 8) | checked at once (the `frost-ext` log: ✔ ✗ …); the line uses it from the next ICE Teach start |
| `ascolta.py` | 5-8 | a `for` loop on the factory's events: prints, counters; a class `Macchina` (lesson 7, objects); lists and dicts (lesson 8) | at once: the `ascolta` container starts it again and reads the run from its beginning |
| `ricetta.yml` | 9 | the recipe: the steps and their order (warehouse trays, pallets to bays, Kairos A and B missions) | checked at once like `comanda.py` (`motore_studenti/controlla_ricetta.py`: also two pallets in one bay or two trays out, which would stop the line for ever; then exercises 9.1-9.8, `esercizi_ricetta.py`); if wrong, the line runs the normal recipe. Translated for the scheduler by `ice-frost-ext/script/ricetta.py` |

For the students, in Italian: `studenti/README.md` (the project, the line explained, which files are theirs and
what not to touch) and `studenti/tutorial/` (a README with the order, then one tutorial per file: warm-up tries
with answers, then every exercise step by step with the log lines it gives). The exercises to complete are in the
three files, lesson by lesson (lessons 2-9; at least 8 per file). Whatever is missing or wrong (an error, `exit()`,
a loop that never ends), the line starts with the normal values and the log says why, in Italian, with the line
number (`motore_studenti/`: the checks, the error translator, the event reader `fabbrica.py` that `ascolta.py`
imports).
The bridge publishes, next to the real-line topics ICE Teach reads, one students' topic, `fabbrica` (one partition:
the events in order), with JSON events such as
`{"secondi": 41.5, "macchina": "kairos_a", "cosa": "occupato", "valore": true}`
(`ice-frost-ext/src/motore/semplice.py`: only changes, and not the machines' initial idle state; every mission
result, also when equal to the previous one).

## Use it

Students do not use the commands below: the ICE Teach build zip has an installer that downloads this
repository and starts the stack by itself (only Docker Desktop is needed). For developers:

```bash
git clone -b students-version --recurse-submodules https://github.com/glacier-project/virtualice-image.git
cd virtualice-image
docker compose up -d --build        # first time: several minutes
```

Then open ICE Teach: `frost-ext` waits for it on Kafka, then runs the line until the recipe is done (the normal one: about 6 minutes).
A new run (ICE Teach restarted, or the line is over): `docker compose restart frost-ext ascolta`.
Logs: `docker compose logs -f frost-ext`. Stop: `docker compose stop`.

## Change the line

| To change | File |
|---|---|
| durations of the operations, conveyor speed, starting pallets (the normal values) | `ice-frost-ext/resources/linea.yml` |
| where the RB-Kairos robots go | `ros_bridge/kairos_waypoints.json` (the way there: the students' `posizione()`) |
| how the Kairos arm moves | `ros_bridge/kairos_arm_trajectories.json` |
| the normal recipe (order of the operations) | `studenti/ricetta.yml`, then `python3 motore_studenti/controlla_ricetta.py` (check) and `python3 ice-frost-ext/script/ricetta.py` (the Docker build runs it too); new step kinds or bays: both |
| the machines' behaviour | `ice-frost/src/*.lf` (Lingua Franca) |

`docker compose up -d --build` rebuilds `frost-ext` when its code changed.

## What is in the repository

- `studenti/`: the students' files and docs (Italian); `motore_studenti/`: their engine (see above).
- `ice-frost` (submodule): the models of the line's machines and the Frost library.
- `ice-frost-ext`: the production line (`src/Linea.lf`, explained for the students in [studenti/README.md](studenti/README.md))
  and the engine that publishes it on Kafka in the same form as the real line (`src/motore/`); see [ice-frost-ext/README.md](ice-frost-ext/README.md).
- `kafka/contract.json`: the messages the line publishes (topics, fields, types); `utils/kafka_contract.py`
  writes the bridge's messages in that form.
- `ros_bridge`: pose and arm of the RB-Kairos robots; see [ros_bridge/README.md](ros_bridge/README.md).

No RabbitMQ in this version: ICE Teach's RPC requests (pallet destination input, last mission results,
ABB program and buffer texts) get no answer.
