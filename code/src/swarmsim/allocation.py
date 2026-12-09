"""M22 Allocation: CBBA with bundle length L_b = 1 and analytic bids (P3_BRIEFS §4; IAllocator, SOFTWARE_INTERFACES §8).

Each robot runs its own `Cbba` replica. There is no master: a robot changes only its own award, and it learns
the others' claims only from their CBBA messages (hard rule 2). With L_b = 1, CBBA is the single-assignment
form CBAA of [Choi2009]: a bundle phase (take the best task on which the robot is not out-bid) and a consensus
phase (per task, keep the highest winning bid heard; ties go to the lower robot id). A robot that is out-bid on
its task releases it and bids again. [ESTABLISHED] With frozen bids and a connected communication graph this
reaches a conflict-free assignment [Choi2009].

Disconnected graphs [PROPOSED] (NEGOTIATION_AND_CONSENSUS §3, TASK_ALLOCATION §5): each connected component
runs the same rules on the messages it receives, so each component is conflict-free internally, while two
components can award the same task. When the components reconnect within the same round, the max merge of
the consensus phase leaves one winner per task and the loser bids again. The conflict-freedom property is
claimed and tested for connected graphs only.

Bids are reward amounts (F-20 tag `REWARD`). Every comparison is between `Quantity` objects, so a bid with a
different tag raises `UnitError` instead of being compared.
"""
from __future__ import annotations

from dataclasses import dataclass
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


def analytic_bids(provider, robot, w0, *, range_max, risk_max, ig_max, w_max, d_q, eps_b):
    """Shifted analytic bids bid⁺_i(f) for every reachable frontier f, from IMapProvider 1.0 outputs only (E2).

    Q_0 = w0["ig"]·ψ_ig + w0["travel"]·ψ_travel + w0["risk"]·ψ_risk (RL §3 "Initial weights w_0"; every other
    w_0 component is 0, and the z-scale factors are 1, i.e. level 2). w0["travel"] = −λ_d·range_max and
    w0["risk"] = −λ_r·risk_max, with λ_d, λ_r from MAV-6. All arguments are given by the caller; nothing has a
    default here. range_max, risk_max: the RL §3 normalisers (maximum planning range; pilot maximum of path
    risk). ig_max: the normaliser of ψ_ig, calibrated like risk_max as the pilot maximum of the raw value.

    shortcut: ψ_ig is the frontier size in cells / ig_max, not the RL §3 ray-cast count of newly observed cells,
    because ray-casting on m_i needs the M03 fused-map consumer; upgrade when M09 features land (P4).

    Unreachable frontiers get no bid, as goals excluded from 𝒰_{i,t}. Returns {frontier id: bid⁺ (REWARD)}.
    """
    pose = provider.get_pose()
    zero = Quantity(0.0, METRES)
    (own,) = provider.derive_position([(robot, pose.node, (zero, zero), Quantity(((0.0, 0.0), (0.0, 0.0)), METRES ** 2))])
    if own.status != "ok":
        raise ValueError("own pose node unknown to own provider: P0 violated")
    bids = {}
    for f in provider.get_frontiers():
        acc = provider.accessibility(own.p_W, f.centroid)
        if not acc.reachable:
            continue
        psi_ig = _clip01(f.size / ig_max)
        psi_travel = _clip01(acc.length / range_max)
        psi_risk = _clip01(acc.risk / risk_max)
        for psi in (psi_ig, psi_travel, psi_risk):
            if psi.unit != DIMENSIONLESS:
                raise UnitError(f"feature must be dimensionless, got {psi.unit}")
        q = w0["ig"] * psi_ig.value + w0["travel"] * psi_travel.value + w0["risk"] * psi_risk.value
        bids[f.id] = shifted_bid(q, w_max, d_q, eps_b)
    return bids


@dataclass(frozen=True)
class CbbaMessage:
    """CONTROL-channel CBBA payload (ROS2_INTERFACE_CONTRACTS: winning bids y, winners z). `round` replaces
    per-agent timestamps: bids are frozen per round, so a message from another round is stale and ignored."""
    sender: int
    round: int
    y: tuple  # per task, in task order: winning bid (REWARD Quantity) or None
    z: tuple  # per task: winner robot id or None


def _beats(bid_a, id_a, bid_b, id_b):
    """(bid_a, robot id_a) wins over (bid_b, id_b): higher bid, ties to the lower id; any bid beats no bid."""
    if bid_a is None:
        return False
    if bid_b is None:
        return True
    return bid_a > bid_b or (bid_a == bid_b and id_a < id_b)


class Cbba:
    """IAllocator (SOFTWARE_INTERFACES §8) for one robot. `message()` is the outgoing side, not named in §8."""

    def __init__(self, robot: int):
        self.robot = robot
        self.round = 0
        self._pending = MappingProxyType({})
        self._bids = MappingProxyType({})
        self._tasks = ()
        self._y, self._z = [], []
        self._heard = {}  # sender -> its latest winner tuple in this round

    def set_bids(self, bids):
        """Store bids (task id -> REWARD Quantity) for the next round. They take effect at `set_tasks`, never
        inside a running round (TASK_ALLOCATION §3 bid freezing; A18 #42)."""
        for b in bids.values():
            if not isinstance(b, Quantity) or b.unit != REWARD:
                raise UnitError(f"a bid must be a REWARD Quantity, got {b!r}")
        self._pending = MappingProxyType(dict(bids))

    def set_tasks(self, tasks):
        """Start a new round on `tasks` (deterministic content ids) with the bids last given to `set_bids`."""
        self.round += 1
        self._tasks = tuple(tasks)
        self._bids = self._pending
        self._y = [None] * len(self._tasks)
        self._z = [None] * len(self._tasks)
        self._heard = {}
        self._bundle()

    def message(self) -> CbbaMessage:
        return CbbaMessage(self.robot, self.round, tuple(self._y), tuple(self._z))

    def on_cbba_message(self, msg: CbbaMessage):
        """Consensus phase for one neighbour message, then the bundle phase again."""
        if msg.round != self.round or msg.sender == self.robot:
            return
        if len(msg.y) != len(self._tasks):
            raise ValueError("CBBA message task count differs from this round's task list")
        for j, (y, z) in enumerate(zip(msg.y, msg.z)):
            if _beats(y, z, self._y[j], self._z[j]):
                self._y[j], self._z[j] = y, z
        self._heard[msg.sender] = msg.z
        self._bundle()

    def _bundle(self):
        if self.current_award() is not None:
            return  # L_b = 1: a robot that still holds its task does not bid again
        best = None
        for j, t in enumerate(self._tasks):
            c = self._bids.get(t)
            if _beats(c, self.robot, self._y[j], self._z[j]) and (best is None or c > self._bids[self._tasks[best]]):
                best = j
        if best is not None:
            self._y[best], self._z[best] = self._bids[self._tasks[best]], self.robot

    def current_award(self):
        """The task this robot holds, or None."""
        for t, z in zip(self._tasks, self._z):
            if z == self.robot:
                return t
        return None

    def winners(self):
        """This replica's view of the winner of every task (read-only copy)."""
        return dict(zip(self._tasks, self._z))

    def conflicts(self) -> Quantity:
        """Tasks on which a neighbour's latest message names a different winner than this replica (COUNT)."""
        return Quantity(sum(any(z[j] != self._z[j] for z in self._heard.values()) for j in range(len(self._tasks))), COUNT)
