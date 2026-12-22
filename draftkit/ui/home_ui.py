"""Home — the league that needs you, up front; the rest quiet.

The premise of the screen is that it already knows which league is most urgent, so
it acts on that: one league gets the room and the detail, the others sit still
until their turn. Sorted by urgency, so you never pick a league to find out
whether it needs you.

The hero adapts rather than always shouting. Most of the year nothing is urgent —
the badge and tone follow the actual state, so a league drafting in five weeks
reads as "next up", not as an emergency. That failure mode (a loud hero with
nothing urgent in it) is the main risk of this layout and is handled explicitly.

Cost: `phase.summary` is two small calls per league, and only the HERO pays for
`phase.detail` (keepers, who's short). Four full contexts here would mean four
registries and four ADP joins before anything appeared.

LAYOUT NOTE: cards are drawn by styling the st.container, never by wrapping a
<div> around widgets — a markdown div does not enclose a widget, which is what put
the buttons outside the box the first time.
"""
from __future__ import annotations

import streamlit as st

from .. import phase as PH, theme
from .widgets import rerun_here

# Tone is a CLASS, not inline hex — inline colours can't follow the theme, which
# is exactly how the notes and badges stayed pale-on-dark when dark became the
# default. The palette for each tone lives in theme.py, once per theme.
_TONES = ("red", "amber", "ok", "nil")

HUBS = {
    "1310907162930733056": ("Kreeper hub", "https://kreeper-league.streamlit.app"),
    "1312885282554535936": ("B&B hub", "https://babies-and-boomer.streamlit.app"),
    "1388606375239643136": ("7½ Men hub", "https://seven-half-men.streamlit.app"),
}
ESPN_URL = "https://fantasy.espn.com/football/team?leagueId={lid}&seasonId={season}"

_BADGE = {"red": "needs you now", "amber": "next up",
          "ok": "in season", "nil": "nothing urgent"}


def _meta_line(s):
    bits = [s.platform.capitalize()]
    if s.num_teams:
        bits.append(f"{s.num_teams} teams")
    bits.append({"pre": "pre-season", "live": "drafting now", "in": "in-season",
                 "done": "season over"}.get(s.phase, ""))
    return " · ".join(b for b in bits if b)


def _note(tone, text):
    return (f'<div class="hm-note tone-{tone}"><i></i><span>{text}</span></div>')


def _hub_or_platform(s):
    hub = HUBS.get(str(s.league_id))
    if hub:
        return hub
    if s.platform == "espn":
        return ("View on ESPN", ESPN_URL.format(lid=s.league_id, season=s.season))
    return None


def _nfl_week() -> int:
    """The week the in-season screens will open on — the SAME function they use.

    Sleeper's state counts preseason weeks, so in August it says week 2 while the
    first week anyone scores is week 1. Home was reading the raw number, so the
    button said "Open week 2" and landed you on a page headed WEEK 1.
    """
    from .in_season_ui import current_week
    return current_week()


def _nfl_pre() -> bool:
    from .. import sleeper_client as api
    try:
        return (api.get_state("nfl") or {}).get("season_type") != "regular"
    except Exception:  # noqa: BLE001
        return True


def _days_label(d) -> str:
    """"1 days" on the tile the night before a draft is a small thing that makes the
    whole screen look unattended. "1 day" three hours before one is a bigger thing:
    on the morning of the draft this is the number he checks, and rounding a
    same-day draft up to a day understates the only deadline that matters.
    """
    hours = float(d) * 24.0
    if hours < 1:
        return "minutes"
    if hours < 23.5:
        n = max(1, int(round(hours)))
        return f"{n} hour" if n == 1 else f"{n} hours"
    n = max(1, int(round(d)))
    return f"{n} day" if n == 1 else f"{n} days"


