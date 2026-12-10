"""CL-17 integration counts (1), (2), (4) and (5) on IMapProvider 1.0 test doubles with fixed per-robot frontier
sets (CL17_M22_CHECK §2 "No-duplicate-award test"; P3_BRIEFS row 6). Pass: count (2) = 0 and count (5) = 0 in
every converged round. Counts (1) and (4) are reported, with no threshold. Count (3) waits for M02, M03, the M25
truly-matched labels and the d_f calibration.

Fused views differ between robots: each robot sees its own subset of the physical frontiers, with its own ids,
perturbed centroids, and some frontiers split into two clusters. d_f, D_round and the schedule (k_r) have no
values (class R and calibrated); the values below are test inputs, passed as parameters.

Rounds follow rule 5 and rule 8: round r starts at step k_r on every robot; one exchange is one simulator step,
in which every robot sends its whole table to its neighbours and every message is delivered at the next step;
a round has converged at the first exchange that changes no replica, and the awards are logged there. The
counts are computed here from the logged awards and the frozen `get_frontiers` records, not by M22."""
import math
import random
from types import SimpleNamespace

import pytest

from swarmsim.allocation import Cbba, FrontierKey, analytic_bids
from swarmsim.units import METRES, REWARD, Quantity

from ..unit.test_allocation import NORM, W0, MapDouble, frontier

SEEDS = range(60)


def connected_graph(rng, n):
    edges = {(rng.randrange(i), i) for i in range(1, n)}
    edges |= {(a, b) for a in range(n) for b in range(a + 1, n) if rng.random() < 0.3}
    return sorted(edges)


def instance(rng):
    """Per-robot frontier sets of one map: physical frontiers seen with a centroid error, some split in two."""
    n = rng.randint(2, 5)
    phys = [(rng.uniform(0, 30), rng.uniform(0, 30)) for _ in range(rng.randint(3, 8))]
    sets = []
    for i in range(n):
        fr = []
        for p, (x, y) in enumerate(phys):
            if rng.random() < 0.6:
                parts = 2 if rng.random() < 0.25 else 1
                for s in range(parts):
                    fr.append(frontier(f"{rng.getrandbits(64):016x}", x + rng.gauss(0, 0.4), y + rng.gauss(0, 0.4),
                                       size=rng.randint(3, 20)))
        sets.append(fr)
    doubles = [MapDouble(pose=(rng.uniform(0, 30), rng.uniform(0, 30)), frontiers=fr, blocked=()) for fr in sets]
    return n, doubles, connected_graph(rng, n)


def run(seed, d_f, d_round, schedule):
    """Returns per-round records: converged flag and counts (2), (4), (5) at the logging point."""
    assert all(b - a >= d_round for a, b in zip(schedule, schedule[1:])), "rule 8: k_{r+1} - k_r >= D_round"
    rng = random.Random(seed)
    n, doubles, edges = instance(rng)
    robots = [Cbba(i, d_f) for i in range(n)]
    content = [f"verify-{c}" for c in range(rng.randint(0, 3))]
    shift = (NORM["w_max"] * NORM["d_q"] + NORM["eps_b"]).value
    records = []
    for r_idx, k_r in enumerate(schedule):
        frozen = []
        for i, (r, m) in enumerate(zip(robots, doubles)):
            m.pose = (rng.uniform(0, 30), rng.uniform(0, 30))  # robots move between rounds; frontier sets fixed
            bids = analytic_bids(m, i, W0, **NORM)
            bids.update({t: Quantity(shift + rng.uniform(-1, 1), REWARD) for t in content if rng.random() < 0.7})
            r.set_bids(bids)
            fl = m.get_frontiers()
            r.set_tasks(content, fl)
            frozen.append({f.id: f.centroid for f in fl})
        end = schedule[r_idx + 1] if r_idx + 1 < len(schedule) else k_r + d_round
        converged_at = None
        for x in range(1, end - k_r + 1):  # exchange x happens at step k_r + x
            before = [r.message() for r in robots]
            for a, b in edges:
                robots[b].on_cbba_message(before[a])
                robots[a].on_cbba_message(before[b])
            if [r.message() for r in robots] == before:
                converged_at = x
                break
        aw = [r.current_award() for r in robots]
        held_f = [(i, frozen[i][a.id]) for i, a in enumerate(aw) if isinstance(a, FrontierKey)]
        assert all(a.robot == i for i, a in enumerate(aw) if isinstance(a, FrontierKey))
        c2 = sum(math.hypot(ca[0].value - cb[0].value, ca[1].value - cb[1].value) <= d_f.value
                 for k, (ia, ca) in enumerate(held_f) for ib, cb in held_f[k + 1:])
        c4 = sum(a is None and bool(frozen[i]) for i, a in enumerate(aw))
        held_c = [a for a in aw if a is not None and not isinstance(a, FrontierKey)]
        c5 = len({t for t in held_c if held_c.count(t) > 1})  # content tasks held by two or more robots (CL-17)
        conv = converged_at is not None and converged_at <= d_round
        if conv:  # the replica's own metric agrees with the logged awards
            assert all(r.frontier_conflicts().value == c2 for r in robots)
        records.append(SimpleNamespace(converged=conv, c2=c2, c4=c4, c5=c5, exchanges=converged_at))
    return records


@pytest.mark.parametrize("d_f, d_round, spacing", [(Quantity(1.5, METRES), 40, 50),
                                                    (Quantity(4.0, METRES), 40, 50),
                                                    (Quantity(1.5, METRES), 2, 50)])
def test_counts_on_test_doubles(d_f, d_round, spacing):
    schedule = [spacing * r for r in range(3)]
    recs = [rec for s in SEEDS for rec in run(s, d_f, d_round, schedule)]
    conv = [rec for rec in recs if rec.converged]
    count1 = len(recs) - len(conv)
    count2 = sum(rec.c2 for rec in conv)
    count4 = sum(rec.c4 for rec in conv)
    count5 = sum(rec.c5 for rec in conv)
    print(f"\nd_f={d_f.value} m D_round={d_round} rounds={len(recs)} converged={len(conv)} | "
          f"count(1)={count1} count(2)={count2} count(4)={count4} count(5)={count5} | "
          f"max exchanges to converge={max((r.exchanges for r in conv), default=None)}")
    assert conv, "no converged round: the pass criterion would be vacuous"
    assert count2 == 0 and count5 == 0  # pass, in every converged round
