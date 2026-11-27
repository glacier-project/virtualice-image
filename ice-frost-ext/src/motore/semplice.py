"""The students' topic: the line's messages (real-line form, what ICE Teach reads) turned into short JSON
events on ONE Kafka topic, "fabbrica" (one partition: all the events in the order they happen, so a run can be
read again from its start), e.g. {"secondi": 412.5, "macchina": "cella1", "cosa": "occupato", "valore": true}.
Published by KafkaBridge next to the real-line topics; read by motore_studenti/fabbrica.py.

    python3 ice-frost-ext/src/motore/semplice.py      # self-check
"""
import json
import logging

_tratto = {}   # pallet -> conveyor segment it is in: "pallet" only when it enters a new one
# The line publishes the state of every variable at its start (occupato False, esito False, 0 checks...): no
# news for the students, and a "libera" or a result before any work would mislead their counters and timers.
RIPOSO = {"occupato": False, "missione": "", "cassetto": 0, "controlli": 0, "scarti": 0}
_ultimo = {}       # (macchina, cosa) -> last value sent, from RIPOSO
_attive = set()    # machines that worked: before that, an "esito" is the initial state, not a result

TOPIC = "fabbrica"

MACCHINE = {"ice_data_conveyor": "nastro", "ice_data_cell6": "magazzino", "ice_data_rbkairos_a": "kairos_a",
            "ice_data_rbkairos_b": "kairos_b", "ice_data_cell1": "cella1", "ice_data_cell2": "cella2",
            "ice_data_cell4": "cella4", "ice_data_cell5": "cella5", "ice_data_etensil": "avvitatore"}

# field of the line message -> what the students see
COSA = {"Busy": "occupato", "MESBusy": "occupato", "Control_Busy": "occupato", "ControlBusy": "occupato",
        "bayBusy": "occupato", "Active": "occupato",
        "CurrentMission": "missione", "Ongoing_Mission_Name": "missione",
        "LastResult": "esito", "MESLastResult": "esito", "Last_Mission_Result": "esito",
        "trayInBay": "cassetto", "FaultsGadget": "scarti", "ChecksGadget": "controlli"}


def _split(text: str, sep: str):
    """Split on sep outside double quotes (line protocol)."""
    out, cur, quoted, esc = [], [], False, False
    for ch in text:
        if esc:
            cur.append(ch); esc = False
        elif ch == "\\":
            cur.append(ch); esc = True
        elif ch == '"':
            cur.append(ch); quoted = not quoted
        elif ch == sep and not quoted:
            out.append("".join(cur)); cur = []
        else:
            cur.append(ch)
    out.append("".join(cur))
    return out


def _value(raw: str):
    if raw.startswith('"'):
        return raw[1:-1].replace('\\"', '"')
    if raw in ("true", "false"):
        return raw == "true"
    if raw.endswith("i"):
        return int(raw[:-1])
    return float(raw)


def parse(line: str):
    """(measurement, tags, fields) of a line-protocol message."""
    words = _split(line, " ")
    head, fields_txt = words[0], (words[1] if len(words) > 1 else "")
    parts = _split(head, ",")
    tags = dict(p.split("=", 1) for p in parts[1:] if "=" in p)
    fields = {k: _value(v) for k, v in (f.split("=", 1) for f in _split(fields_txt, ",") if "=" in f)}
    return parts[0], tags, fields


def evento(topic: str, line: str, secondi: float, ripetuto: bool = False):
    """(TOPIC, JSON text) for a line message the students care about, else None. Never raises: a message it
    does not understand must not stop the line. ripetuto: the variable was written again with the same value
    (not published on the real line): news only for a result ("esito": every mission has one)."""
    try:
        return _evento(topic, line, secondi, ripetuto)
    except Exception:
        logging.getLogger("kafka_bridge").exception("students' event of %s skipped: %.200r", topic, line)
        return None


