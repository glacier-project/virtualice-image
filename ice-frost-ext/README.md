# ice-frost-ext

The production line on the ice-frost models (`../ice-frost`, submodule, imported as is) and its publishing on
Kafka for ICE Teach. For the students: [LEGGIMI.md](LEGGIMI.md) (Italian, no ICE background assumed).

Two parts. What the students read (commented in Italian):

| File | What |
|---|---|
| `src/Linea.lf` | the line: machine instances and the Frost link; Frost loads `resources/linea.yml` by program name |
| `resources/linea.yml` | run configuration: model timings measured on a recorded run; `studenti/motore/avvia_comanda.py` writes the students' values into the container's copy |
| `resources/ricetta.yml` | the recipe |

The engine (`motore`, marked `[motore]` where it shows in the files above):

| File | What |
|---|---|
| `src/motore/KafkaBridge.lf` | publishes the line in the same form as the real ICE line (see below); publishes nothing without Kafka |
| `src/motore/bridge_map.py` | Frost data model paths ↔ OPC UA paths of the line, contract lines |
| `src/motore/bridge_bus.py` | the Kafka producer, on an asyncio thread |
| `src/motore/conveyor_twin.py` | pallet motion for ICE Teach's FrostTwin, observed from the conveyor model's FIFOs and bays |
| `src/motore/semplice.py` | the students' events on the `fabbrica` topic (read by `../studenti/motore/eventi.py`) |
| `../ros_bridge/ros_bridge.py` | Kairos pose and arm, made up from the missions |
| `resources/motore/` | `kafka_bridge.yml` (the bridge's empty data model); `ricetta_compiti.yml`, `ricetta_piano.json`: GENERATED from the recipe |
| `script/ricetta.py` | `resources/ricetta.yml` → `resources/motore/ricetta_*` and the `task_mapping` of `linea.yml` (the Docker build runs it) |
| `script/wait_unity.py` | run by the container first: creates the FrostTwin topics and the students' `fabbrica`, waits for ICE Teach on Kafka |
| `test/test_bridge.py` | self-check of the conveyor twin |

KafkaBridge observes the machines through the Frost link and publishes:
- every variable of `../kafka/contract.json`, in the line's form, on change, plus the current values at start;
- the RB-Kairos pose and arm (`../ros_bridge`), driven by the Kairos missions;
- `ice_data_conveyor_twin`: pallet motion for FrostTwin;
- `fabbrica`: the students' events (`src/motore/semplice.py`).

Machine instance names (`conveyor`, `warehouse`, `kairos_a`, ...) are the keys of `linea.yml`, the Frost message
targets of the recipe and the `TOPICS` of `bridge_map.py`: rename them everywhere or nowhere. Topic and field
names come from the real line (`../kafka/contract.json`): ICE Teach reads them, they do not change.

No RabbitMQ in the students' version, so no RPC from ICE Teach (the dev branch has it).

`lf-packages` links to the frost package of the ice-frost submodule. In Docker: `Dockerfile` (build context:
the repository root), service `frost-ext` of `../docker-compose.yml`. Without Docker, from this folder:

    python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
    source .venv/bin/activate && python script/ricetta.py && lfc src/Linea.lf
    KAFKA_BOOTSTRAP_SERVERS=127.0.0.1:1 python src-gen/Linea/Linea.py   # offline (no Kafka), fast
    python test/test_bridge.py && python src/motore/semplice.py && python ../ros_bridge/ros_bridge.py
