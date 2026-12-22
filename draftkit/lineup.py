"""Weekly lineup optimisation — who to start, and what it's worth to fix.

The maths is a small assignment problem, not a heuristic: with 9-ish slots and a
~15-man roster, every feasible assignment can be enumerated cheaply, so we find
the genuinely best lineup rather than the greedy one. Greedy fails on exactly the
case you care about — it will spend your FLEX on the highest projection left and
strand a better TE on the bench because the TE slot was already filled.

Byes are not a special case; a player on bye simply projects 0 and falls out on
his own. What IS a special case is saying so, because "0.0" in a table reads as a
data problem, not a decision.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Optional

_FLEX_OK = {"RB", "WR", "TE"}
_SUPERFLEX_OK = {"QB", "RB", "WR", "TE"}


# The defense goes by three names (Sleeper's DEF, our DST, ESPN's D/ST).
_DST = {"DST", "DEF", "D/ST"}
# Every position a lineup can start. K and D/ST belong here: leaving them out of
# the optimiser made every kicker and defense look like a man it wanted benched,
# which is how Home came to say "start an RB over your kicker".
_STARTABLE = _SUPERFLEX_OK | {"K"} | _DST


def slot_accepts(slot: str, pos: str) -> bool:
    s = (slot or "").upper()
    if s in _DST:
        return (pos or "").upper() in _DST
    if s in ("FLEX", "W/R/T", "WRT", "REC_FLEX"):
        return pos in _FLEX_OK
    if s in ("SUPER_FLEX", "SUPERFLEX", "SFLEX", "OP", "Q/W/R/T"):
        return pos in _SUPERFLEX_OK
    return s == (pos or "").upper()


@dataclass
class Spot:
    slot: str
    pid: Optional[str] = None
    points: float = 0.0
    note: str = ""          # why this spot needs attention, "" when fine


@dataclass
class Lineup:
    spots: List[Spot] = field(default_factory=list)
    bench: List[tuple] = field(default_factory=list)   # (pid, points)
    total: float = 0.0
    current_total: float = 0.0
    problems: List[str] = field(default_factory=list)

    @property
    def gain(self) -> float:
        return self.total - self.current_total


def _best_assignment(slots: List[str], cands: List[tuple], registry) -> Dict[int, str]:
    """Max-total assignment of players to slots.

    Slots are filled most-constrained-first (a TE slot before a FLEX), and each
    slot only ever considers the best few players it can legally take. That keeps
    the search tiny while still being exact for real rosters — the alternative,
    filling greedily in projection order, systematically misuses FLEX."""
    # Kickers and defenses compete with nobody: best man in, no search. (Inside
    # it, a second kicker would double the work of every lineup in the app.)
    solo: Dict[int, str] = {}
    for i, slot in enumerate(slots):
        if (slot or "").upper() == "K" or (slot or "").upper() in _DST:
            left = [(pts, pid) for pid, pts, pos in cands if slot_accepts(slot, pos) and pid not in solo.values()]
            if left:
                solo[i] = max(left)[1]
    order = sorted((i for i, s in enumerate(slots) if (s or "").upper() != "K" and (s or "").upper() not in _DST),
                   key=lambda i: sum(1 for _, _, pos in cands if slot_accepts(slots[i], pos)))
    best: Dict[int, str] = {}
    best_total = -1.0

    def walk(k: int, used: set, chosen: Dict[int, str], total: float):
        nonlocal best, best_total
        if k == len(order):
            if total > best_total:
                best_total, best = total, dict(chosen)
            return
        i = order[k]
        legal = [(pts, pid) for pid, pts, pos in cands
                 if pid not in used and slot_accepts(slots[i], pos)]
        legal.sort(reverse=True)
        if not legal:
            walk(k + 1, used, chosen, total)
            return
        # Branch over a handful of the best options per slot. Beyond that the
        # remaining choices can't beat what an earlier slot already banked.
        for pts, pid in legal[:4]:
            chosen[i] = pid
            walk(k + 1, used | {pid}, chosen, total + pts)
            chosen.pop(i, None)

    walk(0, set(), {}, 0.0)
    return {**best, **solo}


def optimize(roster_pids, starters, slots, projections, registry, byes=None,
             week=None) -> Lineup:
    """Best legal lineup for the week, and what it gains over the current one."""
    byes = byes or {}
    cands = []
    for pid in roster_pids:
        try:
            pm = registry.meta(pid)
        except Exception:  # noqa: BLE001
            continue
        pos = (pm.position or "").upper()
        if pos not in _STARTABLE:
            continue
        cands.append((str(pid), float(projections.get(str(pid), 0.0) or 0.0), pos))

    start_slots = [s for s in slots if (s or "").upper() not in ("BN", "BENCH", "IR", "TAXI")]
    chosen = _best_assignment(start_slots, cands, registry)
    pts = {pid: p for pid, p, _ in cands}

    lu = Lineup()
    used = set()
    for i, slot in enumerate(start_slots):
        pid = chosen.get(i)
        spot = Spot(slot=slot, pid=pid, points=pts.get(pid, 0.0) if pid else 0.0)
        if pid:
            used.add(pid)
            try:
                pm = registry.meta(pid)
                if byes.get(pm.team) and spot.points <= 0:
                    spot.note = "on bye"
            except Exception:  # noqa: BLE001
                pass
        else:
            spot.note = "empty"
        lu.spots.append(spot)
    lu.total = sum(s.points for s in lu.spots)
    lu.bench = sorted(((pid, pts.get(pid, 0.0)) for pid, _, _ in cands if pid not in used),
                      key=lambda x: -x[1])

    cur = {str(p) for p in (starters or []) if p and str(p) != "0"}
    lu.current_total = sum(pts.get(p, 0.0) for p in cur) if cur else lu.total

    for s in lu.spots:
        if s.note == "empty":
            lu.problems.append(f"{s.slot} is empty")
        elif s.note == "on bye":
            lu.problems.append(f"{s.slot} is on bye")
    if cur:
        moved = [s for s in lu.spots if s.pid and s.pid not in cur]
        if moved and lu.gain > 0.05:
            lu.problems.append(f"{len(moved)} change{'s' if len(moved) != 1 else ''} "
                               f"worth +{lu.gain:.1f}")
    return lu


# ---------------------------------------------------------------- the swaps
def _path_in(seats: Dict[int, Optional[str]], slots: List[str], pid: str, pos_of, free: set,
             avoid: set) -> Optional[List[tuple]]:
    """How `pid` gets into the lineup when only the slots in `free` are open:
    [(player, slot index he takes), ...], himself first, the last one taking the
    open slot. One entry is a straight swap; more means starters shift along.
    None when no legal chain exists. Shortest chain wins."""
    from collections import deque
    pid = str(pid)
    came: Dict[int, tuple] = {}
    q = deque([(pid, None)])
    while q:
        who, via = q.popleft()
        for i, slot in enumerate(slots):
            if i in came or not slot_accepts(slot, pos_of(who)):
                continue
            came[i] = (who, via)
            if i in free:
                out, j = [], i
                while j is not None:
                    w, prev = came[j]
                    out.append((w, j))
                    j = prev
                return out[::-1]
            sitting = seats.get(i)
            if sitting and sitting not in avoid:
                q.append((sitting, i))
    return None


def swap_moves(current, optimal_pids, slots: List[str], pos_of) -> List[dict]:
    """The changes that turn the set lineup into the best one, each one something
    the platform will actually let you do.

    `current` is [(slot, pid or None)] as set; `optimal_pids` the men who should
    start; `pos_of(pid)` a position. Returns [{out, in, slot, reseat}]:

      out     the man who sits, or None when the start fills an EMPTY slot
      in      the man who starts, and `slot` the slot he goes into
      reseat  [(pid, from_slot, to_slot)] — starters who have to shift for it to
              be legal; empty for a straight one-for-one

    Benched and started men used to be paired in list order, which will happily
    pair a running back with a kicker. Here a pair must be legal: same position
    first, then any slot that takes him, then a chain through men already
    starting. Each change stands on its own, so any one can be made alone.
    """
    seats: Dict[int, Optional[str]] = {i: (str(p) if p else None) for i, (_s, p) in enumerate(current)}
    want = [str(p) for p in optimal_pids if p]
    now = {p for p in seats.values() if p}
    ins = [p for p in want if p not in now]
    free = {i for i, p in seats.items() if p is None or p not in set(want)}
    if not ins or not free:
        return []

    # 1 · straight swaps, by augmenting matching: same position, then any slot he fits
    taken: Dict[int, str] = {}

    def fits(i, p, same):
        o = seats[i]
        return slot_accepts(slots[i], pos_of(p)) and (not same or (o and pos_of(o) == pos_of(p)))

    def seat(p, same, seen):
        for i in sorted(free, key=lambda i_: seats[i_] is None):
            if i in seen or not fits(i, p, same):
                continue
            seen.add(i)
            if i not in taken or seat(taken[i], same, seen):
                taken[i] = p
                return True
        return False
    for same in (True, False):
        for p in ins:
            if p not in taken.values():
                seat(p, same, set())
    moves = [{"out": seats[i], "in": p, "slot": slots[i], "reseat": []} for i, p in sorted(taken.items())]
    for i, p in taken.items():
        seats[i] = p
        free.discard(i)

    # 2 · whoever is left gets in by starters shifting along
    fresh = set(taken.values())
    for p in ins:
        if p in taken.values():
            continue
        path = (_path_in(seats, slots, p, pos_of, free, avoid=fresh)
                or _path_in(seats, slots, p, pos_of, free, avoid=set()))
        if not path:
            continue                    # nothing legal: say nothing rather than something untrue
        end = path[-1][1]
        was = {q: i for i, q in seats.items() if q}
        moves.append({"out": seats[end], "in": p, "slot": slots[path[0][1]],
                      "reseat": [(q, slots[was[q]], slots[i]) for q, i in path[1:]]})
        for q, i in path:
            seats[i] = q
        free.discard(end)
        fresh.add(p)
    return moves


def seats_after(current, moves) -> Dict[int, Optional[str]]:
    """{slot index: pid} once `moves` (from swap_moves) have been made to the set
    lineup — where everyone sits before any re-seating by kickoff."""
    seats = {i: (str(p) if p else None) for i, (_s, p) in enumerate(current)}
    labels = [s for s, _p in current]
    for m in moves:
        goes = [(str(m["in"]), None, m.get("slot"))] + [(str(q), a, b) for q, a, b in m.get("reseat") or []]
        gone = {q for q, _a, _b in goes} | ({str(m["out"])} if m.get("out") else set())
        for i, p in list(seats.items()):
            if p in gone:
                seats[i] = None
        for q, _a, b in goes:
            i = next((i for i, p in seats.items() if p is None and labels[i] == b), None)
            if i is not None:
                seats[i] = q
    return seats


def tap_swaps(seats: Dict[int, Optional[str]], target: Dict[int, str], slots: List[str]) -> List[tuple]:
    """The two-man swaps that take `seats` to `target`: [(pid, his slot, other,
    other's slot)], each naming where the man sits when it is his turn. Two slots
    with the same label are the same slot, so RB for RB is never a swap."""
    seats = dict(seats)
    want: Dict[str, str] = {str(p): slots[i] for i, p in target.items() if p}
    out: List[tuple] = []
    for _ in range(len(slots) * 2):
        i = next((i for i, p in sorted(seats.items()) if p and want.get(p, slots[i]) != slots[i]), None)
        if i is None:
            break
        there = [j for j, q in seats.items() if q and slots[j] == want[seats[i]] and want.get(q, slots[j]) != slots[j]]
        if not there:
            break
        # someone who wants this very slot settles two men with one swap
        j = next((j for j in there if want[seats[j]] == slots[i]), there[0])
        out.append((seats[i], slots[i], seats[j], slots[j]))
        seats[i], seats[j] = seats[j], seats[i]
    return out


# ------------------------------------------------------------- slot placement
_RIGID = {"QB", "RB", "WR", "TE", "K", "DST", "DEF", "D/ST"}


def place_by_kickoff(chosen: Dict[int, str], slots: List[str], registry,
                     kickoff_of, current: Optional[Dict[str, int]] = None) -> Dict[int, str]:
    """Same starters, re-seated so the EARLIEST kickoffs sit in the rigid slots.

    Who starts is settled by points; WHERE they sit is not, and it matters on a
    Sunday. A receiver who plays Thursday and a receiver who plays Sunday night
    are both "WR", but only one of them can still be swapped after Thursday. If
    the Thursday man is parked in FLEX, the FLEX is spent before the week's news
    arrives; if he takes the rigid WR slot, the FLEX is still open at 4:25 for
    whoever the inactives leave standing.

    `kickoff_of(pid)` returns a sortable kickoff (earlier = smaller). Players are
    placed earliest first, each into a rigid slot of his own position if one is
    free, else into a flex he is eligible for. The set of starters — and so the
    total — never changes; if the greedy pass cannot seat everyone (a roster
    shape it doesn't fit), the original placement is returned untouched.
    """
    if not chosen:
        return chosen
    start_slots = list(slots)
    try:
        pos_of = {pid: (registry.meta(pid).position or "").upper() for pid in chosen.values()}
    except Exception:  # noqa: BLE001
        return chosen
    # `current` is {pid: slot index} as he has it set. Ties in kickoff keep
    # their seats — two 1:00 receivers are the same lock, and swapping them
    # would be a move for its own sake. Among ties the man already in a rigid
    # slot is placed first so he keeps it, and a man is put back in his own
    # slot whenever it is free.
    current = current or {}

    def _is_rigid_now(p):
        i = current.get(p)
        return i is not None and (start_slots[i] or "").upper() in _RIGID

    order = sorted(chosen.values(),
                   key=lambda p: (kickoff_of(p), 0 if _is_rigid_now(p) else 1, p))
    free = set(range(len(start_slots)))
    out: Dict[int, str] = {}
    for pid in order:
        pos = pos_of.get(pid, "")
        own = current.get(pid)
        # rigid first: a slot whose label IS his position — his own if it's free
        rigid = [i for i in sorted(free) if (start_slots[i] or "").upper() == pos]
        if rigid:
            # Not his own slot? Take the one whose CURRENT occupant kicks off
            # latest — he is the man who belongs in the flex, so the swap that
            # results is one tap, not a chain through a third player.
            occupant = {i_: p_ for p_, i_ in current.items()}
            rigid.sort(key=lambda i_: -kickoff_of(occupant[i_]) if i_ in occupant else 0)
            i = own if (own in rigid) else rigid[0]
        else:
            flex = [i for i in sorted(free)
                    if (start_slots[i] or "").upper() not in _RIGID
                    and slot_accepts(start_slots[i], pos)]
            if not flex:
                return chosen           # can't seat him this way — keep the original
            i = own if (own in flex) else flex[0]
        out[i] = pid
        free.discard(i)
    return out if len(out) == len(chosen) else chosen


def slot_moves(current, slots: List[str], registry, kickoff_of, label_of=None) -> List[dict]:
    """Re-seatings worth making in the lineup he has SET, by kickoff.

    `current` is [(slot, pid)] as the platform reports it. Returns
    [{pid, from_slot, to_slot, swap_pid, why}] — only swaps that change which slot
    an early-kickoff player occupies, never who starts. Empty when his placement
    already keeps every flex for the latest game.
    """
    cur = [(s, str(p)) for s, p in (current or []) if p and str(p) not in ("0", "None", "")]
    if not cur:
        return []
    chosen = {i: p for i, (_s, p) in enumerate(cur)}
    cur_slots = [s for s, _p in cur]
    seated = place_by_kickoff(chosen, cur_slots, registry, kickoff_of,
                              current={p: i for i, p in chosen.items()})
    if seated == chosen:
        return []
    by_pid_now = {p: i for i, p in chosen.items()}
    moves, seen = [], set()
    for i, pid in seated.items():
        j = by_pid_now.get(pid)
        if j is None or j == i or pid in seen:
            continue
        other = chosen.get(i)
        if not other or other in seen:
            continue
        if (cur_slots[i] or "").upper() == (cur_slots[j] or "").upper():
            continue                    # RB1 ↔ RB2 is not a move
        seen.update({pid, other})
        lab = label_of(pid) if label_of else ""
        moves.append({"pid": pid, "from_slot": cur_slots[j], "to_slot": cur_slots[i],
                      "swap_pid": other, "swap_from": cur_slots[i], "swap_to": cur_slots[j],
                      "why": (f"plays {lab} — keep the {cur_slots[j]} open for a later game"
                              if lab else "plays earlier — keep the flex open")})
    return moves
