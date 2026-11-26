"""Frost data models <-> the real ICE line, for KafkaBridge.lf.

which variables of each Frost machine the real line publishes on Kafka (kafka/contract.json), and the
line it publishes for them (utils/kafka_contract.contract_line).

The ice-frost data models follow the real servers, under their own root: OPC UA path = "Objects/" +
Frost path, except the roots in REAL_ROOT.
"""

from machine_data_model.builder.data_model_builder import DataModelBuilder
from machine_data_model.nodes.folder_node import FolderNode
from machine_data_model.nodes.variable_node import ObjectVariableNode, VariableNode

from kafka_contract import contract_line

# Frost machine -> prefix of its topics on the real line (kafka/contract.json)
TOPICS = {"conveyor": "ice_data_conveyor", "cell1": "ice_data_cell1", "cell2": "ice_data_cell2", "cell4": "ice_data_cell4",
          "cell5": "ice_data_cell5", "warehouse": "ice_data_cell6", "etensil": "ice_data_etensil",
          "kairos_a": "ice_data_rbkairos_a", "kairos_b": "ice_data_rbkairos_b"}
REAL_ROOT = {"Objects": "Objects", "Cell1": "Objects", "Cell2": "Objects/OPCUA"}


def real_path(frost_path: str) -> str:
    root, _, rest = frost_path.strip("/").partition("/")
    return f"{REAL_ROOT[root]}/{rest}" if root in REAL_ROOT else f"Objects/{root}/{rest}"


def variables(data_model_path: str):
    """Variable paths of a Frost data model, root included ("Warehouse/Status/trayInBay").
    Properties of object variables count as variables (".../Pallet7/destination")."""
    dm = DataModelBuilder().get_data_model(data_model_path)
    out = []

    def walk(node, path):
        for child in node:
            p = f"{path}/{child.name}"
            if isinstance(child, (FolderNode, ObjectVariableNode)):
                walk(child, p)
            elif isinstance(child, VariableNode):
                out.append(p)
    walk(dm.root, dm.root.name)
    return out


class LineMap:
    """data_models: {Frost machine (a key of TOPICS): its data model path}."""

    def __init__(self, data_models: dict, contract: dict):
        self.contract = contract
        # machine -> Frost paths of the variables the real line publishes
        self.published = {m: [v for v in variables(path) if self.line(m, v, 0, 0)] for m, path in data_models.items()}

    def line(self, machine: str, frost_path: str, value, ts: int):
        """(topic, line) of the real line for this variable, None if the line never publishes it."""
        if value is None:
            return None
        return contract_line(self.contract, TOPICS[machine], real_path(frost_path), value, ts)
