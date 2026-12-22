"""Lineup changes have to be ones the platform will let him make.

Babies and Boomer's Home once said "Start Tyler Allgeier over Cairo Santos": a
running back for a kicker. The optimiser never considered kickers or defenses, so
both looked benched, and benched and started men were paired in list order.
"""
import random
from types import SimpleNamespace

import pytest

from draftkit import lineup as LU, weekly as W, weekview as WV


class Reg:
    def __init__(self, **pos):
        self.pos = pos

    def meta(self, pid):
        return SimpleNamespace(name=pid.title(), team="KC", position=self.pos[pid], injury_status=None,
                               practice_participation=None)


def check(slots, current, reg, proj):
    return W.lineup_check(list(reg.pos), slots, proj, reg, current=current)


def test_a_back_fills_the_empty_flex_and_never_replaces_the_kicker():
    slots = ["QB", "RB", "FLEX", "K", "DST"]
    reg = Reg(milton="QB", bijan="RB", allgeier="RB", santos="K", raiders="DEF")
    r = check(slots, ["milton", "bijan", "0", "santos", "raiders"], reg,
              {"milton": 1.8, "bijan": 16.8, "allgeier": 11.9, "santos": 0.0, "raiders": 0.0})
    assert [(m["out"], m["in"], m["slot"]) for m in r["moves"]] == [(None, "allgeier", "FLEX")]
    assert r["gain"] == pytest.approx(11.9)
    w = WV.move_words(r["moves"][0], reg)
    assert w["title"] == "Start Allgeier in your empty FLEX" and w["also"] == ""


def test_starts_and_benchings_pair_by_position_not_by_list_order():
    slots = ["QB", "RB", "TE", "K"]
    reg = Reg(q1="QB", r1="RB", t1="TE", k1="K", k2="K", t2="TE", r2="RB", q2="QB")
    r = check(slots, ["q1", "r1", "t1", "k1"], reg,
              {"q1": 10, "r1": 10, "t1": 5, "k1": 5, "q2": 18, "r2": 14, "t2": 7, "k2": 6})
    assert {(m["out"], m["in"]) for m in r["moves"]} == {("q1", "q2"), ("r1", "r2"), ("t1", "t2"), ("k1", "k2")}
    assert sum(m["gain"] for m in r["moves"]) == pytest.approx(r["gain"]) == pytest.approx(15)


def test_two_kickers_nobody_projects_are_not_a_move():
    reg = Reg(q="QB", ka="K", kz="K")
    for mine in ("ka", "kz"):
        r = check(["QB", "K"], ["q", mine], reg, {"q": 20})
        assert r["moves"] == [] and r["is_optimal"]


def test_a_change_that_needs_a_third_man_to_shift_says_so():
    # the back can only go in at FLEX, so the receiver there slides to WR
    slots = ["RB", "WR", "FLEX"]
    reg = Reg(r1="RB", w1="WR", w2="WR", r2="RB")
    r = check(slots, ["r1", "w1", "w2"], reg, {"r1": 15, "w1": 4, "w2": 12, "r2": 11})
    (m,) = r["moves"]
    assert (m["out"], m["in"], m["slot"]) == ("w1", "r2", "FLEX")
    assert m["reseat"] == [("w2", "FLEX", "WR")]
    w = WV.move_words(m, reg)
    assert w["title"] == "Start R2, bench W1" and w["also"] == "W2 moves from FLEX to WR"
    assert set(WV.move_pids(m)) == {"w1", "r2", "w2"}


