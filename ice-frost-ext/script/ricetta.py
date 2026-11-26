#!/usr/bin/env python3
"""Turns the recipe (resources/ricetta.yml, short and readable) into the three files the scheduler reads:

  resources/motore/ricetta_compiti.yml   what each step does: its calls to the machines, in order
  resources/motore/ricetta_piano.json    which steps wait for which, and the machine each step occupies
  resources/linea.yml, task_mapping      step name -> its entry in ricetta_compiti.yml

Run it after editing the recipe (the Docker build runs it too):

    python3 script/ricetta.py
"""
import graphlib
import json
import sys
from pathlib import Path

import yaml

RESOURCES = Path(__file__).resolve().parents[1] / "resources"
RECIPE = RESOURCES / "ricetta.yml"
LINE_CONFIG = RESOURCES / "linea.yml"
OUT_STEPS = RESOURCES / "motore" / "ricetta_compiti.yml"
OUT_PLAN = RESOURCES / "motore" / "ricetta_piano.json"

# The conveyor's command methods and variables (ice-frost conveyor data model)
CONVEYOR = "/Objects/ConveyorHMI/ConveyorDataExchange"
CONVEYOR_COMMAND = CONVEYOR + "/Commands/ConveyorCommandsPointer/"
RESERVATION_ID = 2   # reservePallet's second argument, as on the recorded run

# vai_a: bay name -> (conveyor destination number, the variable that holds the pallet once it is there)
BAYS = {
    "carico": (40, CONVEYOR + "/Destinations/destination_palletid_5"),
    "cella1": (9, CONVEYOR + "/Destinations/destination_palletid_1_1"),
}

# The keys a step may have. Exactly one of OCCUPIES: the scheduler gives each step one machine.
OCCUPIES = ("prenota", "cassetto", "pallet", "kairos_a", "kairos_b")
KEYS = set(OCCUPIES) | {"dopo", "vai_a", "pezzi"}


# --- reading ---------------------------------------------------------------------------------------------------

class RecipeLoader(yaml.SafeLoader):
    """Plain YAML keeps only the last of two steps with the same name, silently: here it is an error."""

    def construct_mapping(self, node, deep=False):
        names = [self.construct_object(key, deep=deep) for key, _ in node.value]
        twice = sorted({str(n) for n in names if names.count(n) > 1})
        if twice:
            raise yaml.constructor.ConstructorError(None, None, f"written twice: {twice}", node.start_mark)
        return super().construct_mapping(node, deep)


def read_recipe():
    try:
        with open(RECIPE) as f:
            recipe = yaml.load(f, Loader=RecipeLoader)
    except yaml.YAMLError as e:
        sys.exit(f"ricetta.yml: {' '.join(str(e).split())}")
    if not isinstance(recipe, dict) or not recipe:
        sys.exit("ricetta.yml: no steps (one per line: STEP_NAME: {key: value, ...})")
    return recipe


def read_line():
    """(pallet numbers, {robot: its mission names}) from linea.yml: what a recipe may use."""
    machines = yaml.safe_load(LINE_CONFIG.read_text())["reactors"]
    belt = machines["conveyor"]["reactors"]["conveyor_belt"]["reactors"]
    pallets = {number for _segment, number in belt["controller"]["parameters"]["initial_pallets"]}
    missions = {robot: set(machines[robot]["parameters"]["durations"]) for robot in ("kairos_a", "kairos_b")}
    return pallets, missions


# --- checking --------------------------------------------------------------------------------------------------

def is_int(x):
    return isinstance(x, int) and not isinstance(x, bool)   # True is an int for Python


def is_list_of(x, check):
    return isinstance(x, list) and all(check(item) for item in x)


