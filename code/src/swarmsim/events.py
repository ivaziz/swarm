"""Deterministic event queue (REPRODUCIBILITY §1; ENVIRONMENT_PLAN §5.2).

Ties are broken by (time, robot index, event-type index, insertion sequence). The sequence number makes the order
total even for identical keys, so the queue never compares payloads.
"""
from __future__ import annotations

import heapq
import itertools
from dataclasses import dataclass, field
from typing import Any

EVENT_TYPES = {"delivery": 0, "fault_start": 1, "fault_end": 2}


@dataclass(order=True, frozen=True)
class Event:
    time: float
    robot: int
    type_index: int
    seq: int
    payload: Any = field(compare=False)


class EventQueue:
    def __init__(self) -> None:
        self._heap: list[Event] = []
        self._seq = itertools.count()

    def push(self, time: float, robot: int, kind: str, payload: Any) -> None:
        if kind not in EVENT_TYPES:
            raise ValueError(f"unknown event type {kind!r}")
        if not time == time or time < 0:  # rejects NaN and negative times
            raise ValueError(f"invalid event time {time!r}")
        heapq.heappush(self._heap, Event(time, robot, EVENT_TYPES[kind], next(self._seq), payload))

    def pop_until(self, time: float) -> list[Event]:
        """All events with event.time <= time, in tie-break order."""
        out = []
        while self._heap and self._heap[0].time <= time:
            out.append(heapq.heappop(self._heap))
        return out

    def __len__(self) -> int:
        return len(self._heap)