def render(presets, on_pick, board_age_fn=None) -> None:
    head = st.columns([3, 2])
    with head[0], st.container(key="hmlogo"):
        # Keyed so a shell that draws its own identity (the phone's league
        # strip) can hide it rather than stack two wordmarks.
        st.markdown(f'<h1>{theme.logo_html(34)}</h1>', unsafe_allow_html=True)
    with head[1], st.container(key="hmphase"):
        # Same control as the per-league topbar, doing the analogous job: which half
        # of the year am I looking at. On Home it FILTERS rather than switching a
        # view, because Home is the only screen showing more than one league.
        st.session_state.setdefault("home_phase", "All")
        view = st.segmented_control(
            "view", ["All", "Pre-season", "In-season", "Live · all"], key="home_phase",
            selection_mode="single", label_visibility="collapsed") or "All"
    if view == "Live · all":
        # Every league at once, ticking. It owns the page, so nothing below runs.
        render_live_all([p for p in presets
                         if PH.summary(p).phase in (PH.IN, PH.DONE)] or presets)
        return

    rows = []
    for p in presets:
        age = None
        if board_age_fn:
            try:
                age = board_age_fn(f"{p['platform']}_{p['league_id']}")
            except Exception:  # noqa: BLE001 — a slow age lookup must not blank Home
                age = None
        summ = PH.summary(p, age)
        # A drafted league whose note reads "check your lineup" every week is a
        # note nobody reads. If a starter might not play, say WHO — and let that
        # raise the league's urgency so it sorts up instead of sitting third.
        if summ.phase in (PH.IN, PH.DONE):
            alert = _injury_alert(p)
            if alert:
                summ.tone, summ.note = alert
        rows.append((p, summ, age))
    rows.sort(key=lambda r: PH.sort_key(r[1]))
    if view == "Pre-season":
        rows = [r for r in rows if r[1].phase in (PH.PRE, PH.LIVE)]
    elif view == "In-season":
        rows = [r for r in rows if r[1].phase in (PH.IN, PH.DONE)]
    if not rows:
        st.info("**Nothing here yet.** No league has drafted, so there are no "
                "in-season lineups to set. This fills in as each draft finishes."
                if view == "In-season" else
                "**No leagues in this phase.**")
        return

    # IN SEASON, HOME IS ONE SCREEN. Not four cards to open one at a time, but
    # one row per league that already shows the week's answer — matchup, lineup
    # state, injuries, the claim — so "does anything need me" is answered without
    # a click. Leagues still waiting to draft keep the pre-season cards below.
    live_rows = [r for r in rows if r[1].phase in (PH.IN, PH.DONE) and not r[1].error]
    pre_rows = [r for r in rows if r not in live_rows]
    if live_rows and not _nfl_pre():
        _render_pulse([r[0] for r in live_rows], on_pick)
    else:
        pre_rows = rows
    if not pre_rows:
        return
    if live_rows and not _nfl_pre():
        st.markdown('<div class="hm-h">Still to draft</div>', unsafe_allow_html=True)
    hero, rest = pre_rows[0], pre_rows[1:]
    _render_hero(*hero, on_pick=on_pick)
    if rest:
        st.markdown('<div class="hm-h">Your other leagues</div>', unsafe_allow_html=True)
        cols = st.columns(len(rest))
        for col, (preset, s, age) in zip(cols, rest):
            with col:
                _render_quiet(preset, s, on_pick)


def _pulses(presets_json: str, week: int):
    """Every league's week, on the 15-minute clock the league boards use."""
    from .in_season_ui import _refresh_bucket, _slow_bucket
    from .. import config
    # The header's league switcher draws these on every league open, and four
    # leagues' pulses cost five seconds — far too much to redo every two minutes
    # for a dot. Live scores have the Live tab and Live · all.
    return _pulses_cached(presets_json, week, _slow_bucket(config.current_season(), week))


@st.cache_data(show_spinner=False, max_entries=4)
def _pulses_cached(presets_json: str, week: int, bucket: int):
    """Every league's week, cached two minutes — the one Home read that must be
    fresh on a Sunday and cheap on a Tuesday. The leagues load IN PARALLEL: each
    is four to eight seconds of host round trips, and four in a row is a Home
    that takes twenty seconds to say "nothing needs you"."""
    import json as _json
    from concurrent.futures import ThreadPoolExecutor
    from .. import players as PL, weekpulse as WP, config, udk as _udk
    presets = _json.loads(presets_json)
    try:
        reg = PL.build_registry(config.current_season())
    except Exception as e:  # noqa: BLE001
        return [{"ok": False, "name": p.get("label"), "error": type(e).__name__, "chips": [],
                 "tone": "", "action": "Open", "nav": "Command Center"} for p in presets]
    try:
        byes = _udk.ensure_byes(None, config.current_season())
    except Exception:  # noqa: BLE001
        byes = None

    def _one(p):
        try:
            return WP.pulse(p, reg, week, byes)
        except Exception as e:  # noqa: BLE001
            return {"ok": False, "name": p.get("label"), "error": type(e).__name__, "chips": [],
                    "tone": "", "action": "Open", "nav": "Command Center"}
    # weekpulse and everything under it is Streamlit-free, so threads are safe —
    # st.cache_data inside a worker thread is the trap this deliberately avoids.
    with ThreadPoolExecutor(max_workers=4) as ex:
        return list(ex.map(_one, presets))