def _evento(topic: str, line: str, secondi: float, ripetuto: bool):
    macchina = next((m for prefix, m in MACCHINE.items() if topic.startswith(prefix + "_")), None)
    if macchina is None or topic.endswith("_arm") or topic.endswith("_twin"):
        return None
    try:
        _m, tags, fields = parse(line)
    except (ValueError, IndexError):
        return None
    cosa = valore = None
    if topic.endswith("_pose"):
        if "position.x" in fields:
            cosa, valore = "posizione", [round(fields["position.x"], 2), round(fields["position.y"], 2)]
    elif "Pallet" in fields and "segment" in tags:
        pallet, tratto = fields["Pallet"], int(tags["segment"])
        if pallet > 0 and _tratto.get(pallet) != tratto:   # 0: empty slot; the same pallet again: no news
            _tratto[pallet] = tratto
            cosa, valore = "pallet", [pallet, tratto]
    elif "Content" in fields and "pallet" in tags:
        cosa, valore = "contenuto", [int(tags["pallet"]), int(tags.get("position", 1)), fields["Content"]]
    else:
        for field, v in fields.items():
            if field in COSA:
                cosa, valore = COSA[field], v
                if cosa == "esito" and isinstance(v, str):
                    valore = v.lower() == "true"
                break
        if cosa == "esito" and macchina not in _attive:
            return None
        if cosa in RIPOSO:
            if _ultimo.get((macchina, cosa), RIPOSO[cosa]) == valore:
                return None
            _ultimo[(macchina, cosa)] = valore
            if cosa in ("occupato", "missione") and valore != RIPOSO[cosa]:
                _attive.add(macchina)
    if cosa is None or (ripetuto and cosa != "esito"):
        return None
    return TOPIC, json.dumps({"secondi": round(secondi, 1), "macchina": macchina, "cosa": cosa, "valore": valore})


if __name__ == "__main__":
    C1 = 'Cell1,category=control,datatype=Boolean,opcua_path=Objects/FlyingProbeTester/Busy Busy={} 1'
    R1 = 'Cell1,category=control,opcua_path=Objects/FlyingProbeTester/LastResult LastResult={} 1'
    assert evento("ice_data_cell1_control", C1.format("false"), 1) is None       # initial state: no news
    assert evento("ice_data_cell1_control", R1.format("false"), 1) is None       # no result before any work
    e = evento("ice_data_cell1_control", 'Cell1,category=control,datatype=Boolean,opcua_path=Objects/FlyingProbeTester/Busy '
               'Busy=true 1793973963916365249', 12.34)
    assert e == ("fabbrica", '{"secondi": 12.3, "macchina": "cella1", "cosa": "occupato", "valore": true}'), e
    assert evento("ice_data_cell1_control", C1.format("true"), 13) is None       # same again: no news
    assert json.loads(evento("ice_data_cell1_control", C1.format("false"), 70)[1])["valore"] is False
    assert json.loads(evento("ice_data_cell1_control", R1.format("true"), 70)[1])["valore"] is True
    assert json.loads(evento("ice_data_cell1_control", R1.format("true"), 90, ripetuto=True)[1])["valore"] is True  # results: all
    assert evento("ice_data_cell1_control", C1.format("true"), 91, ripetuto=True) is None   # anything else: changes only
    e = evento("ice_data_rbkairos_a_control", 'RBKairos,category=control,datatype=String,opcua_path=Objects/RBKairos/'
               'Mission_Methods/Ongoing_Mission_Name,robot=a Ongoing_Mission_Name="gotoWarehouse" 1', 3)
    assert json.loads(e[1])["valore"] == "gotoWarehouse" and json.loads(e[1])["macchina"] == "kairos_a", e
    e = evento("ice_data_conveyor_fifos", 'Conveyor,category=state,datatype=Integer,opcua_path=Objects/ConveyorHMI/'
               'ConveyorObjects/Segments/Segment1/FIFO/item0,position=0,segment=3 Pallet=9i 1', 5)
    assert json.loads(e[1]) == {"secondi": 5, "macchina": "nastro", "cosa": "pallet", "valore": [9, 3]}, e
    assert evento("ice_data_conveyor_fifos", 'Conveyor,segment=3,position=0 Pallet=0i 1', 5) is None
    assert evento("ice_data_conveyor_fifos", 'Conveyor,segment=3,position=1 Pallet=9i 1', 6) is None   # still in 3
    e = evento("ice_data_rbkairos_b_pose", 'RBKairos,category=robot_pose,robot=b frame_id="world",position.x=1.214,'
               'position.y=-3.49,position.z=1.5 1', 1)
    assert json.loads(e[1])["valore"] == [1.21, -3.49], e
    assert evento("ice_data_rbkairos_a_arm", "x", 1) is None
    assert evento("ice_data_cell1_control", None, 1) is None   # broken input: logged, no exception
    print("SEMPLICE OK")
