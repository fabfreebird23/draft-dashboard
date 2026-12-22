"""In-season analysis: the numbers behind the weekly screens.

Deliberately separate from the UI, and from the draft path. Everything here
answers one shape of question — *what does this do to my lineup this week* —
because that is what makes an in-season screen worth opening. A projection you
can read on Sleeper is not worth a tab.

Nothing in this module writes anywhere or touches the draft modules.
"""
from __future__ import annotations

import math
import statistics
from typing import Any, Dict, List, Optional

from . import lineup as LU, picks as PK, sleeper_client as api

# ---------------------------------------------------------------- variance
#
# Win probability needs a spread, not just a mean: a QB projected 21 with a 9-point
# floor is not the asset a steady 18 is. Real per-player variance would come from
# game logs, but early in a season there are none, and a projection-scaled
# positional coefficient of variation is close enough to rank decisions by — it
# gets the ORDER of risk right, which is all these screens use it for.
#
# Values are the rough within-season CV of weekly PPR scoring by position: QBs are
# the steadiest startable asset, TEs and DSTs the most volatile.
_CV = {"QB": 0.34, "RB": 0.52, "WR": 0.58, "TE": 0.62, "K": 0.48, "DST": 0.75}
_CV_DEFAULT = 0.55
_FLOOR_SD = 1.5          # even a 2-point projection is not deterministic


def player_sd(pos: str, mean: float) -> float:
    """Standard deviation of one player's week."""
    return max(_FLOOR_SD, float(mean or 0.0) * _CV.get((pos or "").upper(), _CV_DEFAULT))


_RULED_OUT = {"OUT", "IR", "PUP", "SUS", "NA"}


def _playable(pids, registry):
    """`pids` minus anyone the platform has ruled out (Out, IR, PUP, suspended).

    availability() deliberately leaves projections alone and trusts the host to
    price absences, but not every feed does: in B&B week 7 the projections still
    gave Breece Hall (Out) 15.7 and Jordan Mason (IR) 10.5, and the optimiser
    told him to start both. A man who is ruled out is never the best lineup.
    Questionable/Doubtful stay in — those are his call, and they're flagged."""
    out = []
    for p in pids or []:
        try:
            st_ = (getattr(registry.meta(p), "injury_status", None) or "").strip().upper().replace(" ", "")
        except Exception:  # noqa: BLE001
            st_ = ""
        if st_ not in _RULED_OUT:
            out.append(p)
    return out


_LU_MEMO: Dict[tuple, list] = {}
# The memo keys on id(), and Python hands a freed dict's id to the next one it
# makes: after a refresh, a new week's projections could answer with the old
# week's lineup. Holding the object keeps its id its own for as long as the memo
# can be asked about it.
_LU_PIN: Dict[int, Any] = {}


def _pin(*objs) -> None:
    for o in objs:
        if id(o) not in _LU_PIN:
            if len(_LU_PIN) >= 48:
                _LU_MEMO.clear()
                _LU_PIN.clear()
            _LU_PIN[id(o)] = o


def _best_lineup(pids, slots, proj, registry, byes, week) -> list:
    """The optimiser's starters for a roster, memoised on the exact inputs.

    The trade screens ask the same question hundreds of times a run — every
    team's base lineup, then that lineup plus each sell candidate — and the
    exact optimiser costs ~20ms a call. Keyed on the roster as a set, the
    slots, the week and the IDENTITY of the projection dict (one per gathered
    context; a new context is a new dict), so it never serves a stale lineup
    across a refresh. Bounded so a long-lived process can't grow it forever."""
    key = (tuple(sorted(str(p) for p in (pids or []))), tuple(slots or ()), id(proj), len(proj or {}),
           id(registry), week, id(byes))
    _pin(proj, registry, byes)
    hit = _LU_MEMO.get(key)
    if hit is not None:
        return hit
    lu = LU.optimize(_playable(pids, registry), None, slots, proj, registry, byes=byes, week=week)
    used = [getattr(sp, "pid", None) for sp in (getattr(lu, "spots", []) or [])]
    if len(_LU_MEMO) > 20000:
        _LU_MEMO.clear()
    _pin(proj, registry, byes)      # another thread may have cleared the pins meanwhile
    _LU_MEMO[key] = used
    return used


def team_distribution(pids, slots, proj: dict, registry, byes=None, week=None,
                      current=None):
    """(mean, sd) of a lineup — the one that is SET if we know it, else the best legal one.

    `current` is the platform's starters. Pass it and you get what this team will
    actually score if nobody touches anything; leave it off and you get the team's
    ceiling. The distinction is the whole matchup screen: two rosters at the same
    strength are not the same opponent if one of them left a bye week in at RB.

    Without `current` this uses the optimiser, so it still answers "what will this
    team score" rather than "what do its best players project" — a roster forced to
    start a bench body is weaker than its names suggest.
    """
    cur = [str(x) for x in (current or []) if str(x) not in ("0", "")]
    if cur:
        used = cur
    else:
        used = _best_lineup(pids, slots, proj, registry, byes, week)
    mean, var = 0.0, 0.0
    for pid in used:
        if not pid:
            continue
        p = float(proj.get(str(pid)) or 0.0)
        mean += p
        var += player_sd(_pos(registry, pid), p) ** 2
    return mean, math.sqrt(var) if var else 1.0


def win_prob(a_mean: float, a_sd: float, b_mean: float, b_sd: float) -> float:
    """P(A beats B), treating each team total as normal and independent.

    Independent is a simplification — shared game stacks correlate — but the error
    is small next to projection error, and it keeps this explainable.
    """
    sd = math.sqrt((a_sd or 1.0) ** 2 + (b_sd or 1.0) ** 2) or 1.0
    z = (a_mean - b_mean) / sd
    return 0.5 * (1.0 + math.erf(z / math.sqrt(2.0)))


def _pos(registry, pid) -> str:
    try:
        return (registry.meta(str(pid)).position or "").upper()
    except Exception:  # noqa: BLE001
        return ""


def _name(registry, pid) -> str:
    try:
        return registry.meta(str(pid)).name
    except Exception:  # noqa: BLE001
        return str(pid)


# ---------------------------------------------------------------- fast scoring
class _ProjView:
    """Adapter so the greedy lineup filler can read a plain {pid: points} dict."""
    __slots__ = ("_p",)

    def __init__(self, proj):
        self._p = proj

    def proj_of(self, pid):
        return float(self._p.get(str(pid)) or 0.0)


def fast_score(pids, slots, proj, registry) -> float:
    """Best-lineup points, greedily.

    The exact optimiser costs ~21ms, which is fine once and ruinous inside a search:
    a 2-for-1 sweep is ~650 evaluations per trade partner, so ~95 SECONDS across a
    league. The greedy filler in ``grades`` costs 0.023ms — 900x faster — and on 400
    random rosters of 9-18 players it returned an IDENTICAL score every time, worst
    gap 0.00. So searches run on this and the handful of surviving ideas are
    re-scored exactly, which is the only place the difference could ever show.
    """
    from . import grades
    return grades.optimal_lineup(list(pids or []), slots, registry, _ProjView(proj))[1]