def _inbox(presets, pulses, on_pick) -> None:
    """Today: the things that need him, across every league, in lock order.

    Four league rows each with its own Decide button made him open each league
    to find out what it wanted. This is that question answered once: every
    lineup swap, injured starter and worthwhile claim from all four, sorted by
    when it stops mattering, each with the one action that clears it.
    """
    from .. import userstate as US
    from . import components as C
    by_label = {p.get("label"): p for p in presets}
    gone = US.dismissed()
    items = sorted((it for pu in pulses if pu.get("ok") for it in (pu.get("inbox") or [])
                    if it.get("key") not in gone),
                   key=lambda it: it.get("ts") or 9e18)
    nxt = next((it["when"] for it in items if it.get("kind") != "CLAIM"), "")
    # the cover: what needs you, across every league, and each league's one number
    short = {"The Kreeper League": "Kreeper", "Show us your TD's": "TD's", "Babies and Boomer": "B&B"}
    grid = []
    for pr, pu in zip(presets, pulses):
        if not (pu or {}).get("ok"):
            continue
        pp = pu.get("playoff_pct")
        grid.append((short.get(pr.get("label"), pr.get("label")),
                     f"{pp}%" if pp is not None else (pu.get("record") or "—"),
                     "playoffs" if pp is not None else "record"))
    n = len(items)
    st.markdown(C.hero_html(f"ACROSS {len(grid) or len(presets)} LEAGUES" + (f" · FIRST LOCK {nxt.upper()}" if nxt else ""),
                            str(n), ("thing needs" if n == 1 else "things need") + " you before Sunday"
                            if n else "Nothing needs you — every lineup is set", short=True),
                unsafe_allow_html=True)
    for i, it in enumerate(items):
        # the CARD is the container, so its buttons are inside it (a markdown div
        # can't hold a widget: that is what left them hanging off the edge)
        with st.container(key=f"ibcard_{i}"):
            st.markdown(C.inbox_item_html(it), unsafe_allow_html=True)
            with st.container(key=f"ibact_{i}"):
                a, b = st.columns(2)
                if a.button(it.get("action") or "Open", key=f"ib_go_{i}", type="primary",
                            use_container_width=True):
                    preset = by_label.get(it.get("league"))
                    if it.get("kind") == "CLAIM" and preset:
                        US.add_claim(f'{preset["platform"]}_{preset["league_id"]}',
                                     {"pid": it.get("pid"), "name": it.get("title"),
                                      "bid": (it.get("bid") or {}).get("low"),
                                      "range": it.get("bid"), "gain": it.get("gain"),
                                      "drop": None})
                    if preset:
                        st.session_state[f'nav_in_{preset["platform"]}_{preset["league_id"]}'] = \
                            it.get("nav") or "Command Center"
                        on_pick(preset)
                if b.button("Not now", key=f"ib_no_{i}", use_container_width=True):
                    US.dismiss(it["key"])
                    rerun_here()
    short = {"The Kreeper League": "Kreeper", "Babies and Boomer": "B&B",
             "Show us your TD's": "TD's"}
    busy = {it.get("league") for it in items}
    quiet = [short.get(pr.get("label"), pr.get("label")) for pr, pu in zip(presets, pulses)
             if pu.get("ok") and pr.get("label") not in busy]
    if items:
        st.markdown(C.inbox_quiet_html(quiet), unsafe_allow_html=True)
    # the sweep: every starter still to play with a designation or a weather
    # flag, all four leagues, in kickoff order — the list to run down on a
    # Sunday morning. The inbox above is what needs a decision; this is what
    # needs a look.
    try:
        from .. import injuries as IJ
        sw = [(short.get(pr.get("label"), pr.get("label")), pu.get("sweep") or [])
              for pr, pu in zip(presets, pulses) if pu.get("ok")]
        if sw:
            st.markdown(C.sweep_html(sw, IJ.age_minutes()), unsafe_allow_html=True)
    except Exception:  # noqa: BLE001
        pass


