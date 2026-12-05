"""QA-RNG-1..3, QA-P8-1..3 (QA_DESIGN §6, §7)."""
from collections import deque

import numpy as np
import pytest

from swarmsim import maps, robot as rb, streams as st

NON_ROBOT = [(name, idx) for name, (idx, per_robot) in st.STREAM_TABLE.items() if not per_robot]


@pytest.mark.parametrize("master", [0, 1, 123456789])
@pytest.mark.parametrize("name,idx", NON_ROBOT)
def test_qa_rng_1_stream_is_pcg64_of_spawn_key(master, name, idx):
    ref = np.random.Generator(np.random.PCG64(np.random.SeedSequence(master, spawn_key=(idx,))))
    got = st.StreamFactory(master).generator(name)
    assert isinstance(got.bit_generator, np.random.PCG64)
    assert np.array_equal(got.integers(0, 2**63, 16), ref.integers(0, 2**63, 16))


def test_qa_rng_2_adding_a_stream_does_not_shift_others(monkeypatch):
    before = {n: st.StreamFactory(42).generator(n, robot=0 if pr else None).random(8)
              for n, (_, pr) in st.STREAM_TABLE.items()}
    table = dict(st.STREAM_TABLE)
    table["qa_new_stream"] = (max(i for i, _ in table.values()) + 1, False)
    monkeypatch.setattr(st, "STREAM_TABLE", table)
    f = st.StreamFactory(42)
    try:
        f.generator("qa_new_stream").random(1000)  # draw heavily from the new stream
    except Exception:
        pass  # a frozen table is acceptable; the others must still be unchanged
    for n, v in before.items():
        pr = table[n][1]
        assert np.array_equal(f.generator(n, robot=0 if pr else None).random(8), v), n


def test_qa_rng_2b_draws_in_one_stream_do_not_shift_another():
    f = st.StreamFactory(42)
    ref = st.StreamFactory(42).generator("channel").random(8)
    f.generator("sensor_noise", robot=0).random(10000)
    f.generator("map_generation").random(777)
    assert np.array_equal(f.generator("channel").random(8), ref)


def test_qa_rng_3_indices_unique_and_streams_distinct():
    idx = [i for i, _ in st.STREAM_TABLE.values()]
    assert len(idx) == len(set(idx)) and all(isinstance(i, int) for i in idx)
    seen = set()
    f = st.StreamFactory(7)
    for n, (_, pr) in st.STREAM_TABLE.items():
        for r in ((0, 1, 2) if pr else (None,)):
            key = tuple(f.generator(n, robot=r).integers(0, 2**63, 4))
            assert key not in seen
            seen.add(key)


# ---------- P8 ----------
def bfs(free, starts):
    seen = np.zeros_like(free, bool)
    dq = deque(s for s in starts if free[s])
    for s in dq:
        seen[s] = True
    while dq:
        r, c = dq.popleft()
        for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            rr, cc = r + dr, c + dc
            if 0 <= rr < free.shape[0] and 0 <= cc < free.shape[1] and free[rr, cc] and not seen[rr, cc]:
                seen[rr, cc] = True
                dq.append((rr, cc))
    return seen


CASES = [(fam, idx, seed) for fam in maps.MAP_FAMILY_SEED_RANGES for idx in (0, 1, 2) for seed in (1, 2)]


@pytest.mark.parametrize("fam,idx,seed", CASES)
def test_qa_p8_1_2_vehicles_occupy_cells_and_disconnect_nothing(config, fam, idx, seed):
    m = maps.generate_map(fam, idx, config.group("scenario.map"), 3)
    objs = maps.place_objects(m, config.group("scenario.targets"), st.StreamFactory(seed).generator("target_placement"))
    m2 = maps.with_objects(m, objs)
    cells = {o.cell for o in objs}
    assert len(cells) == len(objs)
    for o in objs:
        assert m2.occupied[o.cell], o
    before = bfs(~m.occupied, m.depot)
    after = bfs(~m2.occupied, m2.depot)
    expected = before.copy()
    for c in cells:
        expected[c] = False
    assert np.array_equal(after, expected), "a vehicle disconnected a reachable cell (4-connectivity BFS)"
    assert np.array_equal(m2.reachable, expected)


def test_qa_p8_3_robot_cannot_enter_vehicle_cell(config):
    m = maps.generate_map("train", 0, config.group("scenario.map"), 3)
    objs = maps.place_objects(m, config.group("scenario.targets"), st.StreamFactory(1).generator("target_placement"))
    m2 = maps.with_objects(m, objs)
    p = config.group("scenario.robot")
    tested = 0
    for o in objs:
        r, c = o.cell
        for dr, dc, th in ((0, -1, 0.0), (0, 1, np.pi), (-1, 0, np.pi / 2), (1, 0, -np.pi / 2)):
            rr, cc = r + dr, c + dc
            if not (m2.in_bounds(rr, cc) and not m2.occupied[rr, cc]):
                continue
            x, y = m2.cell_center(rr, cc)
            s = rb.RobotState(0, x, y, th, 1e6)
            for _ in range(10):
                s = rb.move(s, rb.Command(p["v_max"], 0.0), m2, p, 0.5).state
                assert m2.to_cell(s.x, s.y) != (r, c)
                assert m2.is_free(s.x, s.y)
            tested += 1
    assert tested >= len(objs)