# ---------------------------------------------------------------- lineup check
def lineup_check(pids, slots, proj: dict, registry, byes=None, week=None,
                 current=None) -> dict:
    """Your ACTUAL lineup, the best available one, and the moves between them.

    The first version took no `current` at all: it optimised the roster, called the
    result "your lineup", and then looked for improvements to it. Comparing a lineup
    to itself can only ever return "optimal, nothing to change", which is what it
    told him while he had a different lineup set on Sleeper leaving 0.7 points on
    the bench. A screen whose headline answer is structurally fixed is worse than no
    screen.

    `current` is the platform's own starter list, in slot order ("0" for an empty
    slot). When it is missing — a platform that does not expose it — that is stated
    rather than papered over by substituting the optimal.

    Moves are computed on the SET of starters, not slot by slot. Sleeper reports
    Love at RB and Brown at FLEX where the optimiser says the reverse; nobody's week
    changes, and telling him to make five moves when only one alters who plays would
    burn the screen's credibility on noise.
    """
    have_current = bool(current)
    cur = ([(sl, (str(p) if str(p) not in ("0", "None", "") else None))
            for sl, p in zip(slots, list(current or []))] if have_current else [])
    cur_set = {p for _s, p in cur if p}
    # A tie goes to the man already starting: two kickers nobody projects are not
    # a move. The nudge only ever breaks ties; every total below is the real one.
    tied = {**proj, **{p: float(proj.get(p) or 0.0) + 1e-6 for p in cur_set}} if cur_set else proj
    lu = LU.optimize(_playable(pids, registry), None, slots, tied, registry, byes=byes, week=week)
    opt = [(getattr(s, "slot", ""), getattr(s, "pid", None)) for s in (getattr(lu, "spots", []) or [])]
    opt_total, opt_sd = team_distribution(pids, slots, proj, registry, byes, week)
    if not have_current:
        cur = list(opt)
    cur_total = sum(float(proj.get(str(p)) or 0.0) for _s, p in cur if p)

    # Each change is legal on its own (lineup.swap_moves), so its worth is simply
    # the man in minus the man out, and the changes add up to the whole gain.
    moves = []
    if have_current:
        for m in LU.swap_moves(cur, [p for _s, p in opt if p], [s for s, _p in cur],
                               lambda p: _pos(registry, p)):
            gain = float(proj.get(m["in"]) or 0.0) - float(proj.get(str(m["out"])) or 0.0 if m["out"] else 0.0)
            moves.append({**m, "gain": round(gain, 1), "in_pos": _pos(registry, m["in"]),
                          "out_pos": _pos(registry, m["out"]) if m["out"] else ""})
    moves.sort(key=lambda m: -m["gain"])

    started = {str(p) for _s, p in (cur if have_current else opt) if p}
    bench = [str(p) for p in (pids or []) if str(p) not in started]
    return {"spots": opt, "current": cur, "optimal": opt,
            "have_current": have_current,
            "mean": opt_total, "sd": opt_sd,
            "current_total": round(cur_total, 1), "optimal_total": round(opt_total, 1),
            "bench": bench, "fixes": moves, "moves": moves,
            "gain": round(opt_total - cur_total, 1) if have_current else 0.0,
            "is_optimal": have_current and not moves}


# ---------------------------------------------------------------- waivers
def waiver_board(my_pids, slots, proj: dict, registry, free_agents: List[dict],
                 *, byes=None, week=None, limit: int = 12, ecr: dict = None) -> List[dict]:
    """Free agents ranked by what they add to YOUR starting lineup.

    This is the whole reason the tab exists. The top add in fantasy is worth
    nothing to a team that already starts someone better at that slot, and a
    generic "best available" list cannot tell you that.
    """
    base, _ = team_distribution(my_pids, slots, proj, registry, byes, week)
    rows = []
    for fa in free_agents or []:
        pid = str(fa.get("pid") or fa.get("player_id") or "")
        if not pid or pid in {str(p) for p in my_pids}:
            continue
        m, _ = team_distribution(list(my_pids) + [pid], slots, proj, registry, byes, week)
        gain = m - base
        rows.append({"pid": pid, "name": _name(registry, pid), "pos": _pos(registry, pid),
                     "proj": round(float(proj.get(pid) or 0.0), 1),
                     "ecr": ((ecr or {}).get(pid) or {}).get("ecr"),
                     "gain": round(gain, 1), "starts": gain > 0.05})
    # Most weeks nothing on the wire cracks the lineup, so every gain ties at 0.0
    # and the TIEBREAK is what the reader actually sees. Projected points is the
    # wrong one: it is not comparable across positions and buries the wire's best
    # running back under a dozen replacement-level quarterbacks.
    rows.sort(key=lambda r: (-r["gain"], r["ecr"] is None, r["ecr"] or 0.0, -r["proj"]))
    return rows[:limit]


def bid_guidance(gain: float, budget_left: int, weeks_left: int) -> dict:
    """A bid range from what the player is worth to YOU, not from his ADP.

    Anchored on points-per-week gained over the rest of the season as a share of
    the budget you have left to spend across the weeks you have left.
    """
    if gain <= 0.05 or budget_left <= 0:
        return {"low": 0, "high": 0, "note": "no lineup upgrade — don't spend"}
    season_pts = gain * max(1, weeks_left)
    # 1 point of season-long upgrade ≈ 1.5% of the remaining budget, capped so a
    # single claim can never eat a budget that has to last the rest of the year.
    pct = min(0.35, 0.015 * season_pts)
    mid = budget_left * pct
    return {"low": max(1, int(mid * 0.8)), "high": max(1, int(mid * 1.25)),
            "note": f"{gain:+.1f}/wk over {weeks_left} weeks"}


# ---------------------------------------------------------------- matchup
def swing_players(my_pids, opp_pids, slots, proj, registry, *, byes=None, week=None,
                  top: int = 4) -> List[dict]:
    """Whose week decides this game.

    For each starter on both sides, the win probability if he hits his ceiling
    versus his floor. The gap is how much of the result rests on him — which is a
    far more useful thing to look at on Sunday morning than a projection.
    """
    mm, ms = team_distribution(my_pids, slots, proj, registry, byes, week)
    om, os_ = team_distribution(opp_pids, slots, proj, registry, byes, week)
    out = []
    for side, pids in (("you", my_pids), ("opp", opp_pids)):
        lu = LU.optimize(list(pids or []), None, slots, proj, registry, byes=byes, week=week)
        for sp in getattr(lu, "spots", []) or []:
            pid = getattr(sp, "pid", None)
            if not pid:
                continue
            mean = float(proj.get(str(pid)) or 0.0)
            sd = player_sd(_pos(registry, pid), mean)
            hi, lo = mean + 1.5 * sd, max(0.0, mean - 1.5 * sd)
            if side == "you":
                p_hi = win_prob(mm - mean + hi, ms, om, os_)
                p_lo = win_prob(mm - mean + lo, ms, om, os_)
            else:
                p_hi = win_prob(mm, ms, om - mean + hi, os_)
                p_lo = win_prob(mm, ms, om - mean + lo, os_)
            out.append({"pid": str(pid), "name": _name(registry, pid), "side": side,
                        "pos": _pos(registry, pid), "proj": round(mean, 1),
                        "ceiling": round(hi, 1), "floor": round(lo, 1),
                        "p_hi": round(100 * p_hi), "p_lo": round(100 * p_lo),
                        "swing": round(100 * abs(p_hi - p_lo))})
    out.sort(key=lambda r: -r["swing"])
    return out[:top]


def weakest_slot(pids, slots, proj, registry, *, byes=None, week=None):
    """The opponent's softest starting slot — where streaming beats them."""
    lu = LU.optimize(list(pids or []), None, slots, proj, registry, byes=byes, week=week)
    worst = None
    for sp in getattr(lu, "spots", []) or []:
        pid = getattr(sp, "pid", None)
        # a kicker or a defense most sources don't project isn't a soft spot
        if not pid or _pos(registry, pid) in ("K", "DST", "DEF"):
            continue
        p = float(proj.get(str(pid)) or 0.0)
        if worst is None or p < worst[1]:
            worst = (getattr(sp, "slot", ""), p, str(pid))
    return worst


