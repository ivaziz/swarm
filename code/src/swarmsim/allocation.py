"""M22 Allocation: CBBA with bundle length L_b = 1 and analytic bids (P3_BRIEFS §4 and row 6; IAllocator,
SOFTWARE_INTERFACES §8), with frontier tasks related across robots by CL-17 (DECISION_LOG 85; final text in
docs/handoffs/CL17_M22_CHECK.md §2, rules 1-9).

Each robot runs its own `Cbba` replica. There is no master: a robot writes only its own entries, and it learns
the others' claims only from their CBBA messages (hard rule 2). With L_b = 1 the bundle holds one task, and a
robot that is out-bid releases it and bids again.

Two kinds of task share that one bundle:
- Content tasks (verify, assist, relay) keep their content ids and the single-assignment CBBA (CBAA) rules of
  [Choi2009]: per id, keep the higher winning bid; ties go to the lower robot id.
- Frontier tasks are named (o, f) (`FrontierKey`): o extracted the frontier, f is its `get_frontiers` id on o.
  Only o bids on and writes (o, f); its winner is o or none, and an entry naming any other winner is rejected
  (rule 2). A receiver keeps, per (o, f), the entry with the larger (r_o, s_o), never the larger bid, so a
  released award is withdrawn from every replica that receives o's later entry. Contention between robots is
  the conflict relation of rule 3: own task f and peer task (o, f') conflict if their centroids in F_W lie
  within d_f; a robot is out-bid on f by a conflicting held peer award with a higher bid, or an equal bid and a
  lower robot id (rule 6).

Rounds (rule 5) start at a common step schedule k_r, set by the caller: `set_tasks` clears the tables and
freezes the frontier set and the bid vector; entries of any other round are ignored. A "failed" DECIDE about o
filters o's frontier entries until a "recovered" DECIDE, a heartbeat from o, or the next round (rule 7). Under
CommLoss nothing is dropped: o's held award stays until the next round.

Guarantee, scoped as rule 9. [ESTABLISHED] With frozen bids and a connected communication graph, CBAA gives
conflict-freedom of content tasks at convergence [Choi2009]. That result is for one common task index; rule 3
couples distinct frontier indices, which it does not cover. Conflict-freedom of frontier tasks is therefore not
claimed, nor is convergence of the mixed frontier and content round: both are hypothesis H-CL17 (i) and (ii),
tested empirically (no convergence guarantee, CL-3).

Disconnected graphs [PROPOSED] (NEGOTIATION_AND_CONSENSUS §3, TASK_ALLOCATION §5): each connected component
runs the same rules on the messages it receives. Two components can award the same content task or conflicting
frontier tasks; when they reconnect within the round, the merges and rule 3 leave at most one award per
conflicting pair and the loser bids again.

F-20 tags: bids are reward amounts (`REWARD`), centroids and d_f are `METRES`, the metrics are `COUNT`. Every
comparison is between `Quantity` objects, so a mismatched tag raises `UnitError`. d_f has no value here: it is
calibrated offline (CL-17, "the gate d_f") and passed by the caller. Round indices r_o and sequence numbers s_o
are labels, not quantities.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, replace
from types import MappingProxyType

from .units import COUNT, DIMENSIONLESS, METRES, REWARD, Quantity, UnitError


def shifted_bid(q, w_max, d_q, eps_b):
    """RL-4 common shift: bid⁺ = Q + w_max·d_q + ε_b. The shift is the same for every robot.

    q, w_max and eps_b are `REWARD` quantities; d_q (the feature dimension) is a plain int. |Q| ≤ w_max·d_q
    holds whenever ψ ∈ [0,1]^{d_q} and w is clipped (RL §4), so bid⁺ ≥ ε_b > 0. A Q outside that bound means
    unclipped weights or unnormalised features upstream, and is refused.
    """
    bound = w_max * d_q
    if abs(q) > bound:
        raise ValueError(f"|Q| = {abs(q)!r} exceeds w_max·d_q = {bound!r}: weights not clipped or features not in [0, 1]")
    return q + bound + eps_b


def _clip01(x):
    return Quantity(min(max(x.value, 0.0), 1.0), x.unit)


@dataclass(frozen=True)
class FrontierKey:
    """Common index (o, f) of a frontier task (CL-17 rule 1). A class of its own, so it never equals a content id."""
    robot: int
    id: object


def analytic_bids(provider, robot, w0, *, lambda_path, range_max, risk_max, ig_max, w_max, d_q, eps_b):
    """Shifted analytic bids bid⁺_i(f) for every reachable own frontier f, from IMapProvider 1.0 outputs only (E2).

    Q_0 = w0["ig"]·ψ_ig + w0["travel"]·ψ_travel + w0["risk"]·ψ_risk (RL §3 "Initial weights w_0"; every other
    w_0 component is 0, and the z-scale factors are 1, i.e. level 2). w0["travel"] = −λ_d·range_max and
    w0["risk"] = −λ_r·risk_max, with λ_d, λ_r from MAV-6. All arguments are given by the caller; nothing has a
    default here. lambda_path: the risk weight of `accessibility` (`DIMENSIONLESS`, class D, λ_r/λ_d, §1.4).
    range_max (`METRES`), risk_max (`METRES`, the unit of risk(P) in §1.3): the RL §3 normalisers. ig_max
    (`COUNT`): the normaliser of ψ_ig, calibrated like risk_max as the pilot maximum of the raw value.

    shortcut: ψ_ig is the frontier size in cells / ig_max, not the RL §3 ray-cast count of newly observed cells,
    because ray-casting on m_i needs the M03 fused-map consumer; upgrade when M09 features land (P4).

    Unreachable frontiers get no bid, as goals excluded from 𝒰_{i,t}. Returns {FrontierKey(robot, f.id): bid⁺}.
    """
    pose = provider.get_pose(frame="W")
    here = (pose.x, pose.y)
    bids = {}
    for f in provider.get_frontiers():
        acc = provider.accessibility(here, f.centroid, lambda_path)
        if not acc.reachable:
            continue
        psi_ig = _clip01(f.size / ig_max)
        psi_travel = _clip01(acc.length / range_max)
        psi_risk = _clip01(acc.risk / risk_max)
        for psi in (psi_ig, psi_travel, psi_risk):
            if psi.unit != DIMENSIONLESS:
                raise UnitError(f"feature must be dimensionless, got {psi.unit}")
        q = w0["ig"] * psi_ig.value + w0["travel"] * psi_travel.value + w0["risk"] * psi_risk.value
        bids[FrontierKey(robot, f.id)] = shifted_bid(q, w_max, d_q, eps_b)
    return bids


@dataclass(frozen=True)
class Entry:
    """One CBBA table entry: winning bid y (REWARD or None) and winner z (robot id or None). Frontier entries
    also carry the originator's round r_o, sequence number s_o and centroid c_{o,f} in F_W (rule 1)."""
    key: object
    bid: Quantity | None
    winner: int | None
    r: int | None = None
    s: int | None = None
    c: tuple | None = None