def _render_pulse(presets, on_pick) -> None:
    from .. import gametime as GT, weekpulse as WP
    from . import components as C
    import json as _json
    week = _nfl_week()
    pulses = _pulses(_json.dumps(presets, sort_keys=True, default=str), week)
    from .. import config
    games = GT.load_week(config.current_season(), week)
    phase = GT.week_phase(games)
    _inbox(presets, pulses, on_pick)
    # Home is the inbox, the sweep and one row a league. The playoff tiles on
    # the hero, the "games on" band and the league carousel each repeated what
    # the rows below already say; the playoff odds moved onto the rows.
    for preset, p in zip(presets, pulses):
        lkey = f"{preset['platform']}_{preset['league_id']}"
        with st.container(key=f"hmrow_{lkey}"):
            c1, c2 = st.columns([8.2, 1.1])
            with c1:
                if not p.get("ok"):
                    st.markdown(C.league_row_html(
                        name=p.get("name") or preset.get("label"),
                        meta=f'{preset["platform"]} · {p.get("error") or "unavailable"}',
                        me_name="—", me_pts="", opp_name="—", opp_pts="", mid_label="",
                        chips=[("couldn't load", "")], tone=""), unsafe_allow_html=True)
                else:
                    _pp = p.get("playoff_pct")
                    meta = " · ".join(x for x in (
                        "ESPN" if p["platform"] == "espn" else "Sleeper",
                        str(p.get("n_teams") or ""), p.get("record") or "",
                        (f"{_pp:.0f}% playoffs" if _pp is not None else "")) if x)
                    st.markdown(C.league_row_html(
                        name=p["name"], meta=meta, me_name=p["me_name"], me_pts=p.get("me_pts", ""),
                        opp_name=p["opp_name"], opp_pts=p.get("opp_pts", ""),
                        mid_label=p.get("mid", ""), win_pct=p.get("win_pct"),
                        chips=p.get("chips") or [], tone=p.get("tone", "")),
                        unsafe_allow_html=True)
            with c2:
                hot = p.get("action") in ("Fix lineup", "Decide", "Claim")
                if st.button(p.get("action") or "Open", key=f"hmrow_go_{lkey}",
                             type="primary" if hot else "secondary", use_container_width=True):
                    st.session_state[f"nav_in_{lkey}"] = p.get("nav") or "Command Center"
                    on_pick(preset)


def _render_hero(preset, s, age, on_pick) -> None:
    det = PH.detail(preset)
    key = f"hmhero_{s.platform}_{s.league_id}"
    with st.container(key=key):
        st.markdown(f'<style>.st-key-{key}{{border-top-color:'
                    f'var(--tone-{s.tone})}}</style>', unsafe_allow_html=True)
        left, right = st.columns([1.5, 1])
        with left:
            st.markdown(
                f'<div class="hm-heroline"><span class="hm-heroname">{s.name or s.label}</span>'
                f'<span class="hm-badge tone-{s.tone}">'
                f'{_BADGE.get(s.tone, "")}</span></div>'
                f'<div class="hm-meta">{_meta_line(s)}</div>', unsafe_allow_html=True)

            t = st.columns(3)
            d = s.days_to_draft
            in_season = s.phase in (PH.IN, PH.DONE)
            with t[0]:
                if in_season:
                    # A drafted league counting down to a draft that already happened
                    # is the tile telling you the wrong thing about the wrong half of
                    # the year. Once it drafts, the number that matters is the week.
                    _tile("week", str(_nfl_week()), "regular season" if not _nfl_pre() else "preseason")
                else:
                    _tile("drafts in",
                          _days_label(d) if (d is not None and d >= 0) else "—",
                          s.note.split("·")[-1].strip().rstrip(".") if (d is not None and d >= 0)
                          else "no date set yet")
            with t[1]:
                _tile("keepers",
                      (f'{det["kept"]}<span class="hm-of"> / {det["expected"]}</span>'
                       if det["expected"] else (str(det["kept"]) if det["kept"] else "—")),
                      det["short"] or ("all in" if det["kept"] else "none submitted"))
            with t[2]:
                _fresh_for = _stale_after_days(d)
                _tile("your board",
                      "—" if age is None else (f"{int(age)}h" if age < 48 else f"{int(age/24)}d"),
                      "current" if (age is not None and age / 24 < _fresh_for) else
                      ("stale — pull a fresh one" if age is not None else "never pulled"))

            with st.container(key=f"hmact_{s.league_id}"):
                a = st.columns([1.1, 1, 1])
            # The actions have to match the half of the year the league is in. Sending
            # a drafted league to "Draft prep" is how the in-season screens ended up
            # behind a button that reads like it goes somewhere else entirely.
            lkey = f"{s.platform}_{s.league_id}"
            if in_season:
                if a[0].button(f"Open week {_nfl_week()}", key=f"hmgo_{s.league_id}",
                               type="primary", use_container_width=True):
                    st.session_state[f"nav_in_{lkey}"] = "Command Center"
                    on_pick(preset)
                if a[1].button("Waivers", key=f"hmmock_{s.league_id}", use_container_width=True):
                    # app.py setdefaults this key, so writing it BEFORE the league page
                    # exists lands you on the tab you asked for.
                    st.session_state[f"nav_in_{lkey}"] = "Waivers"
                    on_pick(preset)
            else:
                if a[0].button("Draft prep", key=f"hmgo_{s.league_id}", type="primary",
                               use_container_width=True):
                    on_pick(preset)
                if a[1].button("Run a mock", key=f"hmmock_{s.league_id}",
                               use_container_width=True):
                    # via the pending key — see _goto in prep_ui. Home renders before
                    # the league nav exists, but routing both the same way keeps it safe.
                    st.session_state["nav_goto"] = "Mock Draft"
                    on_pick(preset)
            link = _hub_or_platform(s)
            if link:
                a[2].link_button(f"{link[0]} ↗", link[1], use_container_width=True)

        with right, st.container(key=f"hmwl_{s.league_id}"):
            st.markdown('<div class="hm-wl">What\'s left</div>', unsafe_allow_html=True)
            items = []
            # In-season, the thing most likely to need him is a starter who might
            # not play. It leads, because a stale board matters less on a Tuesday
            # than a Questionable WR does on a Sunday.
            if age is None:
                items.append(("nil", "No board saved for this league yet."))
            elif age / 24 >= _stale_after_days(s.days_to_draft):
                items.append(("amber", f"Board is {int(age/24)} days old — pull a fresh one."))
            else:
                items.append(("ok", f"Board pulled {int(age)}h ago — current."))
            if det["short"]:
                items.append(("amber", det["short"] + "."))
            elif det["expected"]:
                items.append(("ok", "All keepers submitted."))
            items.append(("nil", s.note))
            for tone, text in items[:3]:
                st.markdown(_note(tone, text), unsafe_allow_html=True)