# ---------------------------------------------------------------- trades
def trade_ideas(my_pids, their_pids, slots, proj, registry, *, byes=None, week=None,
                max_ideas: int = 4) -> List[dict]:
    """One-for-one swaps, scored for BOTH sides.

    Deals that only help you are noise — they never get accepted. Ranked so the
    mutually positive ones come first, and the lopsided ones are labelled as the
    fantasies they are rather than quietly listed alongside.
    """
    my_base = fast_score(my_pids, slots, proj, registry)
    th_base = fast_score(their_pids, slots, proj, registry)
    ideas = []
    for mine in my_pids:
        for theirs in their_pids:
            if _pos(registry, mine) == _pos(registry, theirs):
                continue                     # same-position swaps rarely move a lineup
            m_after = [p for p in my_pids if str(p) != str(mine)] + [str(theirs)]
            t_after = [p for p in their_pids if str(p) != str(theirs)] + [str(mine)]
            mg = fast_score(m_after, slots, proj, registry) - my_base
            tg = fast_score(t_after, slots, proj, registry) - th_base
            if mg <= 0.05:
                continue
            ideas.append({"send": str(mine), "send_name": _name(registry, mine),
                          "get": str(theirs), "get_name": _name(registry, theirs),
                          "you": round(mg, 1), "them": round(tg, 1),
                          "mutual": tg > 0.05})
    ideas.sort(key=lambda i: (not i["mutual"], -(i["you"] + max(0.0, i["them"]))))
    # One idea per player, each side. Without this the single best target on their
    # roster comes back as the answer to every one of your tradeable players —
    # "send Nabers for Bijan / send Golden for Bijan / send Cooper for Bijan" — which
    # is one idea printed three times, and reads as a tool that cannot count.
    seen_out, seen_in, uniq = set(), set(), []
    for i in ideas:
        if i["send"] in seen_out or i["get"] in seen_in:
            continue
        seen_out.add(i["send"])
        seen_in.add(i["get"])
        uniq.append(i)
        if len(uniq) >= max_ideas:
            break

    # Re-score the survivors with the exact optimiser. Cheap at this size, and it
    # means the numbers on screen never come from the approximation.
    exact_mine = team_distribution(my_pids, slots, proj, registry, byes, week)[0]
    exact_th = team_distribution(their_pids, slots, proj, registry, byes, week)[0]
    for i in uniq:
        m_after = [p for p in my_pids if str(p) not in i["send"]] + list(i["get"])
        t_after = [p for p in their_pids if str(p) not in i["get"]] + list(i["send"])
        i["you"] = round(team_distribution(m_after, slots, proj, registry, byes, week)[0] - exact_mine, 1)
        i["them"] = round(team_distribution(t_after, slots, proj, registry, byes, week)[0] - exact_th, 1)
        i["mutual"] = i["them"] > 0.05
    uniq.sort(key=lambda i: (not i["mutual"], -(i["you"] + max(0.0, i["them"]))))
    return uniq


# ---------------------------------------------------------------- season odds
def season_odds(team_means: Dict[int, float], team_sds: Dict[int, float],
                records: Dict[int, tuple], weeks_left: int, playoff_teams: int,
                *, n_sims: int = 3000, seed: int = 7) -> Dict[int, dict]:
    """Playoff odds from here: current records + simulated remaining weeks.

    A balanced round-robin stands in for the real remaining schedule, the same
    approximation the Report Card already makes, for the same reason — the actual
    fixture list is not exposed uniformly across platforms.
    """
    import random
    rng = random.Random(seed)
    teams = sorted(team_means)
    n = len(teams)
    if n < 2:
        return {}
    made = {t: 0 for t in teams}
    seeds = {t: 0.0 for t in teams}
    for _ in range(n_sims):
        wins = {t: float(records.get(t, (0, 0))[0]) for t in teams}
        pts = {t: 0.0 for t in teams}
        for _w in range(max(0, weeks_left)):
            shuffled = teams[:]
            rng.shuffle(shuffled)
            for i in range(0, n - 1, 2):
                a, b = shuffled[i], shuffled[i + 1]
                sa = rng.gauss(team_means[a], team_sds.get(a, 20) or 20)
                sb = rng.gauss(team_means[b], team_sds.get(b, 20) or 20)
                pts[a] += sa
                pts[b] += sb
                wins[a if sa >= sb else b] += 1
        order = sorted(teams, key=lambda t: (-wins[t], -pts[t]))
        for i, t in enumerate(order):
            seeds[t] += i + 1
            if i < playoff_teams:
                made[t] += 1
    return {t: {"playoff_pct": round(100 * made[t] / n_sims),
                "avg_seed": round(seeds[t] / n_sims, 1)} for t in teams}


def season_sim(team_means: Dict[str, float], team_sds: Dict[str, float],
               records: Dict[str, tuple], points_for: Dict[str, float],
               schedule: Dict[int, List[tuple]], playoff_teams: int, me: str,
               *, n_sims: int = 10000, seed: int = 7, median: bool = False) -> dict:
    """The rest of the season played 10,000 times on the REAL fixture list.

    season_odds pairs teams at random each week; this plays the actual remaining
    matchups, so a brutal last month shows up as a brutal last month. Ties on
    wins go to points for (season so far + simulated), which is how Sleeper and
    ESPN both seed by default.

    Returns {"teams": {t: {playoff_pct, avg_seed}}, "seeds": [pct per seed 1..n]
    for `me`, "weeks": [{week, opp, p_win, if_win, if_lose, swing}] for `me`}.
    `swing` is how far that one game moves his playoff odds — the must-win week
    is the biggest one.
    """
    import numpy as np
    teams = sorted(team_means)
    n = len(teams)
    if n < 2 or me not in team_means:
        return {}
    idx = {t: i for i, t in enumerate(teams)}
    rng = np.random.default_rng(seed)
    mu = np.array([team_means[t] for t in teams])
    sd = np.array([team_sds.get(t, 20) or 20 for t in teams])
    wins = np.tile(np.array([float(records.get(t, (0, 0))[0]) for t in teams]), (n_sims, 1))
    pts = np.tile(np.array([float(points_for.get(t, 0) or 0) for t in teams]), (n_sims, 1))
    m = idx[me]
    my_week = {}
    for wk in sorted(schedule):
        score = rng.normal(mu, sd, size=(n_sims, n))
        pts += score
        for a, b in schedule[wk]:
            if a not in idx or b not in idx:
                continue
            ia, ib = idx[a], idx[b]
            aw = score[:, ia] >= score[:, ib]
            wins[:, ia] += aw
            wins[:, ib] += ~aw
            if m in (ia, ib):
                my_week[wk] = ((aw if m == ia else ~aw), b if m == ia else a)
        if median:
            # B&B and 7½ Men also play the league median each week: every team
            # in the top half of that week's scores takes a second win.
            playing = sorted({idx[t] for pr in schedule[wk] for t in pr if t in idx})
            if playing:
                sub = score[:, playing]
                top = np.argsort(np.argsort(-sub, axis=1), axis=1) < len(playing) // 2
                wins[:, playing] += top
    # rank by wins, then points for: one key, wins weighted far above any points total
    order = np.argsort(-(wins * 1e5 + pts), axis=1)
    rank = np.empty_like(order)
    rows = np.arange(n_sims)[:, None]
    rank[rows, order] = np.arange(n)[None, :]
    made = rank < playoff_teams
    out = {"teams": {t: {"playoff_pct": round(100 * float(made[:, i].mean())),
                         "avg_seed": round(float(rank[:, i].mean()) + 1, 1)} for t, i in idx.items()},
           "seeds": [round(100 * float((rank[:, m] == k).mean())) for k in range(n)],
           "weeks": []}
    mine = made[:, m]
    for wk, (won, opp) in sorted(my_week.items()):
        pw = float(won.mean())
        iw = float(mine[won].mean()) if won.any() else 0.0
        il = float(mine[~won].mean()) if (~won).any() else 0.0
        out["weeks"].append({"week": wk, "opp": opp, "p_win": round(100 * pw),
                             "if_win": round(100 * iw), "if_lose": round(100 * il),
                             "swing": round(100 * (iw - il))})
    return out


# ---------------------------------------------------------------- league pulse
def luck(points_for: float, wins: int, games: int, league_points: List[float]) -> dict:
    """Wins above/below what this team's scoring deserved.

    Expected wins = the share of the league you would beat with your own scoring,
    which is the standard "all-play" record. A 2-0 team scoring 8th of 8 is not
    good, and the standings will not tell you that until it is too late to trade
    with them.
    """
    if not games or len(league_points) < 2:
        return {"exp_wins": 0.0, "delta": 0.0, "label": "—"}
    per = points_for / games
    others = [p for p in league_points if p != points_for] or [per]
    beat = sum(1 for o in others if per > (o / games if games else o))
    exp = beat / max(1, len(others)) * games
    d = wins - exp
    label = ("lucky" if d >= 1 else "unlucky" if d <= -1 else "earned")
    return {"exp_wins": round(exp, 1), "delta": round(d, 1), "label": label}


