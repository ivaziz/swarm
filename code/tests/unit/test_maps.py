"""Procedural map generator (EXPERIMENTAL_DESIGN §3; task 1.5)."""
import itertools

import numpy as np
import pytest

from swarmsim import maps
from swarmsim.maps import MapError, generate_map, map_seed, place_objects
from swarmsim.streams import StreamFactory

pytestmark = pytest.mark.gate("P1")


@pytest.fixture
def params(eng_config):
    return eng_config.group("scenario.map")


def test_family_seed_ranges_are_disjoint():
    ranges = sorted(maps.MAP_FAMILY_SEED_RANGES.values())
    for (a0, a1), (b0, b1) in itertools.pairwise(ranges):
        assert a0 < a1 <= b0 < b1
    assert set(maps.MAP_FAMILY_SEED_RANGES) == {"train", "validation", "test", "pilot"}


@pytest.mark.parametrize("family,index", [("nope", 0), ("train", -1), ("train", 10**6), ("test", 1.0)])
def test_bad_scenario_ids(family, index):
    with pytest.raises(MapError):
        map_seed(family, index)


def test_map_is_a_function_of_family_and_index(params):
    a, b = generate_map("train", 3, params, 3), generate_map("train", 3, params, 3)
    assert np.array_equal(a.occupied, b.occupied) and np.array_equal(a.region, b.region) and a.depot == b.depot
    others = [generate_map(f, 3, params, 3).occupied for f in ("validation", "test", "pilot")]
    others.append(generate_map("train", 4, params, 3).occupied)
    assert all(not np.array_equal(a.occupied, o) for o in others)


@pytest.mark.parametrize("family", ["train", "validation", "test", "pilot"])
def test_structure(params, family):
    for index in range(5):
        m = generate_map(family, index, params, 3)
        assert m.shape == (params["height_cells"], params["width_cells"])
        assert m.occupied.dtype == bool and not m.occupied.flags.writeable
        # reachable cells are free and include the depot; street and building cells exist
        assert not np.any(m.reachable & m.occupied)
        assert all(m.reachable[c] for c in m.depot) and len(set(m.depot)) == 3
        assert np.any(m.region == maps.STREET) and np.any(m.region == maps.BUILDING)
        # every free street cell is reachable: the street grid is connected by construction
        street_free = (m.region == maps.STREET) & ~m.occupied
        assert np.array_equal(street_free & m.reachable, street_free)
        # parking lots keep a free margin: no occluder touches a street cell
        occ_parking = (m.region == maps.PARKING) & m.occupied
        street = m.region == maps.STREET
        near_street = np.zeros_like(street)
        near_street[1:, :] |= street[:-1, :]
        near_street[:-1, :] |= street[1:, :]
        near_street[:, 1:] |= street[:, :-1]
        near_street[:, :-1] |= street[:, 1:]
        assert not np.any(occ_parking & near_street)


def test_regions_of_all_kinds_appear_across_maps(params):
    kinds = set()
    for i in range(10):
        kinds |= set(np.unique(generate_map("train", i, params, 3).region).tolist())
    assert kinds == {maps.BUILDING, maps.STREET, maps.PARKING, maps.ALLEY}


def test_bad_params(params):
    p = dict(params, street_width_min=5, street_width_max=2)
    with pytest.raises(MapError):
        generate_map("train", 0, p, 3)
    with pytest.raises(MapError):
        generate_map("train", 0, dict(params, width_cells=8, height_cells=8), 30)


def test_placement(eng_config, params):
    m = generate_map("train", 0, params, 3)
    t = dict(eng_config.group("scenario.targets"))
    objs = place_objects(m, t, StreamFactory(5).generator("target_placement"))
    assert [o.object_id for o in objs] == list(range(t["n_targets"] + t["n_decoys"]))
    assert sum(o.is_real for o in objs) == t["n_targets"]
    assert len({o.cell for o in objs}) == len(objs)
    assert all(m.reachable[o.cell] and o.cell not in m.depot for o in objs)
    real_attrs = {o.attributes for o in objs if o.is_real}
    assert all(o.attributes in real_attrs for o in objs if not o.is_real)  # decoys share attributes
    again = place_objects(m, t, StreamFactory(5).generator("target_placement"))
    assert again == objs
    only_parking = dict(t, weight_street=0.0, weight_alley=0.0)
    objs = place_objects(m, only_parking, StreamFactory(5).generator("target_placement"))
    assert all(o.region == "parking" for o in objs)


def test_placement_rejects_impossible_requests(eng_config, params):
    m = generate_map("train", 0, params, 3)
    t = dict(eng_config.group("scenario.targets"), n_targets=10**6)
    with pytest.raises(MapError):
        place_objects(m, t, StreamFactory(5).generator("target_placement"))