@st.cache_data(ttl=600, show_spinner=False)
def _injury_alert(preset: dict):
    """(tone, text) when this league has questionable starters, else None.

    Cheap on purpose — it runs for every league card on Home, so it reads the
    roster and the player payload we already cache and does no lineup maths.
    """
    if preset.get("platform") != "sleeper" or not preset.get("my_team"):
        return None
    try:
        from .. import players as PL, sleeper_client as api, weekly as W, config
        reg = PL.build_registry(int(preset.get("season") or config.current_season()))
        r = next((x for x in (api.get_rosters(str(preset["league_id"])) or [])
                  if str(x.get("owner_id")) == str(preset["my_team"])), None)
        if not r:
            return None
        starters = [str(x) for x in (r.get("starters") or []) if str(x) not in ("0", "")]
        flagged = []
        for pid in starters:
            av = W.availability(reg.meta(pid))
            if av["risky"]:
                flagged.append((reg.meta(pid).name, av["status"]))
        if not flagged:
            return None
        who = ", ".join(n for n, _s in flagged[:3])
        tone = "red" if any(s and s.upper().startswith(("OUT", "DOUB")) for _n, s in flagged) else "amber"
        return (tone, f"{len(flagged)} starter{'s' if len(flagged) != 1 else ''} "
                      f"questionable — {who}.")
    except Exception:  # noqa: BLE001 — Home must render even if a league is unreachable
        return None


def _stale_after_days(days_to_draft) -> float:
    """How old a board may be before it stops counting as current.

    A week is fine in July. It is not fine on the morning of the draft: his 7 1/2
    Men board was six days old and the tile still said "current", which is exactly
    when a wrong reassurance costs the most. Inside two days of a draft, two days
    is the limit.
    """
    if days_to_draft is not None and 0 <= days_to_draft <= 2:
        return 2.0
    return 7.0


def _tile(label, value, sub):
    st.markdown(f'<div class="hm-tile"><div class="tl">{label}</div>'
                f'<div class="tv">{value}</div><div class="ts">{sub}</div></div>',
                unsafe_allow_html=True)