def transactions(league_id: str, week: int, limit: int = 12) -> List[dict]:
    """Recent adds/drops/trades. Sleeper only; empty elsewhere or on failure —
    an activity feed is never worth breaking a page for."""
    out = []
    for w in range(week, max(0, week - 3), -1):
        try:
            rows = api._get(f"league/{league_id}/transactions/{w}") or []
        except Exception:  # noqa: BLE001
            continue
        for t in rows:
            if (t.get("status") or "") != "complete":
                continue
            out.append({"type": t.get("type"), "week": w,
                        "adds": t.get("adds") or {}, "drops": t.get("drops") or {},
                        "bid": ((t.get("settings") or {}).get("waiver_bid")),
                        "roster_ids": t.get("roster_ids") or []})
            if len(out) >= limit:
                return out
    return out


# ---------------------------------------------------------------- keepers
def talent_value(rank) -> int:
    """Draft-value curve at an overall ADP rank: #1 ≈ 100, decaying ~3.5% a
    pick. Steep on purpose — the gap between the 1st and 35th player is far
    bigger than between the 60th and 95th."""
    return max(1, round(100 * (0.965 ** (max(1, int(rank)) - 1))))


def replacement_by_round(league_kept, n_teams: int, rounds: int, adp_rank) -> Dict[int, int]:
    """{round: talent of the player that round's pick actually lands once the
    league's keepers are off the board}.

    A keeper league drafts from a depleted pool: with ~40 keepers a 1st-round
    pick doesn't land a 1st-rounder, it lands whoever is left. Keepers also
    occupy picks, so each round has fewer free picks than teams; a round is
    valued at its middle free pick. `league_kept` is {owner: [keeper dicts]}
    as load_keepers returns it — the REAL keepers, not a projection (projected
    keepers are chosen by this value, which would be circular).
    """
    from collections import Counter
    kept_ranks, per_round = set(), Counter()
    for picks in (league_kept or {}).values():
        for k in picks or []:
            try:
                r = adp_rank(k.get("player_name") or "", k.get("position") or "")
            except Exception:  # noqa: BLE001
                r = None
            if r:
                kept_ranks.add(int(r))
            if str(k.get("cost_round")).isdigit():
                per_round[int(k["cost_round"])] += 1

    def nth_available(n: int) -> int:
        seen, rank = -1, 0
        while True:
            rank += 1
            if rank in kept_ranks:
                continue
            seen += 1
            if seen >= n:
                return rank

    out, cum = {}, 0
    for rnd in range(1, max(1, rounds) + 1):
        free = max(1, n_teams - per_round[rnd])
        out[rnd] = talent_value(nth_available(int(cum + free / 2)))
        cum += free
    return out