@dataclass(frozen=True)
class CbbaMessage:
    """CONTROL-channel CBBA payload: the sender's whole table, own and relayed entries alike, forwarded
    unchanged (rule 1). `y` and `z` read the winning bids and winners in table order."""
    sender: int
    round: int
    entries: tuple

    @property
    def y(self):
        return tuple(e.bid for e in self.entries)

    @property
    def z(self):
        return tuple(e.winner for e in self.entries)


def _beats(bid_a, id_a, bid_b, id_b):
    """(bid_a, robot id_a) wins over (bid_b, id_b): higher bid, ties to the lower id; any bid beats no bid."""
    if bid_a is None:
        return False
    if bid_b is None:
        return True
    return bid_a > bid_b or (bid_a == bid_b and id_a < id_b)


def in_gate(a, b, d_f):
    """Rule 3 gate: ‖a − b‖ ≤ d_f for centroids in F_W (`METRES`). A distance of exactly d_f is inside."""
    dx, dy = a[0] - b[0], a[1] - b[1]  # raises UnitError on a mismatched tag
    if dx.unit != METRES or dy.unit != METRES or d_f.unit != METRES:
        raise UnitError(f"gate needs METRES, got {dx.unit}, {dy.unit} and {d_f.unit}")
    return math.hypot(dx.value, dy.value) <= d_f.value