def _render_quiet(preset, s, on_pick) -> None:
    key = f"hmq_{s.platform}_{s.league_id}"
    with st.container(key=key):
        st.markdown(
            f'<div class="hm-qline"><span class="hm-qname">{s.name or s.label}</span>'
            f'<span class="hm-badge tone-{s.tone}">'
            f'{_BADGE.get(s.tone, "")}</span></div>'
            f'<div class="hm-meta">{_meta_line(s)}</div>'
            f'<div class="hm-qnote">{s.note}</div>', unsafe_allow_html=True)
        a = st.columns(2)
        if a[0].button("Open", key=f"hmq_go_{s.league_id}", use_container_width=True):
            on_pick(preset)
        link = _hub_or_platform(s)
        if link:
            a[1].link_button(f"{link[0].split()[0]} ↗", link[1], use_container_width=True)


# ==================================================== Live · every league at once
_LA_CADENCE = {"5s": 5, "10s": 10, "30s": 30}


@st.cache_resource(show_spinner="Reading your four leagues…", max_entries=4)
def _la_static(presets_json: str, week: int, bucket: int):
    """The half of every league that does not move: rosters, slots, projections.

    cache_RESOURCE, not cache_data: this holds live provider objects, which are
    not picklable and must not be copied per session.
    """
    import json as _json
    from concurrent.futures import ThreadPoolExecutor
    from .. import players as PL, liveall as LA, config, udk as _udk
    presets = _json.loads(presets_json)
    reg = PL.build_registry(config.current_season())
    try:
        byes = _udk.ensure_byes(None, config.current_season())
    except Exception:  # noqa: BLE001
        byes = None
    with ThreadPoolExecutor(max_workers=4) as ex:
        stats = list(ex.map(lambda p: LA.static_for(p, reg, week, byes), presets))
    return reg, stats


def render_live_all(presets) -> None:
    """Bind the cadence, then hand the screen to one fragment."""
    st.session_state.setdefault("la_auto", True)
    st.session_state.setdefault("la_every", "10s")
    auto = bool(st.session_state.get("la_auto"))
    every = _LA_CADENCE.get(st.session_state.get("la_every"), 10)
    st.fragment(run_every=(every if auto else None))(_live_all_body)(
        presets, bound_auto=auto, bound_every=every)


def _card(row, stats, games, reg, fresh=None):
    """A liveall row -> the shared live card. Empty seat stays empty.
    `fresh` is {pid: delta} for scores that moved on this poll — they flash once."""
    from .. import livecard as LC
    if not row or not row.get("pid"):
        return {}
    c = LC.build(row["pid"], registry=reg, games=games, pts=row.get("pts") or 0,
                 proj=row.get("proj") or 0, stats=stats)
    d = (fresh or {}).get(str(row["pid"]))
    if c and d:
        c["fresh"] = "up" if d > 0 else "dn"
    return c


def _expose(d, boxes, reg):
    """An exposure row with the two things the card draws: his face and his line."""
    from .. import nflstats as NS
    try:
        pm = reg.meta(d["pid"])
        face = getattr(pm, "sleeper_pid", None) or d["pid"]
    except Exception:  # noqa: BLE001
        face = d.get("pid")
    return {**d, "face": face, "stat": NS.line(d.get("pos") or "", boxes.get(str(face)))}


def _face_row(b, reg):
    """A bench line with the id its headshot is keyed on."""
    try:
        pm = reg.meta(b["pid"])
        return {**b, "face": getattr(pm, "sleeper_pid", None) or b["pid"],
                "team": (pm.team or "").upper()}
    except Exception:  # noqa: BLE001
        return {**b, "face": b.get("pid"), "team": b.get("team") or ""}