def keeper_outlook(my_pids, *, drafted_round: Dict[str, Any], existing: Dict[str, dict],
                   rules: dict, n_teams: int, adp_rank, registry, proj: dict,
                   me: str = "", next_season: Optional[int] = None,
                   league_kept: Optional[Dict[str, List[dict]]] = None,
                   owned_rounds: Optional[Dict[int, int]] = None) -> List[dict]:
    """What each player on your roster costs to keep NEXT year, and whether he is
    worth it.

    The first cut of this screen priced every player at the last round, because it
    reused ``inseason.keeper_price`` — which answers a different question: what a
    WAIVER ADD would cost. A player you drafted in round 3 does not cost round 14,
    and a screen that says he does is worse than no screen, because it reads as a
    roster full of bargains.

    Cost follows the league's own ladder, copied from each hub's engine.py:
      · year 1 (never kept)  -> the round he was DRAFTED in, by whoever drafted
        him — a traded-for player keeps the drafting team's round
      · year 2               -> that round − year2_bump_rounds, bent by ADP per
        the league's policy (rules["_adp_policy"]): Kreeper lets ADP only make
        it dearer; B&B never makes him pay an earlier pick than ADP; 7½ Men takes
        the cheaper of the two but never later than year 1
      · year 3               -> ADP, mandatory, in every league
      · past max_keep_years  -> not keepable
      · rookie in a rookie slot -> the league's fixed rookie round
      · undrafted pickup     -> the last round

    Surplus is keeper VALUE: his talent (talent_value at his consensus ADP)
    minus what his cost round's pick would actually land in this league's
    keeper-depleted draft (replacement_by_round over the league's real
    keepers). It used to be the gap in picks — cost pick minus ADP pick — which
    scored an elite player kept in the 1st as ~0 even though that 1st-round
    pick would only have landed the ~11th-35th best player left.
    """
    def _int(v, default=0):
        """Keeper records are hand-maintained in the hub, so a field that is an int
        for one player is the string "Rookie" for another. Coerce, never crash."""
        try:
            return int(v)
        except (TypeError, ValueError):
            return default

    import math
    bump = _int(rules.get("year2_bump_rounds"))
    max_years = _int(rules.get("max_keep_years"), 99)
    rookie_round = rules.get("rookie_fixed_round")
    last_round = _int(rules.get("_last_round"))
    policy = rules.get("_adp_policy") or "raise_only"
    if rules.get("allow_adp_discount"):
        policy = "discount"
    repl = replacement_by_round(league_kept, max(1, n_teams), last_round or 16, adp_rank)

    def _value(worth_rank, cost_round):
        if not worth_rank or not cost_round:
            return None
        return talent_value(worth_rank) - repl.get(int(cost_round), 1)

    out = []
    for pid in my_pids:
        pid = str(pid)
        try:
            pm = registry.meta(pid)
        except Exception:  # noqa: BLE001
            continue
        # Keepers are skill players in every one of these leagues — a kicker or
        # a team defense has no keeper price, and listing them put the Bills
        # (with a broken photo) on B&B's keeper screen.
        if (getattr(pm, "position", "") or "").upper() not in ("QB", "RB", "WR", "TE"):
            continue
        is_rookie = getattr(pm, "years_exp", None) == 0
        prev = existing.get(pid) or {}
        # ADP first: year 3 is priced by it outright and year 2 can be bent by it.
        worth = None
        try:
            worth = adp_rank(pm.name, pm.position)
        except Exception:  # noqa: BLE001
            worth = None
        adp_round = max(1, math.ceil(worth / max(1, n_teams))) if worth else None

        def _bent(rule_cost, year_one=None):
            """Apply this league's ADP policy to a ladder price."""
            if not adp_round:
                return rule_cost
            if policy == "discount":
                return max(rule_cost, adp_round)          # a later round is cheaper
            if policy == "relief":
                return min(max(rule_cost, adp_round), year_one or rule_cost)
            return rule_cost                              # raise_only: ADP is optional

        rookie_slot = False
        # "Rookie" appears here as a keep_year for rookie-slot keepers.
        raw_year = prev.get("keep_year")
        rookie_slot = str(raw_year).strip().lower() == "rookie" or bool(prev.get("is_rookie_keeper"))
        years_kept = _int(raw_year, 1 if rookie_slot else 0)
        note, cost, blocked = "", None, None
        regular_alt = None
        d = drafted_round.get(pid)
        if isinstance(d, tuple):
            d_round, d_by, d_board = (tuple(d) + ("", ""))[:3]
        else:
            d_round, d_by, d_board = d, "", ""
        own_pick = bool(d_round) and ((not me) or d_by == str(me))
        # A rookie-board pick has no veteran round to price against: the league
        # names a stand-in (7½ Men: R5), flat in year one — no ADP option.
        premium = rules.get("rookie_draft_premium_round")
        if d_board == "rookie" and premium:
            regular_round, flat = _int(premium), True
        else:
            regular_round, flat = (_int(d_round) if d_round else None), False
        if d_board == "rookie":
            is_rookie = True

        if prev and rookie_slot:
            cost = _int(prev.get("cost_round"))
            years_kept += 1
            note = f"rookie slot · was R{prev.get('cost_round')}"
        elif prev:
            next_year = years_kept + 1
            years_kept = next_year
            was = _int(prev.get("cost_round"))
            if next_year > max_years:
                cost = was
                blocked = f"max {max_years} keeper years reached"
                note = f"kept {next_year - 1}x · was R{was}"
            elif next_year >= 3:
                # Year 3 is ADP in every league, no choice.
                cost = adp_round or was
                note = (f"year {next_year} · ADP R{adp_round}" if adp_round
                        else f"year {next_year} · ADP (not out yet)")
            else:
                # Year 2: off the year-1 price, which is the round he was drafted in.
                # Floored at round 1, as the hubs' engines do — a round-1 keeper
                # in year 2 is still a round-1 keeper, not an unkeepable one.
                laddered = max(1, was - bump)
                cost = _bent(laddered, year_one=was)
                note = f"year 2 · R{was} − {bump}"
                if cost != laddered:
                    note += f" → ADP R{cost}"
        elif is_rookie and (rookie_round or rules.get("rookie_last_rounds")) and \
                (own_pick or not rules.get("rookie_must_be_own_draft")):
            cost = _int(rookie_round) if rookie_round else last_round
            rookie_slot = True
            note = "rookie slot"
            # what he costs if the rookie slots are full and he is kept as a
            # regular keeper instead — his draft price, not the rookie one
            regular_alt = regular_round
        elif d_round:
            base = regular_round or _int(d_round)
            cost = base if (flat or policy != "discount") else _bent(base, year_one=base)
            if flat:
                note = f"rookie draft · R{base} premium"
            else:
                note = f"drafted R{d_round}"
            if not own_pick:
                note += " · traded for"
            if cost != base:
                note += f" → ADP R{cost}"
        elif last_round:
            cost = last_round
            note = "waiver add"

        # ADP can point past the end of the draft (a kicker at ADP 217 in a
        # 16-round league is "round 22"); the dearest a pick can be is round 1
        # and the cheapest is the league's last round.
        cost = max(1, cost or 1)
        if last_round:
            cost = min(cost, last_round)
        # A keeper's cost lands on a pick he OWNS next season (the hubs' rule,
        # enforce_owned_picks). He traded his 2027 1st to Ned, so Walker and
        # JSN at R1 can't both — or either — be kept; the hub said so and this
        # screen kept them anyway. `owned_rounds` is {round: count}; None skips it.
        # The bylaw: if the cost round was traded away it moves UP to the
        # nearest earlier round you own (R7 traded -> R6); never down to a
        # cheaper one, and with nothing at that round or earlier he can't be kept.
        if (not blocked and owned_rounds is not None and rules.get("enforce_owned_picks", True)
                and owned_rounds.get(int(cost), 0) <= 0):
            up = next((r for r in range(int(cost) - 1, 0, -1) if owned_rounds.get(r, 0) > 0), None)
            if up is None:
                blocked = (f"needs a {next_season} pick in R{cost} or earlier · you don't own one"
                           if cost > 1 else f"needs a {next_season} R1 · you don't own one")
            else:
                note = (note + " · " if note else "") + f"R{cost} traded → moves up to R{up}"
                cost = up

        # ---- the ladder: what he costs this year and every year he can be kept
        # after it, so the rule behind the number is on the card. Year 3 is ADP by
        # rule, whatever ADP turns out to be by then — so it is shown as ADP, not
        # as today's ADP round dressed up as a prediction.
        S = next_season
        lab = (lambda k: str(S + k)) if S else (lambda k: f"+{k}" if k else "next")
        ladder = []
        if prev and not rookie_slot:
            ladder.append({"season": lab(-1) if S else "now",
                           "price": f"R{_int(prev.get('cost_round'))}", "state": "past"})
        if blocked:
            ladder.append({"season": lab(0), "price": "—", "state": "blocked"})
        elif rookie_slot:
            ladder.append({"season": lab(0), "price": f"R{cost}", "state": "now"})
            ladder.append({"season": lab(1), "price": "no clock", "state": "rookie"})
        else:
            ny = years_kept if prev else 1
            cur_lab = "ADP" if ny >= 3 else f"R{cost}"
            if ny >= 3 and adp_round:
                cur_lab = f"ADP R{cost}"
            ladder.append({"season": lab(0), "price": cur_lab, "state": "now",
                           "adp": ny >= 3})
            if ny == 1:
                nxt = max(1, cost - bump) if bump else cost
                nxt = _bent(nxt, year_one=cost)
                ladder.append({"season": lab(1), "price": f"R{nxt}", "state": "future"})
                ladder.append({"season": lab(2), "price": "ADP", "state": "future", "adp": True})
            elif ny == 2:
                ladder.append({"season": lab(1), "price": "ADP", "state": "future", "adp": True})
            if ny >= max_years:
                ladder.append({"season": lab(1 if ny >= 3 else 2), "price": "done",
                               "state": "end"})
        next_year = ("Rookie" if rookie_slot else (years_kept if prev else 1))

        cost_pick = (cost - 1) * max(1, n_teams) + 1
        # a rookie-slot keeper occupies a rookie slot, not a regular one
        rookie_slotted = bool(rookie_slot)
        surplus = _value(worth, cost)
        out.append({"pid": pid, "name": pm.name, "pos": pm.position, "team": pm.team,
                    "cost_round": cost, "cost_pick": cost_pick, "worth": worth,
                    "surplus": round(surplus) if surplus is not None else None,
                    "rookie": bool(rookie_slotted or is_rookie), "note": note,
                    "regular_alt": regular_alt,
                    "ladder": ladder, "next_year": next_year,
                    "face": getattr(pm, "sleeper_pid", None) or pid,
                    "blocked": blocked,
                    "proj": round(float(proj.get(pid) or 0.0), 1)})

    # Fill the league's actual slots, best surplus first, rookies against their own
    # allowance — telling someone eleven players are bargains when he may keep five
    # is not advice.
    reg_max = int(rules.get("max_regular_keepers") or 0)
    rook_max = int(rules.get("max_rookie_keepers") or 0)
    ranked = sorted([r for r in out if r["surplus"] is not None and not r["blocked"]],
                    key=lambda r: -r["surplus"])
    r_used = k_used = 0
    for r in ranked:
        has_rookie_slots = bool(rookie_round or rules.get("rookie_last_rounds"))
        if r["rookie"] and has_rookie_slots and k_used < rook_max and \
                "rookie slot" in (r.get("note") or ""):
            r["verdict"], r["slot_used"], k_used = "keep", "rookie", k_used + 1
        elif r_used < reg_max:
            # A rookie who misses the rookie allowance falls back to a REGULAR slot
            # rather than being cut. Barring him produced the obviously wrong call
            # of keeping a −19 player over a +64 one purely because the +64 happened
            # to be a rookie. ASSUMPTION: a rookie may be kept as a regular keeper.
            # If this league forbids that, the rookie rows are the ones to check.
            r["verdict"], r["slot_used"], r_used = "keep", "regular", r_used + 1
            if r.get("rookie") and r.get("regular_alt"):
                # 7½ Men: a rookie kept in a REGULAR slot costs his draft price
                # (or the rookie-draft premium), not a last-round rookie pick.
                r["cost_round"] = r["regular_alt"]
                r["cost_pick"] = (r["regular_alt"] - 1) * max(1, n_teams) + 1
                if r.get("worth"):
                    r["surplus"] = _value(r["worth"], r["regular_alt"])
                r["note"] += f" · as a regular keeper R{r['regular_alt']}"
        else:
            r["verdict"] = "cut"
    for r in out:
        r.setdefault("verdict", "blocked" if r["blocked"] else "cut")
    out.sort(key=lambda r: (r["verdict"] != "keep", -(r["surplus"] or -9999)))
    return out