def test_every_change_is_legal_on_its_own_and_they_add_up():
    rnd = random.Random(7)
    slots = ["QB", "RB", "RB", "WR", "WR", "TE", "FLEX", "FLEX", "K", "DST"]
    for _ in range(40):
        pos = {f"{p}{i}".lower(): p for p, n in (("QB", 2), ("RB", 5), ("WR", 5), ("TE", 2), ("K", 2), ("DST", 2))
               for i in range(n)}
        reg, proj = Reg(**pos), {p: round(rnd.uniform(0, 25), 1) for p in pos}
        left, cur = list(pos), []
        rnd.shuffle(left)
        for s in slots:                        # any legal lineup, sometimes with a hole in it
            p = next((x for x in left if LU.slot_accepts(s, pos[x])), None)
            if p is None or rnd.random() < .1:
                cur.append("0")
                continue
            left.remove(p)
            cur.append(p)
        r = check(slots, cur, reg, proj)
        assert sum(m["gain"] for m in r["moves"]) == pytest.approx(r["gain"], abs=.06 * (len(r["moves"]) + 1))
        for m in r["moves"]:                   # alone, against the lineup as set
            men = {p for p in cur if p != "0" and p != m["out"]} | {m["in"]}
            assert _seats(men, slots, pos), (m, cur)


def _seats(men, slots, pos):
    def go(rest, open_):
        if not rest:
            return True
        return any(LU.slot_accepts(slots[i], pos[rest[0]]) and go(rest[1:], open_ - {i}) for i in open_)
    return go(list(men), frozenset(range(len(slots))))


def test_the_cover_for_a_doubtful_quarterback_is_not_a_running_back():
    reg = Reg(milton="QB", bijan="RB", allgeier="RB")
    reg.meta = lambda pid, m=reg.meta: SimpleNamespace(**{**vars(m(pid)), "injury_status": "Doubtful" if pid == "milton" else None})
    a = W.availability_report(list(reg.pos), ["QB", "RB"], {"milton": 1.8, "bijan": 16.8, "allgeier": 11.9}, reg,
                              starters=["milton", "bijan"])
    (r,) = a["at_risk"]
    assert r["replacement"] is None and r["cost_if_out"] == pytest.approx(1.8)


def test_the_taps_end_at_the_lineup_the_page_draws():
    # Nabers comes in for McMillan at WR but belongs in the FLEX, so Lamb has to
    # move too; the steps used to leave that swap out
    slots = ["RB", "WR", "FLEX", "FLEX"]
    cur = [("RB", "walker"), ("WR", "mcmillan"), ("FLEX", "lamb"), ("FLEX", "coleman")]
    after = LU.seats_after(cur, [{"in": "nabers", "out": "mcmillan", "slot": "WR", "reseat": []}])
    assert after == {0: "walker", 1: "nabers", 2: "lamb", 3: "coleman"}
    target = {0: "coleman", 1: "lamb", 2: "nabers", 3: "walker"}
    swaps = LU.tap_swaps(after, target, slots)
    seats = dict(after)
    for a, _sa, b, _sb in swaps:
        i, j = next(k for k, p in seats.items() if p == a), next(k for k, p in seats.items() if p == b)
        seats[i], seats[j] = b, a
    assert len(swaps) == 2
    assert {(slots[i], p) for i, p in seats.items()} == {(slots[i], p) for i, p in target.items()}


def test_two_backs_trading_rb_slots_is_not_a_swap():
    assert LU.tap_swaps({0: "a", 1: "b"}, {0: "b", 1: "a"}, ["RB", "RB"]) == []


def test_an_unprojected_kicker_is_not_the_soft_spot():
    reg = Reg(q="QB", r="RB", k="K")
    assert W.weakest_slot(["q", "r", "k"], ["QB", "RB", "K"], {"q": 20, "r": 9}, reg)[0] == "RB"


def test_a_refreshed_projection_never_gets_the_old_lineup():
    # the memo is keyed on id(), which Python reuses the moment a dict is freed
    reg = Reg(a="QB", b="QB")
    for i in range(300):
        proj = {"a": 10.0, "b": 20.0} if i % 2 else {"a": 20.0, "b": 10.0}
        mean, _sd = W.team_distribution(["a", "b"], ["QB"], proj, reg)
        assert mean == 20.0
        del proj