def _live_all_body(presets, *, bound_auto: bool, bound_every: int) -> None:
    import json as _json, time as _t
    from concurrent.futures import ThreadPoolExecutor
    from .. import gametime as GT, liveall as LA, livecard as LC, nflstats as NS, config
    from . import components as C
    from .components import _esc
    from .in_season_ui import _refresh_bucket, _slow_bucket, current_week

    week, season = current_week(), config.current_season()
    pj = _json.dumps(presets, sort_keys=True, default=str)
    reg, stats = _la_static(pj, week, _slow_bucket(season, week))
    try:
        games = GT.load_week(season, week, max_age=(bound_every if bound_auto else 0)) or {}
    except Exception:  # noqa: BLE001
        games = {}
    # The box scores, once per tick for the whole league — the stat line on every
    # live card comes out of this one call.
    try:
        boxes = NS.weekly(season, week, max_age=(bound_every if bound_auto else 0))
    except Exception:  # noqa: BLE001
        boxes = {}
    # one uncached read per league, all four at once
    with ThreadPoolExecutor(max_workers=4) as ex:
        lvs = list(ex.map(lambda s: LA.live_for(s, week, games), stats))
    leagues = [LA.assemble(s, l, reg, games, week) for s, l in zip(stats, lvs)]
    ok = [lg for lg in leagues if lg.get("ok")]
    now = _t.time()

    # ---- what moved since the last tick, across every league ---------------
    fkey = "la_feed"
    prev = st.session_state.get(fkey) or {"pts": {}, "events": [], "ts": 0.0}
    exp = LA.exposure(ok)
    pts_now = {pid: d.get("pts") or 0.0 for pid, d in exp.items()}
    events = list(prev.get("events") or [])
    if prev.get("pts"):
        for pid, v in pts_now.items():
            was = prev["pts"].get(pid)
            if was is None or abs(v - was) < 0.05:
                continue
            d = exp[pid]
            events.insert(0, {"pid": pid, "name": d["name"], "d": v - was, "ts": now,
                              "leagues": (d["mine"] or d["against"]), "mine": bool(d["mine"])})
    events = events[:14]
    st.session_state[fkey] = {"pts": pts_now, "events": events, "ts": now}
    recent = {e["pid"]: e for e in events if now - e["ts"] <= 150}
    _fresh = {e["pid"]: e["d"] for e in events if e["ts"] == now}
    for pid, d in exp.items():
        if pid in recent and recent[pid]["d"] > 0:
            d["delta"] = recent[pid]["d"]

    # ---- controls ----------------------------------------------------------
    with st.container(key="la_ctl"):
        c = st.columns([1.0, 1.4, 1.0, 1.0, 3.4])
        auto = c[0].toggle("Auto", key="la_auto")
        c[1].segmented_control("Every", list(_LA_CADENCE), key="la_every",
                               selection_mode="single", label_visibility="collapsed")
        if c[2].button("Expand all", key="la_x", use_container_width=True):
            for lg in ok:
                st.session_state[f'la_open_{lg["league_id"]}'] = True
        if c[3].button("Collapse all", key="la_c", use_container_width=True):
            for lg in ok:
                st.session_state[f'la_open_{lg["league_id"]}'] = False
        n_live = sum(1 for v in games.values() if v.get("state") == "in")
        left_all = sum(lg["left"] for lg in ok)
        c[4].markdown(
            f'<div class="lv-meta">updated <b>just now</b> · '
            + (f'<span class="on">{n_live} game{"s" if n_live != 1 else ""} live</span>'
               if n_live else "no game in progress")
            + f' · {left_all} of your starters still to play</div>', unsafe_allow_html=True)
    if auto != bound_auto or _LA_CADENCE.get(st.session_state.get("la_every"), 10) != bound_every:
        st.rerun()          # run_every is fixed at build time; only a full run rebinds it

    if not ok:
        st.info("**No league could be read right now.** "
                + " · ".join(f'{lg.get("name")}: {lg.get("error") or "unknown"}' for lg in leagues))
        return

    # ---- the loudest thing that can be true --------------------------------
    rz = LA.red_zone(ok, games)
    if rz:
        st.markdown(C.all_alert_html(
            title=f'{rz["team"]} in the red zone — you have {rz["name"]} in '
                  f'{len(rz["leagues"])} league{"s" if len(rz["leagues"]) != 1 else ""}',
            detail=" · ".join([x for x in [rz["down"], ", ".join(rz["leagues"])] if x]),
            badge=f'{len(rz["leagues"])} league{"s" if len(rz["leagues"]) != 1 else ""}'),
            unsafe_allow_html=True)

    # ---- the day ------------------------------------------------------------
    import datetime as _dt
    try:
        from zoneinfo import ZoneInfo
        _n = _dt.datetime.now(ZoneInfo("America/New_York"))
    except Exception:  # noqa: BLE001
        _n = _dt.datetime.now()
    lead = sum(1 for lg in ok if lg["me_pts"] > lg["opp_pts"])
    close = [lg for lg in ok if lg.get("wp") is not None and 0.35 <= lg["wp"] <= 0.65]
    st.markdown(C.all_band_html(
        kicker=f'{_n.strftime("%A")} {_n.strftime("%-I:%M%p").lower()} · week {week}',
        title=f'Leading in {lead} of {len(ok)}',
        sub=(f'{close[0]["name"]} is the close one — {100*close[0]["wp"]:.0f}% with '
             f'{close[0]["left"]} still to play.' if close else
             "No game inside 35–65% right now."),
        points=f'{sum(lg["me_pts"] for lg in ok):.1f}',
        record=f'{lead}–{len(ok) - lead}'), unsafe_allow_html=True)

    gx = LA.game_exposure(ok, games)
    if gx:
        st.markdown('<div class="ws-h">Games your players are in</div>', unsafe_allow_html=True)
        st.markdown(C.all_games_html(gx[:6]), unsafe_allow_html=True)

    # ---- a row per league, each one a drawer -------------------------------
    st.markdown('<div class="ws-h">Your leagues</div>', unsafe_allow_html=True)
    for lg in ok:
        lid = lg["league_id"]
        okey = f"la_open_{lid}"
        st.session_state.setdefault(okey, False)
        with st.container(key=f"la_wrap_{lid}"):
            h = st.columns([0.45, 12])
            if h[0].button("▾" if st.session_state[okey] else "▸", key=f"la_t_{lid}",
                           help="Show this league's lineups"):
                st.session_state[okey] = not st.session_state[okey]
                rerun_here()
            with h[1]:
                st.markdown(C.all_row_html(lg), unsafe_allow_html=True)
            if st.session_state[okey]:
                # The drawer opens onto the SAME head-to-head rows the Live tab
                # draws, at drawer size — one component, two sizes. Stacked
                # lineups made you carry a number across the screen to compare
                # a seat.
                st.markdown(f'<div class="la-dr">{_esc(lg["me_name"])} {lg["me_pts"]:.1f} '
                            f'&nbsp;·&nbsp; {_esc(lg["opp_name"])} {lg["opp_pts"]:.1f}</div>',
                            unsafe_allow_html=True)
                pairs = []
                for i, r in enumerate(lg["mine"]):
                    o = lg["opp"][i] if i < len(lg["opp"]) else {}
                    mine = _card(r, boxes, games, reg, _fresh)
                    theirs = _card(o, boxes, games, reg, _fresh)
                    swing = LC.face_off(mine, theirs)
                    pairs.append(C.h2h_pair_html(mine, theirs, slot=r.get("slot", ""),
                                                 swing=swing))
                st.markdown('<div class="h2h sm">' + "".join(pairs) + "</div>",
                            unsafe_allow_html=True)
                st.markdown(C.all_bench_html(total=lg["bench_pts"],
                                             rows=[_face_row(b, reg) for b in lg["bench"]]),
                            unsafe_allow_html=True)

    # ---- the cross-league half ---------------------------------------------
    half = st.columns([1.25, 1])
    with half[0]:
        st.markdown('<div class="ws-h">On the field right now · across every league</div>',
                    unsafe_allow_html=True)
        # Everyone on the field who touches one of his leagues, his or theirs —
        # a man on an opponent's roster cuts both ways and belongs here too.
        onfield = sorted((d for d in exp.values() if d["state"] == "in"),
                         key=lambda d: (0 if d.get("mine") else 1,
                                        -len(d.get("mine") or d.get("against") or []),
                                        -(d.get("pts") or 0)))
        if onfield:
            st.markdown("".join(C.all_player_html(_expose(d, boxes, reg))
                                for d in onfield[:10]), unsafe_allow_html=True)
        else:
            nxt = sorted((d for d in exp.values() if d["state"] == "pre" and d["mine"]),
                         key=lambda d: (-len(d["mine"]), d.get("clock") or ""))
            st.markdown('<div class="ws2-quiet">Nobody of yours is on the field. Next up: '
                        + (", ".join(f'{d["name"]} ({d["clock"]})' for d in nxt[:4])
                           or "nothing left this week") + '</div>', unsafe_allow_html=True)
    with half[1]:
        st.markdown('<div class="ws-h">Scoring feed · every league</div>', unsafe_allow_html=True)
        if events:
            st.markdown("".join(
                C.all_event_html(name=e["name"], delta=e["d"], leagues=e["leagues"],
                                 ago=int(max(0, now - e["ts"])), mine=e["mine"])
                for e in events[:8]), unsafe_allow_html=True)
        else:
            st.markdown('<div class="ws2-quiet">Nothing has scored since this screen opened.</div>',
                        unsafe_allow_html=True)
    st.caption("One poll per league per tick, all four at once. The clock and score come from "
               "ESPN and move every few seconds; the fantasy points come from each league's host, "
               "whose feed updates in bursts, so a change stays marked for a couple of minutes.")