# ---------------------------------------------------------------- packages
def trade_packages(my_pids, their_pids, slots, proj, registry, *, byes=None, week=None,
                   shapes=((2, 1), (1, 2)), pool: int = 9, max_ideas: int = 6) -> List[dict]:
    """Multi-player deals — 2-for-1 consolidation and 1-for-2 depth.

    One-for-one swaps rarely clear in a real league: they only work when two
    managers happen to have exactly mirrored holes. Consolidation is the shape
    most trades actually take — two useful players for one better one, which suits
    the side with depth and a hole, and the other side with a stud and thin slots.

    Cost control matters here. The naive search is C(16,2) x 16 per partner, which
    is ~2k optimiser runs for one team and ~14k across a league. Both sides are cut
    to their `pool` most relevant players first: for the sender, the ones whose
    removal costs the least; for the receiver, the ones worth having. That turns it
    into a few hundred evaluations without losing the deals a human would spot.

    A 2-for-1 also SHRINKS your roster by one, which is a real cost this does not
    model — the freed slot is worth something only if there is a waiver add worth
    making. Treat the gains as the lineup effect, not the whole story.
    """
    my_base = fast_score(my_pids, slots, proj, registry)
    th_base = fast_score(their_pids, slots, proj, registry)

    def _rank(pids, reverse=False):
        vals = sorted(((float(proj.get(str(p)) or 0.0), str(p)) for p in pids), reverse=not reverse)
        return [p for _v, p in vals]

    # senders: cheapest to lose first; receivers: best first
    mine_cheap = _rank(my_pids, reverse=True)[:pool]
    mine_best = _rank(my_pids)[:pool]
    theirs_best = _rank(their_pids)[:pool]
    theirs_cheap = _rank(their_pids, reverse=True)[:pool]

    ideas = []
    for out_n, in_n in shapes:
        if out_n == 2 and in_n == 1:
            senders = [(a, b) for i, a in enumerate(mine_cheap) for b in mine_cheap[i + 1:]]
            receivers = [(c,) for c in theirs_best]
        elif out_n == 1 and in_n == 2:
            senders = [(a,) for a in mine_best]
            receivers = [(c, d) for i, c in enumerate(theirs_cheap) for d in theirs_cheap[i + 1:]]
        else:
            continue
        for outs in senders:
            for ins in receivers:
                m_after = [p for p in my_pids if str(p) not in outs] + list(ins)
                t_after = [p for p in their_pids if str(p) not in ins] + list(outs)
                mg = fast_score(m_after, slots, proj, registry) - my_base
                if mg <= 0.05:
                    continue
                tg = fast_score(t_after, slots, proj, registry) - th_base
                ideas.append({
                    "shape": f"{out_n}-for-{in_n}",
                    "send": list(outs), "get": list(ins),
                    "send_names": [_name(registry, p) for p in outs],
                    "get_names": [_name(registry, p) for p in ins],
                    "you": round(mg, 1), "them": round(tg, 1),
                    "mutual": tg > 0.05,
                    "roster_delta": in_n - out_n,
                })

    ideas.sort(key=lambda i: (not i["mutual"], -(i["you"] + max(0.0, i["them"]))))
    # Same rule as everywhere else: a player can only be in one deal. Without it the
    # one obvious target comes back attached to every package you could build.
    used, uniq = set(), []
    for i in ideas:
        names = set(i["send"]) | set(i["get"])
        if names & used:
            continue
        used |= names
        uniq.append(i)
        if len(uniq) >= max_ideas:
            break
    return uniq


# ---------------------------------------------------------------- analyzer
def _CAPITAL_HEAVY(n_teams: int) -> float:
    """How much draft capital counts as "a lot" — two full rounds.

    Scaled by league size rather than fixed, because 24 picks is two rounds in a
    12-team league and three in an 8-team one, and the sentence "does not pay for
    N picks" should mean the same thing in both.
    """
    return 2.0 * max(1, int(n_teams or 1))


def _trade_out(L: dict, verdict: str, why: str) -> dict:
    """analyze_trade's result, from its locals — shared by every verdict branch."""
    reg, byes, week, slots, proj = L["registry"], L["byes"], L["week"], L["slots"], L["proj"]
    return {
        "week": L["week_delta"], "rest": L["rest_delta"], "them": L["their_delta"],
        "keeper": L["keeper_delta"], "roster": L["roster_delta"],
        "capital": L["cap_delta"] if L["has_picks"] else None,
        "picks_out": list(L["send_picks"] or []), "picks_in": list(L["get_picks"] or []),
        "mine_before": round(L["m0"], 1), "mine_after": round(L["m1"], 1),
        "theirs_before": round(L["t0"], 1), "theirs_after": round(L["t1"], 1),
        "out_keepers": [(_name(reg, p), r) for p, r in L["out_k"]],
        "in_keepers": [(_name(reg, p), r) for p, r in L["in_k"]],
        "verdict": verdict, "why": why, "mode": L.get("mode", "balanced"),
        # lineup effect, slot by slot — where the change actually lands
        "before": lineup_check(L["my_pids"], slots, proj, reg, byes, week)["spots"],
        "after": lineup_check(L["mine_after"], slots, proj, reg, byes, week)["spots"],
    }