def check_step(step, step_names, pallets, missions):
    """What is wrong with one step, or None if it is fine."""
    if not isinstance(step, dict):
        return "the step is empty or not {key: value, ...}"

    unknown = set(step) - KEYS
    if unknown:
        return f"unknown {sorted(unknown)} (known: {sorted(KEYS)})"

    occupies = [key for key in OCCUPIES if key in step]
    if len(occupies) != 1:
        return f"one of {', '.join(OCCUPIES)} per step, found {occupies or 'none'}"

    if "prenota" in step:
        p = step["prenota"]
        if not (p and is_list_of(p, is_int) and set(p) <= pallets):
            return f"'prenota' wants a list of pallets {sorted(pallets)}, e.g. [9, 7]"

    if "cassetto" in step:
        if not (is_int(step["cassetto"]) and step["cassetto"] > 0):
            return "'cassetto' wants a tray number, e.g. 8"

    if "pallet" in step and step["pallet"] not in pallets:
        return f"'pallet' wants one of the pallets {sorted(pallets)}"
    if "vai_a" in step:
        if "pallet" not in step:
            return "'vai_a' without 'pallet'"
        if step["vai_a"] not in BAYS:
            return f"unknown bay {step['vai_a']!r} (known: {sorted(BAYS)})"

    for robot in ("kairos_a", "kairos_b"):
        if robot in step:
            m = step[robot]
            if not (m and is_list_of(m, lambda x: isinstance(x, str))):
                return f"'{robot}' wants a list of missions, e.g. [gotoWarehouse]"
            unknown = set(m) - missions[robot]
            if unknown:
                return f"{robot}: unknown missions {sorted(unknown)} (known: the durations in linea.yml)"

    def is_part(p):   # [pallet, position 1-3, part code]
        return is_list_of(p, is_int) and len(p) == 3 and p[0] in pallets and p[1] in (1, 2, 3)
    if not is_list_of(step.get("pezzi", []), is_part):
        return "'pezzi' wants [pallet, posto 1-3, pezzo] entries, e.g. [[9, 1, 10]]"

    after = step.get("dopo", [])
    if not isinstance(after, list):
        return "'dopo' wants a list of step names, e.g. [VAI_AL_MAGAZZINO]"
    unknown = [name for name in after if name not in step_names]
    if unknown:
        return f"'dopo' names steps that do not exist: {unknown}"

    return None


def check_recipe(recipe):
    pallets, missions = read_line()
    for name, step in recipe.items():
        if not (isinstance(name, str) and name.replace("_", "").isalnum() and name.isascii()):
            sys.exit(f"ricetta.yml, {name}: a step name is letters, digits and _ only")
        problem = check_step(step, recipe, pallets, missions)
        if problem:
            sys.exit(f"ricetta.yml, {name}: {problem}")

    waits_for = {name: step.get("dopo", []) for name, step in recipe.items()}
    try:
        graphlib.TopologicalSorter(waits_for).prepare()
    except graphlib.CycleError as e:
        sys.exit(f"ricetta.yml: steps waiting for each other in a circle, they would never start: {e.args[1]}")


# --- translating a step into calls to the machines -------------------------------------------------------------

def call(machine, method, *args):
    """One remote method call, as a line of ricetta_compiti.yml."""
    return (f"!!CallRemoteMethodNode {{remote_id: {json.dumps(machine)}, method: {json.dumps(method)}, "
            f"args: {json.dumps(list(args))}}}")


def wait_until(machine, variable, value):
    """Wait until a variable of a machine has this value, as a line of ricetta_compiti.yml."""
    return f'!!WaitRemoteEventNode {{remote_id: "{machine}", variable: "{variable}", operator: "==", rhs: {value}}}'


