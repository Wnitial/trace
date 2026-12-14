"""TRACE v15 candidate (v14 + changes C1-C5 in monitor.py): value-provenance reference monitor for tool-using LLM agents, organised by four rules.
R1 writer-based labels (graph.py, labels.py), R2 context label (graph.py), R3 endorsement (labels.py, monitor.py),
R4 evidence only lowers (labels.py); reader sets and the two-key decision table (monitor.py)."""
from .monitor import Monitor
from .schema import AutoTables
__all__ = ["Monitor", "AutoTables"]