def analyze_trade(my_pids, their_pids, send, get, slots, proj, registry, *,
                  byes=None, week=None, keeper_rows=None, weeks_left: int = 11,
                  send_picks=None, get_picks=None, n_teams: int = 12,
                  mode: str = "balanced") -> dict:
    """Judge a SPECIFIC proposal — the one sitting in your inbox.

    The finder answers "what deals exist"; this answers "should I accept this one",
    which is the question you actually get asked. Same engine, opposite direction.

    Four things are reported and deliberately kept separate, because they can point
    different ways and averaging them into a single score would hide exactly the
    disagreement you need to see:

      week      what it does to your lineup THIS week
      rest      the same, multiplied out over the weeks left — a small weekly edge
                compounds, and a 2-point gain for eleven weeks is a real haul
      keeper    keeper value handed over vs received (talent points, see keeper_outlook)
      capital   draft picks in and out, in pick positions — the currency half of
                every keeper-league offer, and the half this could not see at all
                until it took send_picks/get_picks
      roster    spots gained or lost, which a 2-for-1 quietly costs you

    `verdict` is a recommendation, not a score, and it says which of the four drove
    it. A deal that wins the week and loses a +76 keeper is not "slightly positive",
    it is two facts in tension.
    """
    send, get = [str(p) for p in send], [str(p) for p in get]
    mine_after = [p for p in my_pids if str(p) not in send] + get
    theirs_after = [p for p in their_pids if str(p) not in get] + send

    m0, s0 = team_distribution(my_pids, slots, proj, registry, byes, week)
    m1, s1 = team_distribution(mine_after, slots, proj, registry, byes, week)
    t0, _ = team_distribution(their_pids, slots, proj, registry, byes, week)
    t1, _ = team_distribution(theirs_after, slots, proj, registry, byes, week)

    # Only players the model would actually KEEP count as keeper value. Counting
    # every rostered player's surplus made shipping a -30 player look like a keeper
    # cost, and listed him under "shipping keepers" as though he were an asset. A
    # negative-surplus player is one you were never going to keep; losing him costs
    # nothing next year.
    krows = {r["pid"]: r for r in (keeper_rows or []) if r.get("verdict") == "keep"}
    out_k = [(p, krows[p]) for p in send if p in krows]
    in_k = [(p, krows[p]) for p in get if p in krows]
    k_out = sum(max(0, r["surplus"] or 0) for _p, r in out_k)
    k_in = sum(max(0, r["surplus"] or 0) for _p, r in in_k)

    # Picks move no points this week and none the rest of this season — their
    # whole effect is next year, which is why they get their own axis instead of
    # being smeared into a lineup number they cannot influence.
    cap_delta = round(PK.capital(get_picks or [], n_teams)
                      - PK.capital(send_picks or [], n_teams))
    has_picks = bool(send_picks or get_picks)

    week_delta = round(m1 - m0, 1)
    rest_delta = round(week_delta * max(1, weeks_left), 1)
    their_delta = round(t1 - t0, 1)
    keeper_delta = round(k_in - k_out) if (out_k or in_k) else None
    # incoming players are not on your roster, so their keeper cost to YOU is the
    # league's last round — priced by the UI, not guessed at here
    roster_delta = len(get) - len(send)

    # The verdict names its own driver rather than blending everything into a
    # number. Order matters: a deal that moves no players must not be judged by
    # its effect on a lineup it cannot touch, which is how a pick-for-pick loss
    # first came back as "it does not improve your lineup this week" — true, and
    # completely beside the point.
    # TANK: this season is already spent, so a lineup loss isn't a cost — the
    # trade is judged on what it brings back for next year (keepers + picks).
    # CONTEND: the rest of this season is the prize, and future picks are the
    # currency a contender pays in; only a real keeper loss gives pause.
    # The capital figure is on a pick-position scale with a ceiling, so it is
    # never added to keeper value; the tank verdict names the picks instead.
    pick_gain = has_picks and cap_delta > 0
    picks_txt = ", ".join(PK.label(p) for p in sorted(get_picks or [], key=lambda p: (p["season"], p["round"])))
    if mode == "tank" and (send or get or has_picks):
        kd = keeper_delta or 0
        if (pick_gain or kd > 0) and kd > -25:
            bits = [picks_txt if pick_gain else "", f"+{kd} keeper value" if kd > 0 else ""]
            return _trade_out(locals(), "accept",
                              "it builds next year — " + " and ".join(b for b in bits if b)
                              + (f"; the {week_delta:+.1f}/wk this season doesn't matter while you tank"
                                 if week_delta < 0 else ""))
        if pick_gain or kd > 0:
            return _trade_out(locals(), "marginal",
                              f"it brings back {picks_txt or 'keeper value'} but costs "
                              f"{abs(kd)} of keeper value — only if that keeper isn't in your five")
        if week_delta <= 0.05:
            return _trade_out(locals(), "reject",
                              "a tank trade has to bring back next year — this costs you points "
                              "now and returns no keeper value or picks")
        return _trade_out(locals(), "reject",
                          "you're tanking — a lineup gain is the wrong currency; ask for picks "
                          "or a cheap keeper instead")
    if mode == "contend" and (send or get) and week_delta >= 1.0:
        if keeper_delta is not None and keeper_delta <= -40:
            return _trade_out(locals(), "marginal",
                              f"{week_delta:+.1f}/wk for the run, but it costs {abs(keeper_delta)} of "
                              "keeper value — only if this is the piece that wins it")
        return _trade_out(locals(), "accept",
                          f"{week_delta:+.1f}/wk ({rest_delta:+.0f} over the rest of the season) — "
                          "you're contending, and " + ("picks are what contenders pay with"
                                                      if has_picks and cap_delta < 0 else
                                                      "it costs you nothing you need next year"))
    if not send and not get:
        if cap_delta > 0:
            verdict, why = ("accept",
                            f"pure draft capital — you come out {cap_delta} pick "
                            f"positions ahead")
        elif cap_delta < 0:
            verdict, why = ("reject",
                            f"you give up {abs(cap_delta)} pick positions and get "
                            f"nothing back this season")
        else:
            verdict, why = ("marginal",
                            "an even swap — the same draft capital either way, so "
                            "this only matters if you rate the seasons differently")
    elif week_delta <= 0.05 and cap_delta > 0 and not get:
        # Selling the present for the future is a strategy, not a mistake. A pure
        # pick haul SHOULD fail "does it improve your lineup this week" — that is
        # the deal, and the old first branch would have called it a reject.
        verdict, why = ("accept",
                        f"you give up this week to bank {cap_delta} picks of draft capital — "
                        f"the right trade if you are building for next year")
    elif week_delta <= 0.05 and has_picks and cap_delta < 0:
        verdict, why = ("reject",
                        f"no lineup gain AND {abs(cap_delta)} pick positions out the door")
    elif week_delta <= 0.05:
        verdict, why = "reject", "it does not improve your lineup this week"
    elif has_picks and cap_delta <= -_CAPITAL_HEAVY(n_teams) and week_delta < 4:
        verdict, why = ("reject",
                        f"a {week_delta:+.1f}/wk lineup gain does not pay for "
                        f"{abs(cap_delta)} picks of draft capital")
    elif keeper_delta is not None and keeper_delta <= -25 and week_delta < 4:
        verdict, why = ("reject",
                        f"a {week_delta:+.1f}/wk lineup gain does not pay for "
                        f"{abs(keeper_delta)} of keeper value")
    elif their_delta <= 0.05 and cap_delta < 0:
        # Their side of the capital is exactly the negative of ours. Saying "they
        # have no reason to accept" while handing them a first is the screen
        # forgetting that the other manager can see the picks too.
        verdict, why = ("send it",
                        f"their lineup doesn't improve, but you are handing them "
                        f"{abs(cap_delta)} pick positions — that is the reason they say yes")
    elif their_delta <= 0.05:
        verdict, why = ("send it, but expect a no",
                        "you gain and they do not — they have no reason to accept")
    elif week_delta >= 3:
        verdict, why = "accept", f"a clear {week_delta:+.1f}/wk upgrade that also helps them"
    else:
        verdict, why = ("marginal",
                        f"{week_delta:+.1f}/wk is inside the projections' own error bars")

    return _trade_out(locals(), verdict, why)


def counter_offers(my_pids, their_pids, send, get, slots, proj, registry, *,
                   byes=None, week=None, limit: int = 3) -> List[dict]:
    """If the proposal is close, what small change would make it work.

    Holds their ask fixed and varies what you send: the realistic negotiation is
    "not him, but I'll do this instead", not a different trade entirely.
    """
    get = [str(p) for p in get]
    base = team_distribution(my_pids, slots, proj, registry, byes, week)[0]
    th_base = team_distribution(their_pids, slots, proj, registry, byes, week)[0]
    out = []
    for cand in my_pids:
        cand = str(cand)
        if cand in get:
            continue
        mine_after = [p for p in my_pids if str(p) != cand] + get
        theirs_after = [p for p in their_pids if str(p) not in get] + [cand]
        mg = fast_score(mine_after, slots, proj, registry) - base
        tg = fast_score(theirs_after, slots, proj, registry) - th_base
        if mg <= 0.05 or tg <= 0.05:
            continue
        out.append({"send": [cand], "send_names": [_name(registry, cand)],
                    "get": get, "you": round(mg, 1), "them": round(tg, 1)})
    out.sort(key=lambda r: -(r["you"] + r["them"]))
    return out[:limit]


# ---------------------------------------------------------------- availability
#
# Sleeper ships injury_status, injury_body_part, injury_notes, practice_participation
# and practice_description on the player payload we ALREADY download for the
# registry — and until now nothing in-season read any of it. Four of his sixteen
# players were Questionable, three of them in the lineup the Command Center called
# fine. Availability is the single thing most likely to change a lineup, and it was
# the one thing the lineup screen could not see.
_SEV = {"OUT": 4, "IR": 4, "PUP": 4, "SUS": 4, "NA": 4,
        "DOUBTFUL": 3, "QUESTIONABLE": 2, "PROBABLE": 1, "DTD": 2}
_PRACTICE_RISK = {"DNP": 1, "LIMITED": 0, "FULL": -1}


def availability(pm) -> dict:
    """What we know about whether he plays, and how loudly to say it.

    Deliberately does NOT discount the projection. The host's projection already
    prices known absences, and quietly shaving points would make every number on
    every screen disagree with Sleeper for reasons the user cannot see. Flag it,
    show the evidence, offer the contingency — let him decide.
    """
    status = (getattr(pm, "injury_status", None) or "").strip()
    key = status.upper().replace(" ", "")
    sev = _SEV.get(key, 0)
    practice = (getattr(pm, "practice_participation", None) or "").strip()
    pkey = practice.upper().replace(" ", "").replace("PARTICIPATION", "")
    # Practice participation is the tell that moves a Questionable either way: a
    # DNP Friday is a different player from a full participant with the same tag.
    sev += _PRACTICE_RISK.get(pkey, 0) if sev else 0

    parts = [x for x in (getattr(pm, "injury_body_part", None),
                         getattr(pm, "injury_notes", None),
                         getattr(pm, "practice_description", None)) if x]
    return {
        "status": status or None,
        "severity": max(0, sev),
        "practice": practice or None,
        "detail": " · ".join(dict.fromkeys(parts)) or None,
        "playing": sev < 3,               # OUT/DOUBTFUL are effectively not playing
        "risky": sev >= 2,                # worth a flag on a starter
    }


