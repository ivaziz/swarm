"""Typed message schemas (D17; ENVIRONMENT_PLAN §2.1 "frozen dataclasses with explicit range checks").

Every payload a robot sends is an instance of a registered schema. Each schema names its message type and its
channel. COMMUNICATION_ARCHITECTURE keeps the map channel separate from the knowledge/control channels, with its
own budget (§ budget rule). Phase 1 needs only the map channel (baseline B1). The knowledge and control types of
D17 (HEARTBEAT, INFORM, EVIDENCE, PROPOSE, ...) belong to M19 and are implemented in P5. There is no separate
safety channel: emergency and failure messages travel on the control channel and bypass the budget
(COMMUNICATION_ARCHITECTURE §1; D10, DECISION_LOG 27).

Sizes are msgpack byte counts of the wire form (ENVIRONMENT_PLAN §2.1).
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any, ClassVar

import msgpack

CHANNELS = ("map", "knowledge", "control")
CELL_FREE, CELL_OCCUPIED = 0, 1


class MessageError(ValueError):
    pass


@dataclass(frozen=True)
class MapDelta:
    """Map-channel payload: occupancy values of grid cells (flat row-major indices) known to the sender.

    ``full`` marks a periodic full snapshot (anti-entropy, DECISION_LOG 25 P7) instead of a delta.
    """
    cells: tuple[int, ...]
    vals: tuple[int, ...]
    full: bool

    MTYPE: ClassVar[str] = "MAP"
    CHANNEL: ClassVar[str] = "map"

    def __post_init__(self) -> None:
        if not isinstance(self.cells, tuple) or not isinstance(self.vals, tuple) or not isinstance(self.full, bool):
            raise MessageError("MapDelta needs tuple cells, tuple vals and a bool full flag")
        if len(self.cells) != len(self.vals):
            raise MessageError("MapDelta cells and vals differ in length")
        if any(not isinstance(c, int) or isinstance(c, bool) or c < 0 for c in self.cells):
            raise MessageError("MapDelta cell indices must be non-negative ints")
        if any(b <= a for a, b in zip(self.cells, self.cells[1:])):
            raise MessageError("MapDelta cell indices must be strictly increasing")
        if any(v not in (CELL_FREE, CELL_OCCUPIED) for v in self.vals):
            raise MessageError("MapDelta values must be FREE (0) or OCCUPIED (1)")

    def to_wire(self) -> dict[str, Any]:
        return {"cells": list(self.cells), "vals": list(self.vals), "full": self.full}

    @classmethod
    def from_wire(cls, d: dict[str, Any]) -> "MapDelta":
        return cls(tuple(d["cells"]), tuple(d["vals"]), d["full"])


SCHEMAS: dict[str, type] = {MapDelta.MTYPE: MapDelta}


def check_payload(payload: Any) -> None:
    if type(payload) not in SCHEMAS.values():
        raise MessageError(f"payload of type {type(payload).__name__} is not a registered message schema")


def wire_size(payload: Any) -> int:
    check_payload(payload)
    return len(msgpack.packb(payload.to_wire(), use_bin_type=True))