def translate(step):
    """(the machine the step occupies, its calls in order)."""
    if "prenota" in step:
        machine = "conveyor"
        calls = [call("conveyor", CONVEYOR_COMMAND + "reservePallet", pallet, RESERVATION_ID)
                 for pallet in step["prenota"]]
    elif "cassetto" in step:
        machine = "warehouse"
        calls = [call("warehouse", "/Warehouse/SocketLink/extractTray", step["cassetto"])]
    elif "pallet" in step:
        pallet = step["pallet"]
        machine = f"pallet{pallet}"   # not a real machine: two steps moving the same pallet never overlap
        destination, arrived = BAYS[step.get("vai_a", "carico")]
        calls = [call("conveyor", CONVEYOR_COMMAND + "setPalletDestination", pallet, destination),
                 wait_until("conveyor", arrived, pallet)]
    else:
        machine = "kairos_a" if "kairos_a" in step else "kairos_b"
        calls = [call(machine, "/RBKairos/Mission_Methods/start_mission", mission) for mission in step[machine]]

    for pallet, position, part in step.get("pezzi", []):   # after the step's own calls
        calls.append(call("conveyor", CONVEYOR_COMMAND + "setPartOnPallet", pallet, position, part))
    return machine, calls


# --- writing ---------------------------------------------------------------------------------------------------

def write_steps(steps):
    """ricetta_compiti.yml: a folder "Scheduler" with one node per step, holding its calls."""
    out = ["# GENERATED by script/ricetta.py from resources/ricetta.yml: edit that one",
           'name: "scheduler"',
           "root:",
           "  !!FolderNode",
           '  name: "Scheduler"',
           '  description: "resources/ricetta.yml"',
           "  children:"]
    for i, (name, (_machine, calls)) in enumerate(steps.items()):
        if i:
            out.append("")
        out += ["    - !!CompositeMethodNode",
                f"      name: {json.dumps(name)}",
                "      cfg:"]
        out += [f"        - {c}" for c in calls]
    OUT_STEPS.write_text("\n".join(out) + "\n")


def write_plan(recipe, steps):
    """ricetta_piano.json: the steps as one job for frost_planner (ids, dependencies, required machine)."""
    ids = {name: f"{i:04d}" for i, name in enumerate(recipe, 1)}
    tasks = [{"id": ids[name],
              "name": name,
              "processing_time": 2,   # not used to run the line, but frost_planner wants it > 1
              "dependencies": [ids[before] for before in recipe[name].get("dopo", [])],
              "requires": [machine],
              "priority": 1}
             for name, (machine, _calls) in steps.items()]
    machines = sorted({machine for machine, _calls in steps.values()})
    plan = {"jobs": [{"id": "ricetta", "name": "ricetta", "priority": 1, "due_date": None, "tasks": tasks}],
            "machines": [{"id": m, "name": m, "capabilities": [m]} for m in machines],
            "travel_times": {a: {b: 0 for b in machines if b != a} for a in machines}}
    OUT_PLAN.write_text(json.dumps(plan, indent=2) + "\n")


def write_task_mapping(recipe):
    """Replace the task_mapping block of linea.yml, keeping the rest of the file (and its comments) as it is."""
    lines = LINE_CONFIG.read_text().splitlines(keepends=True)
    starts = [i for i, line in enumerate(lines) if line.strip().startswith("task_mapping:")]
    if len(starts) != 1:
        sys.exit(f"{LINE_CONFIG}: expected one task_mapping block, found {len(starts)}")
    start = starts[0]
    indent = lines[start][:len(lines[start]) - len(lines[start].lstrip())]

    end = start + 1   # the old block: the lines below, indented more than task_mapping
    while end < len(lines) and lines[end].strip() and lines[end].startswith(indent + " "):
        end += 1

    block = [f"{indent}task_mapping:   # written by script/ricetta.py\n"]
    block += [f"{indent}  {name}: /Scheduler/{name}\n" for name in recipe]
    LINE_CONFIG.write_text("".join(lines[:start] + block + lines[end:]))


def main():
    recipe = read_recipe()
    check_recipe(recipe)
    steps = {name: translate(step) for name, step in recipe.items()}
    write_steps(steps)
    write_plan(recipe, steps)
    write_task_mapping(recipe)
    print(f"ricetta.yml: {len(steps)} steps written")


if __name__ == "__main__":
    main()
