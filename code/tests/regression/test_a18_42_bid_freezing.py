"""TEST_PLAN A18 #42: bids are frozen within a CBBA round. A Q update during the round does not change the
bids already sent (RL-4; TASK_ALLOCATION §3). It takes effect at the next round."""
from swarmsim.allocation import Cbba
from swarmsim.units import REWARD, Quantity


def R(v):
    return Quantity(float(v), REWARD)


def test_a18_42_bids_frozen_within_round():
    q = {"a": R(3), "b": R(2)}  # the learner's live bid table
    r0, r1 = Cbba(0), Cbba(1)
    r0.set_bids(q)
    r1.set_bids({"a": R(4), "b": R(1)})
    r0.set_tasks(["a", "b"])
    r1.set_tasks(["a", "b"])
    sent = r0.message()
    assert sent.y[0] == R(3) and sent.z[0] == 0

    # Q updates inside the round: the caller mutates its table and also pushes a new one
    q["a"] = R(10)
    r0.set_bids({"a": R(10), "b": R(0.5)})
    assert r0.message() == sent  # the bids already sent are unchanged

    for _ in range(3):
        m0, m1 = r0.message(), r1.message()
        r1.on_cbba_message(m0)
        r0.on_cbba_message(m1)
    # the round ran on the frozen bids: robot 1 (4) beats robot 0's frozen 3 on a, so robot 0 holds b at 2
    assert (r0.current_award(), r1.current_award()) == ("b", "a")
    assert r0.message().y == (R(4), R(2))

    # next round: the update takes effect, and a message from the old round is stale
    r0.set_tasks(["a", "b"])
    r0.on_cbba_message(m1)
    assert r0.current_award() == "a" and r0.message().y == (R(10), None)