class Cbba:
    """IAllocator (SOFTWARE_INTERFACES §8) for one robot. d_f (`METRES`) has no default; it is required as soon
    as the robot has own frontier tasks."""

    def __init__(self, robot: int, d_f: Quantity | None = None):
        if d_f is not None and (not isinstance(d_f, Quantity) or d_f.unit != METRES or d_f.value < 0):
            raise UnitError(f"d_f must be a METRES Quantity ≥ 0, got {d_f!r}")
        self.robot = robot
        self.d_f = d_f
        self.round = 0
        self._seq = 0
        self._pending = MappingProxyType({})
        self._bids = MappingProxyType({})
        self._own = ()        # frozen own frontier keys, in list order (sorted by id, rule 6)
        self._table = {}
        self._failed = set()  # originators under a "failed" DECIDE (rule 7 filter)
        self._heard = {}      # sender -> {key: winner} of its latest message in this round

    def set_bids(self, bids):
        """Store bids (content id or FrontierKey -> REWARD Quantity) for the next round. They take effect at
        `set_tasks`, never inside a running round (TASK_ALLOCATION §3 bid freezing; A18 #42)."""
        for b in bids.values():
            if not isinstance(b, Quantity) or b.unit != REWARD:
                raise UnitError(f"a bid must be a REWARD Quantity, got {b!r}")
        self._pending = MappingProxyType(dict(bids))

    def set_tasks(self, tasks, frontiers=()):
        """Start round r + 1 at k_{r+1} (rule 5): clear the tables and the rule 7 filter, and freeze the content
        tasks `tasks`, the own frontier set `frontiers` (the `get_frontiers` list: id, centroid) and the bids
        last given to `set_bids`. Later changes of the caller's lists have no effect within the round."""
        frontiers = sorted(frontiers, key=lambda f: f.id)
        if frontiers and self.d_f is None:
            raise ValueError("d_f is required when the robot has frontier tasks; it has no default value")
        self.round += 1
        self._seq = 0
        self._bids = self._pending
        self._failed = set()
        self._heard = {}
        self._table = {t: Entry(t, None, None) for t in tasks}
        keys = []
        for f in frontiers:
            k = FrontierKey(self.robot, f.id)
            self._table[k] = Entry(k, None, None, self.round, 0, tuple(f.centroid))
            keys.append(k)
        self._own = tuple(keys)
        self._bundle()

    def message(self) -> CbbaMessage:
        return CbbaMessage(self.robot, self.round, tuple(self._table.values()))

    def on_cbba_message(self, msg: CbbaMessage):
        """Consensus phase for one neighbour message, then the rule 3 check of the held award, then the bundle phase."""
        if msg.round != self.round or msg.sender == self.robot:
            return
        for e in msg.entries:
            k, cur = e.key, self._table.get(e.key)
            if isinstance(k, FrontierKey):
                if (k.robot == self.robot or e.winner not in (k.robot, None) or e.r != self.round
                        or k.robot in self._failed):
                    continue  # own entry (single writer), malformed winner, other round, or failed originator
                if cur is None or (e.r, e.s) > (cur.r, cur.s):
                    self._table[k] = e
            elif cur is None or _beats(e.bid, e.winner, cur.bid, cur.winner):
                self._table[k] = e
        self._heard[msg.sender] = {e.key: e.winner for e in msg.entries}
        self._release_if_outbid()
        self._bundle()

    def on_failed(self, o):
        """Quorum DECIDE "o failed" (rule 7): drop o's frontier entries and filter them on receipt."""
        self._failed.add(o)
        for k in [k for k in self._table if isinstance(k, FrontierKey) and k.robot == o]:
            del self._table[k]
        self._bundle()

    def on_alive(self, o):
        """A "recovered" DECIDE for o or a heartbeat from o lifts the rule 7 filter."""
        self._failed.discard(o)

    def _outbid(self, k):
        """Rule 3: own frontier task k is out-bid by a conflicting held peer award with a higher rank."""
        c, b = self._table[k].c, self._bids.get(k)
        return any(isinstance(p, FrontierKey) and p.robot != self.robot and e.winner is not None
                   and in_gate(c, e.c, self.d_f) and _beats(e.bid, e.winner, b, self.robot)
                   for p, e in self._table.items())

    def _set_own(self, k, bid, winner):
        self._seq += 1
        self._table[k] = replace(self._table[k], bid=bid, winner=winner, s=self._seq)

    def _release_if_outbid(self):
        a = self.current_award()
        if isinstance(a, FrontierKey) and self._outbid(a):
            self._set_own(a, None, None)

    def _bundle(self):
        if self.current_award() is not None:
            return  # L_b = 1: a robot that still holds its task does not bid again
        best, best_bid = None, None
        for k, e in self._table.items():
            c = self._bids.get(k)
            if c is None or (best_bid is not None and not c > best_bid):
                continue  # ties between own tasks keep the earlier one in table order (rule 6, local)
            if isinstance(k, FrontierKey):
                ok = k.robot == self.robot and not self._outbid(k)
            else:
                ok = _beats(c, self.robot, e.bid, e.winner)
            if ok:
                best, best_bid = k, c
        if best is None:
            return
        if isinstance(best, FrontierKey):
            self._set_own(best, best_bid, self.robot)
        else:
            self._table[best] = Entry(best, best_bid, self.robot)

    def current_award(self):
        """The task this robot holds (content id or FrontierKey), or None."""
        for k, e in self._table.items():
            if e.winner == self.robot:
                return k
        return None

    def winners(self):
        """This replica's view of the winner of every task it knows (read-only copy)."""
        return {k: e.winner for k, e in self._table.items()}

    def conflicts(self) -> Quantity:
        """Keys on which a neighbour's latest message names a different winner than this replica (COUNT)."""
        mine = self.winners()
        keys = {k for h in self._heard.values() for k in h.keys() | mine.keys() if h.get(k, -1) != mine.get(k, -1)}
        return Quantity(len(keys), COUNT)

    def frontier_conflicts(self) -> Quantity:
        """Pairs of held frontier awards of different robots in this replica that conflict under rule 3 (COUNT).
        At convergence on a connected graph this is integration count (2)."""
        held = [e for k, e in self._table.items() if isinstance(k, FrontierKey) and e.winner is not None]
        if held and self.d_f is None:
            raise ValueError("d_f is required to relate frontier awards; it has no default value")
        n = sum(a.winner != b.winner and in_gate(a.c, b.c, self.d_f)
                for i, a in enumerate(held) for b in held[i + 1:])
        return Quantity(n, COUNT)