def availability_report(pids, slots, proj, registry, *, byes=None, week=None,
                        starters=None) -> dict:
    """Roster-wide availability, and what it costs if the doubtful ones sit.

    The contingency is the useful half: knowing Nabers is Questionable is a fact,
    knowing your week drops 12.7 points and who replaces him is a decision.
    """
    rows, at_risk = [], []
    start_set = {str(p) for p in (starters or []) if str(p) not in ("0", "")}
    for pid in pids or []:
        pid = str(pid)
        try:
            pm = registry.meta(pid)
        except Exception:  # noqa: BLE001
            continue
        av = availability(pm)
        if not av["status"] and not av["practice"]:
            continue
        av.update({"pid": pid, "name": pm.name, "pos": pm.position, "team": pm.team,
                   "starting": pid in start_set,
                   "proj": round(float(proj.get(pid) or 0.0), 1)})
        rows.append(av)
        if av["starting"] and av["risky"]:
            at_risk.append(av)

    # Contingency, measured against the lineup he ACTUALLY has set — not the
    # optimal one. Measured against optimal, a starter the optimiser would have
    # benched anyway "costs 0.0 if he sits", which is true of a lineup he is not
    # using and useless to a man deciding whether to bench him.
    start_list = [str(p) for p in (starters or []) if str(p) not in ("0", "")]
    cur_total = sum(float(proj.get(p) or 0.0) for p in start_list)
    risky_ids = {r["pid"] for r in at_risk}

    seats = {i: (p if p not in ("0", "", "None") else None)
             for i, p in enumerate(str(x) for x in (starters or []))}
    start_slots = list(slots or [])[:len(seats)]
    # A bench man the lineup already needs elsewhere can't also be the cover —
    # unless this is the very man he comes in for.
    spoken_for = {}
    if at_risk and start_list:
        for m in lineup_check(pids, slots, proj, registry, byes, week, current=starters)["moves"]:
            spoken_for[m["in"]] = m["out"]

    def _best_replacement(out_pid):
        """Best bench player who can legally take over when `out_pid` sits, in his
        slot or by a starter shifting along; one who is himself healthy first.

        It once took anyone a FLEX would take, so a running back "covered" for a
        quarterback and the cost came out as points gained."""
        gone = next((i for i, p in seats.items() if p == out_pid), None)
        cands = []
        for b in _playable(pids, registry):
            b = str(b)
            if b in start_set or gone is None or gone >= len(start_slots):
                continue
            if b in spoken_for and spoken_for[b] != out_pid:
                continue
            if not LU._path_in({**seats, gone: None}, start_slots, b, lambda q: _pos(registry, q), {gone}, set()):
                continue
            av_b = availability(registry.meta(b))
            cands.append((av_b["severity"] >= 2, -float(proj.get(b) or 0.0), b))
        cands.sort()
        return cands[0][2] if cands else None

    for r in at_risk:
        rep_pid = _best_replacement(r["pid"])
        r["replacement"] = _name(registry, rep_pid) if rep_pid else None
        r["replacement_risky"] = bool(rep_pid) and availability(
            registry.meta(rep_pid))["severity"] >= 2
        repl_pts = float(proj.get(rep_pid) or 0.0) if rep_pid else 0.0
        r["cost_if_out"] = round(r["proj"] - repl_pts, 1)

    # Several risky starters often nominate the SAME healthy body — he can only
    # cover one of them. Per-player "if he sits" is still the right question (they
    # rarely all sit), but the sharing has to be visible.
    from collections import Counter
    _rc = Counter(r.get("replacement") for r in at_risk if r.get("replacement"))
    for r in at_risk:
        r["replacement_shared"] = _rc.get(r.get("replacement"), 0) > 1

    all_out_total = cur_total
    for r in at_risk:
        all_out_total -= max(0.0, r["cost_if_out"])

    rows.sort(key=lambda r: (-r["severity"], -r["proj"]))
    return {"rows": rows, "at_risk": at_risk,
            "current_total": round(cur_total, 1),
            "cost_if_all_out": round(cur_total - all_out_total, 1),
            "n_risky_starters": len(at_risk)}


# ---------------------------------------------------------------- play the odds
def blended_sd(pos: str, mean: float, recent=None, spread: float = 0.0) -> float:
    """One player's week-to-week spread, made personal.

    `player_sd` knows only his position. Two more things are known: what he has
    actually scored lately (`recent`, a list of points — a boom-or-bust receiver
    shows it there) and how far apart the sources are on him this week
    (`spread`). The model and his own record are averaged once he has three
    games; the sources' disagreement is added on top as its own uncertainty."""
    sd = player_sd(pos, mean)
    rec = [float(x) for x in (recent or [])]
    if len(rec) >= 3:
        m = sum(rec) / len(rec)
        emp = (sum((x - m) ** 2 for x in rec) / (len(rec) - 1)) ** 0.5
        sd = 0.5 * sd + 0.5 * max(_FLOOR_SD, emp)
    return (sd ** 2 + (float(spread or 0) / 2.0) ** 2) ** 0.5


def odds_swaps(lineup, bench, proj: dict, registry, opp_mean: float, opp_sd: float, *,
               sd_of=None, locked=None, min_gain: float = 0.005, max_n: int = 2) -> List[dict]:
    """Swaps that raise the chance of WINNING, which is not the same as points.

    The optimiser maximises the projected total. But an underdog doesn't need
    the best average — he needs a big week, and a volatile flex gives him more
    of those; a favourite wants the reverse. So this tries every bench man in
    every slot he can fill and keeps the swaps that move the win probability by
    at least `min_gain` while COSTING projection (a swap that gains points is an
    ordinary lineup move and is reported as one already).

    `lineup` = [(slot, pid)], `bench` = [pid], `sd_of(pid)` -> his spread,
    `locked(pid)` -> True once his game has kicked off.
    Returns [{out, in, slot, cost, wp, d_wp, kind: "swing" | "safe"}].
    """
    from .lineup import slot_accepts
    locked = locked or (lambda _p: False)

    def sd(p):
        if sd_of:
            return float(sd_of(p))
        return player_sd(_pos(registry, p), float(proj.get(str(p)) or 0))

    pj = lambda p: float(proj.get(str(p)) or 0.0)  # noqa: E731
    cur = [(s, str(p)) for s, p in lineup if p]
    mean = sum(pj(p) for _s, p in cur)
    var = sum(sd(p) ** 2 for _s, p in cur)
    wp0 = win_prob(mean, var ** 0.5, opp_mean, opp_sd)
    out = []
    for b in map(str, bench or []):
        if pj(b) <= 0 or locked(b) or b not in _playable([b], registry):
            continue
        for slot, s in cur:
            if locked(s) or not slot_accepts(slot, _pos(registry, b)):
                continue
            cost = pj(s) - pj(b)
            if cost < 0.05:
                continue                      # a points gain: already a "move"
            v2 = max(1.0, var - sd(s) ** 2 + sd(b) ** 2)
            wp = win_prob(mean - cost, v2 ** 0.5, opp_mean, opp_sd)
            if wp - wp0 >= min_gain:
                out.append({"out": s, "in": b, "slot": slot, "cost": round(cost, 1), "wp": wp,
                            "d_wp": wp - wp0, "kind": "swing" if sd(b) > sd(s) else "safe"})
    out.sort(key=lambda x: -x["d_wp"])
    seen, keep = set(), []
    for x in out:
        if x["out"] in seen or x["in"] in seen:
            continue
        seen.update({x["out"], x["in"]})
        keep.append(x)
    return keep[:max_n]
