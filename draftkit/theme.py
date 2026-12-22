"""Clean hybrid draft theme — FantasyPros' light, tabular layout with Draft
Sharks' value badges and war-room intel. Restrained blue/green accents, system
fonts, position color-coding, plus shared CSS for the custom draft surfaces and
player headshots."""
from __future__ import annotations

from .ui import icons as IC

SLEEPER_IMG = "https://sleepercdn.com/content/nfl/players/thumb/{pid}.jpg"
SLEEPER_DEFAULT = "https://sleepercdn.com/images/v2/icons/player_default.webp"
ESPN_IMG = "https://a.espncdn.com/i/headshots/nfl/players/full/{eid}.png"

# sleeper_pid -> espn player/headshot id, populated by app at startup.
_ESPN_BY_PID: dict = {}


def set_espn_ids(mapping: dict) -> None:
    _ESPN_BY_PID.clear()
    _ESPN_BY_PID.update({str(k): str(v) for k, v in mapping.items() if v})


# NFL team colour, for the pick card's hero wash. Deliberately the colour that
# READS ON A DARK PANEL rather than the strict brand primary: Las Vegas's black
# and Jacksonville's near-black are invisible washed over #232022, so those teams
# get their secondary (silver, gold). A team we don't know falls back to the
# panel, which simply renders a flat hero rather than a wrong one.
TEAM_WASH = {
    "ARI": "#97233F", "ATL": "#A71930", "BAL": "#241773", "BUF": "#00338D",
    "CAR": "#0085CA", "CHI": "#C83803", "CIN": "#FB4F14", "CLE": "#FF3C00",
    "DAL": "#7F9695", "DEN": "#FB4F14", "DET": "#0076B6", "GB": "#2E6B4F",
    "HOU": "#A71930", "IND": "#0B4F9B", "JAX": "#D7A22A", "KC": "#E31837",
    "LV": "#A5ACAF", "LAC": "#0080C6", "LAR": "#003594", "MIA": "#008E97",
    "MIN": "#4F2683", "NE": "#0B3D6B", "NO": "#D3BC8D", "NYG": "#0B2265",
    "NYJ": "#125740", "PHI": "#006B60", "PIT": "#FFB612", "SF": "#AA0000",
    "SEA": "#69BE28", "TB": "#D50A0A", "TEN": "#4B92DB", "WAS": "#8B2332",
}


def team_wash(team: str, fallback: str = "#2c282a") -> str:
    return TEAM_WASH.get((team or "").upper(), fallback)


# accent palette
BLUE = "#1f4e9b"
GREEN = "#1c8a4d"
NAVY = "#16263f"

CSS = """
<style>
/*bs-theme*/
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=Oswald:wght@400;500;600&family=Anton&display=swap');
/* ===== Night Draft — light variant (teal accent) ===== */
:root{
  /* --- Bloody Sunday. Crimson has exactly TWO jobs: the brand, and genuine
     urgency. Every other signal moves off red, or the brand stops meaning
     anything on a screen that already shouts in red (survival %, byes, reaches). --- */
  --bg:#f6f3f4; --panel:#ffffff; --panel2:#efeaec; --line:#e3dcdf; --line2:#efeaec;
  --ink:#1f1d1e; --muted:#6c6367; --mut2:#7a7277;
  /* The mark and the wordmark keep the badge's own pink-crimson. Everything else
     that is red is one BRICK: the block (--brick), its shade, and a tint of it
     bright enough to read as text (--crimson). */
  --brand:#e0043f; --brick:#a52733; --brick-d:#6e1d27; --cream:#f3ead8; --on-brick:#ecd9c6;
  --crimson:#a52733; --crimson-d:#6e1d27;
  /* --num is the big figures: cream on the dark board, ink on the light one.
     --coal is the scoreboard black that stays black in both themes. */
  --num:#1f1d1e; --bar:#8a8085; --coal:#110f10; --coal-line:#332e30; --coal-mut:#a2989c;
  /* NB --blue is the ACCENT alias, not a hue: it was #0d9488 teal before. It
     drives buttons, active tabs and focus rings, so it follows the brand. The
     real blue lives on --wr. */
  --blue:#a52733; --green:#1d7a55; --red:#a3303a; --amber:#a8570d; --violet:#7a2b6b;
  --accent:#a52733; --accent-fill:#a52733; --accent-soft:#f6e8e8; --accent-line:#dfb6ba;
  /* QB moves off red — it is the one position colour that collides with the brand,
     and a QB chip that reads as an alert is worse than an unfamiliar hue. */
  --bar-lab:#cfc6c9; --bar-me:#dfb6ba; --pos-ink:#fff; --qb:#7a2b6b; --rb:#2d836f; --wr:#2f6fb5; --te:#a8570d; --k:#7a7277; --dst:#3273c8;
  --green-bg:#e7f3ed; --amber-bg:#fbf1e2; --red-bg:#f8e9e9;
  --shadow:0 1px 2px rgba(31,29,30,.06), 0 1px 3px rgba(31,29,30,.06);
  --shadow-lg:0 4px 14px rgba(31,29,30,.10);
}
/* Oswald as the display face for brand, section heads and player names: a
   condensed face buys a column of long names the room they need, and it is
   the broadcast voice the live screen is built around. Oswald tops out at
   700, so a rule asking for 800/900 simply lands on 700. */
h1,h2,h3,.bs-word,.dr-h,.dr-status .rd,.tb-name,.pc-name,.pf-nm,.an-nm,.bz-nm,
.rh-nm,.dr-rec b,.dr-runban b{ font-family:'Oswald',-apple-system,'Segoe UI',sans-serif; }
.stApp{ background:var(--bg); }
html,body,[class*="css"],button,input,textarea,select,[data-testid="stMarkdownContainer"]{
  font-family:'Inter',-apple-system,'Segoe UI',Roboto,Arial,sans-serif; color:var(--ink); }
html,body{ font-size:13px; }
/* Three faces and no more: Anton for the big numerals, Oswald for names, headings
   and tabs, Inter for everything else. 400 to 600; bold is 600. */
:where(.stApp) b, :where(.stApp) strong{ font-weight:600; }
/* columns of figures line up. Only the figures: in Inter the tabular set also
   widens the hyphen, which sets "Smith - Njigba" and "9 - 4" in running text */
.rk-row .c,.xl-g,.xs-e span,.pr-c b,.pr-g,.xp-b em,.lo-c,.lo-e,.sa-sd b,.lt-c b,.lg .side span,.lc-col .pj,
.lv-game .tm span,.la-row .side span,.h2h-val,table.ws-t td.r{ font-variant-numeric:tabular-nums; }
/* tabular figures so every ADP / V / % column lines up cleanly */
.dr-status,.dr-avail,.rs,.lb,.pcard,.dr-grid,.dr-predict,[class*="_brow_"],[class*="_pp_"],
[class*="_steals"],[class*="_traps"]{ font-feature-settings:'tnum' 1,'ss01' 1; }
/* The Streamlit header + its full-width toolbar wrapper sit on top of our sticky
   topbar (z-index 999990) and would otherwise eat clicks on the War-room / Switch
   controls. Make the empty header + toolbar container click-through, and re-enable
   only the actual action controls (app menu, deploy, status) on the right. */
[data-testid="stHeader"]{ background:transparent; pointer-events:none !important; }
[data-testid="stToolbar"],
[data-testid="stToolbar"] *{ pointer-events:none !important; }
[data-testid="stToolbar"] button,
[data-testid="stToolbar"] a,
[data-testid="stMainMenu"] button,
[data-testid="stToolbarActions"] button{ pointer-events:auto !important; }

/* NO "I am refreshing" state. Streamlit fades every element it is about to
   replace — `[data-stale="true"]` carries `opacity 1s ease-in .5s` — so a click
   or a fragment's own tick dropped the whole screen to a ghost and brought it
   back. On a page that re-runs every couple of minutes by itself that reads as
   flicker, not as progress. The old content simply stays solid until the new
   content lands on top of it, which is what a native app does. The "Running…"
   status in the corner goes with it, for the same reason. */
[data-stale="true"],
[data-testid="stElementContainer"][data-stale="true"],
.stElementContainer[data-stale="true"]{
  opacity:1 !important; transition:none !important; filter:none !important; }
[data-testid="stStatusWidget"]{ display:none !important; }
[data-testid="stSidebar"]{ background:#fff; border-right:1px solid var(--line); }

/* layout density (desktop) */
.block-container{ padding:.5rem .9rem 1.5rem; max-width:100%; }
[data-testid="stVerticalBlock"]{ gap:.4rem; }
[data-testid="stHorizontalBlock"]{ gap:.55rem; }
[data-testid="stExpander"]{ border:none; }
[data-testid="stCaptionContainer"]{ font-size:11px; color:var(--mut2); }

h1,h2,h3{ font-weight:600; letter-spacing:-.2px; }
h1{ color:var(--blue); line-height:1.3; overflow:visible; padding-top:2px; }
h2{ color:var(--ink); font-size:1.35rem; } h3{ font-size:1.05rem; }
.bs-logo{ display:inline-flex; align-items:center; gap:9px; line-height:1; }
.bs-mark{ flex:none; border-radius:5px; }
.bs-word{ font-style:italic; font-weight:900; letter-spacing:-.04em; color:var(--ink);
  font-family:"Helvetica Neue",Arial,sans-serif; }
.bs-word em{ font-style:italic; color:var(--brand); }

.neon-logo::first-letter{ color:var(--blue); }
.neon-tag{ font-weight:600; font-size:10px; color:var(--mut2); }

/* buttons: flat, compact; teal primary (Night Draft accent) */
.stButton>button{ font-weight:600; font-size:12.5px; border-radius:7px; padding:5px 14px;
  transition:.12s; }
.stButton>button[kind="secondary"]{ background:#fff; color:var(--ink); border:1.5px solid var(--line); }
/* a button with a help tip sits inside the tip's wrapper, so the > above misses it */
button[kind="secondary"]{ background:var(--panel); color:var(--ink); border-color:var(--line); }
.stButton>button[kind="secondary"]:hover{ border-color:var(--blue); color:var(--blue); }
.stButton>button[kind="primary"],.stButton>button[kind="primaryFormSubmit"]{
  background:var(--blue); color:#fff; border:none; }
.stButton>button[kind="primary"]:hover,.stButton>button[kind="primaryFormSubmit"]:hover{
  filter:brightness(1.06); }
div[data-testid="stRadio"] label{ font-size:12px; }

/* nav styled as underline tabs (persisted radio) */
[class*="navbar"]{ margin-bottom:10px; }
[class*="navbar"] [role="radiogroup"]{ gap:2px; border-bottom:2px solid var(--line); }
[class*="navbar"] [role="radiogroup"] label{ padding:9px 18px; font-weight:600; font-size:14px;
  color:var(--muted); cursor:pointer; margin-bottom:-2px; }
[class*="navbar"] [role="radiogroup"] label:hover{ color:var(--blue); }
[class*="navbar"] [role="radiogroup"] label>:first-child{ display:none; }
[class*="navbar"] [role="radiogroup"] label:has(input:checked){ color:var(--blue);
  border-bottom:2px solid var(--blue); }

/* ---- sticky top app bar ---- */
[class*="dr_topbar"]{ position:sticky; top:0; z-index:999;
  background:var(--panel); backdrop-filter:blur(10px); -webkit-backdrop-filter:blur(10px);
  border-bottom:1px solid var(--line); margin:-.5rem -.9rem 10px; padding:8px .9rem 8px; }
/* War-room button — compact pill, highlighted when dark mode is on */
[class*="tb_war"] .stButton button{ float:none !important; width:100%; min-height:34px;
  border-radius:18px; font-size:12px; font-weight:600; padding:4px 10px; }
[class*="dr_topbar"] .stColumn [data-testid="stVerticalBlock"]{ gap:0; justify-content:center; }
.tb-row{ display:flex; align-items:center; gap:9px; flex-wrap:wrap; min-height:32px; }
.tb-name{ font-weight:600; font-size:16px; color:var(--ink); margin-right:3px; }
.tb-pill{ font-size:11px; font-weight:600; color:var(--muted); background:var(--panel2);
  border:1px solid var(--line); border-radius:20px; padding:2px 9px; }
.dr-health{ display:inline-flex; align-items:center; gap:9px; margin-left:10px; }
.dr-health .hz{ display:inline-flex; align-items:center; gap:4px; font-size:10px;
  font-weight:600; color:var(--mut2); }
.dr-health .hz i{ width:6px; height:6px; border-radius:50%; display:inline-block; }
[class*="dr_topbar"] .stButton button{ float:right; }

/* ---- shared card / scroll wrappers ---- */
.neonwrap{ overflow:auto; border:1px solid var(--line); border-radius:10px; background:#fff; }
.dr-h{ font-weight:600; font-size:11px;
  color:var(--muted); margin:16px 0 9px; padding-top:14px; border-top:1px solid var(--line2);
  display:flex; align-items:center; gap:8px; }
.dr-h.dr-title{ margin-top:2px; padding-top:0; border-top:none; }   /* panel titles: no divider */
.dr-h::before{ content:""; width:3px; height:13px; border-radius:2px; background:var(--blue);
  flex:none; }

/* ---- panel cards: the three main columns read as distinct modules ---- */
[class*="dr_panel_"]{ background:var(--panel); border:1px solid var(--line); border-radius:12px;
  padding:11px 12px 9px; box-shadow:var(--shadow); }
/* draft board is pinned on top: the FULL board renders (every round), capped to a
   compact height and scrollable — the user can freely scroll it to browse other
   rounds, and a tiny script (current_pick_scroll_html, run via components.html
   right after this markdown) snaps it back to the current pick after every draft
   action, since that's a full script rerun. */
[class*="dr_board_top"]{ max-height:var(--dr-board) !important; overflow-y:auto !important;
  overflow-x:auto !important; margin-bottom:8px; }
[class*="dr_board_top"] .dr-grid{ min-width:0; }
/* compact-ish cells in the pinned board (headshots dropped) — still 6 rounds, but
   with real row height so it doesn't feel cramped */
[class*="dr_board_top"] .dr-cell,
[class*="dr_board_top"] .dr-grid.wide .dr-cell{ min-height:56px; padding:4px 6px 14px; }
[class*="dr_board_top"] .dr-grid.wide .dr-cell .c-img{ display:none; }
[class*="dr_board_top"] .dr-grid.wide .dr-cell .c-name{ padding-right:14px; }
[class*="dr_board_top"] .dr-cell.empty,
[class*="dr_board_top"] .dr-grid.wide .dr-cell.empty,
[class*="dr_board_top"] .dr-cell.onclk,
[class*="dr_board_top"] .dr-grid.wide .dr-cell.onclk{ min-height:56px; }
[class*="dr_board_top"] .dr-colhead{ padding:4px 3px; font-size:9.5px; }
[class*="dr_board_top"] .dr-rdlabel{ font-size:11px; }
[class*="dr_board_top"] .dr-rdlabel .dr-snk{ font-size:12px; }
/* the three draft columns fill the rest of one screen so their bottoms align and the
   page itself never scrolls — each scrolls its own content internally */
/* The panel itself is a FLEX ITEM (Streamlit's stVerticalBlock is display:flex)
   with flex-grow:1 — so a plain `height`, even !important, is only used as the
   flex-basis and then OVERRIDDEN by flex-grow distributing the parent's full
   content height to it (confirmed empirically: height:400px!important computed
   to 1655px anyway). The fix is the `flex` SHORTHAND with grow/shrink pinned to
   0, which stops the flex algorithm from resizing it past the given basis. */
/* Height is DERIVED from the two things above it rather than guessed. The old
   `calc(100vh - 800px)` hard-coded a single chrome+board total; measured live it is
   really 251px of chrome + 400px of board + ~13px of gaps = 664px, so the panels
   came up 136px short and left a band of dead space under all three columns. Any
   zoom level or monitor that isn't the one the 800 was tuned on drifts the same
   way. Now: viewport minus real chrome minus whatever the board actually took. */
:root{ --dr-chrome:264px; --dr-board:min(400px, 34vh); }
[class*="dr_panel_board"],[class*="dr_panel_intel"]{
  flex:0 0 calc(100vh - var(--dr-chrome) - var(--dr-board)) !important;
  height:calc(100vh - var(--dr-chrome) - var(--dr-board)) !important;
  min-height:260px !important; overflow-y:auto !important; overflow-x:hidden !important; }
/* SHORT viewports. The 800px subtrahend above assumes a tall screen; on a 13"
   laptop (~750-800px of viewport) calc() floors to the 260px minimum, so all
   three war-room panels collapse to about one row each while the pinned board
   still claims its full 400px. The only other media query in this stylesheet is
   a WIDTH query, so nothing rescued this. Rebalance in viewport-relative units
   as the screen shortens — these must stay AFTER the rule above to win. */
/* The @media (max-height:1000px / 800px) blocks that used to rebalance this were
   removed: they existed only because the split was fixed. `min(400px, 34vh)` now
   shrinks the board on short screens and the panel formula follows it for free. */
/* the flexbox chain (stHorizontalBlock -> stColumn -> stVerticalBlock*) must be
   allowed to SHRINK (min-height:0) for the panel's own height+overflow-y:auto to
   actually clip its content — otherwise a flex ancestor's default min-height:auto
   refuses to shrink below its content's natural height, so the whole COLUMN (and
   with it the page) grows tall instead of the panel scrolling internally. Scoped
   via :has() to just the row containing our draft columns. */
[data-testid="stHorizontalBlock"]:has([class*="dr_panel_board"]),
[data-testid="stHorizontalBlock"]:has([class*="dr_panel_boardc"]),
[data-testid="stHorizontalBlock"]:has([class*="dr_panel_intel"]){ align-items:stretch; }
[data-testid="stHorizontalBlock"]:has([class*="dr_panel_board"]) .stColumn,
[data-testid="stHorizontalBlock"]:has([class*="dr_panel_boardc"]) .stColumn,
[data-testid="stHorizontalBlock"]:has([class*="dr_panel_intel"]) .stColumn,
[data-testid="stHorizontalBlock"]:has([class*="dr_panel_board"]) [data-testid="stVerticalBlockBorderWrapper"],
[data-testid="stHorizontalBlock"]:has([class*="dr_panel_boardc"]) [data-testid="stVerticalBlockBorderWrapper"],
[data-testid="stHorizontalBlock"]:has([class*="dr_panel_intel"]) [data-testid="stVerticalBlockBorderWrapper"],
[data-testid="stHorizontalBlock"]:has([class*="dr_panel_board"]) [data-testid="stVerticalBlock"],
[data-testid="stHorizontalBlock"]:has([class*="dr_panel_boardc"]) [data-testid="stVerticalBlock"],
[data-testid="stHorizontalBlock"]:has([class*="dr_panel_intel"]) [data-testid="stVerticalBlock"]{
  min-height:0 !important; }
[class*="dr_panel_"] [data-testid="stExpander"]{ background:var(--panel2); border:1px solid var(--line);
  border-radius:10px; margin-top:8px; }
[class*="dr_panel_"] [data-testid="stExpander"] summary{ font-size:11px; font-weight:600; color:var(--muted); }

/* segmented pill toggles for the List/By-position + UDK/Value radios */
[class*="dr_panel_board"] [data-testid="stRadio"] [role="radiogroup"]{ gap:0; padding:3px;
  background:var(--line2); border:1px solid var(--line); border-radius:9px; display:inline-flex; }
[class*="dr_panel_board"] [data-testid="stRadio"] [role="radiogroup"] label{ padding:4px 13px;
  margin:0; border-radius:6px; font-size:11.5px; font-weight:600; color:var(--muted); cursor:pointer; }
[class*="dr_panel_board"] [data-testid="stRadio"] [role="radiogroup"] label>:first-child{ display:none; }
[class*="dr_panel_board"] [data-testid="stRadio"] [role="radiogroup"] label:hover{ color:var(--ink); }
[class*="dr_panel_board"] [data-testid="stRadio"] [role="radiogroup"] label:has(input:checked){
  background:var(--panel); color:var(--ink); box-shadow:var(--shadow); }

/* ---- three things these pill radios need, all easy to miss ----
   1. Hiding Streamlit's styled circle (above) leaves the RAW <input> visible, so
      every "pill" grew a native radio dot. Hide it without display:none, which
      would cost the click target and keyboard focus.
   2. Streamlit's inner <p> carries its own colour, so colouring the LABEL does
      nothing — selected and unselected both rendered at the theme text colour and
      the only surviving cue was the background.
   3. Which is why the selected pill went invisible: near-white text on a pale
      selected background. Both now come from theme tokens, so they move together.
*/
[class*="dr_panel_board"] [role="radiogroup"] label>input,
[class*="_posf"] [role="radiogroup"] label>input{
  position:absolute !important; opacity:0 !important; width:1px !important;
  height:1px !important; margin:0 !important; pointer-events:none; }
/* Colour the TEXT node directly rather than the label. `color:inherit` on the
   markdown container loses to Streamlit's own rule, so the accent never reached
   the glyphs and every option rendered at the theme text colour — selected and
   unselected alike. Explicit beats clever here. */
[class*="dr_panel_board"] [data-testid="stRadio"] [role="radiogroup"] label
  [data-testid="stMarkdownContainer"] p,
[class*="_posf"] [data-testid="stRadio"] [role="radiogroup"] label
  [data-testid="stMarkdownContainer"] p{ color:var(--muted) !important; }
[class*="dr_panel_board"] [data-testid="stRadio"] [role="radiogroup"] label:has(input:checked)
  [data-testid="stMarkdownContainer"] p{ color:var(--ink) !important; }
[class*="_posf"] [data-testid="stRadio"] [role="radiogroup"] label:has(input:checked)
  [data-testid="stMarkdownContainer"] p{ color:var(--accent) !important; }

/* ---- left-panel tabs: Rankings / Teams / Queue ---- */
[class*="dr_panel_board"] [data-baseweb="tab-list"]{ gap:6px; margin-bottom:10px;
  border-bottom:1px solid var(--line); }
[class*="dr_panel_board"] button[data-baseweb="tab"]{ padding:7px 18px 9px; font-weight:600;
  font-size:15px; color:var(--muted); }
[class*="dr_panel_board"] button[data-baseweb="tab"]:hover{ color:var(--ink); }
[class*="dr_panel_board"] button[data-baseweb="tab"][aria-selected="true"]{ color:var(--ink); }
[class*="dr_panel_board"] [data-baseweb="tab-highlight"]{ background:var(--blue); height:3px;
  border-radius:3px; }
[class*="dr_panel_board"] [data-baseweb="tab-border"]{ display:none; }

/* ---- position filter pills (All/QB/RB/WR/TE/K/DST) — flat, blue-selected ---- */
[class*="_posf"] [data-testid="stRadio"] [role="radiogroup"]{ background:transparent !important;
  border:none !important; padding:2px 0 !important; gap:3px !important; flex-wrap:wrap; }
[class*="_posf"] [data-testid="stRadio"] [role="radiogroup"] label{ padding:3px 11px !important;
  border-radius:14px; font-weight:600 !important; font-size:12.5px !important; color:var(--muted); }
[class*="_posf"] [data-testid="stRadio"] [role="radiogroup"] label:hover{ color:var(--ink); }
[class*="_posf"] [data-testid="stRadio"] [role="radiogroup"] label:has(input:checked){
  background:var(--accent-soft) !important; color:var(--accent) !important;
  box-shadow:inset 0 0 0 1px var(--accent-line) !important; }

/* ---- ranking source dropdown (prominent, like the cheat-sheet picker) ---- */
[class*="dr_panel_board"] [data-testid="stSelectbox"] > div > div{ border-radius:9px;
  font-weight:600; }

/* ---- status bar ---- */
.dr-status{ display:flex; align-items:center; gap:18px; flex-wrap:wrap;
  background:linear-gradient(180deg,#ffffff,#f7f9fc);
  border:1px solid var(--line); border-radius:13px; padding:12px 20px; margin-bottom:14px;
  box-shadow:var(--shadow); }
.dr-status .rd{ font-weight:600; font-size:26px; color:var(--blue); line-height:1.1;
  letter-spacing:-.5px; }
.dr-status .rd small{ display:block; font-size:8.5px; color:var(--mut2);
  font-weight:600; margin-top:2px; }
.dr-status .clk{ font-weight:600; font-size:13.5px; color:var(--muted); }
.dr-status .clk b{ color:var(--ink); font-weight:600; }
.dr-status .yours{ background:var(--green); color:#fff; border:none; margin-left:auto;
  padding:7px 18px; border-radius:8px; font-weight:600; font-size:13px;
  box-shadow:0 2px 6px rgba(28,138,77,.3); }

/* ---- My Team lineup ---- */
.dr-lineup{ margin-bottom:16px; }
.dr-taxi{ margin:2px 0 16px; }
.dr-taxi .tx-h{ font-size:11px; font-weight:600; color:var(--muted); margin:0 0 6px 2px; }
.dr-taxi .dr-lineup{ margin-bottom:0; }
.dr-lineup .slot .pos.TX{ background:#7c6cf0; }
.dr-taxi .tx-pos{ font-size:10px; font-weight:600; color:var(--muted); margin-left:6px; }
.dr-lineup .slot{ display:flex; align-items:center; gap:8px; background:#fff;
  border:1px solid var(--line); border-radius:8px; padding:6px 11px; margin-bottom:4px; }
.dr-lineup .slot .pos{ font-weight:600; color:#fff; background:#5b6b7f; border-radius:4px;
  font-size:10px; padding:2px 7px; min-width:40px; text-align:center; }
.dr-lineup .slot .pos.QB{ background:var(--qb);} .dr-lineup .slot .pos.RB{ background:var(--rb);}
.dr-lineup .slot .pos.WR{ background:var(--wr);} .dr-lineup .slot .pos.TE{ background:var(--te);}
.dr-lineup .slot .pos.FLEX{ background:#6f5bd0; } .dr-lineup .slot .pos.BN{ background:#aab3bf; }
.dr-lineup .slot .nm{ font-size:13px; font-weight:600; }
.dr-lineup .slot.empty .nm{ color:var(--mut2); font-style:italic; font-weight:400; }

/* ---- needs / alerts / rec ---- */
.dr-needs{ display:flex; gap:6px; flex-wrap:wrap; margin:2px 0 8px; }
.dr-needs .need{ font-weight:600; font-size:11px; padding:3px 10px; border-radius:14px;
  border:1.5px solid var(--line); background:#fff; }
.dr-needs .need.open{ border-color:var(--red); color:var(--red); }
.dr-needs .need.full{ color:var(--mut2); border-color:var(--line); }
.dr-balance{ display:flex; align-items:center; gap:8px; margin:0 0 9px; flex-wrap:wrap; }
.bal-chip{ font-weight:600; font-size:11px; padding:3px 10px; border-radius:14px; }
.bal-chip.bal-ok{ background:#eaf7ef; color:#1c7a44; }
.bal-chip.bal-warn{ background:#fff4e5; color:#b3650a; }
.bal-detail{ font-size:11px; font-weight:600; color:var(--mut2); }
/* all-positions cheat sheet (QB/RB/WR/TE columns + pick-predictor %) */
.cheat-sheet{ font-size:11.5px; }
.cs-cap{ font-size:10.5px; color:var(--mut2); margin:2px 0 7px; }
.cs-cols{ display:grid; grid-template-columns:repeat(4,minmax(0,1fr)); gap:8px; }
.cs-col{ min-width:0; }
.cs-head{ font-weight:600; font-size:12px; text-align:center; padding:4px; border-radius:6px;
  color:#fff; margin-bottom:4px; }
.cs-head.pos-QB{ background:var(--qb); } .cs-head.pos-RB{ background:var(--rb); }
.cs-head.pos-WR{ background:var(--wr); } .cs-head.pos-TE{ background:var(--te); }
.cs-tier{ font-size:9.5px; font-weight:600; color:var(--mut2); margin:5px 0 2px; border-top:1px solid var(--line2); padding-top:3px; }
.cs-row{ display:flex; align-items:center; gap:4px; padding:2px; border-radius:4px; }
.cs-row:hover{ background:var(--panel2); }
.cs-nm{ font-weight:600; white-space:nowrap; overflow:hidden; text-overflow:ellipsis; flex:1;
  color:var(--ink); }
.cs-tm{ font-size:9.5px; color:var(--mut2); font-weight:600; }
.cs-sv{ font-size:9.5px; font-weight:600; border-radius:8px; padding:0 5px; }
/* ADP market read (cross-source spread + buy/sell vs value) */
.dr-market{ display:flex; align-items:center; gap:6px; flex-wrap:wrap; margin:7px 0 0; font-size:11px; }
.mk-tag{ font-weight:600; padding:2px 8px; border-radius:10px; }
.mk-tag.mk-ok{ background:#eef1f4; color:#55606b; }
.mk-tag.mk-split{ background:#fff4e5; color:#b3650a; }
.mk-buy{ font-weight:600; color:#1c7a44; }
.mk-sell{ font-weight:600; color:#b3261e; }
.mk-srcs{ display:flex; gap:4px; flex-wrap:wrap; }
.mk-src{ font-size:10px; font-weight:600; color:var(--mut2); background:#f7f9fb;
  border:1px solid var(--line); border-radius:5px; padding:1px 6px; }
.dr-alerts{ display:flex; gap:8px; flex-wrap:wrap; margin:0 0 9px; }
.dr-alerts .alert{ font-weight:600; font-size:12px; padding:4px 11px; border-radius:8px; }
.alert.cliff{ background:#fdecec; color:var(--red); border:1px solid #f5c2c2; }
.alert.run{ background:#fff3e6; color:#b3650a; border:1px solid #f6d3a8; }
.alert.need{ background:#e9f1fb; color:var(--blue); border:1px solid #c2d6f0; }
.dr-rec{ background:linear-gradient(180deg,#f1faf4,#e9f6ef); border:1px solid #bfe3cd;
  border-left:4px solid var(--green); border-radius:10px; padding:10px 14px; margin:4px 0 10px;
  font-size:13px; box-shadow:0 1px 3px rgba(28,138,77,.10); }
.dr-rec b{ color:#15703d; font-weight:600; } .dr-rec .why{ color:var(--muted); }

/* ---- full roster panel: every slot, filled or not ---- */
.dr-lineup.fr .fr-head{ display:flex; align-items:baseline; gap:8px; flex-wrap:wrap;
  font-size:12px; color:var(--muted); padding:2px 0 7px; border-bottom:1px solid var(--line);
  margin-bottom:5px; }
.dr-lineup.fr .fr-head b{ color:var(--ink); font-size:13.5px; }
.dr-lineup.fr .fr-need{ margin-left:auto; font-weight:600; color:var(--accent); }
.dr-lineup.fr .fr-div{ font-size:9.5px; font-weight:600; color:var(--faint,var(--muted)); margin:9px 0 3px; }
.dr-lineup.fr .fr-meta{ margin-left:auto; font-size:10.5px; color:var(--muted);
  white-space:nowrap; }
.dr-lineup.fr .slot.empty{ opacity:.85; }
.dr-lineup.fr .slot.extra .pos{ opacity:.5; }

/* ================= in-season screens =================
   Everything here is prefixed .ws- and used only by in_season_ui, so the draft
   surfaces cannot be disturbed by a change made for a weekly view. */
.ws-h{ font-size:11px; font-weight:600;
  color:var(--muted); margin:14px 0 7px; }
.ws-tile{ background:var(--panel); border:1px solid var(--line); border-radius:11px;
  padding:11px 12px; }
.ws-tl{ font-size:11px; font-weight:600;
  color:var(--mut2,var(--muted)); }
.ws-tv{ font-size:24px; font-weight:600; line-height:1.15; font-variant-numeric:tabular-nums; }
.ws-ts{ font-size:11.5px; color:var(--muted); margin-top:1px; }
/* A — CAP THE MEASURE. The sprawl was never padding: a five-column table told to
   fill 2000px hands its leftover width to the two text columns, so a number ends
   up ~500px from the name it belongs to and the eye has to cross the screen to
   connect them. Capping the table lets columns sit at their natural width.
   Inside st.columns a table is already narrower than this, so the cap is a no-op
   there — it only bites in the full-width sections where the problem lives. */
table.ws-t{ width:100%; max-width:1080px; border-collapse:collapse; font-size:12.8px; }
/* B — when a table declares column widths, stop the browser negotiating them. */
table.ws-t.ws-fixed{ table-layout:fixed; max-width:1180px; }
table.ws-t.ws-fixed td{ overflow:hidden; text-overflow:ellipsis; }
/* a table that genuinely wants the whole pane (inside a column, or a board) */
table.ws-t.ws-wide{ max-width:none; }
table.ws-t th{ font-size:11px; font-weight:600;
  color:var(--mut2,var(--muted)); padding:0 8px 6px; border-bottom:1px solid var(--line); }
table.ws-t td{ padding:7px 8px; border-bottom:1px solid var(--line2); vertical-align:middle; }
table.ws-t tr:last-child td{ border-bottom:none; }
table.ws-t th:not(:first-child):not(:nth-child(2)),
table.ws-t td:not(:first-child):not(:nth-child(2)){ font-variant-numeric:tabular-nums; }
.ws-sl{ font-size:11px; font-weight:600; color:var(--mut2,var(--muted)); }
.ws-dim{ color:var(--muted); } .ws-fnt{ color:var(--mut2,var(--muted)); }
.ws-up{ color:var(--green); } .ws-dn{ color:var(--red); }
.ws-al{ display:flex; gap:9px; align-items:flex-start; font-size:12.5px; padding:8px 11px;
  border-radius:8px; margin-bottom:7px; line-height:1.45; }
/* the tone is the icon and a tint; the words stay the words' own colour */
.ws-ok{ background:var(--green-bg); } .ws-amb{ background:var(--amber-bg); } .ws-red{ background:var(--red-bg); }
.ws-al{ color:var(--ink); border:1px solid var(--line); }
.ws-ok > span{ color:var(--green); } .ws-amb > span{ color:var(--amber); } .ws-red > span{ color:var(--red); }
.ws-vs{ display:flex; align-items:center; justify-content:space-between; gap:14px;
  font-size:15px; margin-bottom:8px; }
.ws-mid{ font-size:11px; font-weight:600; color:var(--mut2,var(--muted)); }
.ws-wp{ position:relative; height:26px; border-radius:7px; overflow:hidden;
  background:var(--red-bg,#3a1d22); display:flex; align-items:center; }
.ws-wp>i{ position:absolute; left:0; top:0; bottom:0; background:var(--green-bg,#12312a);
  border-right:2px solid var(--green); }
.ws-wp span{ position:relative; font-size:11.5px; font-weight:600; padding:0 9px; }
.ws-verdict{ margin:10px 0 4px; padding:10px 13px; border-radius:9px; background:var(--panel);
  border:1px solid var(--line); border-left-width:4px; font-size:13px; max-width:1080px; }
.ws-verdict b{ }
.ws-bar{ height:7px; border-radius:4px; background:var(--panel2); overflow:hidden; }
.ws-bar>i{ display:block; height:100%; border-radius:4px; }

/* ---- pick predictor ---- */
.dr-predict{ background:#fff; border:1px solid var(--line); border-radius:10px; padding:8px 10px;
  margin-bottom:9px; }
.pp-row{ display:flex; align-items:center; gap:6px; padding:4px 4px; border-bottom:1px solid var(--line2);
  font-size:12px; border-left:4px solid var(--mut2); padding-left:7px; border-radius:0; margin-bottom:1px; }
.pp-row.pos-QB{ border-left-color:var(--qb);} .pp-row.pos-RB{ border-left-color:var(--rb);}
.pp-row.pos-WR{ border-left-color:var(--wr);} .pp-row.pos-TE{ border-left-color:var(--te);}
.pp-pk{ font-weight:600; color:var(--mut2); font-size:10px; min-width:26px; }
.pp-tm{ color:var(--muted); white-space:nowrap; overflow:hidden; text-overflow:ellipsis; max-width:80px; }
.pp-arrow{ color:var(--mut2); }
.pp-img{ width:20px; height:20px; border-radius:50%; object-fit:cover; background:var(--line2); }
.pp-pl{ font-weight:600; flex:1; white-space:nowrap; overflow:hidden; text-overflow:ellipsis; }
.pp-pos{ font-size:9px; font-weight:600; color:#fff; border-radius:3px; padding:1px 5px; }
.pp-pos.pos-QB{ background:var(--qb);} .pp-pos.pos-RB{ background:var(--rb);}
.pp-pos.pos-WR{ background:var(--wr);} .pp-pos.pos-TE{ background:var(--te);}
.dr-avail td.sv{ text-align:right; white-space:nowrap; }
.svbox{ display:inline-block; font-weight:600; font-size:11px; padding:3px 7px; border-radius:5px;
  min-width:36px; text-align:center; }

/* ---- player spotlight card (inspect) ---- */
.pcard{ background:#fff; border:1px solid var(--line); border-radius:11px; padding:11px 12px;
  margin:4px 0 10px; box-shadow:0 1px 3px rgba(0,0,0,.05); }
.pc-head{ display:flex; align-items:center; gap:11px; }
.pc-img{ width:52px; height:52px; border-radius:50%; object-fit:cover; background:#eef1f4;
  border:2px solid var(--line); }
.pc-name{ font-weight:600; font-size:16px; line-height:1.1; }
.pc-pos{ color:var(--muted); font-size:12px; font-weight:600; margin-top:1px; }
.pc-flag{ display:inline-block; font-size:11px; font-weight:600; margin-top:3px;
  padding:1px 7px; border-radius:20px; }
.pc-flag.ok{ background:#eaf7ef; color:#1c7a44; } .pc-flag.ques{ background:#fef6e7; color:#9a6b07; }
.pc-flag.out{ background:#fdecec; color:#b3261e; }
.pc-meta{ margin-top:8px; font-size:12px; color:var(--ink); font-weight:600; }
.pc-meta .pc-mlbl{ font-weight:600; color:var(--mut2); font-size:10px; }
.pc-bio{ font-size:11.5px; color:var(--muted); margin-top:2px; }
.pc-value{ display:flex; align-items:center; gap:7px; margin-top:9px; flex-wrap:wrap; }
.pc-vorp{ font-weight:600; font-size:13px; color:#fff; background:var(--green);
  padding:2px 9px; border-radius:6px; }
.pc-marg{ font-size:11px; font-weight:600; color:#7a4ddb; background:#f1ecfb;
  padding:1px 7px; border-radius:5px; }
.pc-proj{ font-size:11.5px; font-weight:600; color:var(--muted); }
.pc-verdict{ font-size:10.5px; font-weight:600; padding:2px 8px; border-radius:20px; margin-left:auto; }
.pc-verdict.grab{ background:#fdecec; color:#b3261e; } .pc-verdict.lean{ background:#fff4e5; color:#b3650a; }
.pc-verdict.wait{ background:#eaf2fd; color:#1457b0; } .pc-verdict.ok{ background:#eef1f4; color:#55606b; }
.pc-syns{ display:flex; flex-wrap:wrap; gap:5px; margin-top:8px; }
.pc-syn{ font-size:10.5px; font-weight:600; background:#f0ecfb; color:#5b34c7;
  padding:2px 8px; border-radius:6px; }
.pc-drop{ color:#b3232a; font-weight:600; }
.pc-surv{ margin-top:9px; font-size:12px; font-weight:600; color:var(--muted);
  display:flex; align-items:center; gap:7px; flex-wrap:wrap; }
.pc-pts{ margin-top:9px; font-size:12.5px; } .pc-pts b{ color:var(--green); }
.pc-grid{ display:grid; grid-template-columns:repeat(3,1fr); gap:6px; margin-top:7px; }
.pc-stat{ background:#f7f9fb; border:1px solid var(--line); border-radius:7px; padding:5px 4px;
  text-align:center; }
.pc-v{ display:block; font-weight:600; font-size:14px; } .pc-k{ display:block; font-size:9.5px;
  color:var(--mut2); }
.pc-nostat{ margin-top:8px; font-size:12px; color:var(--mut2); font-style:italic; }
.pc-syn.sos-easy{ background:#eaf7ef; color:#1c7a44; } .pc-syn.sos-hard{ background:#fdecec; color:#b3261e; }
.pc-syn.sos-avg{ background:#eef1f4; color:#55606b; }
.pc-opp{ display:flex; flex-wrap:wrap; gap:5px; margin-top:8px; }
.pc-ochip{ font-size:10.5px; font-weight:600; color:var(--muted); background:#f1f5f9;
  border:1px solid var(--line); border-radius:6px; padding:2px 7px; }
.pc-ochip b{ color:var(--ink); font-weight:600; }
.pc-bb{ display:flex; flex-wrap:wrap; align-items:center; gap:6px; margin-top:8px; font-size:11px; }
.pc-fc{ color:var(--muted); font-weight:600; } .pc-fc b{ color:var(--ink); }
.pc-boom{ font-weight:600; color:#1c7a44; background:#eaf7ef; padding:1px 7px; border-radius:5px; }
.pc-bust{ font-weight:600; color:#b3261e; background:#fdecec; padding:1px 7px; border-radius:5px; }
/* ---- compact spotlight: a horizontal banner that sits ABOVE the board/list ---- */
.pcard.compact{ display:flex; flex-wrap:wrap; align-items:center; gap:6px 14px;
  padding:8px 13px; margin:0 0 9px; }
.pcard.compact .pc-head{ flex:0 0 auto; gap:9px; }
.pcard.compact .pc-img{ width:42px; height:42px; border-width:1.5px; }
.pcard.compact .pc-name{ font-size:15px; }
.pcard.compact .pc-pos{ margin-top:0; }
.pcard.compact .pc-flag{ margin-top:2px; }
.pcard.compact .pc-value{ margin-top:0; }
.pcard.compact .pc-meta{ margin-top:0; font-size:11.5px; }
.pcard.compact .pc-surv{ margin-top:0; font-size:11.5px; }
.pcard.compact .pc-syns{ margin-top:0; }
.pcard.compact .pc-bio{ display:none; }               /* drop verbose bio when compact */
/* Keep the compact card a true banner: drop the bulky last-season blocks (deep
   stat grid, opportunity chips, boom/bust) — the season points stay as a one-liner.
   Full stats live in the player's spotlight elsewhere; this is the on-the-clock card. */
.pcard.compact .pc-grid,
.pcard.compact .pc-opp,
.pcard.compact .pc-bb,
.pcard.compact .pc-nostat{ display:none; }
.pcard.compact .pc-pts{ margin-top:0; font-size:11.5px; }
.pcard.compact .pc-verdict{ margin-left:0; }

/* ---- steals & traps ---- */
.st-wrap{ display:grid; grid-template-columns:1fr 1fr; gap:8px; }
.st-head{ font-size:10.5px; font-weight:600; margin-bottom:4px; }
.st-head small{ display:block; font-weight:600; color:var(--mut2); }
.st-head.steal{ color:#1c7a44; } .st-head.trap{ color:#b3261e; }
.st-row{ display:flex; align-items:center; gap:6px; padding:3px 4px; border-radius:6px; font-size:11.5px; }
.st-row.steal{ background:#f0faf3; } .st-row.trap{ background:#fdf1f1; }
.st-img{ width:20px; height:20px; border-radius:50%; object-fit:cover; }
.st-nm{ flex:1; font-weight:600; line-height:1.05; white-space:nowrap; overflow:hidden; text-overflow:ellipsis; }
.st-nm small{ display:block; font-weight:600; color:var(--mut2); font-size:9.5px; }
.st-gap{ font-weight:600; } .st-gap.steal{ color:#1c7a44; } .st-gap.trap{ color:#b3261e; }
.st-none{ color:var(--mut2); font-size:11px; padding:3px; }
.st-head{ cursor:help; }
/* clickable steal/trap rows */
[class*="_steals"] .stButton, [class*="_traps"] .stButton{ margin:0; }
[class*="_steals"] .stButton button, [class*="_traps"] .stButton button{
  width:100%; text-align:left; justify-content:flex-start; padding:4px 8px; min-height:30px;
  font-size:11px; font-weight:600; border-radius:6px; line-height:1.15; margin:2px 0;
  white-space:normal; border:1px solid var(--line); }
[class*="_steals"] .stButton button{ background:#f0faf3; color:#15663a; border-left:3px solid #1c8a4d; }
[class*="_steals"] .stButton button:hover{ background:#e2f5e9; border-color:#1c8a4d; }
[class*="_traps"] .stButton button{ background:#fdf1f1; color:#9a2820; border-left:3px solid #b3261e; }
[class*="_traps"] .stButton button:hover{ background:#fbe4e4; border-color:#b3261e; }
/* clickable pick-predictor rows (headshot ::before injected per row) */
[class*="_pp_"] .stButton{ margin:0; }
[class*="_pp_"] .stButton button{ width:100%; text-align:left; justify-content:flex-start;
  position:relative; padding:5px 8px 5px 34px; min-height:32px; font-size:11px; font-weight:600;
  line-height:1.15; margin:2px 0; border:1px solid var(--line); border-left-width:4px;
  border-radius:7px; background:#fff; color:var(--ink); white-space:normal; }
[class*="_pp_"] .stButton button::before{ content:""; position:absolute; left:7px; top:50%;
  transform:translateY(-50%); width:22px; height:22px; border-radius:50%;
  background:#eef1f5 center/cover no-repeat; border:1px solid var(--line); }
[class*="_pp_"] .stButton button:hover{ box-shadow:0 2px 8px rgba(0,0,0,.10); }
[class*="_pp_QB"] .stButton button{ border-left-color:var(--qb); }
[class*="_pp_RB"] .stButton button{ border-left-color:var(--rb); }
[class*="_pp_WR"] .stButton button{ border-left-color:var(--wr); }
[class*="_pp_TE"] .stButton button{ border-left-color:var(--te); }
/* force left-aligned labels inside every custom clickable row (Streamlit centers
   button text by default; keep its inner markdown/p left no matter the wrapper) */
[class*="_steals"] .stButton button, [class*="_traps"] .stButton button,
[class*="_pp_"] .stButton button{ text-align:left !important; justify-content:flex-start !important; }
[class*="_steals"] .stButton button *, [class*="_traps"] .stButton button *,
[class*="_pp_"] .stButton button *{ text-align:left !important; justify-content:flex-start !important; }

/* ---- queue ★ toggle beside each best-available row ---- */
[class*="_qstar_"] .stButton{ margin:0; }
[class*="_qstar_"] .stButton button{ border:none !important; background:transparent !important;
  box-shadow:none !important; padding:0 !important; min-height:42px; min-width:0;
  font-size:20px; line-height:1; color:#e0a106; }
[class*="_qstar_"] .stButton button:hover{ background:transparent !important; color:#b87f00; }
[class*="_qstar_"] .stButton button:focus,[class*="_qstar_"] .stButton button:active{
  box-shadow:none !important; background:transparent !important; }

/* ---- opponent scouting cards (built from real draft history) ---- */
.dr-scout{ display:flex; flex-direction:column; gap:8px; }
.sc-card{ background:#fff; border:1px solid var(--line); border-left:4px solid #94a3b8;
  border-radius:9px; padding:9px 12px; box-shadow:var(--shadow); }
.sc-card.clk{ box-shadow:0 0 0 2px var(--blue), var(--shadow); }
.sc-head{ display:flex; align-items:center; justify-content:space-between; gap:8px; }
.sc-nm{ font-weight:600; font-size:13px; color:var(--ink); }
.sc-arch{ font-size:10px; font-weight:600; padding:2px 8px;
  border-radius:11px; white-space:nowrap; }
.sc-pred{ display:flex; align-items:center; gap:7px; margin:5px 0 3px; }
.sc-pbar{ flex:1; height:5px; border-radius:3px; background:var(--line2); overflow:hidden; }
.sc-pbar>span{ display:block; height:100%; border-radius:3px; }
.sc-plabel{ font-size:9.5px; font-weight:600; color:var(--mut2); white-space:nowrap; }
.sc-tend{ margin:4px 0 0; padding-left:16px; }
.sc-tend li{ font-size:11.5px; color:var(--ink); margin:2px 0; line-height:1.3; }
.sc-target{ margin-top:6px; font-size:11px; font-weight:600; color:var(--muted);
  border-top:1px dashed var(--line); padding-top:5px; }
.sc-target b{ color:var(--blue); }
.sc-thin,.sc-empty{ font-size:11px; color:var(--mut2); font-style:italic; }

/* ---- rankings list: no height of its own — the outer panel (dr_panel_board,
   height:calc(100vh - 800px)) is the ONLY scroll region. A second independent
   max-height here used to be shorter than the outer panel and leave a dead gap
   below the list; letting it size to content and scroll with the panel fixes that. */
[class*="_ranklist"]{ overflow-x:hidden; padding-right:4px; margin-top:2px; }

/* ---- live 'Picks' rail (FantasyPros-style) — same reasoning: no independent
   height/scroll, the outer dr_panel_intel panel handles it alone. ---- */
.dr-picks{ display:flex; flex-direction:column; gap:5px; padding-right:3px; margin-bottom:8px; }
.pf-head{ font-size:12px; font-weight:600; color:var(--ink); padding:3px 2px 6px;
  position:sticky; top:0; background:var(--panel); z-index:2; }
.pf-head b{ color:var(--blue); }
.pf-rd{ font-size:9px; font-weight:600;
  color:var(--mut2); text-align:center; margin:7px 0 0; }
.pf-card{ background:#fff; border:1px solid var(--line); border-radius:9px; padding:6px 10px; }
.pf-card.me{ border-color:var(--blue); background:#f4f8ff; }
.pf-card.cur{ box-shadow:0 0 0 2px var(--blue); }
.pf-card.yours{ background:var(--blue); border:none; box-shadow:0 3px 10px rgba(31,78,155,.3); }
.pf-l{ display:flex; align-items:center; gap:7px; }
.pf-pk{ font-size:10px; font-weight:600; color:var(--mut2); min-width:30px; }
.pf-mgr{ font-size:11px; font-weight:600; color:var(--muted); white-space:nowrap;
  overflow:hidden; text-overflow:ellipsis; }
.pf-player{ display:flex; align-items:center; gap:7px; margin-top:3px; }
.pf-img{ width:26px; height:26px; border-radius:6px; object-fit:cover; background:var(--line2); }
.pf-nm{ font-weight:600; font-size:12.5px; color:var(--ink); flex:1; white-space:nowrap;
  overflow:hidden; text-overflow:ellipsis; }
.pf-meta{ font-size:10px; font-weight:600; color:var(--mut2); white-space:nowrap; }
.pf-pos{ color:#fff; font-size:9px; font-weight:600; border-radius:3px; padding:0 4px; margin-right:3px; }
.pf-pos.pos-QB{ background:var(--qb);} .pf-pos.pos-RB{ background:var(--rb);}
.pf-pos.pos-WR{ background:var(--wr);} .pf-pos.pos-TE{ background:var(--te);}
.pf-needs{ margin-top:4px; display:flex; align-items:center; gap:3px; flex-wrap:wrap; }
.pf-needl{ font-size:10px; color:var(--mut2); margin-right:2px; }
.pf-needl.set{ color:var(--green); font-weight:600; }
.pf-need{ color:#fff; font-size:9px; font-weight:600; border-radius:9px; padding:1px 6px; }
.pf-need.pos-QB{ background:var(--qb);} .pf-need.pos-RB{ background:var(--rb);}
.pf-need.pos-WR{ background:var(--wr);} .pf-need.pos-TE{ background:var(--te);}
.pf-yours{ font-size:14px; font-weight:600; color:#fff; margin-top:2px; }
.pf-pred .pf-likely{ font-size:8px; font-weight:600;
  color:var(--mut2); border:1px solid var(--line); border-radius:8px; padding:0 5px; margin-left:auto; }
.pf-pred .pf-snipe{ font-size:8px; font-weight:600;
  color:#fff; background:var(--red); border-radius:8px; padding:1px 6px; margin-left:auto; }
.pf-card .pf-pred.pf-warn{ background:#fdecec; border-radius:6px; padding:3px 5px; margin-top:3px; }

/* ---- one-line draft-strategy bar atop Suggestions ---- */
.dr-strategy{ display:flex; align-items:center; gap:8px; background:#fff8e6;
  border:1px solid #f3d98a; border-radius:9px; padding:7px 11px; margin:2px 0 9px;
  font-size:12.5px; color:#7a5b14; }
.dr-strategy b{ color:#5a430d; }
.ds-tag{ font-size:9px; font-weight:600;
  color:#fff; background:#e0a106; border-radius:6px; padding:2px 7px; flex:none; }

/* ---- 'beat the room' read in the spotlight ---- */
.dr-room{ font-size:11.5px; border-radius:7px; padding:6px 10px; margin:8px 0 2px;
  border:1px solid var(--line); }
.dr-room.grab{ background:#fdecec; border-color:#f3c4c4; color:#9a2820; }
.dr-room.lean{ background:#fff6e8; border-color:#f3dcb0; color:#8a5a12; }
.dr-room.wait{ background:#eef6f0; border-color:#cfe6d6; color:#1c6b3f; }

/* ---- Coach AI (outlook + Q&A) ---- */
.dr-ai{ font-size:12.5px; line-height:1.5; color:#27303b; background:#f3f7fc;
  border:1px solid #d9e4f0; border-left:3px solid #6c8fd6; border-radius:7px;
  padding:8px 11px; margin:2px 0 8px; }
.dr-ai-q{ font-size:12px; color:#3a4150; margin:5px 0 1px; }
.dr-ai-a{ font-size:12.5px; line-height:1.5; color:#27303b; background:#f6f8fa;
  border:1px solid #e2e8ef; border-radius:7px; padding:7px 10px; margin:1px 0 6px; }

/* ---- on-the-clock run banner + act-now list + waiver buzz ---- */
.dr-runban{ font-size:12.5px; font-weight:500; border-radius:8px; padding:7px 11px;
  margin:2px 0 9px; border:1px solid #f3c4b0; background:#fdeee6; color:#8a3d1c; }
.dr-runban.grab{ background:#fdecec; border-color:#f0b3b3; color:#9a2820; }
.dr-actnow,.dr-buzzlist{ border:1px solid var(--line); border-radius:9px;
  padding:7px 9px; margin:6px 0; background:#fff; }
.an-h,.bz-h{ font-size:11px; font-weight:600; color:#5a6470; margin:0 0 5px; }
.an-row,.bz-row{ display:flex; align-items:center; gap:6px; padding:3px 2px;
  border-top:1px solid #f0f2f5; font-size:12px; }
.an-row:first-of-type,.bz-row:first-of-type{ border-top:none; }
.an-img,.bz-img{ width:22px; height:16px; border-radius:3px; object-fit:cover; }
.an-rk{ font-weight:600; color:#6a7480; font-size:11px; min-width:26px; }
.an-nm,.bz-nm{ font-weight:600; color:#222; }
.an-tm,.bz-tm{ color:#8a929c; font-size:11px; }
.an-sv{ margin-left:auto; font-weight:600; color:#b14a2a; font-size:11.5px; }
.bz-ct{ margin-left:auto; font-weight:600; color:#c2410c; font-size:11.5px; }
.an-row.pos-QB,.bz-row.pos-QB{ box-shadow:inset 3px 0 0 -1px #e0556a; padding-left:6px; }
.an-row.pos-RB,.bz-row.pos-RB{ box-shadow:inset 3px 0 0 -1px #36a26b; padding-left:6px; }
.an-row.pos-WR,.bz-row.pos-WR{ box-shadow:inset 3px 0 0 -1px #4a7fd6; padding-left:6px; }
.an-row.pos-TE,.bz-row.pos-TE{ box-shadow:inset 3px 0 0 -1px #d98a2b; padding-left:6px; }
.dr-buzz{ display:inline-block; font-size:11px; font-weight:600; border-radius:6px;
  padding:2px 7px; margin:6px 0 2px; border:1px solid #f3d2b0; }
.dr-buzz.up{ background:#fff2e6; color:#c2410c; border-color:#f3cda3; }
.dr-buzz.down{ background:#eef3f8; color:#436389; border-color:#cdd9e6; }

/* ---- rookie reach (league-history boost readout) ---- */
.dr-rookhist{ border:1px solid var(--line); border-radius:9px; padding:7px 9px;
  margin:6px 0; background:#fbf7ff; }
.rh-h{ font-size:11px; font-weight:600; color:#6b4a8a; margin:0 0 5px; }
.rh-row{ display:flex; align-items:center; gap:6px; padding:3px 2px;
  border-top:1px solid #efe7f6; font-size:12px; }
.rh-row:first-of-type{ border-top:none; }
.rh-img{ width:22px; height:16px; border-radius:3px; object-fit:cover; }
.rh-nm{ font-weight:600; color:#222; }
.rh-tm{ color:#8a929c; font-size:11px; }
.rh-adp{ margin-left:auto; color:#8a929c; font-size:11px; }
.rh-arrow{ color:#b9a0d6; }
.rh-slot{ font-weight:600; color:#6b4a8a; font-size:11.5px; }
.rh-up{ background:#efe2fb; color:#6b3fa0; border-radius:5px; padding:1px 5px;
  font-size:10.5px; font-weight:600; }
.rh-flat{ color:#9aa4b0; font-size:11px; }
.rh-foot{ font-size:10.5px; color:#8a7da0; margin-top:5px; }
.rh-row.pos-QB{ box-shadow:inset 3px 0 0 -1px #e0556a; padding-left:6px; }
.rh-row.pos-RB{ box-shadow:inset 3px 0 0 -1px #36a26b; padding-left:6px; }
.rh-row.pos-WR{ box-shadow:inset 3px 0 0 -1px #4a7fd6; padding-left:6px; }
.rh-row.pos-TE{ box-shadow:inset 3px 0 0 -1px #d98a2b; padding-left:6px; }

/* ---- always-visible roster-needs tray ---- */
.dr-needs{ display:flex; align-items:center; gap:5px; flex-wrap:wrap; margin:0 0 8px;
  padding:5px 8px; background:#f6f8fb; border:1px solid var(--line); border-radius:8px; }
.ns-h{ font-size:11px; font-weight:600; color:#5a6470; margin-right:3px; }
.ns-chip{ font-size:11px; font-weight:600; border-radius:5px; padding:2px 7px;
  border:1px solid transparent; }
.ns-fill{ background:#eef1f4; color:#9aa3ad; border-color:#e2e6ea; }
.ns-open{ background:#fff4e6; color:#b5631a; border-color:#f1cfa1; }
.ns-open.ns-QB{ background:#fdeef0; color:#b1364a; border-color:#f3c4cc; }
.ns-open.ns-RB{ background:#eaf6ef; color:#1f7d4d; border-color:#c2e4ce; }
.ns-open.ns-WR{ background:#eaf1fb; color:#2d5fa8; border-color:#c2d6f0; }
.ns-open.ns-TE{ background:#fbf2e6; color:#9a6312; border-color:#eed7b0; }

/* ---- inline stack / handcuff badge on board + suggestion rows ---- */
.stk-badge{ font-size:11px; }

/* ---- roster-construction path ---- */
.dr-plan{ background:#fff; border:1px solid var(--line); border-radius:9px; padding:8px 11px;
  margin-bottom:10px; box-shadow:var(--shadow); }
.pl-h{ font-size:9.5px; font-weight:600;
  color:var(--mut2); margin-bottom:5px; }
.pl-row{ display:flex; align-items:center; flex-wrap:wrap; gap:3px; }
.pl-step{ display:inline-flex; align-items:center; gap:5px; }
.pl-pos{ font-size:10px; font-weight:600; padding:2px 7px; border-radius:10px; }
.pl-nm{ font-size:11px; font-weight:600; color:var(--ink); }
.pl-arrow{ color:var(--mut2); font-weight:600; margin:0 2px; }

/* ---- post-draft grade ---- */
.dr-grade{ display:flex; align-items:center; gap:14px; background:#fff; border:1px solid var(--line);
  border-radius:11px; padding:12px 16px; margin-bottom:12px; box-shadow:var(--shadow-lg); }
.g-badge{ font-size:30px; font-weight:600; color:#fff; width:58px; height:58px; border-radius:12px;
  display:flex; align-items:center; justify-content:center; flex:none; }
.g-top{ font-weight:600; font-size:13px; color:var(--ink); margin-bottom:5px; }
.g-pcs{ display:flex; gap:5px; flex-wrap:wrap; }
.g-pc{ font-size:11px; font-weight:600; padding:2px 8px; border-radius:7px; }
.g-pc.g-ok{ background:#e6f6ec; color:#15663a; }
.g-pc.g-low{ background:#fdecec; color:#9a2820; }
.g-best{ font-size:11px; color:var(--muted); margin-top:5px; }

/* ---- quick-draft button beside each best-available row (List view) ---- */
[class*="_qdraft_"] .stButton{ margin:0; }
[class*="_qdraft_"] .stButton button{ width:100%; min-height:42px; padding:0 4px;
  border-radius:7px; border:none;
  background:#1b854a; color:#fff;
  font-size:10px; font-weight:600;
  box-shadow:0 1px 2px rgba(27,133,74,.32);
  transition:filter .12s ease, transform .12s ease, box-shadow .12s ease; }
[class*="_qdraft_"] .stButton button:hover{ filter:brightness(1.06); transform:translateY(-1px);
  box-shadow:0 3px 9px rgba(27,133,74,.42); }
[class*="_qdraft_"] .stButton button:active{ transform:translateY(0); }
/* force white label — Streamlit's inner <p> can carry its own (dark) text colour
   that wins over the button's `color`, so set it explicitly on the descendants */
[class*="_qdraft_"] .stButton button,
[class*="_qdraft_"] .stButton button *{ color:#fff !important; }
[class*="_qdraft_"] .stButton button *{ justify-content:center !important; }

/* drafted players left in the queue: struck through + dimmed */
[class*="_brow_"] .stButton button:disabled{ text-decoration:line-through;
  opacity:.5; filter:grayscale(.4); }

/* ---- clickable queue rows (open the player's card) + remove ✕ ---- */
[class*="_qrow_"] .stButton{ margin:0; }
[class*="_qrow_"] .stButton button{ width:100%; text-align:left !important;
  justify-content:flex-start !important; padding:5px 10px; min-height:30px; font-size:11.5px;
  font-weight:600; border-radius:7px; border:1px solid var(--line); background:#fff;
  color:var(--ink); margin:2px 0; }
[class*="_qrow_"] .stButton button *{ text-align:left !important; justify-content:flex-start !important; }
[class*="_qrow_"] .stButton button:hover{ border-color:var(--blue); background:#f4f8fd; }
[class*="_qrow_"] .stButton button:disabled{ color:var(--mut2); text-decoration:line-through;
  background:var(--panel2); border-style:dashed; }
[class*="_qx_"] .stButton{ margin:0; }
[class*="_qx_"] .stButton button{ border:none !important; background:transparent !important;
  color:var(--mut2); padding:0 !important; min-height:34px; font-size:13px; box-shadow:none !important; }
[class*="_qx_"] .stButton button:hover{ color:var(--red); background:transparent !important; }
/* the queue's add-box is search-only — hide its selected chips (the rows are the
   queue display), so a player isn't shown twice */
[class*="_q_ms"] [data-baseweb="tag"]{ display:none !important; }

/* ---- drafted players kept in the list (Show-drafted mode), struck through ---- */
.brow-drafted{ display:flex; align-items:center; gap:9px; padding:6px 12px; margin:2px 0;
  border:1px dashed var(--line); border-radius:7px; background:var(--panel2); opacity:.58; }
.brow-drafted .bd-img{ width:24px; height:24px; border-radius:50%; object-fit:cover;
  filter:grayscale(1); border:1px solid var(--line); }
.brow-drafted .bd-nm{ flex:1; font-size:12px; font-weight:600; text-decoration:line-through;
  color:var(--muted); white-space:nowrap; overflow:hidden; text-overflow:ellipsis; }
.brow-drafted .bd-tag{ font-size:8.5px; font-weight:600; color:var(--mut2);
  background:var(--line2); padding:2px 6px; border-radius:4px; }
.dr-avail tr.drafted{ opacity:.55; }
.dr-avail tr.drafted b{ text-decoration:line-through; color:var(--muted); }
.dr-avail tr.drafted img{ filter:grayscale(1); }
.dr-avail .drafted-tag{ font-size:8px; font-weight:600; color:var(--mut2); background:var(--line2);
  padding:1px 5px; border-radius:3px; margin-left:6px; }
.cs-row.drafted{ opacity:.5; }
.cs-row.drafted .cs-nm{ text-decoration:line-through; }
.lm-track{ flex:1; max-width:46px; height:7px; background:var(--line2); border-radius:4px;
  overflow:hidden; margin-left:auto; }
.lm-track i{ display:block; height:100%; }
.lm-wrap{ display:flex; align-items:center; gap:5px; justify-content:flex-end; font-size:12px; }

/* ---- Juice's Value rows: grid layout (name + ADP/ECR/Δ/LANDMINE), same trick as
   the Suggestions rows so a real ☆ button can sit beside each row. ---- */
:root{ --jc-cols:26px minmax(0,1fr) 40px 40px 46px 88px; }
.jc-colhead{ display:grid; grid-template-columns:var(--jc-cols); align-items:center; gap:8px;
  padding:4px 6px 6px; color:var(--mut2); font-size:9.5px; font-weight:600; border-bottom:1px solid var(--line2); margin-bottom:2px; }
.jc-colhead .c{ text-align:center; } .jc-colhead .r{ text-align:right; }
.jc-row{ display:grid; grid-template-columns:var(--jc-cols); align-items:center; gap:8px;
  padding:5px 6px; border-radius:8px; }
.jc-row:hover{ background:var(--panel2); }
.jc-row .c{ text-align:center; font-weight:600; font-size:12.5px; font-variant-numeric:tabular-nums; }
.jc-row .r{ text-align:right; }
.jc-rk{ text-align:center; color:var(--mut2); font-weight:600; font-size:12px; }
.jc-who{ display:flex; align-items:center; gap:8px; min-width:0; }
.jc-nm-wrap{ min-width:0; }
.jc-nm{ font-weight:600; font-size:13px; white-space:nowrap; overflow:hidden; text-overflow:ellipsis; }
.jc-row .pp{ font-size:10px; color:var(--mut2); }
.jc-row.drafted{ opacity:.5; }
.jc-row.drafted .jc-nm{ text-decoration:line-through; }

/* ---- league board (opponent rosters/needs) ---- */
.lb{ display:flex; flex-direction:column; gap:3px; }
.lb-row{ display:flex; align-items:center; gap:6px; font-size:11px; padding:2px 5px; border-radius:6px; }
.lb-row.me{ background:#f3f9f5; font-weight:600; } .lb-row.clk{ box-shadow:inset 0 0 0 1.5px var(--blue); }
.lb-nm{ width:84px; white-space:nowrap; overflow:hidden; text-overflow:ellipsis; }
.lb-chips{ display:flex; gap:3px; }
.lb-pc{ font-size:9.5px; font-weight:600; background:#eef1f4; color:var(--mut2); padding:1px 5px; border-radius:4px; }
.lb-pc.lb-low{ background:#fdecec; color:#b3261e; }
.lb-need{ margin-left:auto; font-size:10px; color:var(--mut2); font-weight:600; }

/* ---- post-draft recap ---- */
.recap{ background:#fff; border:1px solid var(--line); border-radius:11px; padding:13px; margin:6px 0; }
.rc-top{ display:flex; align-items:center; gap:13px; }
.rc-grade{ font-size:30px; font-weight:600; width:54px; height:54px; border-radius:12px;
  display:flex; align-items:center; justify-content:center; color:#fff; }
.rc-grade.gA{ background:#1c8a4d; } .rc-grade.gB{ background:#1f6fd6; }
.rc-grade.gC{ background:#b3650a; } .rc-grade.gD{ background:#b3232a; }
.rc-rank{ font-size:14px; } .rc-pts{ font-size:12px; color:var(--muted); margin-top:2px; }
.rc-line{ font-size:12px; margin-top:8px; } .rc-line b{ color:var(--ink); }

/* ---- roster strength ---- */
.rs{ display:flex; flex-direction:column; gap:3px; margin-bottom:16px; }
.rs-row{ display:flex; align-items:center; gap:7px; font-size:12px; padding:2px 4px; border-radius:6px; }
.rs-row.me{ background:#f3f9f5; font-weight:600; }
.rs-rk{ width:14px; color:var(--mut2); font-weight:600; text-align:center; }
.rs-nm{ width:96px; white-space:nowrap; overflow:hidden; text-overflow:ellipsis; }
.rs-bar{ flex:1; height:8px; background:var(--line2); border-radius:5px; overflow:hidden; }
.rs-bar i{ display:block; height:100%; background:var(--blue); }
.rs-row.me .rs-bar i{ background:var(--green); }
.rs-val{ width:32px; text-align:right; color:var(--mut2); font-weight:600; }

/* ---- best-available TABLE (FantasyPros-style) ---- */
table.dr-avail{ width:100%; border-collapse:collapse; }
table.dr-avail td{ padding:6px 10px; border-bottom:1px solid var(--line2); font-size:13px; }
table.dr-avail td.r{ color:var(--mut2); width:30px; text-align:center; font-weight:600; }
table.dr-avail td.a{ text-align:right; color:var(--ink); white-space:nowrap; font-weight:600; }
.dr-avail .tierband td{ background:var(--blue); color:#fff; font-weight:600; font-size:11px; padding:5px 10px; }
.dr-avail tr.rec td{ background:#fbfdff; box-shadow:inset 3px 0 0 var(--blue); }
.dr-avail .recbadge{ background:var(--blue); color:#fff; font-size:9px; padding:1px 6px;
  border-radius:4px; font-weight:600; margin-left:6px; }
.dr-avail .pp{ font-size:10px; color:var(--mut2); }

/* position chips + value badges (Draft Sharks intel) */
.posrank{ display:inline-block; font-weight:600; font-size:10px; color:#fff; border-radius:4px;
  padding:1px 6px; margin-right:5px; vertical-align:middle; }
.posrank.QB,.cheat-head.QB{ background:var(--qb);} .posrank.RB,.cheat-head.RB{ background:var(--rb);}
.posrank.WR,.cheat-head.WR{ background:var(--wr);} .posrank.TE,.cheat-head.TE{ background:var(--te);}
.posrank.K{ background:var(--k);} .posrank.DST,.posrank.D{ background:var(--dst);}
.vchip{ font-size:9px; font-weight:600; padding:2px 6px; border-radius:5px; margin-left:6px; }
.vchip.value{ background:#e6f6ec; color:var(--green); }
.vchip.reach{ background:#fdecec; color:var(--red); }
.hs{ width:28px; height:28px; border-radius:50%; object-fit:cover; background:var(--line2);
  vertical-align:middle; margin-right:7px; }

/* FantasyPros-style clickable row (markdown half; Draft button is a real widget) */
.fp-row{ display:flex; align-items:center; gap:4px; }
.fp-row img.hs{ margin-right:5px; }
.fp-row .nm{ font-weight:600; }
.fp-row .pb{ color:#fff; font-size:9px; font-weight:600; border-radius:3px; padding:1px 5px; margin:0 5px; }
.fp-row .pb.QB{ background:var(--qb);} .fp-row .pb.RB{ background:var(--rb);}
.fp-row .pb.WR{ background:var(--wr);} .fp-row .pb.TE{ background:var(--te);}
.fp-row .pb.K{ background:var(--k);} .fp-row .pb.DST{ background:var(--dst);}
.fp-row .tm{ color:var(--mut2); font-size:11px; }
.fp-row .sp{ flex:1; }
.fp-row .by{ color:var(--mut2); font-size:10px; margin-right:8px; }
.fp-row .adp{ font-weight:600; width:34px; text-align:right; }
.fp-row .adp small{ color:var(--mut2); font-weight:600; font-size:9px; }
.fp-star{ color:var(--amber); font-weight:600; margin-right:3px; }

/* ---- by-position cheat sheet ---- */
.dr-cheat{ display:grid; grid-template-columns:repeat(4,1fr); gap:10px; }
.cheat-col{ border:1px solid var(--line); border-radius:9px; background:#fff; overflow:hidden; }
.cheat-head{ font-weight:600; color:#fff; text-align:center; padding:5px; font-size:12px; border-radius:7px; margin-bottom:2px; }
/* slim tier divider for the narrow by-position columns */
.ptier-mini{ font-weight:600; font-size:9.5px; color:var(--mut2); padding:5px 2px 2px; margin-top:2px;
  border-top:1px solid var(--line2); }
.ptier-mini:first-child{ border-top:none; padding-top:1px; }
.cheat-row{ display:flex; align-items:center; gap:6px; padding:5px 8px; font-size:12px;
  border-bottom:1px solid var(--line2); }
.cheat-row .chs{ width:22px; height:22px; border-radius:50%; object-fit:cover; background:var(--line2); }
.cheat-row .cn{ font-weight:600; flex:1; white-space:nowrap; overflow:hidden; text-overflow:ellipsis; }
.cheat-row .ca{ color:var(--mut2); font-size:10px; white-space:nowrap; }
.ptier{ font-weight:600; font-size:10px; padding:4px 9px; margin:11px 0 4px;
  border-radius:0 6px 6px 0; }

/* ---- pick queue ---- */
.dr-queue{ display:flex; flex-direction:column; gap:3px; }
.q-row{ display:flex; align-items:center; gap:6px; font-size:12.5px; padding:3px 8px;
  border:1px solid var(--line); border-radius:7px; background:#fff; }
.q-row.gone{ opacity:.45; text-decoration:line-through; }
.q-row .qn{ font-weight:600; flex:1; white-space:nowrap; overflow:hidden; text-overflow:ellipsis; }
.q-row .qp{ font-size:10px; color:var(--mut2); }

/* ---- draft board grid ---- */
.dr-grid{ display:grid; gap:2px; min-width:0; width:100%; }
/* compact color-coded player cards — sized to fit the whole board in the column */
.dr-cell{ position:relative; min-height:50px; padding:4px 6px 16px; border-radius:7px;
  background:#fff; border:1px solid rgba(0,0,0,.05); overflow:hidden; }
.dr-cell .pk{ position:absolute; top:3px; right:5px; font-size:8.5px; font-weight:600;
  color:#27384c; opacity:.7; }
.dr-cell .c-name{ display:flex; flex-direction:column; line-height:1.02; max-width:100%;
  padding-right:14px; }
.dr-cell .c-name span{ font-weight:600; font-size:11px; color:#15212e; white-space:nowrap;
  overflow:hidden; text-overflow:ellipsis; }
.dr-cell .c-img{ display:none; }
/* roomy (≤8-team) boards keep a small headshot */
.dr-grid.wide .dr-cell{ min-height:58px; }
.dr-grid.wide .dr-cell .c-img{ display:block; position:absolute; right:5px; bottom:14px;
  width:26px; height:26px; border-radius:6px; object-fit:cover; object-position:top center;
  background:rgba(0,0,0,.06); }
.dr-grid.wide .dr-cell .c-name{ padding-right:30px; }
.dr-grid.wide .dr-cell.empty,.dr-grid.wide .dr-cell.onclk{ min-height:58px; }
.dr-cell .c-meta{ position:absolute; left:6px; bottom:3px; font-size:8.5px; font-weight:600; color:#33465b; white-space:nowrap; }
/* position tints — RB blue, WR green, TE pink, QB purple, K/DST grey */
.dr-cell.pos-RB{ background:#c6e6f8; } .dr-cell.pos-WR{ background:#c8edcc; }
.dr-cell.pos-TE{ background:#f8ccd6; } .dr-cell.pos-QB{ background:#ddd2f3; }
.dr-cell.pos-K{ background:#e2e6ec; } .dr-cell.pos-DST,.dr-cell.pos-D{ background:#e2e6ec; }
.dr-cell.me{ outline:2px solid var(--blue); outline-offset:-2px; }
/* traded pick: accent left bar + a small "⇄ new owner" chip (bottom-right) */
.dr-cell.traded{ box-shadow:inset 3px 0 0 var(--amber); }
.dr-trade{ position:absolute; right:5px; bottom:3px; max-width:calc(100% - 12px);
  overflow:hidden; text-overflow:ellipsis; white-space:nowrap; font-size:8px;
  font-weight:600; color:#fff; background:var(--amber);
  border-radius:4px; padding:0 3px; }
.dr-cell.empty .dr-trade{ bottom:auto; top:50%; right:50%; transform:translate(50%,-50%);
  background:transparent; color:var(--amber); font-size:9px; }
.dr-cell.onclk .dr-trade{ color:#fff; background:rgba(0,0,0,.28); }
.dr-cell .c-meta .ktag{ font-weight:600; font-size:8px; color:#fff; background:var(--amber);
  border-radius:3px; padding:0 3px; margin-left:2px; }
.dr-cell .c-meta .rtag{ font-weight:600; font-size:8px; color:#fff; background:#7c3aed;
  border-radius:3px; padding:0 3px; margin-left:2px; }
.dr-cell.empty{ background:var(--panel2); border-color:var(--line2);
  display:flex; align-items:flex-start; min-height:50px; padding:4px 6px; }
.dr-cell.empty .pk{ position:static; opacity:.5; font-weight:600; }
.dr-cell.onclk{ background:var(--blue); display:flex; align-items:center; justify-content:center;
  gap:4px; border:none; box-shadow:0 2px 8px rgba(31,78,155,.3); min-height:50px; padding:4px; }
.dr-cell.onclk .oc-pk{ font-size:14px; font-weight:600; color:#fff; }
.dr-cell.onclk .oc-arrow{ font-size:14px; font-weight:600; color:#bcd2f7; }
.dr-colhead{ font-weight:600; font-size:10px; text-align:center; color:var(--muted); padding:5px 3px; background:var(--line2); border-radius:6px 6px 0 0;
  white-space:nowrap; overflow:hidden; text-overflow:ellipsis;
  position:sticky; top:0; z-index:6; box-shadow:0 2px 4px rgba(0,0,0,.06); }
.dr-colhead.me{ background:var(--green); color:#fff; }
.dr-colhead.rd{ background:var(--blue); color:#fff; z-index:7; }
.dr-strat{ background:rgba(34,211,170,.10); border:1px solid rgba(34,211,170,.40);
  border-radius:8px; padding:6px 11px; margin:2px 0 6px; font-size:.84rem;
  color:var(--ink); line-height:1.35; }
.dr-strat .st-tgt{ display:block; color:var(--muted); margin-top:1px; }
.dr-strat .st-tgt b{ color:var(--blue); }
.dr-rdlabel{ display:flex; flex-direction:column; align-items:center; justify-content:center;
  gap:1px; font-weight:600; font-size:12px; color:#fff; background:var(--blue); border-radius:6px; }
.dr-rdlabel .dr-snk{ font-size:13px; line-height:1; font-weight:600; opacity:.7; }

/* ---- last-pick / on-the-clock banners ---- */
.dr-lastpick{ display:flex; align-items:center; gap:9px; background:#fff; border:1px solid var(--line);
  border-left:5px solid var(--blue); border-radius:8px; padding:7px 12px; margin-bottom:8px; font-size:13px; }
.dr-lastpick.pos-QB{ border-left-color:var(--qb);} .dr-lastpick.pos-RB{ border-left-color:var(--rb);}
.dr-lastpick.pos-WR{ border-left-color:var(--wr);} .dr-lastpick.pos-TE{ border-left-color:var(--te);}
.dr-lastpick .lp-pk{ font-weight:600; color:var(--mut2); font-size:11px; min-width:30px; }
.dr-lastpick .lp-img{ width:26px; height:26px; border-radius:50%; object-fit:cover; background:#eef1f5;
  border:1px solid var(--line); }
.dr-lastpick .lp-nm{ color:var(--ink); }
.dr-lastpick small{ color:var(--mut2); }
.dr-onclock{ background:#fff8ec; border:1px solid #f6d3a8; color:#9a6500; border-radius:8px;
  padding:7px 12px; margin-bottom:8px; font-weight:600; font-size:13px; animation:ocpulse 1.3s ease-in-out infinite; }

/* ---- Waivers: the recap of the last run ---- */
.wr{ margin:2px 0 14px; }
.wr-head{ padding:2px 2px 10px; }
.wr-k{ font-family:'Inter',sans-serif; font-size:11px; color:var(--crimson); }
.wr-season .wr-k{ color:var(--mut2); }
.wr-t{ font-family:'Oswald',sans-serif; font-weight:500; font-size:24px; margin-top:4px; color:var(--ink); }
.wr-s{ font-size:12.5px; color:var(--mut2); margin-top:2px; }
.wr-item{ background:var(--panel); border:1px solid var(--line); border-left:3px solid var(--line2);
  border-radius:12px; padding:10px 12px; margin-bottom:8px; }
.wr-item.won{ border-left-color:var(--green); } .wr-item.lost{ border-left-color:var(--red); }
.wr-tag{ display:flex; gap:8px; align-items:center; font-family:'Inter',sans-serif; font-size:11px; }
.wr-item.won .kind{ color:var(--green); } .wr-item.lost .kind{ color:var(--red); }
.wr-tag .nm{ color:var(--ink); } .wr-tag .amt{ margin-left:auto; color:var(--mut2); }
.wr-row{ display:flex; gap:10px; align-items:center; margin-top:8px; }
.wr-row .h2h-av{ width:38px; height:38px; flex:none; }
.wr-txt b{ font-family:'Oswald',sans-serif; font-weight:500; font-size:15px; display:block; color:var(--ink); }
.wr-txt span{ font-size:12px; color:var(--muted); }
.wr-note{ font-size:12px; color:var(--muted); margin-top:8px; line-height:1.45; }
.wr-season{ background:var(--panel); border:1px solid var(--line); border-radius:13px; padding:10px 12px; }
.wr-tiles{ display:grid; grid-template-columns:repeat(3,1fr); gap:6px; margin-top:9px; }
.wr-tiles>div{ background:var(--panel2); border:1px solid var(--line2); border-radius:9px; padding:7px 9px; }
.wr-tiles span{ display:block; font-family:'Inter',sans-serif; font-size:11px; color:var(--mut2); }
.wr-tiles b{ display:block; font-family:'Oswald',sans-serif; font-weight:600; font-size:19px; margin-top:2px; color:var(--ink); }
.wr-tiles b.g{ color:var(--green); } .wr-tiles b.a{ color:var(--amber); }
.wr-tiles em{ font-style:normal; font-size:11px; color:var(--mut2); }

/* ---- Playoffs: the season arc ---- */
.sa{ margin:6px 0 16px; max-width:760px; }
.sa-hero span{ font-family:'Inter',sans-serif; font-size:11px; color:var(--crimson); display:block; }
.sa-hero b{ font-family:'Oswald',sans-serif; font-weight:600; font-size:40px; line-height:1.1; }
.sa .g{ color:var(--green); } .sa .a{ color:var(--amber); } .sa .d{ color:var(--red); }
.sa-box{ background:var(--panel); border:1px solid var(--line); border-radius:13px; padding:10px 12px; margin-top:8px; }
.sa-k{ font-family:'Inter',sans-serif; font-size:11px; color:var(--mut2); }
.sa-seeds{ display:flex; gap:6px; align-items:flex-end; height:100px; margin-top:8px; }
.sa-sd{ flex:1; display:flex; flex-direction:column; align-items:center; justify-content:flex-end; gap:3px; }
.sa-sd i{ width:100%; border-radius:5px 5px 2px 2px; background:var(--muted); opacity:.45; display:block; }
.sa-sd.in i{ background:var(--green); opacity:.9; }
.sa-sd.zero i{ background:var(--line2); opacity:1; }
.sa-sd.top b{ color:var(--ink); }
.sa-sd b{ font-family:'Inter',sans-serif; font-size:11px; font-weight:500; color:var(--muted); }
.sa-sd span{ font-family:'Inter',sans-serif; font-size:11px; color:var(--mut2); }
.sa-cap{ font-size:12px; color:var(--mut2); margin-top:7px; } .sa-cap b{ color:var(--ink); }
.sa-strip{ display:grid; gap:5px; }
.sa-wk{ background:var(--panel); border:1px solid var(--line); border-radius:9px; padding:6px 0 5px; display:flex;
  flex-direction:column; align-items:center; gap:3px; height:112px; justify-content:flex-end; }
.sa-wk.must{ border-color:var(--amber); background:rgba(240,179,87,.08); }
.sa-wk span{ font-family:'Inter',sans-serif; font-size:11px; color:var(--mut2); order:-2; margin-bottom:auto; }
.sa-wk b{ font-family:'Oswald',sans-serif; font-weight:600; font-size:14px; order:-1; }
.sa-wk i{ width:58%; border-radius:3px; display:block; }
.sa-wk i.g{ background:rgba(95,220,143,.55); } .sa-wk i.a{ background:rgba(240,179,87,.55); } .sa-wk i.d{ background:rgba(255,107,107,.55); }
.sa-wk em{ font-style:normal; font-size:11px; color:var(--mut2); }
.sa-must{ background:var(--panel); border:1px solid var(--line); border-left:3px solid var(--amber); border-radius:12px; padding:10px 12px; margin-top:10px; }
.sa-mk{ display:flex; gap:8px; align-items:center; font-family:'Inter',sans-serif; font-size:11px; }
.sa-mk span{ color:var(--amber); } .sa-mk b{ color:var(--ink); font-weight:500; } .sa-mk em{ margin-left:auto; font-style:normal; color:var(--mut2); }
.sa-mn{ font-size:12.5px; color:var(--muted); margin-top:7px; line-height:1.5; }


/* ---- Lineup: start or sit, two players side by side ---- */
.ss{ max-width:760px; margin:4px 0 16px; }
.ss-pair{ display:grid; grid-template-columns:1fr 30px 1fr; align-items:center; }
.ss-c{ background:var(--panel); border:1px solid var(--line); border-radius:12px; padding:10px 6px 9px;
  display:flex; flex-direction:column; align-items:center; gap:5px; text-align:center; }
.ss-c.on{ border-color:var(--green); background:rgba(95,220,143,.06); }
.ss-c .h2h-av{ width:46px; height:46px; }
.ss-c b{ font-family:'Oswald',sans-serif; font-weight:500; font-size:15px; color:var(--ink); }
.ss-c span{ font-size:11px; color:var(--mut2); }
.ss-vs{ text-align:center; font-family:'Inter',sans-serif; font-size:11px; color:var(--mut2); }
.ss-box{ background:var(--panel); border:1px solid var(--line); border-radius:12px; padding:9px 12px; margin-top:8px; }
.ss-k{ font-family:'Inter',sans-serif; font-size:11px; color:var(--mut2); }
.ss-rr{ display:grid; grid-template-columns:80px 1fr 40px 46px; gap:8px; align-items:center; margin-top:10px; }
.ss-rr span{ font-size:12px; color:var(--muted); overflow:hidden; text-overflow:ellipsis; white-space:nowrap; }
.ss-rr>b{ font-family:'Oswald',sans-serif; font-weight:600; font-size:15px; text-align:right; color:var(--ink); }
.ss-rr em{ font-style:normal; font-family:'Inter',sans-serif; font-size:11px; color:var(--mut2); }
.ss-rg{ position:relative; height:10px; background:var(--panel2); border-radius:99px; }
.ss-rl{ position:absolute; top:0; bottom:0; border-radius:99px; }
.ss-rl.g{ background:rgba(95,220,143,.45); } .ss-rl.a{ background:rgba(240,179,87,.45); }
.ss-rm{ position:absolute; top:-3px; width:3px; height:16px; background:var(--ink); border-radius:2px; }
.ss-why>div{ display:grid; grid-template-columns:64px 1fr; gap:8px; margin-top:8px; font-size:12px; }
.ss-why b{ font-family:'Oswald',sans-serif; font-weight:500; font-size:13px; }
.ss-why b.g{ color:var(--green); } .ss-why b.a{ color:var(--amber); } .ss-why b.m{ color:var(--mut2); }
.ss-why span{ color:var(--muted); }
.ss-t{ display:grid; grid-template-columns:repeat(3,1fr); gap:6px; margin-top:8px; }
.ss-t>div{ background:var(--panel); border:1px solid var(--line); border-radius:10px; padding:7px 9px; }
.ss-t span{ display:block; font-family:'Inter',sans-serif; font-size:11px; color:var(--mut2); }
.ss-t b{ display:block; font-family:'Oswald',sans-serif; font-weight:600; font-size:19px; margin-top:2px; color:var(--ink); }
.ss-t b.g{ color:var(--green); } .ss-t em{ font-style:normal; font-size:11px; color:var(--mut2); }
.ss-call{ margin-top:8px; padding:9px 12px; border-radius:11px; border:1px solid rgba(95,220,143,.45);
  background:rgba(95,220,143,.07); color:var(--green); font-family:'Oswald',sans-serif; font-weight:500; font-size:16px; }

/* ---- the per-tab fact strip (replaces the four-tile row) ---- */
.ws-strip{ display:flex; flex-wrap:wrap; align-items:baseline; gap:6px 18px; padding:9px 2px 10px;
  margin:0 0 12px; border-bottom:1px solid var(--line); }
.ws-sf{ display:inline-flex; align-items:baseline; gap:6px; font-size:12.5px; color:var(--muted); white-space:nowrap; }
.ws-sf b{ font-family:'Oswald',sans-serif; font-weight:500; font-size:16px; }
.ws-sf em{ font-style:normal; color:var(--muted); }
.ws-sf i{ font-style:normal; color:var(--mut2); font-size:11.5px; }
.ws-sf + .ws-sf::before{ content:""; width:3px; height:3px; border-radius:50%; background:var(--line2);
  margin-right:12px; align-self:center; }
/* a score that moved on this poll flashes once, then settles */
@keyframes h2hfresh{ 0%{background:rgba(95,220,143,.32);box-shadow:0 0 0 1px rgba(95,220,143,.6);}
  100%{background:transparent;box-shadow:0 0 0 1px transparent;} }
@keyframes h2hfreshdn{ 0%{background:rgba(255,107,107,.3);} 100%{background:transparent;} }
.h2h-val .pts.fresh{ border-radius:6px; animation:h2hfresh 2.4s ease-out 1; }
.h2h-val .pts.fresh.dn{ animation-name:h2hfreshdn; }
@keyframes ocpulse{ 0%,100%{opacity:1;} 50%{opacity:.6;} }

/* ---- recent-picks ticker ---- */
.dr-ticker{ display:flex; align-items:center; gap:6px; overflow-x:auto; padding:2px 0 8px;
  white-space:nowrap; }
.dr-ticker .tk-l{ font-weight:600; font-size:9px; color:var(--mut2); }
.tk-chip{ font-size:11px; font-weight:600; background:#fff; border:1px solid var(--line);
  border-left-width:3px; border-radius:6px; padding:3px 9px; }
.tk-chip b{ color:var(--mut2); font-weight:600; margin-right:3px; }
.tk-chip small{ color:var(--mut2); }
.tk-chip.pos-QB{ border-left-color:var(--qb);} .tk-chip.pos-RB{ border-left-color:var(--rb);}
.tk-chip.pos-WR{ border-left-color:var(--wr);} .tk-chip.pos-TE{ border-left-color:var(--te);}
.tk-chip.pos-K{ border-left-color:var(--k);} .tk-chip.pos-DST,.tk-chip.pos-D{ border-left-color:var(--dst);}

/* keep the draft board compact so the rest of the page stays visible */
.dr-board-scroll{ max-height:calc(100vh - 360px); overflow:auto; border:1px solid var(--line);
  border-radius:10px; margin-bottom:8px; }

/* ---- Suggestions rows: clean columnar layout (avatar/name + ADP/RANK/VALUE/SURVIVAL) ---- */
.sg-colhead{ display:grid; grid-template-columns:var(--sg-cols); align-items:center; gap:8px;
  padding:4px 6px 6px; color:var(--mut2); font-size:9.5px; font-weight:600; border-bottom:1px solid var(--line2); margin-bottom:2px; }
.sg-colhead .r{ text-align:center; }
:root{ --sg-cols:minmax(0,1fr) 42px 48px 56px 78px; }
.sg-row{ display:grid; grid-template-columns:var(--sg-cols); align-items:center; gap:8px;
  padding:5px 6px; border-radius:8px; }
.sg-row:hover{ background:var(--panel2); }
.sg-who{ display:flex; align-items:center; gap:9px; min-width:0; }
.sg-av{ width:30px; height:30px; border-radius:50%; object-fit:cover; flex:none;
  background:var(--panel2); border:1px solid var(--line); }
.sg-nm-wrap{ min-width:0; }
.sg-nm{ font-weight:600; font-size:13px; white-space:nowrap; overflow:hidden; text-overflow:ellipsis; }
.sg-tag{ font-size:8px; font-weight:600; color:#fff; padding:1px 4px; border-radius:4px;
  margin-left:4px; vertical-align:middle; white-space:nowrap; }
.sg-tag.rook{ background:var(--te); } .sg-tag.fall{ background:var(--red); }
.sg-tag.stack{ background:var(--violet); } .sg-tag.bye{ background:var(--red); }
.sg-tag.value{ background:var(--green); } .sg-tag.landmine{ background:var(--red); }
.sg-sub{ font-size:10.5px; color:var(--muted); font-weight:600; margin-top:1px;
  white-space:nowrap; overflow:hidden; text-overflow:ellipsis; }
.sg-sub .dot{ display:inline-block; width:6px; height:6px; border-radius:50%; margin-right:4px;
  vertical-align:middle; }
.sg-num{ text-align:center; font-weight:600; font-variant-numeric:tabular-nums; font-size:12px;
  color:var(--muted); }
.sg-rank{ text-align:center; font-weight:600; font-size:11.5px; }
.sg-val{ justify-self:center; font-weight:600; font-size:11.5px; font-variant-numeric:tabular-nums;
  padding:2px 8px; border-radius:7px; background:var(--accent-soft); color:var(--blue); }
.sg-val.lo{ background:var(--line2); color:var(--mut2); }
.sg-surv{ display:flex; flex-direction:column; gap:3px; }
.sg-surv .lab{ font-size:10.5px; font-weight:600; font-variant-numeric:tabular-nums; text-align:right; }
.sg-track{ height:5px; border-radius:3px; background:var(--line2); overflow:hidden; }
.sg-track>i{ display:block; height:100%; border-radius:3px; }
/* the star + Draft buttons flank the html row inside their own thin columns */
[class*="_sgstar2_"] .stButton button{ background:transparent !important; border:none !important;
  color:var(--mut2) !important; font-size:16px !important; padding:0 !important; min-height:0 !important;
  box-shadow:none !important; }
[class*="_sgstar2_"] .stButton button:hover{ color:var(--blue) !important; }
[class*="_sgdraft2_"] .stButton button{ background:var(--accent) !important; color:#fff !important;
  border:none !important; font-weight:600 !important; border-radius:8px !important; }
[class*="_sgdraft2_"] .stButton button:hover{ filter:brightness(1.08); }

/* ---- whole-row clickable draft cards ---- */
[class*="_board_"] [data-testid="stVerticalBlock"]{ gap:3px; }
[class*="_brow_"]{ margin:0 !important; }
[class*="_brow_"] .stButton{ margin:0; }
/* ---- THE BOARD ROW, dense. Two lines inside one button: the NAME (Inter, the
   thing you hunt for) and a META line (smaller, so the numbers read as
   data). Value and survival are painted on the right as pseudo-elements, which
   is the only way to get real columns out of a Streamlit button label — and
   columns are the point: the panel's job is comparison, and a run-on sentence
   cannot be compared to the sentence above it. ---- */
[class*="_brow_"] .stButton button{ width:100%; text-align:left !important;
  justify-content:flex-start !important; align-items:center;
  padding:3px 74px 3px 38px; font-size:12.5px; font-weight:600; min-height:34px;
  line-height:1.15;
  border:1px solid var(--line); border-left-width:3px; border-radius:8px; background:var(--panel);
  color:var(--ink); white-space:normal; position:relative; }
/* the name */
[class*="_brow_"] .stButton button p{ white-space:nowrap; overflow:hidden;
  text-overflow:ellipsis; max-width:100%; }
[class*="_brow_"] .stButton button p strong{ font-family:'Inter',sans-serif; font-weight:600;
  font-size:12.5px; }
/* the meta line — em is the only wrapper a markdown label can give us, so it
   carries the mono face rather than italics */
[class*="_brow_"] .stButton button p em{ font-style:normal; font-family:'Inter',sans-serif;
  font-size:9px; color:var(--mut2); }
[class*="_brow_"] .stButton button p em strong{ font-family:'Inter',sans-serif;
  font-size:9px; font-weight:600; }
/* keep the label left-aligned no matter how Streamlit wraps the button content.
   Streamlit 1.58 nests it as button(flex) > div(flex,justify:center) > span(flex)
   > markdown > p — so a plain text-align can't win; we force flex-start on the
   inner flex wrappers too. */
[class*="_brow_"] .stButton button div,
[class*="_brow_"] .stButton button span{ justify-content:flex-start !important; }
[class*="_brow_"] .stButton button div,
[class*="_brow_"] .stButton button p,
[class*="_brow_"] .stButton button [data-testid="stMarkdownContainer"]{
  text-align:left !important; }
/* player headshot as a ::before circle (per-row background-image injected inline) */
[class*="_brow_"] .stButton button::before{ content:""; position:absolute; left:7px; top:50%;
  transform:translateY(-50%); width:26px; height:26px; border-radius:7px;
  background:#eef1f5 center/cover no-repeat; border:1px solid var(--line); }
/* availability % as a shaded ::after box (per-row content+colors injected inline) */
[class*="_brow_"] .stButton button::after{ position:absolute; right:6px; top:50%;
  transform:translateY(-50%); font-family:'Inter',sans-serif; font-size:11px;
  font-weight:600; padding:2px 4px; border-radius:5px; line-height:1.1; min-width:30px;
  text-align:center; }
/* the value, painted on the CONTAINER so the button's own two pseudo-elements stay
   free for the headshot and the survival box. Two lines: value, then the fall. */
[class*="_brow_"]{ position:relative; }
[class*="_brow_"]::after{ position:absolute; right:44px; top:50%; transform:translateY(-50%);
  font-family:'Inter',sans-serif; font-size:12.5px; font-weight:600; line-height:1.25;
  text-align:right; white-space:pre; pointer-events:none; z-index:2; }
/* the tier, as a chip the first time it appears — no band rows at all, so a run of
   one-player tiers costs nothing */
.rk-tchip{ display:inline-block; font-family:'Inter',sans-serif; font-size:8px; padding:0 4px; border-radius:4px; border:1px solid currentColor;
  margin-left:4px; }
.rk-cliff{ display:flex; align-items:center; gap:7px; margin:5px 2px 4px;
  font-family:'Inter',sans-serif; font-size:8.5px; color:var(--mut2); }
.rk-cliff i{ height:1px; flex:1; background:var(--line2); }
.rk-cliff b{ color:var(--amber); font-weight:600; }
[class*="_brow_"] .stButton button:hover{ border-color:var(--ink); box-shadow:0 2px 8px rgba(0,0,0,.10); }
[class*="_brow_QB"] .stButton button{ border-left-color:var(--qb); }
[class*="_brow_QB"] .stButton button:hover{ background:#fdf2f2; }
[class*="_brow_RB"] .stButton button{ border-left-color:var(--rb); }
[class*="_brow_RB"] .stButton button:hover{ background:#eefaf2; }
[class*="_brow_WR"] .stButton button{ border-left-color:var(--wr); }
[class*="_brow_WR"] .stButton button:hover{ background:#eef4fc; }
[class*="_brow_TE"] .stButton button{ border-left-color:var(--te); }
[class*="_brow_TE"] .stButton button:hover{ background:#fdf6ec; }
/* by-position cheat columns are narrow — compact the clickable rows (no headshot/
   survival box, tighter padding) so labels word-wrap instead of going vertical */
[class*="_board_QB"] .stButton button,[class*="_board_RB"] .stButton button,
[class*="_board_WR"] .stButton button,[class*="_board_TE"] .stButton button{
  padding:6px 6px 6px 29px; min-height:32px; font-size:10.5px; line-height:1.2; font-weight:600; }
/* small headshot in the narrow columns; survival box hidden (no room) */
[class*="_board_QB"] .stButton button::before,[class*="_board_RB"] .stButton button::before,
[class*="_board_WR"] .stButton button::before,[class*="_board_TE"] .stButton button::before{
  width:21px; height:21px; left:4px; }
[class*="_board_QB"] .stButton button::after,[class*="_board_RB"] .stButton button::after,
[class*="_board_WR"] .stButton button::after,[class*="_board_TE"] .stButton button::after{ display:none; }

/* ---- empty lineup slot pill ---- */
.dr-lineup .slot .empty-pill{ display:inline-block; font-size:10px; font-weight:600;
  color:var(--mut2); border:1px dashed var(--line); border-radius:20px; padding:1px 11px; }

/* ---- search input ---- */
[class*="dr_panel_board"] [data-testid="stTextInput"]{ position:relative; }

/* ---- micro-interactions ---- */
[class*="_brow_"] .stButton button{ transition:transform .1s ease, box-shadow .1s ease,
  border-color .1s ease, background .1s ease; }
[class*="_brow_"] .stButton button:hover{ transform:translateY(-1px); }
[class*="_qrow_"] .stButton button, [class*="_pp_"] .stButton button,
[class*="_steals"] .stButton button, [class*="_traps"] .stButton button{
  transition:transform .1s ease, box-shadow .1s ease, border-color .1s ease, background .1s ease; }
.pcard,.recap{ transition:box-shadow .15s ease; }
.dr-cell.now{ animation:nowpulse 1.9s ease-in-out infinite; }
@keyframes nowpulse{
  0%,100%{ box-shadow:0 0 0 2px var(--blue), 0 3px 10px rgba(31,78,155,.20); }
  50%{ box-shadow:0 0 0 3px var(--blue), 0 5px 16px rgba(31,78,155,.40); } }

/* ---- mobile / tablet ---- */
@media (max-width:820px){
  .block-container{ padding:.5rem .7rem 2rem; }
  [class*="dr_panel_"]{ padding:11px 11px 9px; border-radius:11px; margin-bottom:10px; }
  .dr-status{ padding:10px 13px; gap:10px; } .dr-status .rd{ font-size:21px; }
  .dr-board-scroll{ max-height:300px; } .dr-grid{ font-size:10px; }
  h2{ font-size:1.15rem !important; }
  [class*="navbar"] [role="radiogroup"] label{ padding:8px 11px; font-size:12.5px; }
}

/* ---- Player card (popup) — the click-to-inspect card inside st.dialog ---- */
.pcd{ font-size:13px; }
.pcd-top{ display:flex; align-items:center; gap:12px; margin-bottom:10px; }
.pcd-img{ width:54px; height:54px; border-radius:50%; object-fit:cover;
  background:var(--panel2); flex:none; }
.pcd-id{ min-width:0; }
.pcd-nm{ font-size:19px; font-weight:600; line-height:1.15; }
.pcd-bits{ font-size:12px; color:var(--mut2); margin-top:2px; }
.pcd-chips{ display:flex; flex-wrap:wrap; gap:5px; }
.pcd-chiprow{ margin-bottom:12px; }
.pcd-chip{ font-size:11px; font-weight:600; padding:3px 8px; border-radius:6px;
  background:var(--panel2); color:var(--muted); }
.pcd-c-red{ background:#fdecec; color:#b3261e; } .pcd-c-green{ background:#eaf7ef; color:#1c7a44; }
.pcd-c-amber{ background:#fdf3e3; color:#8a5a06; } .pcd-c-pink{ background:#fbeaf0; color:#8a2b4c; }
.pcd-inj-ok{ background:#eaf7ef; color:#1c7a44; } .pcd-inj-ques{ background:#fdf3e3; color:#8a5a06; }
.pcd-inj-out{ background:#fdecec; color:#b3261e; }
.pcd-stats{ display:grid; grid-template-columns:repeat(auto-fit,minmax(90px,1fr)); gap:8px;
  margin-bottom:10px; }
.pcd-stat{ background:var(--panel2); border-radius:8px; padding:8px 10px; }
.pcd-sl{ font-size:10px; color:var(--mut2); }
.pcd-sv{ font-size:20px; font-weight:600; line-height:1.2; }
.pcd-tn{ font-size:11px; font-weight:600; color:var(--mut2); }
.pcd-vtag{ margin-left:auto; flex:none; font-size:12px; font-weight:600; padding:5px 11px; border-radius:8px; }
.pcd-sec1{ border-top:none; padding-top:0; margin-top:0; }
.pcd-call{ border-radius:8px; padding:9px 11px; font-size:12.5px; line-height:1.45;
  margin-bottom:12px; background:var(--panel2); color:var(--muted); }
.pcd-call-grab{ background:#fdecec; color:#8c2320; } .pcd-call-wait{ background:#fdf3e3; color:#7a4f06; }
.pcd-sec{ border-top:1px solid var(--line2); padding-top:10px; margin-top:10px; }
.pcd-h{ font-size:10.5px; font-weight:600;
  color:var(--mut2); margin-bottom:7px; display:flex; align-items:center; gap:7px; }
.pcd-sub{ font-weight:600; text-transform:none; color:var(--mut2); }
.pcd-tag{ margin-left:auto; font-size:10.5px; font-weight:600; padding:2px 7px; border-radius:6px; }
.pcd-t-easy{ background:#eaf7ef; color:#1c7a44; } .pcd-t-hard{ background:#fdecec; color:#b3261e; }
.pcd-t-avg{ background:#eef1f4; color:#55606b; }
.pcd-wk{ display:grid; grid-template-columns:38px 38px 1fr 84px; align-items:center; gap:8px;
  padding:3px 0; }
.pcd-wkn{ font-size:11px; color:var(--mut2); font-weight:600; }
.pcd-opp{ font-size:12px; font-weight:600; }
.pcd-rk{ font-size:10.5px; color:var(--mut2); text-align:right; }
.pcd-track{ height:6px; border-radius:4px; background:var(--panel2); overflow:hidden; }
.pcd-fill{ display:block; height:100%; border-radius:4px; }
.pcd-easy{ background:#3fae72; } .pcd-avg{ background:#9aa6b2; } .pcd-hard{ background:#d9534f; }
.pcd-none{ font-size:12px; color:var(--mut2); font-style:italic; }
.pcd-mk{ display:grid; grid-template-columns:1fr 46px 46px; font-size:12px; padding:2px 0; }
.pcd-mk span:first-child{ color:var(--mut2); }
.pcd-mv{ text-align:right; font-weight:600; } .pcd-md{ text-align:right; color:var(--mut2); }
.pcd-grid{ display:grid; grid-template-columns:repeat(auto-fit,minmax(64px,1fr)); gap:8px;
  font-size:13px; font-weight:600; }

/* ---- Home: hero league up front, the rest quiet ----
   Cards are the st.container, never a markdown wrapper div — a div from
   st.markdown does not enclose a widget, which is what left the buttons outside
   the box. Note also that the container key must not be a PREFIX of any widget
   key inside it, or [class*=] styles the widget as a second card. */
.hm-h{ font-size:11px; font-weight:600;
  color:var(--mut2); margin:16px 0 9px; }
[class*="st-key-hmhero_"]{ background:var(--panel); border:1px solid var(--line);
  border-top:3px solid var(--mut2); border-radius:12px; padding:16px 18px 14px; }
.hm-heroline{ display:flex; align-items:center; gap:10px; }
.hm-heroname{ font-size:19px; font-weight:600; letter-spacing:-.015em; }
.hm-badge{ font-size:11px; font-weight:600;
  padding:3px 8px; border-radius:6px; }
.hm-meta{ font-size:11.5px; color:var(--mut2); margin:2px 0 12px; }
.hm-tile{ background:var(--panel2); border-radius:9px; padding:10px 12px; }
/* These three were used by the prep desk AND Home but never defined — which is why
   neither screen had any type hierarchy in its tiles. */
.tl{ font-size:11px; font-weight:600;
  color:var(--mut2); line-height:1.5; }
.tv{ font-size:20px; font-weight:600; line-height:1.25; letter-spacing:-.01em;
  font-variant-numeric:tabular-nums; }
.ts{ font-size:11px; color:var(--mut2); line-height:1.45; }
.hm-of{ font-size:13px; font-weight:600; color:var(--mut2); }
.hm-wl{ font-size:11px; font-weight:600;
  color:var(--mut2); margin-bottom:8px; }
.hm-note{ display:flex; gap:8px; align-items:flex-start; font-size:12.5px; line-height:1.45;
  padding:9px 11px; border-radius:8px; margin-bottom:7px; }
.hm-note i{ width:7px; height:7px; border-radius:50%; flex:none; margin-top:5px; }
/* scoped to the what's-left panel: the previous :last-child rule matched the last
   column of EVERY horizontal block inside the hero, so a divider appeared between
   the tiles and again between the action buttons. */
[class*="st-key-hmwl_"]{ border-left:1px solid var(--line2); padding-left:17px;
  height:100%; }
/* the action row is its own band, not a fourth thing stacked under the tiles */
[class*="st-key-hmact_"]{ margin-top:12px; }
[class*="st-key-hmq_"]{ background:var(--panel); border:1px solid var(--line);
  border-radius:11px; padding:12px 13px; height:100%; display:flex; flex-direction:column; }
.hm-qline{ display:flex; align-items:center; gap:8px; }
.hm-qname{ font-size:14px; font-weight:600; }
.hm-qnote{ font-size:12px; color:var(--mut2); line-height:1.45; margin-bottom:11px;
  min-height:52px; }
[class*="st-key-hmq_"] [data-testid="stHorizontalBlock"]{ margin-top:auto; }
[class*="st-key-hmhero_"] [data-testid="stLinkButton"] a,
[class*="st-key-hmq_"] [data-testid="stLinkButton"] a{ border-radius:8px; font-size:12px;
  font-weight:600; width:100%; }

/* ---- phase bar: pre-season vs in-season, above the section nav ---- */
.ph-note{ font-size:12px; color:var(--mut2); padding-top:9px; }
[class*="phasebar"] [role="radiogroup"]{ gap:4px; }
[class*="phasebar"] [role="radiogroup"] label{ padding:6px 14px; font-size:12px;
  font-weight:600; border-radius:7px; }

/* ---- Pre-season prep desk ---- */
[class*="st-key-pk1_"],[class*="st-key-pk2_"],[class*="st-key-pk3_"]{
  background:var(--panel2); border-radius:10px; padding:11px 13px; }
[class*="st-key-pc1_"],[class*="st-key-pc2_"],[class*="st-key-pc3_"],
[class*="st-key-pc4_"]{ background:var(--panel); border:1px solid var(--line);
  border-radius:12px; padding:13px 14px 12px; height:100%;
  display:flex; flex-direction:column; }
/* the card's action sits at the bottom so cards of different text length line up */
[class*="st-key-pc1_"] .stButton,[class*="st-key-pc2_"] .stButton,
[class*="st-key-pc3_"] .stButton,[class*="st-key-pc4_"] .stButton,
[class*="st-key-pc2_"] [data-testid="stLinkButton"]{ margin-top:auto; }
[class*="st-key-pc2_"] [data-testid="stLinkButton"] a{ border-radius:8px;
  font-size:12.5px; font-weight:600; }
.pk-of{ font-size:14px; font-weight:600; color:var(--mut2); }
.pk-t{ font-size:14px; font-weight:600; }
.pk-m{ font-size:11.5px; color:var(--mut2); margin:1px 0 9px; }
.pk-n{ font-size:12.5px; line-height:1.45; padding:9px 10px; border-radius:8px;
  margin-bottom:11px; min-height:58px; }
.pk-ok{ background:#e6f4ec; color:#14603f; } .pk-amb{ background:#fdf3e3; color:#7a4f06; }
.pk-red{ background:#fdecec; color:#8c2320; } .pk-nil{ background:var(--panel2); color:var(--muted); }

/* ---- topbar: one row, phase on the right, health folded into the pills ---- */
/* pills must never wrap the bar onto a second row — clip instead */
.tb-pills{ flex-wrap:nowrap; overflow:hidden; justify-content:flex-end; }
.tb-id{ flex-wrap:nowrap; gap:9px; align-items:center; min-width:0; }
.tb-id .bs-word{ font-size:15px; flex:none; }
.tb-sep{ width:1px; height:18px; background:var(--line); flex:none; }
/* health as ONE cluster of dots, not four pills — see app.py for why */
.tb-hc{ display:inline-flex; align-items:center; gap:5px; flex:none;
  padding:4px 9px; border-radius:7px; background:var(--panel2); }
.tb-hc i{ width:6px; height:6px; border-radius:50%; display:inline-block; }
.tb-hc > span{ font-size:11px; font-weight:600; color:var(--mut2); margin-left:2px; }
/* degraded states are LOUDER than healthy, not quieter */
.tb-hc.hc-warn{ background:var(--accent-soft); }
.tb-hc.hc-warn > span{ color:var(--amber); }
.tb-hc.hc-bad{ background:var(--accent-soft); }
.tb-hc.hc-bad > span{ color:var(--red); }
.tb-name{ white-space:nowrap; overflow:hidden; text-overflow:ellipsis; }
.tb-bf{ font-size:11px; color:var(--mut2); font-variant-numeric:tabular-nums;
  margin-top:9px; }
.tb-hh{ font-size:11px; font-weight:600;
  color:var(--mut2); margin:10px 0 5px; }
.tb-hr{ display:flex; align-items:center; gap:7px; font-size:12px; padding:3px 0; }
.tb-hr b{ margin-left:auto; font-variant-numeric:tabular-nums; }
.tb-dot{ width:6px; height:6px; border-radius:50%; display:inline-block; margin-right:5px; }
/* The phase / nav controls are st.segmented_control now, not styled radios —
   see app.py for why. Streamlit ships it already looking like a segment, so this
   is only sizing and brand colour, no DOM archaeology. */
[class*="st-key-tb_phase"] [data-testid="stButtonGroup"],
[class*="st-key-hmphase"] [data-testid="stButtonGroup"],
[class*="navbar"] [data-testid="stButtonGroup"]{ gap:2px; }
[class*="st-key-tb_phase"] [data-testid="stButtonGroup"] button,
[class*="st-key-hmphase"] [data-testid="stButtonGroup"] button{
  font-size:11.5px; font-weight:600; padding:5px 15px; border-radius:7px; }
[class*="navbar"] [data-testid="stButtonGroup"] button{
  font-size:13.5px; font-weight:600; padding:8px 15px; }
[class*="st-key-tb_more"] button{ padding:4px 0; font-weight:600; }

/* ---- tone scale: one place, both themes. Anything that was inline hex could not
   follow the theme, which is how the Home notes and badges stayed pale-on-dark
   the moment dark became the default. ---- */
:root{ --tone-red:#b00335; --tone-amber:#a8570d; --tone-ok:#1d7a55; --tone-nil:#8a8085; }
.tone-red{ background:#fdeaf0; color:#8e0230; } .tone-red > i{ background:var(--tone-red); }
.tone-amber{ background:#fbf1e2; color:#7a4f06; } .tone-amber > i{ background:var(--tone-amber); }
.tone-ok{ background:#e7f3ed; color:#155f43; } .tone-ok > i{ background:var(--tone-ok); }
.tone-nil{ background:var(--panel2); color:var(--muted); } .tone-nil > i{ background:var(--tone-nil); }

/* ---- PICK CARDS. The live view's card grammar from sportsbot, applied to a
   pick: a two-colour hero (team on the left, position on the right), the pick
   clock as a pill, the four numbers the suggestions table already carries, then
   the reasons as strips with a verdict each. Palette and faces stay this app's.
   The wrapper is a Streamlit container so the Draft / ☆ buttons sit INSIDE the
   card instead of orphaned beneath it. ---- */
[class*="st-key-pcw_"]{ background:var(--panel); border:1px solid var(--line);
  border-left:4px solid var(--line2); border-radius:14px; overflow:hidden;
  box-shadow:var(--shadow-lg); margin-bottom:12px; }
.pc2-hero{ position:relative; padding:12px 14px 10px; margin:-1rem -1rem 0;
  background:linear-gradient(100deg,var(--c1) 0%,var(--panel) 42%,var(--panel) 58%,var(--c2) 100%); }
.pc2-hero:after{ content:""; position:absolute; inset:0; pointer-events:none;
  background:linear-gradient(180deg,rgba(0,0,0,.10),rgba(0,0,0,.42)); }
.pc2-hero > *{ position:relative; }
.pc2-row{ display:grid; grid-template-columns:minmax(0,1.15fr) minmax(0,1fr) auto;
  align-items:center; gap:12px; }
.pc2-who{ display:flex; align-items:center; gap:9px; min-width:0; }
.pc2-who img{ width:38px; height:38px; border-radius:10px; flex:none; object-fit:cover;
  background:rgba(255,255,255,.92); box-shadow:inset 0 0 0 1px rgba(0,0,0,.08); }
.pc2-nm{ min-width:0; }
.pc2-nm b{ display:block; font-family:'Oswald',sans-serif; font-weight:600; font-size:18px;
  line-height:1.05; letter-spacing:-.01em; color:#fff; white-space:nowrap; overflow:hidden;
  text-overflow:ellipsis; }
.pc2-nm span{ display:block; white-space:nowrap; overflow:hidden; text-overflow:ellipsis;
  font-size:10px; color:rgba(255,255,255,.74); }
.pc2-mid{ text-align:center; display:grid; gap:4px; justify-items:center; min-width:0; width:100%; }
.pc2-clk{ display:inline-flex; align-items:center; gap:5px; font-size:9.5px; color:var(--crimson); padding:3px 9px; border-radius:999px;
  background:rgba(224,4,63,.14); border:1px solid rgba(224,4,63,.4); white-space:nowrap; }
.pc2-clk i{ width:5px; height:5px; border-radius:999px; background:var(--crimson);
  animation:pcpulse 1.6s infinite; }
.pc2-clk.soon{ color:rgba(255,255,255,.8); background:rgba(255,255,255,.10);
  border-color:rgba(255,255,255,.22); }
@keyframes pcpulse{ 0%,100%{opacity:1} 50%{opacity:.25} }
.pc2-sit{ font-size:10px; color:rgba(255,255,255,.8); white-space:nowrap; max-width:100%;
  overflow:hidden; text-overflow:ellipsis; }
.pc2-sit b{ color:#fff; }
.pc2-big{ font-family:'Oswald',sans-serif; font-weight:600; font-size:29px; line-height:1;
  letter-spacing:-.02em; color:#fff; text-align:right; white-space:nowrap; }
.pc2-big small{ display:block; font-size:8.5px; font-weight:500; color:rgba(255,255,255,.62); margin-top:3px; }
.pc2-cells{ display:grid; grid-template-columns:repeat(4,1fr); gap:6px; padding:9px 0 0;
  font-size:8.5px; color:var(--mut2);
  text-align:center; }
.pc2-cell{ display:block; background:var(--panel2); border:1px solid var(--line);
  border-radius:8px; padding:6px 4px; text-align:center; color:var(--ink); font-size:13px;
  font-weight:600; text-transform:none; }
.pc2-cell.on{ border-color:var(--green); color:var(--green); }
.pc2-cell.warn{ border-color:var(--amber); color:var(--amber); }
.pc2-cell.bad{ border-color:var(--red); color:var(--red); }
.pc2-why{ display:grid; gap:6px; padding:10px 0 2px; }
.pc2-r{ display:grid; grid-template-columns:1fr auto; gap:10px; align-items:center;
  padding:8px 11px; border-radius:10px; background:var(--panel2); border:1px solid var(--line); }
.pc2-r.g{ border-color:var(--green); } .pc2-r.w{ border-color:var(--amber); }
.pc2-r.b{ border-color:var(--red); }
.pc2-r .v{ font-weight:600; font-size:13px; }
.pc2-r .d{ font-size:10.5px; color:var(--muted); margin-top:2px; }
.pc2-vd{ font-size:9.5px; padding:3px 8px;
  border-radius:5px; border:1px solid var(--line2); color:var(--mut2); white-space:nowrap; }
.pc2-vd.g{ color:var(--green); border-color:var(--green); }
.pc2-vd.w{ color:var(--amber); border-color:var(--amber); }
.pc2-vd.b{ color:var(--red); border-color:var(--red); }
.pc2-foot{ font-size:11.5px; color:var(--mut2); padding:4px 0 6px; line-height:1.35; }
/* the button row that closes the card */
[class*="st-key-pcw_"] [data-testid="stHorizontalBlock"]{ gap:6px; }
[class*="st-key-pcw_"] button{ padding:5px 0; font-size:11px; }

/* ---- the same grammar for the TWO-SIDED screens: a matchup is a game, a trade
   is two sides, a waiver is a swap. Standalone (its own border) because these
   cards carry no Streamlit buttons inside them. ---- */
.pc2-card{ background:var(--panel); border:1px solid var(--line); border-left:4px solid var(--line2);
  border-radius:14px; overflow:hidden; box-shadow:var(--shadow-lg); margin:0 0 12px; }
.pc2-card.good{ border-left-color:var(--green); } .pc2-card.warn{ border-left-color:var(--amber); }
.pc2-card.bad{ border-left-color:var(--red); }
.pc2-card .pc2-hero{ margin:0; }
.pc2-card .pc2-cells, .pc2-card .pc2-why, .pc2-card .pc2-foot{ padding-left:14px; padding-right:14px; }
.pc2-two{ display:grid; grid-template-columns:minmax(0,1.2fr) minmax(0,1fr) minmax(0,1.2fr);
  align-items:center; gap:12px; }
.pc2-side{ display:flex; align-items:center; gap:9px; min-width:0; }
.pc2-side.r{ justify-content:flex-end; text-align:right; }
.pc2-crest{ width:34px; height:34px; border-radius:9px; flex:none; display:grid; place-items:center;
  font-family:'Oswald',sans-serif; font-weight:600; font-size:12px; color:#141314;
  background:rgba(255,255,255,.92); box-shadow:inset 0 0 0 1px rgba(0,0,0,.08); }
.pc2-pts{ font-family:'Oswald',sans-serif; font-weight:600; font-size:28px; line-height:1; color:#fff;
  letter-spacing:-.02em; white-space:nowrap; flex:none; }
.pc2-pts.trail{ color:rgba(255,255,255,.6); }
.pc2-swap{ font-size:15px; color:rgba(255,255,255,.65); }
.pc2-gb{ flex:none; font-family:'Oswald',sans-serif; font-weight:600; font-size:28px; line-height:1;
  color:#fff; background:rgba(255,255,255,.12); border:1px solid rgba(255,255,255,.2);
  border-radius:11px; padding:6px 12px; letter-spacing:-.02em; }
/* win probability — ours is a projection distribution, not a market */
.pc2-wp{ display:flex; height:5px; border-radius:999px; overflow:hidden; margin:9px 14px 0;
  background:rgba(255,255,255,.10); }
.pc2-wp i{ display:block; height:100%; }
.pc2-wpk{ display:flex; justify-content:space-between; font-size:9px; color:var(--mut2); padding:5px 14px 0; }
.pc2-cells.three{ grid-template-columns:repeat(3,1fr); }
.pc2-cells.two{ grid-template-columns:repeat(2,1fr); }
/* the seat run between your two picks */
.pc2-seats{ display:flex; gap:5px; padding:9px 14px 0; flex-wrap:wrap; }
.pc2-seats b{ font-size:9.5px; font-weight:500; padding:4px 8px;
  border-radius:6px; background:var(--panel2); border:1px solid var(--line); color:var(--mut2); }
.pc2-seats b.me{ color:var(--crimson); border-color:var(--crimson); background:var(--accent-soft); }
.pc2-seats b.next{ color:var(--ink); border-color:var(--muted); }

/* ---- IN-SEASON, with a pulse. The flat screen was not wrong, it was UNRANKED:
   nine rows of the same weight where two decide the week. One hero, colour spent
   only on "do something", and every number next to its consequence. ---- */
.ws2-week{ position:relative; border-radius:18px; overflow:hidden;
  border:1px solid var(--line); box-shadow:var(--shadow-lg); margin:0 0 14px; }
.ws2-top{ position:relative; padding:18px 20px 14px;
  background:var(--panel2); }
.ws2-score{ display:grid; grid-template-columns:minmax(0,1fr) auto minmax(0,1fr);
  align-items:center; gap:16px; }
.ws2-tm{ display:flex; align-items:center; gap:12px; min-width:0; }
.ws2-tm.r{ justify-content:flex-end; text-align:right; }
.ws2-badge{ width:44px; height:44px; border-radius:13px; flex:none; display:grid;
  place-items:center; font-family:'Oswald',sans-serif; font-weight:600; font-size:14px;
  color:#141314; background:#fff; box-shadow:0 6px 18px -6px rgba(0,0,0,.7); }
.ws2-who{ min-width:0; }
.ws2-who b{ display:block; font-family:'Oswald',sans-serif; font-weight:600; font-size:18px;
  line-height:1.05; letter-spacing:-.015em; white-space:nowrap; overflow:hidden;
  text-overflow:ellipsis; }
.ws2-who span{ display:block; font-size:11px;
  color:var(--mut2); white-space:nowrap; }
.ws2-num{ font-family:'Oswald',sans-serif; font-weight:600; font-size:48px; line-height:.92;
  letter-spacing:-.035em; white-space:nowrap; }
.ws2-num.dn{ color:var(--mut2); }
.ws2-vs{ display:grid; justify-items:center; gap:6px; min-width:0; }
.ws2-wk{ font-size:11px; color:var(--crimson);
  padding:4px 11px; border-radius:999px; background:var(--accent-soft);
  border:1px solid var(--accent-line); display:inline-flex; align-items:center; gap:6px;
  white-space:nowrap; }
.ws2-wk i{ width:5px; height:5px; border-radius:999px; background:var(--crimson);
  animation:pcpulse 1.6s infinite; }
.ws2-mg{ font-size:11px; color:var(--ink); white-space:nowrap; }
.ws2-lab{ font-size:11px; color:var(--mut2); }
.ws2-prob{ padding:0 20px 15px; background:var(--panel2); }
.ws2-track{ height:11px; border-radius:999px; overflow:hidden; display:flex;
  background:var(--panel); box-shadow:inset 0 1px 3px rgba(0,0,0,.35); }
.ws2-track i{ display:block; height:100%; }
.ws2-track .me{ background:var(--green); }
.ws2-track .them{ background:var(--line2); }
.ws2-pl{ display:flex; justify-content:space-between; margin-top:7px; font-size:11px; color:var(--mut2); }
.ws2-pl b{ color:var(--green); font-size:13px; }
.ws2-pl b.r{ color:var(--muted); }
.ws2-tiles{ display:grid; grid-template-columns:repeat(4,1fr); gap:1px; background:var(--line);
  border-top:1px solid var(--line); }
.ws2-tile{ background:var(--panel); padding:11px 13px; }
.ws2-tile .k{ font-size:11px; color:var(--mut2); }
.ws2-tile .v{ font-family:'Oswald',sans-serif; font-weight:600; font-size:21px; line-height:1.15;
  margin-top:3px; }
.ws2-tile .s{ font-size:11px; color:var(--muted); margin-top:1px; }
.ws2-tile .v.up{ color:var(--green); } .ws2-tile .v.dn{ color:var(--red); }
.ws2-tile .v.mid{ color:var(--amber); }
/* ---- in-season, arranged: day band, league rows, still-to-play ---- */
.dayband{ display:grid; grid-template-columns:auto 1fr auto; gap:14px; align-items:center;
  padding:11px 15px; border-radius:12px; margin:0 0 12px; border:1px solid var(--line);
  background:var(--panel); }
.dayband .k{ font-family:'Inter',sans-serif; font-size:11px; color:var(--crimson); }
.dayband .t{ font-weight:600; font-size:14px; }
.dayband .t small{ display:block; font-weight:400; font-size:11.5px; color:var(--muted);
  margin-top:2px; }
.dayband .n{ font-family:'Oswald',sans-serif; font-weight:600; font-size:22px; color:var(--amber);
  text-align:right; line-height:1; }
.dayband .n small{ display:block; font-family:'Inter',sans-serif;
  font-size:11px; font-weight:500;
  color:var(--mut2); margin-top:3px; }
.lg{ display:grid; grid-template-columns:150px 1fr 168px; gap:14px; align-items:center;
  padding:10px 14px; border-radius:12px; background:var(--panel); border:1px solid var(--line);
  border-left:4px solid var(--line2); margin:0 0 4px; }
.lg.go{ border-left-color:var(--green); } .lg.warn{ border-left-color:var(--amber); }
.lg.bad{ border-left-color:var(--red); } .lg.live{ border-left-color:var(--crimson); }
.lg .nm b{ display:block; font-family:'Oswald',sans-serif; font-weight:600; font-size:14px; }
.lg .nm span{ display:block; font-family:'Inter',sans-serif; font-size:11px;
  color:var(--mut2); margin-top:2px; }
.lg .mu{ display:grid; grid-template-columns:1fr auto 1fr; align-items:center; gap:10px;
  min-width:0; }
.lg .side{ min-width:0; }
.lg .side b{ display:block; font-size:12.5px; font-weight:600; white-space:nowrap;
  overflow:hidden; text-overflow:ellipsis; }
.lg .side span{ font-family:'Inter',sans-serif; font-size:15px;
  font-weight:600; }
.lg .side.r{ text-align:right; } .lg .side.r span{ color:var(--muted); }
.lg .mid{ text-align:center; min-width:0; }
.lg .mid small{ font-family:'Inter',sans-serif; font-size:11px;
  color:var(--mut2); white-space:nowrap; }
.lg .wp{ height:5px; border-radius:999px; background:var(--line2); overflow:hidden; width:110px;
  margin:3px auto 0; }
.lg .wp i{ display:block; height:100%; background:var(--green); }
/* the chips are a LIST, not badges: Inter, left-aligned, a coloured dot for
   tone and no border. Chosen over eight alternatives on 2026-09-08 — the mono
   badges read like a terminal, and three of them stacked were unreadable. */
.lg .chips{ display:flex; flex-direction:column; gap:2px; min-width:0; }
.lg .chip{ font-family:'Inter',system-ui,sans-serif; font-size:11px; font-weight:500;
  color:var(--ink); padding:1px 0; display:flex; align-items:center; gap:6px;
  white-space:nowrap; overflow:hidden; text-overflow:ellipsis; min-width:0; }
.lg .chip::before{ content:""; width:6px; height:6px; border-radius:50%; background:var(--line2);
  flex:none; }
.lg .chip.g::before{ background:var(--green); }
.lg .chip.w::before{ background:var(--amber); }
.lg .chip.b::before{ background:var(--red); }
.lg .chip.l::before{ background:var(--crimson); }
.lg .chip:not(.g):not(.w):not(.b):not(.l){ color:var(--mut2); }
[class*="st-key-hmrow_"]{ margin-bottom:8px; }
[class*="st-key-hmrow_"] [data-testid="stHorizontalBlock"]{ align-items:center; }
[class*="st-key-hmrow_"] .stButton button{ font-family:'Inter',sans-serif;
  font-size:9.5px; border-radius:8px;
  padding:8px 6px; }
.ws2-act.live{ border-left-color:var(--crimson); }
.ws2-act.live .ws2-ic{ color:var(--crimson); border-color:var(--crimson); }
.ws2-act.live .n{ color:var(--crimson); }
.ws2-act.info{ border-left-color:var(--wr); }
.ws2-act.info .ws2-ic{ color:var(--wr); border-color:var(--wr); }
.ws2-act.info .n{ color:var(--wr); }
.ws2-act.dim{ opacity:.55; }
.ws2-left{ display:grid; grid-template-columns:1fr 1fr; gap:1px; background:var(--line);
  border:1px solid var(--line); border-radius:14px; overflow:hidden; margin-top:10px; }
.ws2-left>div{ background:var(--panel); padding:10px 14px; }
.ws2-left .k{ font-family:'Inter',sans-serif; font-size:11px; color:var(--mut2); margin-bottom:6px; }
.ws2-left .pl{ display:flex; justify-content:space-between; font-size:12px; padding:3px 0;
  border-bottom:1px solid var(--line2); gap:8px; }
.ws2-left .pl:last-child{ border-bottom:0; }
.ws2-left .pl b{ font-weight:600; white-space:nowrap; overflow:hidden; text-overflow:ellipsis; }
.ws2-left .pl span{ font-family:'Inter',sans-serif; color:var(--muted);
  font-size:11px; white-space:nowrap; }
.ws2-left .pl.done b{ color:var(--mut2); font-weight:500; }
.ws2-left .pl.done span{ color:var(--ink); }
.ws2-left .pl.now span{ color:var(--crimson); }
.ws2-left .pl.bye b{ color:var(--mut2); text-decoration:line-through; }
.ws-day{ font-family:'Inter',sans-serif; font-size:11px; color:var(--mut2); line-height:1.6; margin:0 0 10px; }
.ws-day b{ color:var(--ink); font-weight:600; }
.ws-day .on{ color:var(--crimson); }
/* ---- Lineup tab: now vs set this ---- */
.lc-two{ display:grid; grid-template-columns:1fr 46px 1fr; gap:0; align-items:start; }
.lc-col{ background:var(--panel); border:1px solid var(--line); border-radius:14px; overflow:hidden; }
.lc-col .hd{ display:flex; justify-content:space-between; align-items:baseline; padding:10px 14px;
  background:var(--panel2); border-bottom:1px solid var(--line); }
.lc-col .hd b{ font-family:'Oswald',sans-serif; font-size:13px; }
.lc-col .hd span{ font-family:'Inter',sans-serif; font-size:9.5px; color:var(--mut2); }
.lc-col .tot{ font-family:'Oswald',sans-serif; font-weight:600; font-size:18px; }
.lc-col .tot.up{ color:var(--green); }
.lc-col .rw{ display:grid; grid-template-columns:44px 1fr 74px 52px; gap:10px; align-items:center;
  padding:8px 14px; border-bottom:1px solid var(--line); min-height:52px; }
.lc-col .rw:last-child{ border-bottom:0; }
.lc-col .sl{ font-family:'Inter',sans-serif; font-size:10px; font-weight:600; }
.lc-col .pl b{ display:block; font-size:13px; font-weight:600; }
.lc-col .pl > span{ display:block; font-size:11px; color:var(--mut2); margin-top:1px; }
.lc-col .pl b .lc-tag{ display:inline-block; font-size:8.5px; color:inherit; margin-top:0; }
.lc-col .kick{ font-family:'Inter',sans-serif; font-size:10.5px; color:var(--muted);
  text-align:right; white-space:nowrap; }
.lc-col .kick.early{ color:var(--amber); } .lc-col .kick.late{ color:var(--wr); }
.lc-col .pj{ font-family:'Inter',sans-serif; font-size:12px; font-weight:600;
  text-align:right; }
.lc-col .rw.out{ background:rgba(255,143,174,.07); }
.lc-col .rw.out .pl b{ color:var(--red); text-decoration:line-through; text-decoration-thickness:1px; }
.lc-col .rw.in{ background:rgba(127,216,180,.08); border-left:3px solid var(--green); padding-left:11px; }
.lc-col .rw.mv{ background:rgba(106,166,240,.08); border-left:3px solid var(--wr);
  padding-left:11px; }
.lc-tag{ font-family:'Inter',sans-serif; font-size:8.5px; padding:2px 6px; border-radius:4px; margin-left:6px; vertical-align:middle; }
.lc-tag.in{ color:var(--green); border:1px solid var(--green); }
.lc-tag.mv{ color:var(--wr); border:1px solid var(--wr); }
.lc-mid{ display:grid; align-content:start; padding-top:44px; }
.lc-mid .a{ height:53px; display:grid; place-items:center; font-family:'Inter',sans-serif;
  font-size:12px; color:var(--mut2); }
.lc-mid .a.on{ color:var(--wr); } .lc-mid .a.g{ color:var(--green); }
.lc-steps{ margin-top:12px; background:var(--panel); border:1px solid var(--line); border-radius:12px;
  padding:10px 14px; }
.lc-steps .k{ font-family:'Inter',sans-serif; font-size:9px; color:var(--mut2); margin-bottom:6px; }
.lc-steps ol{ margin:0; padding-left:18px; font-size:12.5px; line-height:1.7; }
.lc-steps li b{ font-weight:600; }
.lc-steps li em{ font-family:'Inter',sans-serif; font-style:normal; font-size:10.5px;
  color:var(--mut2); }
/* ---- deep links into the league's own site ---- */
.ws-ext{ display:flex; gap:6px; align-items:center; justify-content:flex-end; margin:6px 0 0;
  font-family:'Inter',sans-serif; font-size:11px; }
.ws-ext span{ color:var(--mut2); }
.ws-ext span{ margin-right:4px; }
.ws-ext a{ color:var(--muted); text-decoration:none; padding:5px 9px; border-radius:7px;
  border:1px solid var(--line2); }
.ws-ext a:hover{ color:var(--ink); border-color:var(--mut2); }
.ws-ext a.on{ color:var(--crimson); border-color:var(--crimson); background:var(--accent-soft); }
[class*="st-key-lineup_src"]{ margin-bottom:6px; }
[class*="st-key-lineup_src"] [role="radiogroup"] label{ font-size:11.5px; padding:4px 12px; }
/* ---- the player table (Rankings, rest of season, Waivers) ----
   A table: one line a player, a hairline between them, every number right-aligned
   under its heading. It used to be a pill per value, ten to a row, forty rows deep.
   Which third of the column a number falls in is told by its brightness: the top
   third is bold and brightest, the middle is grey, the bottom fades. */
[class*="st-key-rk_ctl"]{ padding:0; margin-bottom:8px; }
.rk[role="table"]{ --cols:330fr 92fr 70fr 70fr 78fr 84fr 74fr 100fr 78fr 66fr 230fr; margin-bottom:16px; }
/* the weekly board's headings are Streamlit columns of the SAME weights as --cols,
   with this same gap and padding, so the buttons sit over their columns */
.rk-hd,.rk-row{ display:grid; grid-template-columns:var(--cols); column-gap:16px; align-items:center; padding:0 8px; }
.rk-hd > *,.rk-row > *{ min-width:0; }
.rk-hd,[class*="st-key-rk_hd"]{ border-bottom:1px solid var(--line); }
.rk-hd{ min-height:36px; position:sticky; top:0; z-index:5; background:var(--bg); }
.rk-hd span,.rk-hl{ font-size:12px; font-weight:500; color:var(--muted); text-align:right; white-space:nowrap; }
.rk-hd span:first-child,.rk-hd .lbl,.rk-hl.lbl{ text-align:left; }
.rk-hd span.on,.rk-hl.on{ color:var(--ink); }
[class*="st-key-rk_hd"]{ padding:0 8px; }
@media (min-width:761px){
  [class*="st-key-rk_hd"] [data-testid="stHorizontalBlock"]{ display:grid !important; column-gap:16px !important; align-items:center;
    grid-template-columns:330fr 92fr 70fr 70fr 78fr 84fr 74fr 100fr 78fr 66fr 230fr; }
  [class*="st-key-rk_hd"] [data-testid="stColumn"]{ width:auto !important; min-width:0 !important; flex:none !important; }
}
[class*="st-key-rk_hd"] [data-testid="stTooltipHoverTarget"],[class*="st-key-rk_hd"] .stButton,[class*="st-key-rk_hd"] .stButton > div{ width:100%; }
[class*="st-key-rk_hd"] [data-testid="stMarkdownContainer"]{ margin:0; }
[class*="st-key-rk_hd"] button [data-testid="stMarkdownContainer"]{ color:inherit; }
[class*="st-key-rk_hd"] .stButton button[kind]{ width:100%; min-height:32px; padding:0 !important; border:0 !important; border-radius:4px;
  background:none !important; color:var(--muted) !important; justify-content:flex-end; box-shadow:none !important; }
[class*="st-key-rk_hd"] .stButton button *{ justify-content:flex-end; text-align:right; }
[class*="st-key-rk_hd"] .stButton button p{ font-size:12px; font-weight:500; white-space:nowrap; color:inherit !important; }
[class*="st-key-rk_hd"] .stButton button[kind]:hover{ color:var(--ink) !important; }
[class*="st-key-rk_hd"] .stButton button[kind="primary"]{ color:var(--ink) !important; border-radius:0; box-shadow:inset 0 -2px 0 var(--num) !important; }
[class*="st-key-rk_hd"] .stButton button:disabled{ opacity:.5; }
.rk-row{ min-height:44px; border-bottom:1px solid var(--line2); }
.rk-row:hover{ background:var(--panel); }
.rk-row .pl{ display:flex; align-items:center; gap:12px; }
.rk-row .pl img{ width:32px; height:32px; border-radius:50%; object-fit:cover; flex:none; }
.rk-row .pl b{ font-size:14px; font-weight:500; white-space:nowrap; overflow:hidden; text-overflow:ellipsis; }
.rk-row .pl b small{ font-size:12px; font-weight:400; color:var(--muted); margin-left:8px; }
.rk-row .c{ font-size:13px; line-height:16px; text-align:right; color:var(--ink); white-space:nowrap; }
.rk-row .c.g{ color:var(--num); font-weight:600; }
.rk-row .c.y{ color:var(--muted); }
.rk-row .c.r,.rk-row .c.dim{ color:var(--mut2); }
.rk-row .c.wide{ color:var(--amber); }
.rk-row .c small,.rk-row .c sub{ display:block; font-size:11px; font-weight:400; line-height:14px; color:var(--mut2); vertical-align:baseline; }
.rk-row .c sub.up{ color:var(--green); } .rk-row .c sub.dn{ color:var(--red); }
.rk-row .c.ln{ font-size:12px; color:var(--muted); overflow:hidden; text-overflow:ellipsis; }
.rk-row .opp{ font-size:12px; line-height:16px; text-align:right; color:var(--ink); white-space:nowrap; }
.rk-row .opp small{ display:block; font-size:11px; color:var(--mut2); } .rk-row .opp.early small{ color:var(--amber); }
.rk-row .own{ font-size:12px; line-height:16px; color:var(--muted); overflow:hidden; text-overflow:ellipsis; }
.rk-row .own b{ color:var(--ink); font-weight:500; }
.rk-row .own b.bid{ font-size:13px; font-weight:600; color:var(--num); }
.rk-row .dl{ margin-left:auto; font-size:12px; font-weight:500; white-space:nowrap; }
.rk-row .dl.up{ color:var(--green); } .rk-row .dl.dn{ color:var(--red); }
/* a tier is a heading in the table, not a banner across it */
.rk-tier{ padding:20px 8px 8px; border-bottom:1px solid var(--line); }
.rk-tier i{ display:none; }
.rk-tier .band{ display:flex; align-items:center; gap:8px; font-family:'Oswald',sans-serif; font-weight:500; font-size:15px;
  line-height:20px; color:var(--ink); }
.rk-tier .band em{ display:inline-grid; place-items:center; width:20px; height:20px; border-radius:4px; font-style:normal;
  font-size:12px; color:var(--ink); box-shadow:inset 0 0 0 1px var(--mut2); }
.rk-tier .tS em{ background:var(--num); color:var(--bg); box-shadow:none; }
.rk-tier .band small{ font-family:'Inter',sans-serif; font-weight:400; font-size:12px; color:var(--muted); }
.rk-tier .tC,.rk-tier .tD{ color:var(--muted); }
/* ---- header: league switcher + week line ---- */
[class*="st-key-tb_leagues"] [data-testid="stButtonGroup"]{ gap:2px; }
[class*="st-key-tb_leagues"] [data-testid="stButtonGroup"] button{ padding:4px 10px; font-size:12px;
  font-weight:600; border-radius:8px; }
.tb-wk{ font-family:'Inter',sans-serif; font-size:11px; color:var(--mut2); white-space:nowrap; text-align:right; }
.tb-wk b{ color:var(--ink); font-weight:600; } .tb-wk .on{ color:var(--crimson); }
[class*="st-key-navbar"] [data-testid="stHorizontalBlock"]{ align-items:flex-end; }
/* ==== NAV · "Broadcast rail" (design/nav_remock_4x.html, option A) ====
   Leagues: an uppercase rail, your record beside each, a crimson underline on
   the one you're in. Tabs: condensed caps on a hairline, the active one
   underlined. Sub-tabs: small mono pills, the active one filled. */
.st-key-tb_leagues [data-testid="stButtonGroup"]{ gap:22px !important; justify-content:flex-end; }
.st-key-tb_leagues [data-testid="stButtonGroup"] button{ background:transparent !important;
  border:0 !important; border-bottom:2px solid transparent !important; border-radius:0 !important;
  padding:4px 0 7px !important; box-shadow:none !important; min-height:0; margin:0 0 0 20px !important; }
.st-key-tb_leagues [data-testid="stButtonGroup"] button p{ font-family:'Oswald',sans-serif !important;
  font-size:14.5px !important; font-weight:400 !important; letter-spacing:.04em; text-transform:uppercase;
  color:var(--muted); white-space:nowrap; }
.st-key-tb_leagues [data-testid="stButtonGroup"] button p::first-letter{ font-size:9px; vertical-align:2px; }
.st-key-tb_leagues [data-testid="stButtonGroup"] button p::after{ font-family:'Inter',sans-serif;
  font-size:10px; letter-spacing:0; color:var(--mut2); margin-left:7px; text-transform:none; }
.st-key-tb_leagues [data-testid="stButtonGroup"] button:hover p{ color:var(--ink); }
.st-key-tb_leagues [data-testid="stButtonGroup"] button[kind="segmented_controlActive"]{
  border-bottom-color:var(--crimson) !important; }
.st-key-tb_leagues [data-testid="stButtonGroup"] button[kind="segmented_controlActive"] p{ color:var(--ink); }
.st-key-tb_leagues [data-testid="stButtonGroup"] button[kind="segmented_controlActive"] p::after{ color:var(--crimson); }

.st-key-navbar{ border-bottom:1px solid var(--line); margin-bottom:12px !important; }
.st-key-navbar [class*="st-key-nav_in_"] [data-testid="stButtonGroup"],
.st-key-navbar [class*="st-key-nav_in_"] [data-testid="stButtonGroup"] > div{ width:100%; border:0 !important; }
/* the tabs take the row; the Sleeper link takes only what it needs, and a tab
   never shrinks to "COMMAND CEN…" — past the edge the row scrolls instead */
.st-key-navbar [data-testid="stHorizontalBlock"]{ flex-wrap:nowrap !important; }
.st-key-navbar [data-testid="stHorizontalBlock"] > [data-testid="stColumn"]:first-child{ flex:1 1 auto !important; min-width:0 !important; width:auto !important; }
.st-key-navbar [data-testid="stHorizontalBlock"] > [data-testid="stColumn"]:last-child{ flex:0 0 auto !important; width:auto !important; min-width:0 !important; }
.st-key-navbar [class*="st-key-nav_in_"] [data-testid="stButtonGroup"]{ overflow-x:auto; scrollbar-width:none; }
.st-key-navbar [class*="st-key-nav_in_"] [data-testid="stButtonGroup"]::-webkit-scrollbar{ display:none; }
.st-key-navbar [class*="st-key-nav_in_"] [data-testid="stButtonGroup"] button{ flex:0 0 auto !important; }
.st-key-navbar [class*="st-key-nav_in_"] [data-testid="stButtonGroup"] button p{ overflow:visible !important; text-overflow:clip !important; }
/* the league rail keeps one line too */
.st-key-tb_league_pick [data-testid="stButtonGroup"] > div{ flex-wrap:nowrap !important; overflow-x:auto; scrollbar-width:none; }
.st-key-tb_league_pick [data-testid="stButtonGroup"] button{ flex:0 0 auto !important; }
@media (max-width:1180px){
  .tb-id{ flex-wrap:wrap; row-gap:3px; }
  .tb-wk-in{ flex-basis:100%; margin-left:0; font-size:11px; }
  .st-key-tb_leagues [data-testid="stButtonGroup"] button{ margin-left:12px !important; }
  .st-key-tb_leagues [data-testid="stButtonGroup"] button p{ font-size:12.5px !important; }
  .st-key-tb_leagues [data-testid="stButtonGroup"] button p::after{ margin-left:4px; }
}
/* More sits right after Trades: pushed to the far edge it left a dead gap on
   wide screens and, on mid widths, pushed the row past its box so it
   scrolled and clipped "WAIVERS" at the left */
.st-key-navbar [class*="st-key-nav_in_"] [data-testid="stButtonGroup"] > div{ flex-wrap:nowrap !important; overflow:visible; }
@media (max-width:1180px){
  .st-key-navbar [class*="st-key-nav_in_"] [data-testid="stButtonGroup"] button{ padding:10px 11px 11px !important; }
  .st-key-navbar [class*="st-key-nav_in_"] [data-testid="stButtonGroup"] button p{ font-size:14.5px !important; letter-spacing:.04em; }
  .st-key-navbar [class*="st-key-nav_in_"] [data-testid="stButtonGroup"] button[kind="segmented_controlActive"]::after{ left:11px; right:11px; }
}
.st-key-navbar .ws-ext{ justify-content:flex-end; margin:0; }
.st-key-tb_leagues [data-testid="stButtonGroup"], .st-key-tb_leagues [data-testid="stButtonGroup"] > div,
.st-key-tb_leagues [data-testid="stButtonGroup"] div:has(> button){ width:100%; justify-content:safe flex-end !important; }
.st-key-tb_league_pick, .st-key-navbar [class*="st-key-nav_in_"]{ width:100% !important; }
.st-key-tb_league_pick [data-testid="stButtonGroup"], .st-key-tb_league_pick [data-testid="stButtonGroup"] > div{ width:100% !important; }
/* Streamlit closes every button group with a flex:10000 ::after spacer, which
   eats the free space and pins the buttons left whatever justify-content says */
.st-key-tb_league_pick [data-testid="stButtonGroup"] > div::after,
.st-key-navbar [class*="st-key-nav_in_"] [data-testid="stButtonGroup"] > div::after{ content:none !important; display:none !important; }
.tb-wk-in{ margin-left:22px; text-align:left; }
.st-key-navbar [class*="st-key-nav_in_"] [data-testid="stButtonGroup"]{ gap:0 !important; }
.st-key-navbar [class*="st-key-nav_in_"] [data-testid="stButtonGroup"] button{ background:transparent !important;
  border:0 !important; border-radius:0 !important; box-shadow:none !important; padding:10px 16px 11px !important;
  position:relative; min-height:0; }
.st-key-navbar [class*="st-key-nav_in_"] [data-testid="stButtonGroup"] button p{
  font-family:'Oswald',sans-serif !important; font-weight:500 !important; font-size:16px !important;
  letter-spacing:.06em; text-transform:uppercase; color:var(--muted); white-space:nowrap; }
.st-key-navbar [class*="st-key-nav_in_"] [data-testid="stButtonGroup"] button:hover p{ color:var(--ink); }
.st-key-navbar [class*="st-key-nav_in_"] [data-testid="stButtonGroup"] button[kind="segmented_controlActive"] p{ color:var(--ink); }
.st-key-navbar [class*="st-key-nav_in_"] [data-testid="stButtonGroup"] button[kind="segmented_controlActive"]::after{
  content:""; position:absolute; left:16px; right:16px; bottom:-1px; height:3px; background:var(--crimson);
  border-radius:3px 3px 0 0; }

.st-key-navbar_more, .st-key-navbar_draft, .st-key-lineup_src{ position:relative; }
.st-key-navbar_more [data-testid="stButtonGroup"], .st-key-navbar_draft [data-testid="stButtonGroup"],
.st-key-lineup_src [data-testid="stButtonGroup"]{ gap:6px !important; align-items:center; }
/* the row's label sits on the CONTAINER, not inside the widget: Cloud's newer
   Streamlit nests the buttons differently, and a pseudo-element in there landed
   on its own line above the pills */
.st-key-navbar_more, .st-key-lineup_src{ padding-left:58px; }
.st-key-navbar_more::before, .st-key-lineup_src::before{ position:absolute; left:0; top:50%;
  transform:translateY(-50%); font-family:'Inter',sans-serif; font-size:10px;
  color:var(--mut2); }
.st-key-navbar_more::before{ content:"More"; }
.st-key-lineup_src::before{ content:"Source"; }
.st-key-navbar_more [data-testid="stButtonGroup"] button, .st-key-navbar_draft [data-testid="stButtonGroup"] button,
.st-key-lineup_src [data-testid="stButtonGroup"] button{ background:transparent !important; margin-right:6px !important;
  border:1px solid var(--line) !important; border-radius:20px !important; padding:4px 12px !important;
  min-height:0; box-shadow:none !important; }
.st-key-navbar_more [data-testid="stButtonGroup"] button p, .st-key-navbar_draft [data-testid="stButtonGroup"] button p,
.st-key-lineup_src [data-testid="stButtonGroup"] button p{ font-family:'Inter',sans-serif !important;
  font-size:12px !important; font-weight:400 !important; color:var(--muted); white-space:nowrap; }
.st-key-navbar_more [data-testid="stButtonGroup"] button[kind="segmented_controlActive"],
.st-key-navbar_draft [data-testid="stButtonGroup"] button[kind="segmented_controlActive"],
.st-key-lineup_src [data-testid="stButtonGroup"] button[kind="segmented_controlActive"]{
  background:var(--accent-fill) !important; border-color:var(--accent-fill) !important; }
.st-key-navbar_more [data-testid="stButtonGroup"] button[kind="segmented_controlActive"] p,
.st-key-navbar_draft [data-testid="stButtonGroup"] button[kind="segmented_controlActive"] p,
.st-key-lineup_src [data-testid="stButtonGroup"] button[kind="segmented_controlActive"] p{ color:#fff; }
@media (max-width:760px){
  .st-key-tb_leagues [data-testid="stButtonGroup"], .st-key-tb_leagues [data-testid="stButtonGroup"] > div,
  .st-key-tb_leagues [data-testid="stButtonGroup"] div:has(> button){ justify-content:flex-start !important; }
  .tb-wk-in{ margin-left:10px; overflow:hidden; text-overflow:ellipsis; }
  .st-key-tb_leagues [data-testid="stButtonGroup"] button{ margin:0 14px 0 0 !important; }
  .st-key-tb_leagues [data-testid="stButtonGroup"] button p{ font-size:12.5px !important; }
  .st-key-navbar [class*="st-key-nav_in_"] [data-testid="stButtonGroup"] button{ padding:9px 11px 10px !important; }
  .st-key-navbar [class*="st-key-nav_in_"] [data-testid="stButtonGroup"] button p{ font-size:14px !important; }
  .st-key-navbar [class*="st-key-nav_in_"] [data-testid="stButtonGroup"] button[kind="segmented_controlActive"]::after{ left:11px; right:11px; }
}
/* ---- movers: the ticker over the table ---- */
[class*="st-key-rk_tick"]{ margin:0 0 8px; }
[class*="st-key-rk_tick"] .stButton button{ border-radius:8px; padding:4px 8px; min-height:32px; white-space:nowrap; }
[class*="st-key-rk_tick"] .stButton button p{ font-size:12px; }
.rk-tk{ display:flex; align-items:center; height:32px; }
.rk-tk .k{ font-size:12px; color:var(--muted); white-space:nowrap; } .rk-tk .k b{ color:var(--ink); }
.rk-row.focus{ box-shadow:0 0 0 2px var(--num); border-radius:8px; }
/* ---- Live feed ---- */
[class*="st-key-lv_ctl"]{ background:var(--panel); border:1px solid var(--line); border-radius:12px;
  padding:6px 12px 2px; margin-bottom:10px; }
.lv-meta{ font-family:'Inter',sans-serif; font-size:11px; color:var(--mut2); text-align:right; padding-top:9px; }
.lv-meta b{ color:var(--ink); font-weight:600; }
.lv-meta .on{ color:var(--crimson); } .lv-meta .bad{ color:var(--red); }
.lv-game{ display:grid; grid-template-columns:150px 150px 120px 1fr; gap:12px; align-items:center;
  padding:8px 13px; border-radius:11px; background:var(--panel); border:1px solid var(--line);
  border-left:3px solid var(--line2); margin-bottom:6px; }
.lv-game.on{ border-left-color:var(--crimson); }
.lv-game.rz{ background:var(--accent-soft); }
.lv-game .tm{ display:flex; align-items:baseline; justify-content:space-between; gap:10px; }
.lv-game .tm b{ font-family:'Oswald',sans-serif; font-weight:600; font-size:13px; }
.lv-game .tm span{ font-family:'Inter',sans-serif; font-size:16px;
  font-weight:600; }
.lv-game .cl{ font-family:'Inter',sans-serif; font-size:11px; color:var(--ink);
  text-align:center; }
.lv-game .cl small{ display:block; font-size:11px;
  color:var(--mut2); }
.lv-game .cl small.rz{ color:var(--crimson); }
.lv-game .lp{ font-size:11px; color:var(--muted); line-height:1.35; overflow:hidden;
  display:-webkit-box; -webkit-line-clamp:2; -webkit-box-orient:vertical; }
/* ---- the live matchup, head to head (E1) --------------------------------
   One row per SLOT: his man on the left, the opponent's on the right, the
   position between them. Inside a card exactly one line is bright — the stat
   line — because the clock, the score and the projection are context, not
   news; the old row had a crimson pill, a bolded team score, a possession dot
   and a tint all at once, and nothing in it read as the loudest.
   The rail is the man's share of the slot's points, so a glance down the
   middle says which seats are being won without reading a number. */
/* ---- Waivers: the claim builder ---- */
.cb-budget{ background:var(--panel); border:1px solid var(--line); border-radius:13px; padding:11px 13px; margin:4px 0 10px; }
.cb-k{ display:flex; justify-content:space-between; align-items:baseline; }
.cb-k span{ font-family:'Inter',sans-serif; font-size:11px; color:var(--mut2); }
.cb-k b{ font-family:'Oswald',sans-serif; font-weight:600; font-size:24px; }
.cb-k small{ font-family:'Inter',sans-serif; font-size:12px; color:var(--mut2); font-weight:400; }
.cb-bar{ height:8px; border-radius:99px; background:var(--panel2); margin:9px 0 7px; display:flex; overflow:hidden; }
.cb-bar .spent{ background:var(--mut2); } .cb-bar .queued{ background:var(--crimson); }
.cb-l{ display:flex; justify-content:space-between; gap:10px; font-family:'Inter',sans-serif;
  font-size:11px; color:var(--mut2); }
.cb-l b{ color:var(--ink); } .cb-l .over{ color:var(--red); }
.cb-l i.q{ display:inline-block; width:7px; height:7px; border-radius:2px; background:var(--crimson); margin-right:5px; }
.cb-row{ display:grid; grid-template-columns:18px 38px 1fr 70px; gap:9px; align-items:center;
  background:var(--panel); border:1px solid var(--line); border-radius:12px 12px 4px 4px; padding:9px 11px; margin-top:8px; }
.cb-row .h2h-av,.cb-row .h2h-av .hs{ width:38px; height:38px; }
.cb-pr{ font-family:'Oswald',sans-serif; font-weight:600; font-size:16px; color:var(--mut2); text-align:center; }
.cb-t{ min-width:0; } .cb-t b{ font-family:'Oswald',sans-serif; font-weight:500; font-size:15px; display:block; }
.cb-t span{ font-size:11px; color:var(--mut2); }
.cb-v{ text-align:right; } .cb-v b{ font-family:'Oswald',sans-serif; font-weight:600; font-size:19px; display:block; }
.cb-v span{ font-family:'Inter',sans-serif; font-size:11px; color:var(--mut2); }
[class*="st-key-cbctl_"]{ background:#1b191a; border:1px solid var(--line); border-top:0; border-radius:0 0 12px 12px;
  padding:6px 10px 8px; margin-top:-8px; }
[class*="st-key-cbctl_"] [data-testid="stHorizontalBlock"]{ gap:6px; align-items:center; }
/* The controls stay ONE row even on a phone: Streamlit stacks columns below
   ~640px, which put the bid, the drop and three arrow buttons on five rows. */
[class*="st-key-cbctl_"] [data-testid="stHorizontalBlock"]{ flex-direction:row !important;
  flex-wrap:nowrap !important; }
[class*="st-key-cbctl_"] [data-testid="stColumn"]{ min-width:0 !important; width:auto !important; }
[class*="st-key-cbctl_"] [data-testid="stColumn"]:nth-child(1){ flex:2.2 1 0 !important; }
[class*="st-key-cbctl_"] [data-testid="stColumn"]:nth-child(2){ flex:3.2 1 0 !important; }
[class*="st-key-cbctl_"] [data-testid="stColumn"]:nth-child(n+3){ flex:0 0 34px !important; }
[class*="st-key-cbctl_"] .stButton button{ padding:3px 0; min-height:0; font-size:12px; border-radius:7px; }
.cb-empty{ font-size:12px; color:var(--mut2); border:1px dashed var(--line2); border-radius:11px; padding:10px 12px; margin:6px 0; }
.cb-go{ display:block; text-align:center; padding:10px 0; border-radius:11px; background:var(--crimson);
  color:#fff !important; font-weight:600; font-size:13.5px; text-decoration:none; margin:10px 0 4px; }

/* ---- Keepers: the tray and each player's price ladder ---- */
.kt-tray{ background:var(--panel); border:1px solid var(--line); border-radius:13px; padding:10px 12px; margin:4px 0 12px; }
.kt-k{ font-family:'Inter',sans-serif; font-size:11px; color:var(--mut2); }
.kt-slots{ display:grid; gap:8px; margin-top:9px; }
.kt-slot{ display:flex; flex-direction:column; align-items:center; gap:4px; padding:8px 0 7px; border-radius:10px;
  border:1px solid var(--line2); background:var(--panel2); min-width:0; }
.kt-slot.rk{ border-color:rgba(181,156,240,.45); }
.kt-slot .h2h-av,.kt-slot .h2h-av .hs{ width:36px; height:36px; }
.kt-slot b{ font-family:'Inter',sans-serif; font-size:11px; }
.kt-slot span{ font-size:11px; color:var(--muted); max-width:100%; overflow:hidden; text-overflow:ellipsis; white-space:nowrap; padding:0 4px; }
.kt-slot.empty{ opacity:.5; } .kt-empty{ width:36px; height:36px; border-radius:10px; border:1px dashed var(--line2); }
.kl-grid{ display:grid; grid-template-columns:repeat(2,minmax(0,1fr)); gap:8px; }
.kl-card{ background:var(--panel); border:1px solid var(--line); border-radius:12px; padding:10px 12px; }
.kl-card.keep{ border-color:rgba(95,220,143,.35); } .kl-card.blocked{ opacity:.6; }
.kl-head{ display:grid; grid-template-columns:38px 1fr auto; gap:10px; align-items:center; }
.kl-head .h2h-av,.kl-head .h2h-av .hs{ width:38px; height:38px; }
.kl-who{ min-width:0; } .kl-who b{ font-family:'Oswald',sans-serif; font-weight:500; font-size:15px; display:block; }
.kl-who span{ font-size:11px; color:var(--mut2); }
.kl-v{ text-align:right; } .kl-v b{ font-family:'Oswald',sans-serif; font-weight:600; font-size:15px; display:block; }
.kl-v span{ font-family:'Inter',sans-serif; font-size:11px; color:var(--mut2); }
.kl-v .g{ color:var(--green); } .kl-v .d{ color:var(--red); } .kl-v .m{ color:var(--mut2); }
.kl-ladder{ display:flex; align-items:center; gap:6px; margin-top:10px; }
.kl-st{ flex:1; min-width:0; border:1px solid var(--line2); border-radius:9px; padding:6px 8px; background:var(--panel2); }
.kl-st span{ display:block; font-family:'Inter',sans-serif; font-size:11px; color:var(--mut2); }
.kl-st b{ font-family:'Oswald',sans-serif; font-weight:600; font-size:15px; white-space:nowrap; }
.kl-st.now{ border-color:var(--crimson); background:rgba(232,84,95,.08); }
.kl-st.past{ opacity:.45; } .kl-st.adp b{ color:var(--amber); } .kl-st.end b,.kl-st.blocked b{ color:var(--mut2); }
.kl-st.rookie b{ color:var(--violet); font-size:12px; }
.kl-ar{ color:var(--mut2); font-size:12px; }
.kl-why{ font-size:11px; color:var(--mut2); margin-top:7px; }

/* ---- Today's inbox: one list across every league, in lock order ---- */
.ib-head{ padding:4px 2px 10px; }
.ib-head .k{ font-family:'Inter',sans-serif; font-size:11px;
  color:var(--crimson); }
.ib-head .t{ font-family:'Oswald',sans-serif; font-weight:500; font-size:24px; margin-top:4px; }
.ib-head .s{ font-size:12px; color:var(--mut2); margin-top:2px; }
.ib-item{ background:var(--panel); border:1px solid var(--line); border-left:3px solid var(--line2);
  border-radius:12px; padding:10px 12px 8px; }
.ib-item.ib-lock{ border-left-color:var(--amber);  }
.ib-item.ib-claim{ border-left-color:var(--green); }
.ib-item.ib-lineup{ border-left-color:var(--crimson); }
.ib-item .ib-tag{ display:flex; gap:8px; align-items:center; font-family:'Inter',sans-serif;
  font-size:11px; }
.ib-item .ib-kind{ color:var(--amber); } .ib-item.ib-claim .ib-kind{ color:var(--green); }
.ib-item.ib-lineup .ib-kind{ color:var(--crimson); }
.ib-item .ib-lg{ color:var(--ink); } .ib-item .ib-when{ margin-left:auto; color:var(--mut2); }
.ib-item .ib-row{ display:grid; grid-template-columns:38px 1fr auto; gap:10px; align-items:center; margin-top:8px; }
.ib-item .ib-row .h2h-av,.ib-item .ib-row .h2h-av .hs{ width:38px; height:38px; }
.ib-item .ib-txt b{ font-family:'Oswald',sans-serif; font-weight:500; font-size:15px; display:block; }
.ib-item .ib-txt span{ font-size:11.5px; color:var(--muted); }
.ib-item .ib-gain{ font-family:'Oswald',sans-serif; font-weight:600; font-size:20px; color:var(--green); }
.ib-item .ib-gain.dn{ color:var(--red); }
[class*="st-key-ibact_"]{ margin:-2px 0 8px; }
[class*="st-key-ibact_"] [data-testid="stHorizontalBlock"]{ gap:8px; }
[class*="st-key-ibact_"] .stButton button{ width:100%; border-radius:9px; font-size:12.5px; padding:6px 0; }
.ib-quiet{ font-family:'Inter',sans-serif; font-size:11px; color:var(--mut2);
  border:1px dashed var(--line2); border-radius:10px; padding:8px 11px; margin:4px 0 10px; }
.ib-strip{ display:grid; grid-template-columns:repeat(4,1fr); gap:6px; margin:6px 0 14px; }
.ib-strip .m{ background:var(--panel); border:1px solid var(--line); border-radius:10px; padding:7px 9px; }
.ib-strip b{ display:block; font-family:'Oswald',sans-serif; font-weight:500; font-size:12px; }
.ib-strip span{ font-family:'Oswald',sans-serif; font-weight:600; font-size:17px; }
.ib-strip .g{ color:var(--green); } .ib-strip .a{ color:var(--amber); } .ib-strip .d{ color:var(--red); }

/* the lock screen, for the public Cloud copy */
.lock{ text-align:center; padding:16vh 0 10px; }
.lock .t{ font-family:'Oswald',sans-serif; font-weight:600; font-size:28px; margin-top:14px; }
.lock .d{ color:var(--mut2); font-size:13px; margin-top:6px; }
[class*="st-key-lockbox"]{ max-width:260px; margin:10px auto 0; }

.h2h{ display:flex; flex-direction:column; gap:6px; }
.h2h-pair{ display:grid; grid-template-columns:1fr 58px 1fr; align-items:stretch; }
.h2h-side{ background:var(--panel); border:1px solid var(--line); border-radius:12px;
  padding:9px 13px 10px; display:grid; grid-template-columns:44px 1fr 74px; gap:12px;
  align-items:center; min-width:0; }
.h2h-side.l{ border-top-right-radius:4px; border-bottom-right-radius:4px; }
.h2h-side.r{ border-top-left-radius:4px; border-bottom-left-radius:4px;
  grid-template-columns:74px 1fr 44px; }
.h2h-side.on{ background:rgba(232,84,95,.07); border-color:rgba(232,84,95,.28); }
.h2h-side.done{ opacity:.78; }
.h2h-side.empty{ opacity:.6; }
.h2h-av{ position:relative; width:44px; height:44px; flex:none; }
.h2h-av .hs{ width:44px; height:44px; border-radius:11px; object-fit:cover;
  object-position:top center; background:var(--panel2); border:1px solid var(--line2); display:block; }
.h2h-av .tm{ position:absolute; width:18px; height:18px; bottom:-3px; object-fit:contain;
  background:var(--bg); border-radius:5px; padding:1px; border:1px solid var(--line); }
.h2h-av.l .tm{ right:-4px; } .h2h-av.r .tm{ left:-4px; }
.h2h-body{ min-width:0; }
.h2h-side.r .h2h-body{ text-align:right; }
.h2h-who{ display:flex; align-items:baseline; gap:7px; min-width:0; }
.h2h-side.r .h2h-who{ justify-content:flex-end; flex-direction:row-reverse; }
.h2h-who b{ font-family:'Oswald',sans-serif; font-weight:500; font-size:15px;
  white-space:nowrap; overflow:hidden; text-overflow:ellipsis; }
.h2h-who .pt{ font-family:'Inter',sans-serif; font-size:11px; color:var(--mut2); white-space:nowrap; }
.h2h-who .q{ font-family:'Inter',sans-serif; font-size:11px; color:var(--amber);
  border:1px solid rgba(240,179,87,.5); border-radius:4px; padding:0 3px; white-space:nowrap; }
.h2h-rail{ height:3px; border-radius:99px; background:var(--panel2); position:relative; margin:7px 0 6px; }
.h2h-rail i{ position:absolute; top:0; bottom:0; border-radius:99px;
  background:var(--bar); }
.h2h-side.l .h2h-rail i{ left:0; } .h2h-side.r .h2h-rail i{ right:0; }
.h2h-rail .dot{ position:absolute; top:50%; width:11px; height:11px; border-radius:50%;
  background:var(--crimson); transform:translate(-50%,-50%); border:2px solid var(--bg); }
.h2h-rail.pre i{ background:var(--line2); }
.h2h-rail.pre .dot{ background:var(--line2); width:9px; height:9px; }
.h2h-meta{ font-family:'Inter',sans-serif; font-size:11px; color:var(--mut2);
  font-variant-numeric:tabular-nums; white-space:nowrap; overflow:hidden; text-overflow:ellipsis; }
.h2h-rz{ font-family:'Inter',sans-serif; font-size:11px; font-weight:600; color:#fff; background:var(--crimson); border-radius:4px; padding:1px 4px;
  margin-right:5px; }
.h2h-stat{ margin-top:3px; font-family:'Inter',sans-serif; font-size:11px;
  color:var(--ink); white-space:nowrap; overflow:hidden; text-overflow:ellipsis; min-height:14px; }
.h2h-side.pre .h2h-stat{ color:var(--mut2); }
.h2h-val{ font-family:'Inter',sans-serif; font-variant-numeric:tabular-nums;
  text-align:right; white-space:nowrap; }
.h2h-side.r .h2h-val{ text-align:left; }
.h2h-val .pts{ font-family:'Oswald',sans-serif; font-weight:600; font-size:22px; line-height:1; }
.h2h-side.pre .h2h-val .pts{ color:var(--muted); font-weight:400; }
.h2h-val .p{ display:block; font-size:11px; margin-top:5px; color:var(--mut2); }
.h2h-val .p .up{ color:var(--green); } .h2h-val .p .dn{ color:var(--red); }
.h2h-mid{ display:flex; flex-direction:column; align-items:center; justify-content:center; gap:5px; }
.h2h-badge{ width:30px; height:30px; border-radius:9px; display:grid; place-items:center;
  font-family:'Inter',sans-serif; font-size:11px; font-weight:600;
  border:1px solid var(--line2); background:var(--panel2); color:var(--muted); }
.h2h-badge.QB{ color:#e879a6; border-color:rgba(232,121,166,.45); }
.h2h-badge.RB{ color:var(--green); border-color:rgba(127,216,180,.45); }
.h2h-badge.WR{ color:var(--wr); border-color:rgba(106,166,240,.45); }
.h2h-badge.TE{ color:var(--amber); border-color:rgba(240,179,87,.45); }
.h2h-badge.DST,.h2h-badge.DEF{ color:var(--violet); border-color:rgba(181,156,240,.45); }
.h2h-swing{ font-family:'Inter',sans-serif; font-size:11px; font-weight:600;
  font-variant-numeric:tabular-nums; }
.h2h-swing.me{ color:var(--crimson); } .h2h-swing.op{ color:var(--green); }
.h2h-swing.tie{ color:var(--mut2); }

/* drawer size: the same card, smaller. One component, two sizes — the
   all-leagues screen opens onto these rather than two stacked lineups. */
.h2h.sm{ gap:5px; }
.h2h.sm .h2h-pair{ grid-template-columns:1fr 50px 1fr; }
.h2h.sm .h2h-side{ padding:7px 11px 8px; grid-template-columns:34px 1fr 62px; gap:10px; }
.h2h.sm .h2h-side.r{ grid-template-columns:62px 1fr 34px; }
.h2h.sm .h2h-av,.h2h.sm .h2h-av .hs{ width:34px; height:34px; }
.h2h.sm .h2h-av .hs{ border-radius:9px; }
.h2h.sm .h2h-av .tm{ width:15px; height:15px; }
.h2h.sm .h2h-who b{ font-size:13.5px; }
.h2h.sm .h2h-val .pts{ font-size:19px; }
.h2h.sm .h2h-stat{ font-size:11px; }
.h2h.sm .h2h-badge{ width:27px; height:27px; font-size:11px; }

.lv-lu{ background:var(--panel); border:1px solid var(--line); border-radius:13px; overflow:hidden; }
.lv-lu .rw{ display:grid; grid-template-columns:44px 1fr 92px; gap:10px; align-items:center;
  padding:7px 13px; border-bottom:1px solid var(--line); }
.lv-lu .rw:last-child{ border-bottom:0; }
.lv-lu .rw.live{ background:rgba(232,84,95,.06); }
.lv-lu .rw.done .pl b{ color:var(--mut2); }
.lv-lu .sl{ font-family:'Inter',sans-serif; font-size:11px; font-weight:600;
  color:var(--mut2); }
.lv-lu .pl b{ display:block; font-size:13px; font-weight:600; }
.lv-lu .pl span{ display:block; font-family:'Inter',sans-serif; font-size:11px;
  color:var(--mut2); margin-top:1px; }
.lv-lu .pt{ font-family:'Inter',sans-serif; font-size:15px; font-weight:600;
  text-align:right; white-space:nowrap; }
.lv-lu .pt .d{ font-size:11px; margin-left:5px; padding:1px 5px; border-radius:5px; }
.lv-lu .pt .d.up{ color:var(--green); background:rgba(95,220,143,.14); }
.lv-lu .pt .d.dn{ color:var(--red); background:rgba(255,107,107,.14); }
.lv-ev{ display:grid; grid-template-columns:62px 1fr auto auto; gap:10px; align-items:center;
  padding:6px 13px; border-radius:9px; background:var(--panel); border:1px solid var(--line);
  margin-bottom:4px; font-size:12.5px; }
.lv-ev.me{ border-color:rgba(232,84,95,.35); }
.lv-ev .d{ font-family:'Oswald',sans-serif; font-weight:600; font-size:14px; text-align:center; }
.lv-ev .d.up{ color:var(--green); } .lv-ev .d.dn{ color:var(--red); }
.lv-ev .to, .lv-ev .ago{ font-family:'Inter',sans-serif; font-size:11px;
  color:var(--mut2); }
/* ---- Live, all leagues ---- */
[class*="st-key-la_ctl"]{ background:var(--panel); border:1px solid var(--line); border-radius:12px;
  padding:6px 12px 2px; margin-bottom:10px; }
.la-band{ display:grid; grid-template-columns:auto 1fr auto auto; gap:16px; align-items:center;
  padding:12px 16px; border-radius:13px; margin-bottom:10px; border:1px solid var(--line);
  background:var(--panel); }
.la-band .k{ font-family:'Inter',sans-serif; font-size:11px; color:var(--crimson); }
.la-band .k i{ display:inline-block; width:6px; height:6px; border-radius:50%; background:var(--crimson);
  margin-right:6px; animation:pcpulse 1.6s infinite; }
.la-band .t{ font-weight:600; font-size:15px; }
.la-band .t small{ display:block; font-weight:400; font-size:11.5px; color:var(--muted); margin-top:2px; }
.la-band .n{ text-align:right; font-family:'Oswald',sans-serif; font-weight:600; font-size:23px; line-height:1; }
.la-band .n.g{ color:var(--green); }
.la-band .n small{ display:block; font-family:'Inter',sans-serif; font-size:11px;
  font-weight:500; color:var(--mut2); margin-top:3px; }
.la-alert{ display:grid; grid-template-columns:auto 1fr auto; gap:12px; align-items:center;
  padding:11px 14px; border-radius:12px; margin-bottom:10px; border:1px solid rgba(232,84,95,.45);
  background:var(--accent-soft); }
.la-alert .ic{ width:30px; height:30px; border-radius:9px; display:grid; place-items:center;
  border:1px solid var(--crimson); color:var(--crimson); font-size:14px; animation:pcpulse 1.6s infinite; }
.la-alert .t{ font-weight:600; font-size:13px; }
.la-alert .d{ font-size:11.5px; color:var(--muted); margin-top:2px; }
.la-alert .n{ font-family:'Oswald',sans-serif; font-weight:600; font-size:17px; color:var(--crimson);
  white-space:nowrap; }
.la-games{ display:grid; grid-template-columns:repeat(3,1fr); gap:7px; margin-bottom:12px; }
.la-games .gm{ display:grid; grid-template-columns:1fr auto; gap:10px; align-items:center;
  padding:8px 12px; border-radius:11px; background:var(--panel); border:1px solid var(--line);
  border-left:2px solid var(--line2); }
.la-games .gm.on{ border-left-color:var(--crimson); }
.la-games .sc{ font-family:'Inter',sans-serif; font-size:11px; color:var(--muted);
  font-variant-numeric:tabular-nums; }
.la-games .sc b{ color:var(--ink); font-weight:500; }
.la-games .cl{ font-family:'Inter',sans-serif; font-size:11px; color:var(--mut2);
  margin-top:3px; display:block; }
.la-games .cl .rz{ color:#fff; background:var(--crimson); border-radius:4px; padding:1px 4px;
  margin-right:5px; font-size:11px; }
.la-games .ex{ text-align:right; font-family:'Inter',sans-serif; font-size:11px; color:var(--mut2); white-space:nowrap; }
.la-games .ex b{ display:block; font-family:'Oswald',sans-serif; font-weight:600; font-size:17px;
  color:var(--ink); }
.la-games .ex.hot b{ color:var(--crimson); }
/* the row + its drawer */
[class*="st-key-la_wrap_"]{ border:1px solid var(--line); border-radius:12px; background:var(--panel);
  padding:6px 10px 8px; margin-bottom:7px; }
[class*="st-key-la_wrap_"] [data-testid="stHorizontalBlock"]{ align-items:center; }
[class*="st-key-la_wrap_"] .stButton button{ border:0; background:none; color:var(--mut2);
  font-size:15px; padding:0; min-height:0; }
[class*="st-key-la_wrap_"] .stButton button:hover{ color:var(--crimson); }
.la-row{ display:grid; grid-template-columns:150px 1fr 120px 92px; gap:14px; align-items:center;
  border-left:3px solid var(--line2); padding-left:12px; }
.la-row.win{ border-left-color:var(--green); } .la-row.lose{ border-left-color:var(--red); }
.la-row.close{ border-left-color:var(--amber); }
.la-row .nm b{ display:block; font-family:'Oswald',sans-serif; font-weight:500; font-size:15px; }
.la-row .nm span{ display:block; font-family:'Inter',sans-serif; font-size:11px;
  color:var(--mut2); margin-top:2px; }
.la-row .mu{ display:grid; grid-template-columns:1fr auto 1fr; gap:14px; align-items:center; }
.la-row .side b{ display:block; font-size:12px; font-weight:600; white-space:nowrap; overflow:hidden;
  text-overflow:ellipsis; }
.la-row .side span{ font-family:'Oswald',sans-serif; font-weight:600; font-size:20px;
  font-variant-numeric:tabular-nums; }
.la-row .side.r{ text-align:right; } .la-row .side.r span{ color:var(--muted); }
/* the margin is the only coloured number in the row */
.la-row .d{ text-align:center; font-family:'Inter',sans-serif; font-size:11px;
  color:var(--mut2); white-space:nowrap; }
.la-row .d b{ display:block; font-family:'Oswald',sans-serif; font-size:14px; font-weight:600;
  margin-bottom:2px; }
.la-row .d b.up{ color:var(--green); } .la-row .d b.dn{ color:var(--red); }
.la-row .onnow{ display:flex; flex-direction:column; gap:3px; }
.la-row .onnow .p{ font-family:'Inter',sans-serif; font-size:11px; color:var(--muted);
  display:flex; justify-content:space-between; gap:8px; }
.la-row .onnow .p i{ width:4px; height:4px; border-radius:50%; background:var(--crimson);
  display:inline-block; margin-right:5px; animation:pcpulse 1.6s infinite; }
.la-row .onnow .none{ font-family:'Inter',sans-serif; font-size:11px;
  color:var(--mut2); }
.la-row .wp2{ text-align:right; font-family:'Oswald',sans-serif; font-weight:600; font-size:19px;
  font-variant-numeric:tabular-nums; }
.la-row .wp2.up{ color:var(--green); } .la-row .wp2.dn{ color:var(--red); }
.la-row .wp2 small{ display:block; font-family:'Inter',sans-serif; font-size:11px;
  font-weight:400; color:var(--mut2); margin-top:3px; }
.la-dr{ font-family:'Inter',sans-serif; font-size:11px; color:var(--mut2); margin:9px 0 6px; }
.la-bench{ margin-top:9px; }
.la-bench .k{ font-family:'Inter',sans-serif; font-size:11px; color:var(--mut2); display:block; margin-bottom:6px; }
.la-bench .chips{ display:flex; gap:6px; flex-wrap:wrap; }
.la-bench .b{ display:flex; align-items:center; gap:7px; padding:4px 9px; border-radius:8px;
  border:1px solid var(--line2); background:var(--panel); }
.la-bench .b .h2h-av,.la-bench .b .h2h-av .hs{ width:20px; height:20px; }
.la-bench .b .h2h-av .hs{ border-radius:6px; }
.la-bench .b .h2h-av .tm{ display:none; }
.la-bench .b b{ font-family:'Inter',sans-serif; font-size:11px; color:var(--ink);
  font-weight:500; }
.la-bench .b span{ font-family:'Inter',sans-serif; font-size:11px; color:var(--muted); }
.la-bench .none{ font-family:'Inter',sans-serif; font-size:11px; color:var(--mut2); }
.la-of{ display:grid; grid-template-columns:44px 1fr 76px; gap:11px; align-items:center;
  padding:8px 12px; border-radius:11px; background:var(--panel); border:1px solid var(--line);
  margin-bottom:5px; }
.la-of.mine{ border-color:rgba(232,84,95,.28); background:rgba(232,84,95,.06); }
.la-of.against{ border-color:rgba(95,220,143,.22); }
.la-of .t{ min-width:0; }
.la-of .who{ display:flex; align-items:baseline; gap:6px; }
.la-of .who b{ font-family:'Oswald',sans-serif; font-weight:500; font-size:14px; }
.la-of .who .pt{ font-family:'Inter',sans-serif; font-size:11px; color:var(--mut2); }
.la-of .lgs{ margin-top:4px; font-family:'Inter',sans-serif; font-size:11px;
  color:var(--mut2); white-space:nowrap; overflow:hidden; text-overflow:ellipsis; }
.la-of .lgs .mine{ color:var(--crimson); } .la-of .lgs .ag{ color:var(--green); }
.la-of .stat{ margin-top:3px; font-family:'Inter',sans-serif; font-size:11px;
  color:var(--ink); white-space:nowrap; overflow:hidden; text-overflow:ellipsis; }
.la-of .val{ text-align:right; font-family:'Inter',sans-serif;
  font-variant-numeric:tabular-nums; }
.la-of .val b{ display:block; font-family:'Oswald',sans-serif; font-weight:600; font-size:19px;
  line-height:1; }
.la-of .val small{ display:block; font-size:11px; color:var(--mut2); margin-top:4px; }
.la-ev{ display:grid; grid-template-columns:54px 1fr auto; gap:10px; align-items:center;
  padding:6px 12px; border-radius:9px; background:var(--panel); border:1px solid var(--line);
  margin-bottom:4px; font-size:12px; }
.la-ev.me{ border-color:rgba(232,84,95,.3); }
.la-ev .d{ font-family:'Oswald',sans-serif; font-weight:600; font-size:14px; color:var(--green);
  text-align:center; }
.la-ev .d.dn{ color:var(--red); }
.la-ev .who b{ font-weight:600; }
.la-ev .who span{ font-family:'Inter',sans-serif; font-size:11px; color:var(--mut2);
  margin-left:6px; }
.la-ev .ago{ font-family:'Inter',sans-serif; font-size:11px; color:var(--mut2); }
/* ranked actions */
.ws2-act{ display:grid; grid-template-columns:auto 1fr auto; gap:13px; align-items:center;
  padding:12px 14px; border-radius:13px; background:var(--panel); border:1px solid var(--line);
  border-left:4px solid var(--line2); margin-bottom:8px; }
.ws2-act.go{ border-left-color:var(--green); }
.ws2-act.warn{ border-left-color:var(--amber); }
.ws2-act.bad{ border-left-color:var(--red); }
.ws2-ic{ width:32px; height:32px; border-radius:10px; display:grid; place-items:center;
  font-size:14px; background:var(--panel2); border:1px solid var(--line2); }
.ws2-act.go .ws2-ic{ color:var(--green); border-color:var(--green); }
.ws2-act.warn .ws2-ic{ color:var(--amber); border-color:var(--amber); }
.ws2-act.bad .ws2-ic{ color:var(--red); border-color:var(--red); }
.ws2-act .t{ font-weight:600; font-size:13.5px; }
.ws2-act .d{ font-size:11.5px; color:var(--muted); margin-top:2px; line-height:1.4; }
.ws2-act .n{ font-family:'Oswald',sans-serif; font-weight:600; font-size:19px; white-space:nowrap;
  text-align:right; }
.ws2-act .n small{ display:block; font-size:11px; font-weight:500; color:var(--mut2); margin-top:2px; }
.ws2-act.go .n{ color:var(--green); } .ws2-act.warn .n{ color:var(--amber); }
.ws2-act.bad .n{ color:var(--red); }
.ws2-quiet{ padding:10px 14px; border-radius:13px; background:var(--panel);
  border:1px dashed var(--line2); color:var(--muted); font-size:12px; }
/* the lineup as bars */
.ws2-lu{ background:var(--panel); border:1px solid var(--line); border-radius:14px; overflow:hidden; }
.ws2-lu .hd, .ws2-lu .rw{ display:grid; grid-template-columns:42px 1fr 96px 62px; gap:10px;
  align-items:center; padding:9px 13px; }
.ws2-lu .hd{ font-size:11px; color:var(--mut2);
  border-bottom:1px solid var(--line); }
.ws2-lu .rw{ border-bottom:1px solid var(--line2); }
.ws2-lu .rw:last-child{ border-bottom:0; }
.ws2-lu .rw.hot{ background:var(--amber-bg, rgba(240,179,87,.10)); }
.ws2-slot{ font-size:11px; font-weight:600; padding:3px 0; text-align:center;
  border-radius:6px; background:var(--panel2); color:var(--mut2); }
.ws2-pl2 b{ font-weight:600; font-size:13px; }
.ws2-pl2 span{ font-size:11px; color:var(--mut2); }
.ws2-mtr{ height:8px; border-radius:999px; background:var(--panel2); overflow:hidden; }
.ws2-mtr i{ display:block; height:100%; border-radius:999px; }
.ws2-pj{ font-size:13px; font-weight:600; text-align:right; }
.ws2-pj.zero{ color:var(--mut2); font-weight:400; }
.ws-q{ color:var(--amber); font-size:11px; margin-left:5px; }

/* ---- PICK STRIP. The pick card, at a tenth of the height. The full card was
   277px, so the war room's middle column held one and a half of them — and on
   the clock the job is COMPARISON, which a screen showing one player cannot do.
   Ten of these fit in the space one card used. What survives: who he is, the
   value that ranks him, survival (the only figure that says now-or-never), and
   one reason folded into the subtitle. ---- */
.pk3{ display:grid; grid-template-columns:34px minmax(0,1fr) auto auto; gap:11px;
  align-items:center; padding:8px 11px 8px 8px; border-radius:11px; background:var(--panel);
  border:1px solid var(--line); border-left:4px solid var(--line2);
  position:relative; overflow:hidden; }
.pk3:before{ content:""; position:absolute; left:0; top:0; bottom:0; width:120px;
  pointer-events:none; background:linear-gradient(90deg,var(--tc,transparent),transparent); }
.pk3 > *{ position:relative; }
.pk3.go{ border-left-color:var(--green); } .pk3.warn{ border-left-color:var(--amber); }
.pk3.bad{ border-left-color:var(--red); }
.pk3 img{ width:34px; height:34px; border-radius:9px; object-fit:cover;
  background:rgba(255,255,255,.9); }
.pk3 .nm b{ display:block; font-family:'Oswald',sans-serif; font-weight:600; font-size:14.5px;
  line-height:1.1; white-space:nowrap; overflow:hidden;
  text-overflow:ellipsis; }
.pk3 .nm span{ display:block; font-size:9.5px; color:var(--mut2); white-space:nowrap;
  overflow:hidden; text-overflow:ellipsis; margin-top:2px; }
.pk3 .nm span i{ font-style:normal; color:var(--ink); }
.pk3 .nm span i.go{ color:var(--green); } .pk3 .nm span i.warn{ color:var(--amber); }
.pk3 .nm span i.bad{ color:var(--red); }
.pk3 .sv{ font-size:12px; font-weight:600; width:44px; text-align:right; }
.pk3 .sv small{ display:block; font-size:8px; font-weight:500; color:var(--mut2); margin-top:2px; }
.pk3 .sv.hi{ color:var(--green); } .pk3 .sv.mid{ color:var(--amber); }
.pk3 .sv.lo{ color:var(--red); }
.pk3 .val{ font-family:'Oswald',sans-serif; font-weight:600; font-size:19px; line-height:1;
  text-align:right; white-space:nowrap; }
.pk3 .val small{ display:block; font-size:8px; font-weight:500; color:var(--mut2); margin-top:3px; }
.pk3 .val.on{ color:var(--green); } .pk3 .val.off{ color:var(--mut2); }
/* The Draft button beside a strip must stay on ONE line — wrapped to "Dra/ft" it
   is both ugly and taller than the strip it sits next to, which undoes the point. */
[class*="_pcd2_"] button, [class*="_pcq2_"] button{ white-space:nowrap; padding:6px 2px;
  font-size:10.5px; }

/* ============================ PHONE =======================================
   The in-season screens are a dense desktop board by design, and that is the
   right call on a laptop. On a phone the same markup has to become a LIST: the
   fixed grids (a 150px name column, an eleven-column ranking board) do not
   narrow, they overlap — which is exactly what they did.

   The rule here is the same everywhere: a horizontal grid becomes a stack, a
   wide strip of controls becomes a horizontally scrollable strip, and any cell
   that loses its column header grows a label of its own (`data-k`).

   Streamlit already stacks its own st.columns below ~640px, so this only has to
   deal with the app's own CSS grids and the few strips that must NOT stack. */
@media (max-width:760px){
  .kl-grid{ grid-template-columns:1fr; }
  /* Two men side by side do not fit a phone, so the slot becomes three stacked
     bands with the position in the middle — the same reading order, top to
     bottom instead of left to right. */
  /* The two men stack, and BOTH read left to right: face, name, line, points.
     Mirroring the opponent works across a gutter and not down a column — on a
     phone it just makes every other name start in a different place. The
     opponent is told apart by sitting under the badge and by a darker panel. */
  .h2h-pair{ grid-template-columns:1fr; gap:0; }
  .h2h-side.l,.h2h-side.r{ grid-template-columns:38px 1fr 62px; text-align:left; }
  .h2h-side.l{ border-bottom-left-radius:4px; border-bottom-right-radius:4px; }
  .h2h-side.r{ border-top-left-radius:4px; border-top-right-radius:4px; background:#1c1a1b; }
  .h2h-side.r.on{ background:rgba(232,84,95,.055); }
  .h2h-side.r .h2h-body{ text-align:left; }
  .h2h-side.r .h2h-who{ justify-content:flex-start; flex-direction:row; }
  .h2h-side.r .h2h-meta,.h2h-side.r .h2h-stat{ text-align:left; }
  .h2h-side.r .h2h-rail i{ right:auto; left:0; }
  .h2h-side.r .h2h-val{ text-align:right; order:3; }
  .h2h-side.r .h2h-av{ order:1; } .h2h-side.r .h2h-body{ order:2; }
  .h2h-av,.h2h-av .hs{ width:38px; height:38px; }
  .h2h-who b{ font-size:14px; }
  .h2h-val .pts{ font-size:19px; }
  .h2h-mid{ flex-direction:row; gap:9px; justify-content:center; padding:4px 0; }
  .h2h-badge{ width:24px; height:24px; font-size:11px; }
  /* the drawer's smaller card stacks too — its own rules are later in the
     sheet, so they have to be restated here or they win at phone width. */
  .h2h.sm .h2h-pair{ grid-template-columns:1fr; }
  .h2h.sm .h2h-side.l,.h2h.sm .h2h-side.r{ grid-template-columns:34px 1fr 58px; }

  .block-container{ padding:.4rem .55rem 2.5rem !important; }

  /* ---- header: identity, the league switcher, the week line ---- */
  .tb-id .bs-word{ font-size:14px; }
  .tb-row{ min-height:26px; gap:7px; }
  .tb-name{ font-size:14px; }
  [class*="st-key-tb_leagues"] [data-testid="stButtonGroup"] button{ padding:4px 9px;
    font-size:11.5px; }
  .tb-wk{ text-align:left; font-size:11px; }
  .tb-pills{ gap:4px; } .tb-pill{ font-size:11px; padding:3px 7px; }

  /* EVERY segmented strip — tabs, the league switcher, the Rankings controls —
     scrolls sideways instead of wrapping or squeezing. In Streamlit 1.50 these
     are <button>s inside [data-testid="stButtonGroup"], NOT a radiogroup of
     labels, and they default to `flex:0 1 auto`, which is what turned seven
     tabs into "Com… L… R…" instead of letting them run off the edge. */
  [class*="st-key-navbar"] [data-testid="stButtonGroup"],
  [class*="st-key-rk_ctl"] [data-testid="stButtonGroup"],
  [class*="st-key-tb_leagues"] [data-testid="stButtonGroup"],
  [class*="st-key-lineup_src"] [data-testid="stButtonGroup"]{ overflow-x:auto;
    scrollbar-width:none; max-width:100%; }
  [class*="st-key-navbar"] [data-testid="stButtonGroup"]::-webkit-scrollbar,
  [class*="st-key-rk_ctl"] [data-testid="stButtonGroup"]::-webkit-scrollbar,
  [class*="st-key-tb_leagues"] [data-testid="stButtonGroup"]::-webkit-scrollbar,
  [class*="st-key-lineup_src"] [data-testid="stButtonGroup"]::-webkit-scrollbar{ display:none; }
  [class*="st-key-navbar"] [data-testid="stButtonGroup"] > div,
  [class*="st-key-rk_ctl"] [data-testid="stButtonGroup"] > div,
  [class*="st-key-tb_leagues"] [data-testid="stButtonGroup"] > div,
  [class*="st-key-lineup_src"] [data-testid="stButtonGroup"] > div{ flex-wrap:nowrap; }
  [class*="st-key-navbar"] [data-testid="stButtonGroup"] button,
  [class*="st-key-rk_ctl"] [data-testid="stButtonGroup"] button,
  [class*="st-key-tb_leagues"] [data-testid="stButtonGroup"] button,
  [class*="st-key-lineup_src"] [data-testid="stButtonGroup"] button{ flex:0 0 auto;
    white-space:nowrap; }
  [class*="st-key-navbar"] [data-testid="stButtonGroup"] button{ padding:7px 12px;
    font-size:12.5px; }
  [class*="st-key-tb_more"]{ max-width:110px; margin-left:auto; }
  .ws-ext{ justify-content:flex-start; overflow-x:auto; flex-wrap:nowrap;
    scrollbar-width:none; margin-top:8px; }
  .ws-ext::-webkit-scrollbar{ display:none; }
  .ws-ext span{ display:none; }              /* "on Sleeper" — the links say it */
  .ws-ext a{ flex:none; }

  /* ---- Home: one league per card, not three columns ---- */
  .dayband{ grid-template-columns:1fr auto; gap:10px; padding:10px 12px; }
  .dayband > div:nth-child(2){ display:none; }   /* the desktop spacer would wrap the count */
  .dayband .t{ font-size:13px; } .dayband .t small{ font-size:11px; }
  .lg{ grid-template-columns:1fr; gap:9px; padding:11px 12px; }
  .la-row,.la-row.win,.la-row.lose,.la-row.close{ border-left:0; padding-left:0; }
.lg .nm b{ font-size:15px; }
  .lg .mu{ grid-template-columns:1fr auto 1fr; gap:8px; }
  .lg .side b{ font-size:12px; } .lg .side span{ font-size:14px; }
  .lg .wp{ width:72px; }
  .lg .chips{ flex-direction:row; flex-wrap:wrap; gap:6px; }
  .lg .chip{ text-align:left; }
  [class*="st-key-hmrow_"] .stButton button{ padding:9px 6px; }

  /* ---- the week hero ---- */
  /* the middle cell (week pill, "projected") takes its own line, so the two
     sides get half the screen each instead of "Brand…" vs "Jorda…" */
  .ws2-top{ padding:14px 13px 11px; }
  .ws2-score{ grid-template-columns:1fr 1fr; gap:7px; row-gap:5px; }
  .ws2-score .ws2-vs{ grid-column:1 / -1; order:-1; }
  .ws2-badge{ width:34px; height:34px; border-radius:10px; font-size:12px; }
  .ws2-who b{ font-size:14px; } .ws2-who span{ font-size:11px; }
  .ws2-num{ font-size:32px; }
  .ws2-tiles{ grid-template-columns:repeat(2,1fr); }
  .ws2-tile .v{ font-size:18px; }
  .ws2-prob{ padding:0 13px 12px; }

  /* actions, the lineup bars, still-to-play */
  .ws2-act{ grid-template-columns:auto 1fr auto; gap:9px; padding:10px 11px; }
  .ws2-act .ic, .ws2-ic{ width:26px; height:26px; font-size:12px; }
  .ws2-act .t{ font-size:12.5px; } .ws2-act .d{ font-size:11px; }
  .ws2-act .n{ font-size:15px; }
  .ws2-lu .hd, .ws2-lu .rw{ grid-template-columns:34px 1fr 54px 44px; gap:7px; }
  .ws2-left{ grid-template-columns:1fr; }

  /* ---- Lineup: the two columns become two stacked lists ---- */
  .lc-two{ grid-template-columns:1fr; gap:10px; }
  .lc-mid{ display:none; }                   /* the arrow gutter has no column to sit in */
  .lc-col .rw{ grid-template-columns:36px 1fr 60px 44px; gap:7px; min-height:46px;
    padding:7px 11px; }
  .lc-col .pl b{ font-size:12.5px; } .lc-col .pl > span{ font-size:10.5px; }
  .lc-col .kick{ font-size:9.5px; } .lc-col .pj{ font-size:11px; }
  .lc-steps ol{ font-size:12px; }

  /* ---- Rankings: a card per player, every cell labelled ---- */
  /* the sort headers stay ONE row and scroll; stacked they would be eleven
     full-width buttons before the first player */
  [class*="st-key-rk_hd"] [data-testid="stHorizontalBlock"]{ flex-wrap:nowrap;
    overflow-x:auto; gap:5px !important; scrollbar-width:none; }
  [class*="st-key-rk_hd"] [data-testid="stHorizontalBlock"]::-webkit-scrollbar{ display:none; }
  [class*="st-key-rk_hd"] [data-testid="stHorizontalBlock"] > div{ flex:0 0 auto !important;
    width:auto !important; min-width:0 !important; }
  [class*="st-key-rk_hd"] .rk-hl{ display:none; }   /* labels ride on the cells now */


  [class*="st-key-rk_tick"] [data-testid="stHorizontalBlock"]{ flex-wrap:nowrap;
    overflow-x:auto; scrollbar-width:none; }
  [class*="st-key-rk_tick"] [data-testid="stHorizontalBlock"]::-webkit-scrollbar{ display:none; }
  [class*="st-key-rk_tick"] [data-testid="stHorizontalBlock"] > div{ flex:0 0 auto !important;
    width:auto !important; min-width:0 !important; }

  /* the headings are gone on a phone, so each number carries its own */
  .rk-hd{ display:none; }
  .rk-row{ grid-template-columns:repeat(4,minmax(0,1fr)); gap:8px 12px; padding:12px 4px; align-items:start; }
  [class*="st-key-rk_hd"] [data-testid="stHorizontalBlock"]{ gap:4px !important; }
  [class*="st-key-rk_hd"] .stButton button[kind]{ min-height:40px; padding:0 8px !important; }
  .rk-row .pl{ grid-column:1 / -1; }
  .rk-row .own{ grid-column:1 / -1; white-space:normal; }
  .rk-row .opp{ grid-column:1 / -1; text-align:left; margin-top:-4px; color:var(--muted); }
  .rk-row .opp small{ display:inline; margin-left:8px; }
  .rk-row .c{ text-align:left; }
  .rk-row .c::before{ content:attr(data-k); display:block; font-size:11px; font-weight:400; line-height:16px; color:var(--mut2);
    overflow:hidden; text-overflow:ellipsis; white-space:nowrap; }
  .rk-row .c.ln{ white-space:normal; }
  .rk-row .own[data-k]::before{ content:attr(data-k); margin-right:8px; color:var(--mut2); }

  .lv-game{ grid-template-columns:1fr 1fr; gap:6px; }
  .lv-game .cl{ grid-column:1 / -1; text-align:left; }
  .lv-game .lp{ grid-column:1 / -1; }
  .lv-meta{ text-align:left; }
  .lv-lu .rw{ grid-template-columns:36px 1fr 76px; gap:7px; }
  .la-band{ grid-template-columns:1fr auto; }
  .la-band > div:nth-child(2){ display:none; }
  .la-games{ grid-template-columns:1fr; }
  .la-row{ grid-template-columns:1fr; gap:8px; }
  .la-row .wp2{ text-align:left; }
  .la-of{ grid-template-columns:36px 1fr 62px; }
  /* ---- tables: scroll rather than crush ---- */
  table.ws-t{ display:block; overflow-x:auto; white-space:nowrap; }
  table.ws-t.ws-fixed{ table-layout:auto; }
  .ws-h{ margin:14px 0 8px; }

  /* ---- pick cards / draft strips, for the weeks they matter ---- */
  .pc2-two{ grid-template-columns:1fr; }
  /* .pc2-cells is four LABELS then four VALUES — a 4-col grid whose two rows
     pair up. Narrowing it to two columns split every label from its number. */
  .pc2-cells{ font-size:10px; gap:4px; }
  .pc2-cells > div{ padding:0 2px; }
  .cs-cols{ grid-template-columns:repeat(2,minmax(0,1fr)); }
  .dr-cheat{ grid-template-columns:repeat(2,1fr); }
  .st-wrap{ grid-template-columns:1fr; }
}
/* ---- Playoffs: next season's draft lottery ---- */
.lt{ margin-top:12px; }
.lt-row{ display:grid; grid-template-columns:minmax(220px,1fr) 1.4fr; gap:14px; align-items:end; padding:10px 0; border-top:1px solid var(--line); }
.lt-row:first-of-type{ border-top:0; }
.lt-l b{ font-family:'Oswald',sans-serif; font-weight:500; font-size:15px; color:var(--ink); display:block; }
.lt-l span{ display:block; font-size:12px; color:var(--muted); margin-top:2px; } .lt-l span b{ display:inline; font-size:13px; color:var(--green); }
.lt-bars{ display:flex; gap:6px; align-items:flex-end; height:84px; }
.lt-c{ flex:1; display:flex; flex-direction:column; align-items:center; justify-content:flex-end; gap:3px; }
.lt-c i{ width:100%; border-radius:4px 4px 1px 1px; background:var(--muted); opacity:.5; display:block; }
.lt-c i.g{ background:var(--green); opacity:.9; }
.lt-c b{ font-family:'Inter',sans-serif; font-size:11px; color:var(--muted); font-weight:500; }
.lt-c span{ font-family:'Inter',sans-serif; font-size:11px; color:var(--mut2); }
@media (max-width:760px){ .lt-row{ grid-template-columns:1fr; } }

/* ---- byes through the playoffs ---- */
.bp-lead{ font-size:13px; color:var(--muted); margin:2px 0 10px; } .bp-lead b{ color:var(--red); font-family:'Oswald',sans-serif; font-weight:500; font-size:15px; }
.bp-g{ width:100%; border-collapse:separate; border-spacing:3px; font-size:11.5px; }
.bp-g th{ font-family:'Inter',sans-serif; font-size:11px; color:var(--mut2); font-weight:500; } .bp-g th.po{ color:var(--amber); }
.bp-g td{ background:var(--panel2); border-radius:4px; height:22px; text-align:center; } .bp-g td.po{ background:rgba(240,179,87,.1); }
.bp-g td i{ display:inline-block; width:5px; height:5px; border-radius:50%; background:var(--line2); }
.bp-g td.bye{ background:rgba(255,107,107,.28); color:#ffb0b0; font-family:'Inter',sans-serif; font-size:11px; }
.bp-g td.bye.po{ background:rgba(255,107,107,.5); color:#fff; }
.bp-g td.nm{ background:none; text-align:left; white-space:nowrap; padding-right:8px; color:var(--ink); }
.bp-g tr.tot td{ background:none; font-family:'Inter',sans-serif; font-weight:600; color:var(--muted); }
.bp-g tr.tot td.bad{ color:var(--red); } .bp-g tr.tot td.warn{ color:var(--amber); }
.bp-ps{ font-family:'Inter',sans-serif; font-size:11px; color:var(--mut2); margin-right:6px; display:inline-block; min-width:30px; }
.bp-fix{ display:grid; grid-template-columns:90px 1fr; gap:8px; font-size:12px; color:var(--muted); padding:6px 0; border-top:1px solid var(--line); }
.bp-fix span{ font-family:'Inter',sans-serif; font-size:11px; color:var(--amber); } .bp-fix b{ color:var(--ink); }
/* ---- league GM board ---- */
.gm-t{ width:100%; border-collapse:collapse; font-size:12.5px; }
.gm-t th{ font-family:'Inter',sans-serif; font-size:11px; color:var(--mut2); text-align:left; font-weight:500; padding:6px; border-bottom:1px solid var(--line); }
.gm-t td{ padding:7px 6px; border-bottom:1px solid var(--line); color:var(--ink); } .gm-t tr.me td{ font-weight:600; }
.gm-t td.n{ font-family:'Inter',sans-serif; } .gm-t td.sm{ font-size:11.5px; color:var(--muted); }
.gm-md{ font-family:'Inter',sans-serif; font-size:11px; padding:2px 7px; border-radius:999px; border:1px solid var(--line2); }
.gm-md.contend{ color:var(--green); border-color:rgba(95,220,143,.5); } .gm-md.seller{ color:var(--red); border-color:rgba(255,107,107,.5); } .gm-md.bubble{ color:var(--amber); border-color:rgba(240,179,87,.5); }
.gm-m{ margin-top:10px; } .gm-m div{ font-size:12.5px; color:var(--muted); padding:5px 0; } .gm-m b{ color:var(--green); }
/* ---- next year's draft preview ---- */
.dp-pks{ display:grid; grid-template-columns:repeat(auto-fill,minmax(150px,1fr)); gap:8px; margin-top:8px; }
.dp-pk{ background:var(--panel2); border:1px solid var(--line2); border-radius:10px; padding:9px 10px; }
.dp-pk b{ font-family:'Oswald',sans-serif; font-weight:600; font-size:16px; display:block; color:var(--ink); }
.dp-pk span{ font-family:'Inter',sans-serif; font-size:11px; color:var(--mut2); display:block; }
.dp-pk em{ font-style:normal; font-weight:600; font-size:13px; display:block; margin-top:6px; color:var(--ink); }
.dp-pk i{ font-style:normal; font-size:11px; color:var(--muted); }
.dp-drs{ display:flex; gap:16px; flex-wrap:wrap; margin-top:10px; font-size:12px; color:var(--muted); }
.dp-dr b{ font-family:'Inter',sans-serif; color:var(--ink); margin-right:6px; }

/* ==== tab heroes (the editorial cover on every tab) ======================
   The crimson block from the tank screen, on every tab: cream Anton number,
   its sentence, the player multiplied into the red. */
.bh{ position:relative; display:grid; grid-template-columns:1fr; align-items:end; background:var(--brick);
  border:0; border-radius:12px; overflow:hidden; min-height:220px; margin:0 0 12px; }
.bh.has-grid{ grid-template-columns:1fr auto; }
.bh-l{ position:relative; z-index:2; padding:18px 24px 20px; }
.bh-k{ display:block; font-size:11px; font-weight:600; color:var(--on-brick); }
.bh-n{ display:block; font-family:'Anton',sans-serif; font-weight:400; color:var(--cream); line-height:.92;
  margin-top:22px; background:none !important; padding:0 !important; }
.bh-n.bh-xl{ font-size:140px; } .bh-n.bh-lg{ font-size:112px; } .bh-n.bh-md{ font-size:84px; }
.bh-l em{ display:block; font-family:'Inter',sans-serif; font-style:normal; font-weight:500; font-size:25px;
  color:var(--cream); margin-top:8px; max-width:46ch; line-height:1.25; }
.bh-l em b{ font-style:normal; color:#fff; text-decoration:underline; text-decoration-color:rgba(243,234,216,.45);
  text-underline-offset:4px; }
.bh-grid{ position:relative; z-index:2; display:grid; grid-template-columns:repeat(2,minmax(140px,1fr)); align-self:stretch;
  border-left:1px solid rgba(243,234,216,.22); background:rgba(17,15,16,.18); }
.bh-grid div{ padding:12px 16px; border-bottom:1px solid rgba(243,234,216,.18); border-right:1px solid rgba(243,234,216,.18); }
.bh-grid span{ display:block; font-size:11px; color:var(--on-brick); }
.bh-grid b{ display:block; font-family:'Anton',sans-serif; font-weight:400; font-size:38px; color:var(--cream); line-height:1.15; }
.bh-grid i{ font-style:normal; font-size:12px; color:var(--on-brick); }
.bh-duo{ position:absolute; right:3%; bottom:0; height:118%; max-height:330px; object-fit:cover; z-index:1;
  filter:grayscale(1) contrast(1.15); mix-blend-mode:multiply; opacity:.92; }
.bh.has-grid .bh-duo{ display:none; }
@media (max-width:760px){
  .bh{ min-height:180px; } .bh.has-grid{ grid-template-columns:1fr; }
  .bh-grid{ border-left:0; border-top:1px solid rgba(243,234,216,.22); }
  .bh-n.bh-xl{ font-size:104px; } .bh-n.bh-lg{ font-size:84px; } .bh-n.bh-md{ font-size:64px; }
  .bh-l em{ font-size:20px; } .bh-duo{ opacity:.6; height:100%; right:0; }
}
/* the ink tone: a status hero is black with a thin red edge */
.bh.ink{ background:var(--coal); box-shadow:inset 0 0 0 1px var(--coal-line); }
.bh.ink::after{ content:""; position:absolute; left:0; top:0; bottom:0; width:5px; background:var(--brick); z-index:3; }
.bh.ink .bh-k,.bh.ink .bh-grid span,.bh.ink .bh-grid i{ color:var(--coal-mut); }
.bh.ink .bh-grid{ background:rgba(165,39,51,.08); border-left-color:var(--coal-line); }
.bh.ink .bh-grid div{ border-color:var(--coal-line); }
/* the thumbs carry a light backdrop: on black it is faded out from the edges,
   anchored to the bottom, and never glows */
.bh.ink .bh-duo{ mix-blend-mode:normal; opacity:.85; bottom:0; height:112%; right:4%;
  filter:grayscale(1) contrast(1.2) brightness(.92);
  -webkit-mask-image:radial-gradient(ellipse 56% 92% at 50% 100%,#000 62%,transparent 100%);
  mask-image:radial-gradient(ellipse 56% 92% at 50% 100%,#000 62%,transparent 100%); }

/* ==== the scoreboard (Live, Matchup) ===================================== */
.xb{ display:grid; grid-template-columns:1fr 300px 1fr; border-radius:12px 12px 0 0; overflow:hidden; min-height:176px; }
.xb-side{ display:flex; align-items:flex-end; gap:14px; padding:14px 20px; overflow:hidden; min-width:0; }
/* both sides hug the middle: scores sit beside the win %, photos on the outside */
.xb-side.me{ background:var(--brick); justify-content:flex-end; }
.xb-side.op{ background:var(--coal); justify-content:flex-start; box-shadow:inset 0 0 0 1px var(--coal-line); }
.xb-ph{ height:196px; width:auto; max-width:none; aspect-ratio:350 / 254; object-fit:cover; object-position:center top;
  filter:grayscale(1) contrast(1.2); margin:0 0 -26px; flex:none; }
.xb-ph.none{ display:none; }
.xb-side.me .xb-ph{ mix-blend-mode:multiply; }
/* the thumbs carry a light backdrop: on black it is faded out from the edges */
.xb-side.op .xb-ph{ opacity:.62; filter:grayscale(1) contrast(1.25) brightness(.9);
  -webkit-mask-image:radial-gradient(ellipse 50% 58% at 50% 46%,#000 52%,transparent 100%);
  mask-image:radial-gradient(ellipse 50% 58% at 50% 46%,#000 52%,transparent 100%); }
.xb-t{ min-width:0; } .xb-t.r{ text-align:right; }
.xb-t span{ display:block; font-size:11px; font-weight:600; color:var(--on-brick);
  white-space:nowrap; overflow:hidden; text-overflow:ellipsis; }
.xb-side.op .xb-t span{ color:var(--coal-mut); }
.xb-t b{ display:block; font-family:'Anton',sans-serif; font-weight:400; font-size:76px; line-height:.98; color:var(--cream); }
.xb-side.op .xb-t b{ color:#cfc6c8; }
.xb-t i{ font-style:normal; font-size:12px; color:var(--on-brick); } .xb-side.op .xb-t i{ color:#a2989c; }
.xb-mid{ background:#0d0c0c; box-shadow:inset 0 1px 0 var(--coal-line), inset 0 -1px 0 var(--coal-line); display:flex; flex-direction:column;
  align-items:center; justify-content:center; padding:10px; }
.xb-k{ font-family:'Inter',sans-serif; font-size:11px; color:var(--crimson); }
.xb-mid b{ font-family:'Anton',sans-serif; font-weight:400; font-size:86px; line-height:1; color:var(--cream); }
.xb-mid sup{ font-size:32px; }
.xb-mid em{ font-family:'Inter',sans-serif; font-style:normal; font-size:16px; color:#a2989c; }
.xb-bar{ width:80%; height:6px; background:#3a3436; border-radius:99px; margin-top:10px; overflow:hidden; }
.xb-bar i{ display:block; height:100%; background:var(--cream); }
.xb-tiles{ display:grid; grid-template-columns:repeat(4,1fr); gap:1px; background:var(--coal-line); border:1px solid var(--coal-line);
  border-top:0; border-radius:0 0 12px 12px; overflow:hidden; margin-bottom:12px; }
.xb-tiles div{ background:var(--coal); padding:10px 14px; min-width:0; }
.xb-tiles span{ display:block; font-size:11px; color:#8c8286; }
.xb-tiles b{ display:block; font-family:'Anton',sans-serif; font-weight:400; font-size:28px; color:var(--cream);
  white-space:nowrap; overflow:hidden; text-overflow:ellipsis; }
.xb-tiles i{ font-style:normal; font-size:11.5px; color:#a2989c; }
.xb-gap{ height:12px; }
/* a laptop-width pane gives each side ~270px — the photo beside the score
   took all of it and the score collapsed to nothing, so from here down the
   photo sits behind the number the way it does on a phone */
@media (max-width:1180px){
  .xb-side{ position:relative; }
  .xb-side.me{ justify-content:flex-end; } .xb-side.op{ justify-content:flex-start; }
  .xb-ph{ position:absolute; bottom:0; height:170px; margin:0; z-index:0; }
  .xb-side.me .xb-ph{ left:-10px; } .xb-side.op .xb-ph{ right:-10px; opacity:.45; }
  .xb-t{ position:relative; z-index:1; flex:0 0 auto; max-width:100%; } .xb-side.me .xb-t{ text-align:right; }
  .xb-side.me .xb-t .m3-flap{ justify-content:flex-end; }
}
@media (max-width:760px){
  .xb{ grid-template-columns:1fr 1fr; min-height:0; }
  .xb-mid{ grid-column:1 / -1; grid-row:2; flex-direction:row; flex-wrap:wrap; gap:4px 10px; padding:8px 12px; }
  .xb-mid b{ font-size:44px; } .xb-mid sup{ font-size:18px; } .xb-mid em{ font-size:13px; }
  .xb-bar{ width:100%; margin-top:2px; }
  /* the photo sits BEHIND the score on a phone — beside it, the number wraps */
  .xb-side{ position:relative; padding:10px 12px; min-height:118px; }
  .xb-side.me{ justify-content:flex-end; } .xb-side.op{ justify-content:flex-start; }
  .xb-ph{ position:absolute; bottom:0; height:104px; margin:0; z-index:0; }
  .xb-side.me .xb-ph{ left:-14px; } .xb-side.op .xb-ph{ right:-14px; opacity:.4; }
  .xb-t{ position:relative; z-index:1; } .xb-side.me .xb-t{ text-align:right; }
  .xb-t b{ white-space:nowrap; } .xb-t i{ display:block; white-space:nowrap; }
  .xb-t b{ font-size:44px; } .xb-t span{ font-size:11px; } .xb-t i{ font-size:11px; }
  .xb-tiles{ grid-template-columns:repeat(2,1fr); } .xb-tiles b{ font-size:22px; }
}

/* ==== slot by slot, swing cards, callouts ================================ */
.xs-r{ display:grid; grid-template-columns:40px minmax(0,1fr) 46px 150px 46px minmax(0,1fr); gap:8px; align-items:center;
  padding:7px 0; border-bottom:1px solid var(--line); }
.xs-s{ font-family:'Inter',sans-serif; font-size:11px; color:var(--mut2); }
.xs-n{ min-width:0; } .xs-n b{ display:block; font-size:13px; font-weight:600; white-space:nowrap; overflow:hidden; text-overflow:ellipsis; }
.xs-n.r{ text-align:right; } .xs-n i{ display:block; font-style:normal; font-size:11px; color:var(--amber); }
.xs-p{ font-family:'Anton',sans-serif; font-weight:400; font-size:20px; text-align:center; color:var(--mut2); }
.xs-p.win{ color:var(--ink); } .xs-p.zero{ color:var(--amber); }
.xs-e{ display:grid; grid-template-columns:1fr 46px 1fr; align-items:center; gap:4px; }
.xs-e span{ font-family:'Inter',sans-serif; font-size:11.5px; text-align:center; color:var(--mut2); }
.xs-e span.g{ color:var(--red); } .xs-e span.d{ color:var(--muted); }
.xs-h{ height:8px; background:var(--panel2); border-radius:99px; display:flex; overflow:hidden; }
.xs-h.l{ justify-content:flex-end; } .xs-h.l i{ display:block; height:100%; background:var(--brick); }
.xs-h.r i{ display:block; height:100%; background:#5d5457; }
.xc{ margin:10px 0; background:var(--panel); border:1px solid var(--line); border-left:4px solid var(--amber); border-radius:10px;
  padding:9px 12px; color:var(--muted); font-size:12.5px; line-height:1.5; }
.xc b{ color:var(--ink); }
.xc.red{ background:var(--brick); border:0; color:var(--on-brick); } .xc.red b{ color:var(--cream); font-family:'Inter',sans-serif;
  font-style:normal; font-size:15.5px; }
.xw{ background:var(--panel); border:1px solid var(--line); border-radius:12px; padding:10px 12px; margin-bottom:8px; }
.xw-h{ display:flex; align-items:center; gap:10px; }
.xw-p{ width:38px; height:38px; border-radius:50%; object-fit:cover; object-position:top; filter:grayscale(1);
  background:var(--panel2); flex:none; }
.xw-h b{ display:block; font-family:'Oswald',sans-serif; font-weight:500; font-size:15px; }
.xw-h span{ font-size:11px; color:var(--mut2); }
.xw-h em{ margin-left:auto; font-style:normal; font-family:'Anton',sans-serif; font-size:28px; color:var(--ink); }
.xw-r{ display:grid; grid-template-columns:62px 1fr 76px; gap:8px; align-items:center; margin-top:8px;
  font-family:'Inter',sans-serif; font-size:11px; color:var(--mut2); }
.xw-r span:last-child{ text-align:right; }
.xw-b{ position:relative; height:8px; background:var(--panel2); border-radius:99px; }
.xw-b i{ position:absolute; top:0; bottom:0; border-radius:99px; background:var(--bar); }
.xw-w{ display:flex; justify-content:space-between; margin-top:6px; font-size:11.5px; color:var(--muted); }
.xw-w b.g{ color:var(--red); } .xw-w b.d{ color:var(--mut2); }
@media (max-width:760px){
  .xs-r{ grid-template-columns:30px minmax(0,1fr) 36px 70px 36px minmax(0,1fr); gap:4px; }
  .xs-e{ grid-template-columns:1fr; } .xs-h{ display:none; } .xs-p{ font-size:16px; } .xs-n b{ font-size:11.5px; }
}

/* ==== League: power list, positional heat-map, the wire ================== */
.xp{ display:grid; grid-template-columns:34px minmax(0,1.3fr) minmax(0,1.6fr) 76px; gap:10px; align-items:center;
  padding:8px 10px; border-bottom:1px solid var(--line); }
.xp.me{ background:var(--panel2); border-radius:10px; }
.xp-n{ font-family:'Anton',sans-serif; font-size:26px; color:var(--mut2); } .xp.me .xp-n{ color:var(--num); }
.xp-t{ min-width:0; } .xp-t b{ display:block; font-family:'Oswald',sans-serif; font-weight:500; font-size:15px;
  white-space:nowrap; overflow:hidden; text-overflow:ellipsis; }
.xp-t span{ font-size:11px; color:var(--mut2); }
.xp-b{ position:relative; height:16px; background:var(--panel2); border-radius:4px; }
.xp-b i{ position:absolute; left:0; top:0; bottom:0; background:var(--bar-lab); border-radius:4px; } .xp.me .xp-b i{ background:var(--bar-me); }
.xp-b em{ position:absolute; right:6px; top:1px; font-style:normal; font-family:'Inter',sans-serif; font-size:11px; color:var(--ink); }
.xp-l{ font-family:'Inter',sans-serif; font-size:11px; text-align:center;
  padding:3px 0; border-radius:6px; border:1px solid var(--line2); color:var(--muted); }
.xp-l.lucky{ color:var(--amber); border-color:rgba(240,179,87,.5); } .xp-l.unlucky{ color:var(--crimson); border-color:rgba(232,84,95,.5); }
.xh{ display:grid; gap:4px; } .xh-r{ display:grid; grid-template-columns:96px repeat(4,1fr); gap:4px; align-items:center; }
.xh-r.hd span{ font-family:'Inter',sans-serif; font-size:11px; color:var(--mut2); text-align:center; }
.xh-t{ font-size:12px; color:var(--muted); white-space:nowrap; overflow:hidden; text-overflow:ellipsis; }
.xh-r.me .xh-t{ color:var(--crimson); font-weight:600; }
.xh-c{ text-align:center; font-family:'Anton',sans-serif; font-size:16px; padding:5px 0; border-radius:6px; color:var(--cream);
  background:rgba(165,39,51,calc(var(--h) * .9 + .04)); }
.xh-c.xh-lo{ color:var(--ink); }
.xh-r.me .xh-c{ box-shadow:inset 0 0 0 1px var(--mut2); }
.xf{ display:grid; grid-template-columns:30px minmax(0,130px) minmax(0,1fr) auto; gap:8px; padding:7px 0;
  border-bottom:1px solid var(--line); font-size:12px; color:var(--muted); align-items:center; }
.xf-w{ font-family:'Inter',sans-serif; font-size:11px; color:var(--mut2); }
.xf>b{ color:var(--ink); font-weight:600; white-space:nowrap; overflow:hidden; text-overflow:ellipsis; }
.xf span b{ color:var(--ink); } .xf em{ font-style:normal; font-family:'Inter',sans-serif; color:var(--muted); }
@media (max-width:760px){
  .xp{ grid-template-columns:26px minmax(0,1fr) 90px 62px; gap:6px; padding:7px 4px; } .xp-n{ font-size:20px; }
  .xf{ grid-template-columns:26px 80px minmax(0,1fr) auto; }
  .xh-r{ grid-template-columns:70px repeat(4,1fr); }
}

/* a global img rule scales photos DOWN inside their box, which left heroes
   with a face floating mid-banner — sit them on the floor instead */
.bh-duo,.xb-ph{ object-fit:cover !important; object-position:center bottom !important; }
/* ==== Command Center, below the hero ====================================
   The to-do list in one voice: quiet cards, mono icons, cream Anton numbers.
   The ONE that needs you is a red card. Later rules win over the per-tone ones. */
.ws2-act,.ws2-act.go,.ws2-act.warn,.ws2-act.bad,.ws2-act.live,.ws2-act.info{ border-left:4px solid var(--line2); }
.ws2-act .ws2-ic,.ws2-act.go .ws2-ic,.ws2-act.warn .ws2-ic,.ws2-act.bad .ws2-ic,.ws2-act.live .ws2-ic,.ws2-act.info .ws2-ic{
  color:var(--muted); border-color:var(--line2); }
.ws2-act .n,.ws2-act.go .n,.ws2-act.warn .n,.ws2-act.bad .n,.ws2-act.live .n,.ws2-act.info .n{
  font-family:'Anton',sans-serif; font-weight:400; font-size:28px; color:var(--mut2); text-align:right; }
.ws2-act .t{ font-family:'Oswald',sans-serif; font-weight:500; font-size:15px; }
.ws2-act.bad,.ws2-act.warn{ border-left-color:var(--brick); }
.ws2-act.hot{ background:var(--brick) !important; border:0 !important; }
.ws2-act.hot .ws2-ic{ color:var(--cream) !important; border-color:rgba(243,234,216,.5) !important; }
.ws2-act.hot .t,.ws2-act.hot .n{ color:var(--cream) !important; } .ws2-act.hot .d,.ws2-act.hot .n small{ color:var(--on-brick) !important; }
/* the lineup: one crimson ramp, a face on every row */
.ws2-slot{ color:var(--mut2) !important; font-family:'Inter',sans-serif; }
.ws2-mtr i{ background:var(--bar) !important; }
.ws2-lu .rw.hot{ background:rgba(165,39,51,.14); }
.ws2-pl2{ display:flex; align-items:center; gap:9px; min-width:0; }
.ws2-pl2>div{ min-width:0; } .ws2-pl2 b{ white-space:nowrap; }
.ws2-face{ width:30px; height:30px; border-radius:50%; object-fit:cover !important; object-position:top !important;
  background:var(--panel2); flex:none; }
.ws2-face.none{ display:inline-block; }
.ws2-pj{ font-family:'Anton',sans-serif; font-weight:400; font-size:18px; color:var(--num); }

/* ==== Today inbox ========================================================
   A red edge on every card, the face bigger, the gain as a cream Anton
   number, and a cream primary in place of nine full-width hot-pink buttons. */
.ib-item,.ib-item.ib-claim,.ib-item.ib-lineup,.ib-item.ib-lock{ border-left:4px solid var(--brick) !important; background:var(--panel) !important; }
.ib-item.ib-lock{ border-left-color:var(--crimson) !important; }
.ib-item .ib-kind,.ib-item.ib-claim .ib-kind,.ib-item.ib-lineup .ib-kind{ color:var(--muted); }
.ib-item .ib-row{ grid-template-columns:48px 1fr auto; gap:12px; }
.ib-item .ib-row .h2h-av,.ib-item .ib-row .h2h-av .hs{ width:48px; height:48px; }
.ib-item .ib-txt b{ font-size:16px; }
.ib-item .ib-gain{ font-family:'Anton',sans-serif; font-weight:400; font-size:32px; color:var(--num); }
.ib-item .ib-gain.dn{ color:var(--mut2); }
[class*="st-key-ibact_"] [data-testid="stHorizontalBlock"]{ justify-content:flex-start; }
[class*="st-key-ibact_"] [data-testid="stColumn"]{ flex:0 0 auto !important; width:auto !important; min-width:0 !important; }
[class*="st-key-ibact_"] .stButton button{ width:auto !important; padding:6px 16px !important; background:transparent;
  border:1px solid var(--line2); color:var(--muted); }
[class*="st-key-ibact_"] .stButton button[kind="primary"],
[class*="st-key-ibact_"] [data-testid="stBaseButton-primary"]{ background:var(--cream) !important; border-color:var(--cream) !important;
  color:#141314 !important; font-weight:600; }
[class*="st-key-ibact_"]{ margin:4px 0 16px 64px; }
@media (max-width:760px){ [class*="st-key-ibact_"]{ margin-left:0; } }
.ib-strip .g{ color:var(--num); } .ib-strip .a{ color:var(--muted); } .ib-strip .d{ color:var(--crimson); }

/* ==== Playoffs: the season in crimson ===================================
   Playoff seeds glow crimson, the rest grey; week tiles carry a crimson bar
   and an Anton number; the biggest game is the one red tile and a red card. */
.sa-seeds{ height:130px; }
.sa-sd i{ background:#3a3436; opacity:1; }
.sa-sd.in i{ background:var(--num); opacity:1; }
.sa-sd.zero i{ background:var(--line2); }
.sa-sd b{ font-family:'Anton',sans-serif; font-weight:400; font-size:15px; color:var(--mut2); }
.sa-sd.in b{ color:var(--num); }
.sa-wk{ padding:8px 0 6px; }
.sa-wk b,.sa-wk b.g,.sa-wk b.a,.sa-wk b.d{ font-family:'Anton',sans-serif; font-weight:400; font-size:20px; color:var(--num); }
.sa-wk b.d{ color:var(--mut2); }
.sa-wk i,.sa-wk i.g,.sa-wk i.a,.sa-wk i.d{ background:var(--crimson); opacity:.85; }
.sa-wk i.d{ background:#5d5457; }
.sa-wk.must{ background:var(--brick); border-color:var(--brick); }
.sa-wk.must span,.sa-wk.must em{ color:var(--on-brick); } .sa-wk.must b{ color:var(--cream) !important; }
.sa-wk.must i{ background:var(--cream) !important; }
.sa-must{ background:var(--brick) !important; border:0 !important; }
.sa-mk span{ color:var(--on-brick); } .sa-mk b{ color:var(--cream); } .sa-mk em{ font-family:'Anton',sans-serif; font-size:22px; color:var(--cream); }
.sa-mn{ color:var(--on-brick) !important; } .sa-mn b.g,.sa-mn b.d{ color:var(--cream); font-family:'Inter',sans-serif; font-style:normal; font-size:15px; }

/* ==== Trades: targets as cards ========================================== */
.xt{ display:grid; grid-template-columns:76px minmax(0,1fr) auto; gap:14px; align-items:center; background:var(--panel);
  border:1px solid var(--line); border-left:4px solid var(--brick); border-radius:12px; padding:10px 14px; margin:10px 0 6px; }
.xt-p{ width:76px; height:76px; border-radius:12px; object-fit:cover !important; object-position:top !important;
  background:rgba(165,39,51,.3); }
.xt-t{ min-width:0; } .xt-t span{ font-family:'Inter',sans-serif; font-size:11px; color:var(--muted); }
.xt-t b{ display:block; font-family:'Oswald',sans-serif; font-weight:500; font-size:19px; margin:1px 0 2px; }
.xt-t p{ margin:0; font-size:12px; color:var(--muted); line-height:1.45; } .xt-t p b{ display:inline; font-family:inherit; font-size:inherit; color:var(--ink); }
.xt-n{ text-align:right; } .xt-n em{ display:block; font-style:normal; font-family:'Anton',sans-serif; font-size:40px; line-height:1; color:var(--num); }
.xt-n small{ font-size:11px; color:var(--muted); white-space:nowrap; }
/* width has to give back the indent, or the row is 90px wider than the page and the whole tab scrolls sideways */
[class*="st-key-tcact_"]{ margin:0 0 8px 90px; width:calc(100% - 90px) !important; max-width:calc(100% - 90px); }
[class*="st-key-tcact_"] [data-testid="stColumn"]{ flex:0 0 auto !important; width:auto !important; min-width:0 !important; }
[class*="st-key-tcact_"] .stButton button{ width:auto !important; padding:5px 14px !important; font-size:12px; border-radius:8px;
  background:transparent; border:1px solid var(--line2); color:var(--muted); }
[class*="st-key-tcact_"] .stButton button[kind="primary"],
[class*="st-key-tcact_"] [data-testid="stBaseButton-primary"]{ background:var(--cream) !important; border-color:var(--cream) !important;
  color:#141314 !important; font-weight:600; }
@media (max-width:760px){ .xt{ grid-template-columns:52px minmax(0,1fr) auto; gap:10px; } .xt-p{ width:52px; height:52px; }
  .xt-n em{ font-size:28px; } [class*="st-key-tcact_"]{ margin-left:0; width:100% !important; max-width:100%; } }

/* the label lives in a nested <p> with its own colour */
[class*="st-key-tcact_"] [data-testid="stBaseButton-primary"] *,
[class*="st-key-ibact_"] [data-testid="stBaseButton-primary"] *{ color:#141314 !important; }
/* ==== Player photos, treatment H (Rankings and Waivers boards only) =====
   Full colour on a cream disc — the hero numerals' cream — and YOUR players
   on a red disc with a crimson ring, so they read at a glance down a long
   board. Everywhere else keeps its own photo look. */
.rk-row .pl img{ filter:none !important; background:var(--cream) !important; border:2px solid var(--cream) !important; }
.rk-row.me .pl img{ background:var(--brick) !important; border-color:var(--brick) !important; }

/* ==== Lineup: one list, the change inline =============================== */
.xl-h{ display:flex; align-items:center; gap:10px; margin:2px 0 8px; }
.xl-pill{ font-family:'Inter',sans-serif; font-size:11px; padding:3px 10px; border-radius:999px;
  border:1px solid var(--mut2); color:var(--num); white-space:nowrap; }
.xl-pill.red{ background:var(--brick); border-color:var(--brick); }
.xl-hs{ font-size:12px; color:var(--muted); }
.xl{ display:grid; grid-template-columns:44px 34px minmax(0,1fr) minmax(48px,112px) 52px 36px; gap:10px; align-items:center;
  padding:7px 8px; border-bottom:1px solid var(--line); }
.xl-s{ font-family:'Inter',sans-serif; font-size:11px; color:var(--mut2); }
.xl-f{ width:34px; height:34px; border-radius:50%; object-fit:cover !important; object-position:top !important;
  background:var(--panel2); filter:grayscale(1); flex:none; }
.xl-f.none{ display:inline-block; }
.xl-n{ min-width:0; } .xl-n b{ display:block; font-family:'Oswald',sans-serif; font-weight:500; font-size:15px;
  white-space:nowrap; overflow:hidden; text-overflow:ellipsis; }
.xl-n b em{ font-style:normal; font-family:'Inter',sans-serif; font-size:11px; background:var(--cream); color:#141314;
  padding:1px 5px; border-radius:4px; margin-left:6px; vertical-align:2px; }
.xl-n i{ display:block; font-style:normal; font-size:11px; color:var(--mut2); line-height:1.35;
  /* never clamped: the wind, the role and the reason for a move come last, and were the part being cut off */ }
.xl-n i b.xl-q{ display:inline; font-family:'Inter',sans-serif; font-size:11px; font-weight:600; color:var(--red); }
.xl.in .xl-n i b.xl-q,.xl.mv .xl-n i b.xl-q{ color:var(--num); }
.xl-b{ height:9px; background:var(--panel2); border-radius:99px; overflow:hidden; }
.xl-b i{ display:block; height:100%; background:var(--bar); }
.xl-p{ font-family:'Anton',sans-serif; font-weight:400; font-size:21px; color:var(--num); text-align:right; }
.xl-g{ font-family:'Inter',sans-serif; font-size:12px; color:var(--num); text-align:right; }
.xl.in,.xl.mv{ background:var(--brick); border:0; border-radius:10px; margin:3px 0; }
.xl.mv{ background:var(--brick-d); }
.xl.in .xl-s,.xl.in .xl-n i,.xl.mv .xl-s,.xl.mv .xl-n i{ color:var(--on-brick); }
.xl.in .xl-f,.xl.mv .xl-f{ filter:none; box-shadow:0 0 0 2px var(--num); }
.xl.in .xl-b,.xl.mv .xl-b{ background:rgba(0,0,0,.3); } .xl.in .xl-b i,.xl.mv .xl-b i{ display:block; height:100%; background:var(--bar); }
.xl-src{ font-family:'Inter',sans-serif; font-size:11px; color:var(--mut2); margin-top:6px; }
.xbn{ display:grid; grid-template-columns:34px minmax(0,1fr) auto; gap:10px; align-items:center; padding:6px 0; border-bottom:1px solid var(--line); }
.xbn b{ display:block; font-size:13px; font-weight:600; white-space:nowrap; overflow:hidden; text-overflow:ellipsis; }
.xbn i{ font-style:normal; font-size:11px; color:var(--mut2); }
.xbn i b.xl-q{ display:inline; font-family:'Inter',sans-serif; font-size:11px; color:var(--red); }
.xbn em{ font-style:normal; font-family:'Anton',sans-serif; font-size:18px; color:var(--mut2); }
@media (max-width:760px){
  .xl{ grid-template-columns:34px 30px minmax(0,1fr) 44px 36px; gap:6px; padding:6px 4px; } .xl-b{ display:none; }
  .xl-f{ width:30px; height:30px; } .xl-p{ font-size:18px; }
}

/* ==== Start or sit: the duel ============================================ */
.xd{ display:grid; grid-template-columns:1fr 230px 1fr; border-radius:12px; overflow:hidden; min-height:170px; margin:6px 0; }
.xd-s{ display:flex; align-items:flex-end; gap:14px; padding:14px 18px; overflow:hidden; min-width:0; }
.xd-s.me{ background:var(--brick); justify-content:flex-end; }
.xd-s.op{ background:var(--coal); box-shadow:inset 0 0 0 1px var(--coal-line); justify-content:flex-start; }
.xd-ph{ height:160px; width:auto; aspect-ratio:350 / 254; object-fit:cover !important; object-position:center bottom !important;
  filter:grayscale(1) contrast(1.15); margin-bottom:-14px; flex:none; }
.xd-ph.none{ display:none; }
.xd-s.me .xd-ph{ mix-blend-mode:multiply; }
.xd-s.op .xd-ph{ opacity:.6; -webkit-mask-image:radial-gradient(ellipse 56% 92% at 50% 100%,#000 62%,transparent 100%);
  mask-image:radial-gradient(ellipse 56% 92% at 50% 100%,#000 62%,transparent 100%); }
.xd-t{ min-width:0; flex:0 1 240px; } .xd-t.r{ text-align:right; }
.xd-t span{ display:block; font-size:11px; font-weight:600; color:var(--on-brick); }
.xd-s.op .xd-t span{ color:var(--coal-mut); }
.xd-t b{ display:block; font-family:'Oswald',sans-serif; font-weight:500; font-size:21px; color:var(--cream);
  white-space:nowrap; overflow:hidden; text-overflow:ellipsis; }
.xd-t em{ display:block; font-style:normal; font-family:'Anton',sans-serif; font-size:56px; line-height:1; color:var(--cream); }
.xd-s.op .xd-t em{ color:#cfc6c8; }
.xd-t small{ display:block; font-size:11px; color:var(--on-brick); line-height:1.4; } .xd-s.op .xd-t small{ color:var(--muted); }
.xd-rg{ position:relative; height:7px; background:rgba(0,0,0,.3); border-radius:99px; margin:8px 0 5px; }
.xd-rg i{ position:absolute; top:0; bottom:0; background:rgba(243,234,216,.55); border-radius:99px; }
.xd-rg u{ position:absolute; top:-4px; width:3px; height:15px; background:var(--cream); margin-left:-1px; }
.xd-s.op .xd-rg{ background:#2a2627; } .xd-s.op .xd-rg i{ background:#5d5457; }
.xd-m{ background:#0d0c0c; box-shadow:inset 0 1px 0 var(--coal-line), inset 0 -1px 0 var(--coal-line); display:flex; flex-direction:column;
  align-items:center; justify-content:center; text-align:center; padding:10px 12px; }
.xd-k{ font-family:'Inter',sans-serif; font-size:11px; color:var(--crimson); }
.xd-m b{ font-family:'Anton',sans-serif; font-weight:400; font-size:70px; line-height:1; color:var(--cream); }
.xd-m em{ font-family:'Inter',sans-serif; font-style:normal; color:var(--muted); }
.xd-m i{ font-style:normal; font-size:12.5px; color:var(--ink); margin-top:6px; font-weight:600; }
.xd-m small{ font-family:'Inter',sans-serif; font-size:11px; color:var(--mut2); margin-top:4px; }
@media (max-width:760px){
  .xd{ grid-template-columns:1fr 1fr; } .xd-m{ grid-column:1 / -1; grid-row:2; }
  .xd-s{ position:relative; padding:10px 12px; min-height:150px; }
  .xd-ph{ position:absolute; bottom:0; height:100px; margin:0; z-index:0; } .xd-s.me .xd-ph{ left:-14px; } .xd-s.op .xd-ph{ right:-14px; }
  .xd-t{ position:relative; z-index:1; } .xd-s.me .xd-t{ text-align:right; } .xd-t em{ font-size:40px; } .xd-m b{ font-size:48px; }
}

/* ==== next season's simulated board ===================================== */
.nb{ display:grid; gap:4px; padding-bottom:4px; }
@media (max-width:1100px){ .nb{ overflow-x:auto; } }
.nb-r{ display:grid; grid-template-columns:30px repeat(var(--n), minmax(92px,1fr)); gap:4px; }
.nb-r.hd span{ font-family:'Inter',sans-serif; font-size:11px; color:var(--mut2);
  white-space:nowrap; overflow:hidden; text-overflow:ellipsis; padding:2px 4px; }
.nb-r.hd span.me{ color:var(--crimson); }
.nb-rd{ font-family:'Anton',sans-serif; font-size:16px; color:var(--mut2); align-self:center; }
.nb-c{ position:relative; background:var(--panel); border:1px solid var(--line); border-radius:7px; padding:5px 7px; min-height:52px; min-width:0; }
.nb-c b{ display:block; font-family:'Oswald',sans-serif; font-weight:500; font-size:13px; white-space:nowrap; overflow:hidden; text-overflow:ellipsis; }
.nb-c small{ font-family:'Inter',sans-serif; font-size:11px; color:var(--mut2); }
.nb-c .nb-p{ position:absolute; top:4px; right:6px; font-family:'Inter',sans-serif; font-size:11px; color:var(--mut2); }
.nb-c em, .nb-c i{ display:block; font-style:normal; font-size:11px; color:var(--muted); white-space:nowrap; overflow:hidden; text-overflow:ellipsis; }
.nb-c i{ color:var(--mut2); }
.nb-c.QB{ box-shadow:inset 3px 0 0 var(--qb); } .nb-c.RB{ box-shadow:inset 3px 0 0 var(--green); }
.nb-c.WR{ box-shadow:inset 3px 0 0 var(--wr); } .nb-c.TE{ box-shadow:inset 3px 0 0 var(--amber); }
.nb-c.keep{ background:#1d1718; border-color:#5a4a2a; } .nb-c.keep small{ color:var(--num); }
.nb-c.me{ background:rgba(165,39,51,.32); border-color:var(--brick); }
/* ---- 2027 board: practice draft ---- */
.nb-c.mine{ background:rgba(165,39,51,.55); border-color:var(--crimson); }
.nb-c.clock{ border:1px dashed var(--crimson); background:rgba(232,84,95,.12); }
.nb-c.clock small{ color:var(--crimson); font-weight:600; }
.np-clk{ display:flex; align-items:baseline; gap:12px; flex-wrap:wrap; background:#160f10; border:1px solid #5a2128;
         border-radius:10px; padding:10px 14px; margin:2px 0 8px; }
.np-clk span{ font-family:'Inter',sans-serif; font-size:11px; color:var(--crimson); }
.np-clk b{ font-family:'Oswald',sans-serif; font-size:28px; font-weight:500; color:var(--cream); line-height:1; }
.np-clk i{ font-style:normal; font-size:12px; color:#bfb3a8; } .np-clk i strong{ color:var(--cream); font-weight:600; }
.np-clk.done span{ color:var(--green); }
.np-mine{ display:flex; flex-wrap:wrap; gap:5px; align-items:center; margin:6px 0 10px; }
.np-h{ font-family:'Inter',sans-serif; font-size:11px; color:var(--mut2); margin-right:4px; }
.np-p{ display:inline-flex; gap:6px; align-items:baseline; background:var(--panel); border:1px solid var(--line);
       border-radius:6px; padding:3px 8px; font-family:'Oswald',sans-serif; font-size:13px; }
.np-p em{ font-style:normal; font-family:'Inter',sans-serif; font-size:11px; color:var(--mut2); }
.np-p small{ font-family:'Inter',sans-serif; font-size:11px; color:var(--muted); }
.np-p.QB{ box-shadow:inset 3px 0 0 var(--qb); } .np-p.RB{ box-shadow:inset 3px 0 0 var(--green); }
.np-p.WR{ box-shadow:inset 3px 0 0 var(--wr); } .np-p.TE{ box-shadow:inset 3px 0 0 var(--amber); }
/* ---- 2027 board: draft-order odds heat map ---- */
.lo{ display:grid; gap:3px; margin:4px 0 6px; font-family:'Inter',sans-serif; }
.lo-r{ display:grid; grid-template-columns:minmax(80px,1.3fr) repeat(var(--n),minmax(26px,1fr)) 44px; gap:3px; align-items:center; }
.lo-r.hd span{ font-size:11px; color:var(--mut2); text-align:center; }
.lo-r.hd span:first-child{ text-align:left; }
.lo-t{ font-family:'Oswald',sans-serif; font-size:13px; white-space:nowrap; overflow:hidden; text-overflow:ellipsis; }
.lo-c{ text-align:center; font-size:11px; padding:5px 0; border-radius:4px; color:var(--cream);
       background:rgba(165,39,51,var(--a)); border:1px solid rgba(165,39,51,calc(var(--a) * .9 + .1)); }
.lo-c.z{ background:transparent; border-color:var(--line); color:var(--mut2); }
.lo-c.top{ outline:1px solid var(--cream); outline-offset:-1px; font-weight:600; }
.lo-e{ text-align:right; font-size:11px; color:var(--muted); }
.lo-r.me .lo-t{ color:var(--crimson); }
.lo-k{ font-size:12px; color:var(--muted); margin:2px 0 8px; }
.lo-k b{ color:var(--text); }
@media (max-width:760px){ .lo-r{ grid-template-columns:64px repeat(var(--n),minmax(18px,1fr)) 32px; gap:2px; } .lo-c{ font-size:11px; } }
.nb-c.me.keep{ background:rgba(165,39,51,.5); }
@media (max-width:760px){ .nb-r{ grid-template-columns:24px repeat(var(--n), 84px); } }

/* 2027 board: keepers only, and the available list */
.nb-c.open{ background:transparent; border-style:dashed; border-color:#2e292b; }
.nb-c.open small{ color:#5d5457; }
.nb-c.open.me{ background:rgba(165,39,51,.12); border-style:solid; border-color:var(--brick); } .nb-c.open.me small{ color:var(--red); }
.nbl-list{ max-height:1100px; overflow-y:auto; padding-right:4px; }
.nbl{ display:grid; grid-template-columns:30px 32px minmax(0,1fr) 92px 112px; gap:9px; align-items:center; padding:6px 8px; border-bottom:1px solid var(--line); }
.nbl.mine{ background:var(--panel2); border-radius:8px; }
.nbl-n{ font-family:'Anton',sans-serif; font-size:17px; color:var(--mut2); }
.nbl-f{ width:32px; height:32px; border-radius:50%; object-fit:cover !important; object-position:top !important; filter:grayscale(1); background:var(--panel2); }
.nbl-t{ min-width:0; } .nbl-t b{ display:block; font-family:'Oswald',sans-serif; font-weight:500; font-size:14.5px; white-space:nowrap; overflow:hidden; text-overflow:ellipsis; }
.nbl-t span{ font-size:11px; color:var(--mut2); }
.nbl-r{ font-family:'Anton',sans-serif; font-size:17px; color:var(--num); } .nbl-r small{ display:block; font-family:'Inter',sans-serif; font-size:11px; color:var(--mut2); }
.nbl-g{ font-family:'Inter',sans-serif; font-size:11px; color:var(--muted); text-align:right; }
.nbl.mine .nbl-g{ color:var(--red); font-weight:600; }
.nbl-mark{ margin:8px 0; padding:8px 12px; border-radius:10px; background:var(--brick); display:flex; flex-wrap:wrap; align-items:baseline; gap:4px 12px; }
.nbl-mark span{ font-family:'Inter',sans-serif; font-size:11px; font-weight:600; color:var(--cream); }
.nbl-mark i{ font-family:'Inter',sans-serif; font-style:normal; color:var(--on-brick); }
@media (max-width:760px){ .nbl{ grid-template-columns:24px 28px minmax(0,1fr) 70px; } .nbl-g{ grid-column:3 / -1; text-align:left; } }

/* click a player on the 2027 board for his keeper history */
details.nbh{ position:static; }
details.nbh > summary{ list-style:none; cursor:pointer; }
details.nbh > summary::-webkit-details-marker{ display:none; }
details.nbh > summary:hover b{ text-decoration:underline; text-decoration-color:var(--crimson); text-underline-offset:3px; }
.nb-c{ overflow:visible; }
details.nbh[open]{ z-index:30; }
.nbh-pop{ position:absolute; z-index:40; top:100%; left:0; margin-top:4px; width:260px; background:var(--coal); border:1px solid var(--brick);
  border-radius:10px; padding:10px 12px; box-shadow:0 10px 30px rgba(0,0,0,.55); text-align:left; }
.nbh-pop strong{ display:block; font-family:'Oswald',sans-serif; font-weight:500; font-size:15px; margin-bottom:4px; color:var(--cream); }
.nbh-pop li b{ font-family:'Inter',sans-serif; font-size:11px; color:var(--mut2); margin-right:4px; } .nbh-pop li b.k{ color:var(--red); }
.nbh-pop ul{ margin:0; padding:0 0 0 14px; } .nbh-pop li{ font-size:11.5px; color:var(--ink); line-height:1.5; white-space:normal; }
.nbh-f{ margin-top:6px; padding-top:6px; border-top:1px solid var(--coal-line); font-family:'Inter',sans-serif; font-size:11px; color:var(--red); white-space:normal; }
.nbl{ position:relative; } .nbl-t{ position:relative; }

/* black-and-white photo rows to match: the keeper tray and the boards */
.kt-slot img, .kl-card img{ filter:grayscale(1); }
/* the keeper tray as a photo row: B&W portraits, Anton rounds, Oswald names */
.kt-tray{ background:transparent !important; border:0 !important; padding:0 !important; }
.kt-slots{ gap:10px !important; }
.kt-slot{ background:var(--coal) !important; border:0 !important; border-radius:4px !important; padding:0 0 10px !important;
  overflow:hidden; gap:0 !important; }
.kt-slot.rk{ box-shadow:inset 0 -3px 0 rgba(181,156,240,.55); }
.kt-ph{ width:100%; height:auto; aspect-ratio:350 / 254; max-height:190px; object-fit:cover !important; object-position:center top !important; filter:grayscale(1) contrast(1.05);
  background:#2a2627; display:block; }
.kt-slot b{ font-family:'Anton',sans-serif !important; font-weight:400 !important; font-size:32px !important;
  color:var(--coal-mut) !important; line-height:1.15; margin-top:6px; }
.kt-slot span{ font-family:'Inter',sans-serif !important; font-weight:500; font-size:14.5px !important; color:var(--cream) !important; }
.kt-slot.empty .kt-empty{ width:100%; height:auto; aspect-ratio:350 / 254; max-height:190px; border-radius:0; border:0; background:#1b1819; }
@media (max-width:760px){ .kt-ph,.kt-slot.empty .kt-empty{ height:80px; } .kt-slot b{ font-size:24px !important; }
  .kt-slot span{ font-size:12px !important; } }
@media (max-width:760px){
  .bh.has-grid{ grid-template-columns:1fr; } .bh-grid{ border-left:0; border-top:1px solid #3a2f2a; }
  .bh-n.xl{ font-size:104px; } .bh-n.lg{ font-size:84px; } .bh-n.md{ font-size:64px; }
  .bh-l em{ font-size:20px; } .bh-duo{ opacity:.32; }
}

/* ==== One card grammar =====================================================
   Every card built this season brought its own header, padding and number
   size. These rules put them on one shape: a 12px-radius panel, a mono
   kicker, an Oswald headline, numbers in one size on the right, and a quiet
   footnote. Later rules win, so this sits after the per-feature blocks. */
.wr-item,.wr-season,.sa-box,.sa-must,.ss-box,.cb-budget,.kt-tray,.kl-card,.ib-item{
  border-radius:12px !important; padding:11px 13px !important; border-color:var(--line) !important; }
.wr-k,.sa-k,.ss-k,.cb-k span,.kt-k,.wr-tag,.sa-mk,.ib-tag{
  font-family:'Inter',sans-serif !important; font-size:11px !important; }
.wr-t,.ss-call,.ct-h{ font-family:'Oswald',sans-serif !important; font-weight:500 !important; }
.wr-tiles b,.ss-t b,.td-tiles b{ font-size:18px !important; }
.wr-note,.sa-cap,.sa-mn,.kn{ font-size:12px !important; line-height:1.5 !important; }
.ws-h{ font-size:11px !important; margin:18px 0 8px !important; }

/* notes: short = one quiet line; long = folded behind ⓘ */
.ws-note{ font-size:11.5px; color:var(--mut2); margin:4px 0 10px; line-height:1.5; }
.ws-note b{ color:var(--muted); font-weight:600; }
details.ws-why{ margin:4px 0 12px; font-size:11.5px; color:var(--mut2); }
details.ws-why summary{ cursor:pointer; list-style:none; display:flex; gap:7px; align-items:baseline; }
details.ws-why summary::-webkit-details-marker{ display:none; }
details.ws-why summary span{ color:var(--muted); font-size:12px; }
details.ws-why[open] summary{ color:var(--muted); }
details.ws-why > div{ margin:6px 0 0 19px; line-height:1.55; color:var(--muted); max-width:90ch; }
details.ws-why b{ color:var(--ink); font-weight:600; }

/* drawers: a section folded to one line that says what's inside */
[data-testid="stExpander"]{ border:0 !important; border-top:1px solid var(--line) !important; border-radius:0 !important;
  background:transparent !important; margin:0 !important; }
[data-testid="stExpander"] details{ border:0 !important; background:transparent !important; }
[data-testid="stExpander"] summary{ padding:11px 2px !important; background:transparent !important; }
[data-testid="stExpander"] summary p{ font-size:13px !important; color:var(--muted) !important; }
[data-testid="stExpander"] summary p strong{ font-family:'Oswald',sans-serif; font-weight:500; font-size:14.5px;
  color:var(--ink); margin-right:6px; }
[data-testid="stExpanderDetails"]{ padding:2px 2px 14px !important; }
.st-key-drawers{ border-bottom:1px solid var(--line); margin-top:10px; }
@media (max-width:760px){ .ws-sf + .ws-sf::before{ display:none; } .ws-strip{ gap:4px 16px; } }

/* a tab's lead: the one decision it exists for, as a sentence */
.ld{ background:var(--panel); border:1px solid var(--line); border-radius:12px; padding:12px 14px; margin:0 0 6px; }
.ld.go{ border-color:rgba(95,220,143,.35); } .ld.warn{ border-color:rgba(240,179,87,.4); }
.ld-k{ display:flex; gap:8px; align-items:baseline; font-family:'Inter',sans-serif; font-size:11px; color:var(--crimson); }
.ld-k span{ margin-left:auto; color:var(--mut2); }
.ld-t{ font-family:'Oswald',sans-serif; font-weight:500; font-size:22px; margin-top:5px; color:var(--ink); }
.ld-s{ font-size:13px; color:var(--muted); line-height:1.5; margin-top:3px; max-width:80ch; }
.ld-s b{ color:var(--ink); font-weight:600; }
.ld-r{ display:flex; align-items:center; gap:10px; margin-top:11px; padding-top:10px; border-top:1px solid var(--line); }
.ld-r .h2h-av{ width:34px; height:34px; flex:none; }
.ld-r .n b{ font-family:'Oswald',sans-serif; font-weight:500; font-size:15px; display:block; color:var(--ink); }
.ld-r .n span{ font-size:11.5px; color:var(--mut2); }
.ld-r .v{ margin-left:auto; text-align:right; }
.ld-r .v b{ font-family:'Oswald',sans-serif; font-weight:600; font-size:18px; color:var(--green); display:block; }
.ld-r .v span{ font-size:11px; color:var(--mut2); }
/* ==== 3D motion (design/anim3d_6x.html) — m3-/kx- ==== */
/* 6 · split-flap score digits */
.m3-flap{ display:inline-flex; gap:2px; align-items:stretch; }
.m3-fl{ position:relative; display:inline-block; width:.54em; height:1em; perspective:300px; }
.m3-fl > span{ position:absolute; left:0; right:0; height:50%; overflow:hidden; background:rgba(0,0,0,.28); }
.m3-fl > span i{ position:absolute; left:0; right:0; height:1em; line-height:1em; text-align:center; font-style:normal; }
.m3-fl .t, .m3-fl .lt{ top:0; border-radius:.06em .06em 0 0; }
.m3-fl .t i, .m3-fl .lt i{ top:0; }
.m3-fl .b, .m3-fl .lb{ bottom:0; border-radius:0 0 .06em .06em; }
.m3-fl .b i, .m3-fl .lb i{ bottom:0; }
.m3-fl::after{ content:""; position:absolute; left:0; right:0; top:50%; height:1px; background:rgba(0,0,0,.55); z-index:4; }
.m3-fl .lt{ z-index:3; transform-origin:bottom; backface-visibility:hidden; animation:m3top .32s ease-in var(--dl,0ms) 1 both; }
.m3-fl .lb{ z-index:3; transform-origin:top; backface-visibility:hidden; animation:m3bot .32s ease-out calc(var(--dl,0ms) + .32s) 1 both; }
@keyframes m3top{ from{ transform:rotateX(0); } to{ transform:rotateX(-90deg); } }
@keyframes m3bot{ from{ transform:rotateX(90deg); } to{ transform:rotateX(0); } }
.m3-fp{ display:inline-block; width:.26em; text-align:center; }
/* pool watch */
.pw{ display:grid; grid-template-columns:repeat(4,minmax(0,1fr)); gap:12px; }
.pw-c{ background:var(--panel); border:1px solid var(--line); border-radius:10px; padding:10px 12px; min-width:0; }
.pw-r{ display:flex; justify-content:space-between; gap:8px; font-size:12.5px; padding:3px 0; border-bottom:1px solid var(--line2); }
.pw-r span{ white-space:nowrap; overflow:hidden; text-overflow:ellipsis; }
.pw-r b{ font-family:'Inter',sans-serif; font-weight:500; font-size:11.5px; } .pw-r b.in{ color:var(--green); } .pw-r b.out{ color:var(--red); }
@media (max-width:900px){ .pw{ grid-template-columns:1fr 1fr; } }
@media (max-width:520px){ .pw{ grid-template-columns:1fr; } }
/* usage trend tags + sources-split line */
.ux{ font-family:'Inter',sans-serif !important; font-style:normal; font-weight:500 !important; font-size:11px !important; white-space:nowrap; display:inline !important; }
.ux.up{ color:var(--green); } .ux.dn{ color:var(--red); }
.xl-sp{ display:block; font-size:11px; color:var(--mut2); margin-top:2px; }
.xl-sp b{ font-family:'Inter',sans-serif; font-size:11px; font-weight:500; color:var(--amber);
  border:1px solid rgba(240,179,87,.45); border-radius:3px; padding:0 4px; margin-right:5px; }
/* the pre-kickoff sweep (Home) */
.ux.wx{ color:var(--dst); }
.sw{ background:var(--panel); border:1px solid var(--line); border-radius:12px; padding:10px 14px 6px; margin:8px 0 12px; }
.sw-h{ display:flex; align-items:baseline; gap:10px; margin-bottom:6px; }
.sw-h b{ font-family:'Inter',sans-serif; font-size:11px; color:var(--crimson); font-weight:500; }
.sw-h span{ font-size:11.5px; color:var(--mut2); }
.sw-r{ display:grid; grid-template-columns:150px 1fr; gap:10px; align-items:center; padding:6px 0; border-top:1px solid var(--line2); }
.sw-l{ font-family:'Oswald',sans-serif; font-size:14px; white-space:nowrap; overflow:hidden; text-overflow:ellipsis; }
.sw-cs{ display:flex; flex-wrap:wrap; gap:6px; }
.sw-ok{ font-family:'Inter',sans-serif; font-size:11px; color:var(--green); }
.sw-c{ display:inline-flex; align-items:baseline; gap:7px; border:1px solid var(--line); border-radius:7px; padding:3px 9px; font-size:12px;
  box-shadow:inset 3px 0 0 var(--amber); }
.sw-c.hot{ box-shadow:inset 3px 0 0 var(--crimson); } .sw-c.wx{ box-shadow:inset 3px 0 0 var(--wr); }
.sw-c b{ font-weight:600; } .sw-c em{ font-style:normal; font-family:'Inter',sans-serif; font-size:11px; color:var(--amber); }
.sw-c.hot em{ color:var(--red); } .sw-c.wx em{ color:var(--dst); }
.sw-c i{ font-style:normal; font-family:'Inter',sans-serif; font-size:11px; color:var(--mut2); }
.sw-c u{ text-decoration:none; font-size:11px; color:var(--muted); }
@media (max-width:760px){ .sw-r{ grid-template-columns:1fr; gap:4px; } }
/* trade ledger working */
.tl-lines{ background:var(--panel); border:1px solid var(--line); border-radius:10px; padding:4px 14px; }
.tl-lines > div{ font-size:13px; line-height:1.5; padding:7px 0; border-bottom:1px solid var(--line2); color:var(--muted); }
.tl-lines > div:last-child{ border-bottom:0; } .tl-lines b{ color:var(--ink); font-weight:600; }
/* playoff run */
.pr-c{ display:inline-flex; flex-direction:column; align-items:center; min-width:44px; padding:3px 6px; border-radius:6px;
  background:var(--panel2); line-height:1.15; }
.pr-c b{ font-family:'Inter',sans-serif; font-size:12px; font-weight:500; color:var(--muted); }
.pr-c i{ font-style:normal; font-family:'Inter',sans-serif; font-size:11px; color:var(--mut2); }
.pr-c.start b{ color:var(--ink); font-weight:600; }
.pr-c.start{ box-shadow:inset 0 0 0 1px rgba(243,234,216,.35); }
.pr-c.soft{ background:rgba(95,220,143,.16); } .pr-c.tough{ background:rgba(232,84,95,.16); }
.pr-c.bye, .pr-c.out{ font-family:'Inter',sans-serif; font-size:11px; color:var(--mut2); background:transparent;
  border:1px dashed var(--line); padding:5px 6px; }
.pr-c.out{ color:var(--red); border-color:rgba(232,84,95,.4); }
.pr-gs{ display:flex; flex-wrap:wrap; gap:5px; margin-top:6px; }
.pr-g{ font-family:'Inter',sans-serif; font-size:11px; color:var(--mut2); border:1px solid var(--line);
  border-radius:5px; padding:1px 6px; }
.pr-g.on{ color:var(--green); border-color:rgba(95,220,143,.45); } .pr-g i{ font-style:normal; color:var(--mut2); }
/* keeper unlock finder */
.un-h{ display:flex; align-items:baseline; gap:10px; margin:10px 0 4px; }
.un-h b{ font-family:'Oswald',sans-serif; font-weight:500; font-size:17px; }
.un-h span{ font-size:12px; color:var(--muted); } .un-h em{ font-style:normal; color:var(--crimson); font-weight:600; }
.un-r{ display:flex; align-items:center; gap:10px; flex-wrap:wrap; background:var(--panel); border:1px solid var(--line);
  border-radius:9px; padding:8px 12px; font-size:13px; }
.un-w{ font-weight:600; min-width:110px; } .un-p{ font-family:'Inter',sans-serif; color:var(--num); background:var(--accent-soft);
  border:1px solid var(--accent-line); border-radius:5px; padding:1px 7px; }
.un-a{ color:var(--mut2); font-size:11px; } .un-s{ font-family:'Inter',sans-serif; font-size:12px; color:var(--ink); }
.un-v{ margin-left:auto; font-family:'Inter',sans-serif; font-size:11px; color:var(--green); } .un-v.thin{ color:var(--amber); }
.xl-lk{ font-family:'Inter',sans-serif; font-style:normal; font-size:11px; font-weight:500;
  color:var(--num); background:#3a2f32; border-radius:3px; padding:1px 5px; margin-right:3px; }
/* a score just landed: one pulse of light on that side of the board */
.xb-side.up{ animation:m3hit 1.6s ease-out 1; }
.xb-side.me.up{ --hit:rgba(232,84,95,.55); } .xb-side.op.up{ --hit:rgba(243,234,216,.28); }
@keyframes m3hit{ 0%{ box-shadow:inset 0 0 0 0 var(--hit); } 18%{ box-shadow:inset 0 0 0 3px var(--hit), inset 0 0 60px var(--hit); }
  100%{ box-shadow:inset 0 0 0 0 transparent; } }
@media (prefers-reduced-motion:reduce){ .xb-side.up{ animation:none; } }
/* the scoreboard styles every span under .xb-t as its small caps label — the
   flap is made of spans, so it takes its size and layout back here */
.xb-t .m3-flap, .xb-t .m3-flap span, .xb-t .m3-flap i{ font-size:inherit !important; font-style:normal !important; line-height:1em !important; text-transform:none !important;
  font-weight:inherit !important; color:inherit !important; margin:0 !important; }
.xb-t .m3-flap{ display:inline-flex !important; }
.xb-t .m3-fl{ display:inline-block !important; }
.xb-t .m3-fl > span{ display:block !important; position:absolute !important; }
.xb-t .m3-fp{ display:inline-block !important; }
.xb-t .m3-fl > span > i{ display:block !important; position:absolute !important; height:1em !important; }
.xb-side.me .xb-t .m3-flap{ justify-content:flex-start; }
/* flap digits are boxes, not glyphs, so they run wider than the plain number;
   on anything short of a big screen they shrink with the column instead of
   crushing the line under them to a letter a row */
.xb-t b > .m3-flap{ font-size:clamp(30px, 4.3vw, 76px) !important; }
.xb-t{ min-width:0; } .xb-t i{ white-space:nowrap; overflow:hidden; text-overflow:ellipsis; display:block; }
@media (max-width:760px){ .xb-t b > .m3-flap{ font-size:38px !important; } }

/* 5 · matchup towers (SVG) */
.m3-tw{ background:var(--panel); border:1px solid var(--line); border-radius:12px; padding:14px 16px 12px; margin:6px 0 14px; }
.m3-svg{ display:block; width:100%; max-width:var(--tw); height:auto; margin:0 auto; overflow:visible; }
.m3-pr .f{ fill:var(--brick); } .m3-pr .s{ fill:var(--brick-d); } .m3-pr .t{ fill:#c4434e; }
.m3-pr.op .f{ fill:var(--coal-line); } .m3-pr.op .s{ fill:#221e20; } .m3-pr.op .t{ fill:#4a4245; }
.m3-pr{ transform-box:fill-box; transform-origin:50% 100%; animation:m3grow 1.1s cubic-bezier(.3,.9,.3,1) var(--dl,0ms) 1 backwards; }
@keyframes m3grow{ from{ transform:scaleY(0); } }
.m3-ln{ stroke:var(--line); stroke-width:2; } .m3-ln.me{ stroke:var(--crimson); } .m3-ln.op{ stroke:#6c6367; }
.m3-tp{ font-family:'Oswald',sans-serif; font-weight:500; font-size:17px; fill:var(--ink); text-anchor:middle; }
.m3-tv{ font-family:'Inter',sans-serif; font-size:13px; } .m3-tv.me{ fill:var(--crimson); } .m3-tv.op{ fill:var(--mut2); }
.m3-tk{ display:flex; justify-content:flex-end; gap:14px; margin-top:6px; font-family:'Inter',sans-serif; font-size:11px; color:var(--mut2); flex-wrap:wrap; }
.m3-tk i{ display:inline-block; width:9px; height:9px; margin-right:5px; vertical-align:-1px; background:var(--crimson); }
.m3-tk i.op{ background:#4a4245; }

/* 2 · the pick on the clock */
.m3-cube{ position:relative; width:84px; height:62px; transform-style:preserve-3d; flex:none; transform:translateZ(-42px); }
.m3-cube.roll{ animation:m3roll .8s cubic-bezier(.7,0,.2,1) 1 both; }
@keyframes m3roll{ from{ transform:translateZ(-42px) rotateY(90deg); } to{ transform:translateZ(-42px) rotateY(0); } }
.np-clk{ perspective:600px; }
.m3-cf{ position:absolute; inset:0; display:flex; flex-direction:column; align-items:center; justify-content:center;
  border-radius:8px; backface-visibility:hidden; }
.m3-cf.fr{ background:var(--brick); transform:translateZ(42px); }
.m3-cf.sd{ background:var(--coal); border:1px solid #5a2128; transform:rotateY(-90deg) translateZ(42px); }
.m3-cf b{ font-family:'Oswald',sans-serif; font-weight:600; font-size:28px; line-height:1; color:var(--cream); }
.m3-cf small{ font-family:'Inter',sans-serif; font-size:11px; color:#ffd0dc; margin-top:3px; }
.np-clk{ align-items:center !important; }

/* ==== Home inbox: one card per thing, its buttons inside it ===============
   The container is the card. On a wide screen it is one line: who, what it is
   worth, what to do. On a phone the buttons sit under the words, still inside. */
[class*="st-key-ibcard_"]{ background:var(--panel); border:1px solid var(--line); border-radius:12px;
  padding:12px 16px; margin:0; gap:12px !important; }
[class*="st-key-ibcard_"] .ib-item{ background:none !important; border:0 !important; border-radius:0 !important;
  padding:0 !important; }
[class*="st-key-ibcard_"] [data-testid="stMarkdownContainer"]{ margin-bottom:0; }
[class*="st-key-ibcard_"] [class*="st-key-ibact_"]{ margin:0 !important; }
[class*="st-key-ibcard_"] [class*="st-key-ibact_"] [data-testid="stHorizontalBlock"]{ flex-wrap:nowrap; gap:8px; }
@media (min-width:761px){
  [class*="st-key-ibcard_"]{ flex-direction:row !important; align-items:center; gap:24px !important; }
  [class*="st-key-ibcard_"] > *{ width:auto !important; min-width:0; flex:0 0 auto; }
  [class*="st-key-ibcard_"] > *:first-child{ flex:1 1 0; }
  /* one width, so every gain sits in the same column whatever its button says */
  [class*="st-key-ibcard_"] [class*="st-key-ibact_"]{ width:216px !important; }
  [class*="st-key-ibcard_"] [class*="st-key-ibact_"] [data-testid="stHorizontalBlock"]{ justify-content:flex-end; }
}
@media (max-width:760px){
  /* thumb-sized, and lined up with the words rather than the photo */
  [class*="st-key-ibcard_"] .stButton button{ min-height:40px; }
  [class*="st-key-ibcard_"] [class*="st-key-ibact_"]{ padding-left:60px; }
}
/* the short cover: the number and its sentence on one line */
.bh.short{ min-height:0; }
.bh.short .bh-l{ display:grid; grid-template-columns:auto 1fr; align-items:end; column-gap:20px; padding:16px 24px; }
.bh.short .bh-n{ grid-column:1; grid-row:1 / span 2; margin:0; font-size:88px; line-height:.95; }
.bh.short .bh-l em{ grid-column:2; grid-row:1; margin:0; align-self:end; }
.bh.short .bh-k{ grid-column:2; grid-row:2; align-self:end; padding:4px 0 8px; }
@media (max-width:760px){ .bh.short .bh-l{ padding:12px 16px; column-gap:14px; } .bh.short .bh-n{ font-size:64px; } }
/* the hero's four numbers never split a word */
.bh-grid b{ white-space:nowrap; }
@media (max-width:760px){ .bh-grid{ grid-template-columns:repeat(2,minmax(0,1fr)); } .bh-grid b{ font-size:30px; } }
@media (max-width:760px){
  .xl{ grid-template-columns:34px 30px minmax(0,1fr) auto !important; }
  .xl-g{ grid-column:4; margin-top:-4px; } .xl-g:empty{ display:none; }
}
.xl-h{ flex-wrap:wrap; gap:0 10px; }
.xl-f.logo,.ws2-face.logo{ object-fit:contain !important; object-position:center !important; padding:4px; }
@media (max-width:760px){ .xl{ padding:8px 4px 8px 8px; } .tb-wk-in .tb-ph:not(.on){ display:none; } }
.sw-c{ flex-wrap:wrap; gap:0 8px; } .sw-c > *{ white-space:nowrap; }
@media (max-width:760px){ .xs-n b{ white-space:normal; line-height:16px; font-size:12px; font-weight:500; } }
/* the bench: under the to-do list on a wide screen, after the lineup on a phone */
.bn-narrow{ display:none; }
@media (max-width:760px){ .bn-wide{ display:none; } .bn-narrow{ display:block; } }

/* ==== Header ==============================================================
   Wide: one row, clear of Streamlit's own menu in the corner. Phone: identity,
   then the week with the data dots and the menu, then the leagues, each on a
   row of its own; the tabs and the leagues scroll sideways, and the edge they
   run off fades so it is plain there is more. */
[data-testid="stAppDeployButton"]{ display:none !important; }
@media (min-width:761px) and (max-width:1180px){ .tb-wk-in{ margin-left:0; } }
.st-key-dr_topbar{ padding-right:3rem !important; width:calc(100% + 1.8rem) !important; max-width:none !important; }
@media (max-width:760px){
  .st-key-dr_topbar{ position:static; margin:0 -.55rem 6px !important; padding:8px .55rem 4px !important; width:auto !important; }
  .st-key-dr_topbar > [data-testid="stLayoutWrapper"], .st-key-dr_topbar > div{ width:100% !important; }
  .st-key-dr_topbar [data-testid="stHorizontalBlock"]{ display:grid !important; align-items:center;
    grid-template-columns:minmax(0,1fr) auto 52px; gap:4px 8px !important; }
  .st-key-dr_topbar [data-testid="stColumn"]{ width:auto !important; min-width:0 !important; flex:none !important; }
  .st-key-dr_topbar [data-testid="stColumn"]:nth-child(1){ grid-column:1; grid-row:1 / span 2; align-self:start; }
  .st-key-dr_topbar [data-testid="stColumn"]:nth-child(2){ grid-column:1 / -1; grid-row:3; }
  .st-key-dr_topbar [data-testid="stColumn"]:nth-child(3){ grid-column:2; grid-row:2; align-self:end; }
  .st-key-dr_topbar [data-testid="stColumn"]:nth-child(4){ grid-column:3; grid-row:2; align-self:end; }
  .st-key-dr_topbar .tb-id{ display:grid; grid-template-columns:auto 1fr; gap:0 8px; align-items:center; }
  .st-key-dr_topbar .tb-id > *{ min-height:28px; display:flex; align-items:center; }
  .st-key-dr_topbar .bs-mark{ min-height:0 !important; }
  .st-key-dr_topbar .bs-word em{ margin:0; }
  .st-key-dr_topbar .tb-wk-in{ grid-column:1 / -1; margin:0; min-height:36px !important; display:block !important; line-height:36px; }
  .st-key-dr_topbar .tb-pills{ min-height:36px; }
  .st-key-dr_topbar .st-key-tb_more{ max-width:none; margin:0; }
  .st-key-dr_topbar .st-key-tb_more button{ min-height:36px; padding:0 !important; }
  .st-key-navbar_more [data-testid="stButtonGroup"],.st-key-navbar_draft [data-testid="stButtonGroup"],
  .st-key-tb_league_pick [data-testid="stButtonGroup"]{ -webkit-mask-image:linear-gradient(90deg,#000 88%,transparent);
    mask-image:linear-gradient(90deg,#000 88%,transparent); }
  .st-key-tb_leagues [data-testid="stButtonGroup"] button{ min-height:40px; }
  .st-key-tb_leagues [data-testid="stButtonGroup"] button:last-of-type{ margin-right:44px !important; }
  /* all five tabs fit beside the site link; the link is its arrow alone */
  .st-key-navbar [data-testid="stHorizontalBlock"]{ gap:4px !important; }
  .st-key-navbar [class*="st-key-nav_in_"] [data-testid="stButtonGroup"] button{ padding:10px 7px 11px !important; min-height:44px; }
  .st-key-navbar [class*="st-key-nav_in_"] [data-testid="stButtonGroup"] button p{ font-size:14px !important; letter-spacing:.02em; }
  .st-key-navbar [class*="st-key-nav_in_"] [data-testid="stButtonGroup"] button[kind="segmented_controlActive"]::after{ left:7px; right:7px; }
}
/* on a phone the sentence runs over the photo, so the photo drops right back */
@media (max-width:760px){ .bh .bh-duo,.bh.ink .bh-duo{ opacity:.28; right:-32px; height:100%; } }
.nw{ white-space:nowrap; }
/* a keyboard user can always see where he is */
.stApp button:focus-visible,.stApp a:focus-visible,.stApp summary:focus-visible{ outline:2px solid var(--num) !important;
  outline-offset:2px; }
/* inside a strip that scrolls, a ring outside the button is cut off */
.stApp [data-testid="stButtonGroup"] button:focus-visible,.stApp summary:focus-visible{ outline-offset:-2px; }

/* ==== Type, where the general pass isn't enough ============================ */
.ws-h,.hm-h{ font-family:'Oswald',sans-serif; font-weight:500 !important; font-size:15px !important; line-height:20px;
  color:var(--ink); margin:16px 0 0 !important; padding-bottom:8px; }
/* Streamlit pulls the next block up 16px under every markdown block, which ate the
   gap under a heading and between cards */
.stApp [data-testid="stMarkdownContainer"]:has(> .ws-h),.stApp [data-testid="stMarkdownContainer"]:has(> .hm-h),
.stApp [data-testid="stMarkdownContainer"]:has(> .ws2-act),.stApp [data-testid="stMarkdownContainer"]:has(> .xt),
.stApp [data-testid="stMarkdownContainer"]:has(> .ws-ext),.stApp [data-testid="stMarkdownContainer"]:has(> .lc-steps),
.stApp [data-testid="stMarkdownContainer"]:has(> .sw),.stApp [data-testid="stMarkdownContainer"]:has(> .la-row),
.stApp [data-testid="stMarkdownContainer"]:has(> .ws2-quiet),.stApp [data-testid="stMarkdownContainer"]:has(> .ws-al),
.stApp [data-testid="stMarkdownContainer"]:has(> .xc),.stApp [data-testid="stMarkdownContainer"]:has(> .m3-tw),
.stApp [data-testid="stMarkdownContainer"]:has(> .bh),.stApp [data-testid="stMarkdownContainer"]:has(> .xb),
.stApp [data-testid="stMarkdownContainer"]:has(> .cb-budget),.stApp [data-testid="stMarkdownContainer"]:has(> .cb-empty){ margin-bottom:0; }
.bh{ margin-bottom:4px; } .xb-tiles{ margin-bottom:4px; } .m3-tw{ margin:0 0 4px; }
/* an odd number of figures: the last one takes the row, so there is no blank cell */
.bh-grid div:last-child:nth-child(odd){ grid-column:1 / -1; }
.xl-h{ align-items:baseline; margin:16px 0 0; padding-bottom:8px; min-height:28px; }
.xl-pill,.xl-pill.red{ font-family:'Oswald',sans-serif; font-weight:500; font-size:15px; line-height:20px; color:var(--ink); }
@media (min-width:761px){ .ws-day + .ws-h{ margin-top:8px !important; } .xl-h{ margin-top:32px; } }
.xl-sp b{ display:inline !important; }
.bh-k{ font-size:13px; font-weight:500; color:var(--on-brick); }
.bh.ink .bh-k,.bh.ink .bh-grid span,.bh.ink .bh-grid i{ color:var(--coal-mut); }
.bh-n{ margin-top:12px; } .bh-n.bh-xl{ font-size:120px; } .bh-n.bh-lg{ font-size:100px; }
.bh-l em{ font-size:18px; font-weight:500; line-height:1.4; max-width:56ch; }
.bh-l em b{ font-weight:600; color:var(--cream); text-decoration:none; }
.bh.short .bh-l em{ font-family:'Oswald',sans-serif; font-size:24px; line-height:1.2; }
.bh-grid span,.bh-grid i{ font-size:12px; color:var(--on-brick); }
.ws2-act .n small{ font-family:'Inter',sans-serif; font-weight:400; font-size:11px; margin-top:0; }
.ws-day{ font-size:12px; color:var(--muted); margin:8px 0 0; }
.xb-t span,.xd-t span{ font-size:12px; font-weight:500; } .xb-k,.xd-k{ font-size:12px; color:var(--coal-mut); }
.xb-mid em,.xd-m em{ font-size:13px; color:var(--coal-mut); }
.xb-tiles span{ font-size:12px; }
.h2h-badge{ width:38px; height:26px; font-size:11px; } .h2h.sm .h2h-badge{ width:36px; height:24px; }
.kt-slot span{ font-family:'Oswald',sans-serif !important; font-weight:500; font-size:14px !important; }
.kt-slot b{ color:var(--cream) !important; font-size:28px !important; }
.lc-steps .k,.ib-head .k,.wr-k,.sa-k,.ss-k,.cb-k span,.kt-k,.ld-k{ font-size:12px !important; color:var(--muted); }
.ib-item .ib-tag{ font-size:12px !important; } .ib-item .ib-lg{ color:var(--muted); }
.xl-s,.xs-s,.ws2-slot,.ws-sl{ font-size:11px; font-weight:500; }
.tb-hc > span{ font-size:12px; font-weight:500; } .tb-wk{ font-size:12px; }
.hm-badge{ font-weight:500; font-size:11px; }
@media (max-width:760px){
  .bh-n.bh-xl{ font-size:92px; } .bh-n.bh-lg{ font-size:76px; } .bh-n.bh-md{ font-size:56px; }
  .bh-l em{ font-size:16px; } .bh.short .bh-l em{ font-size:20px; }
  .kt-slot b{ font-size:22px !important; }
}

/* Streamlit's own controls, in our tokens. The server's theme is dark (config.toml),
   so in light mode these stayed black with our ink on them: unreadable. */
[data-testid="stButtonGroup"] button[kind]{ background:var(--panel); color:var(--ink); border-color:var(--line); }
[data-testid="stButtonGroup"] button[kind]:hover{ border-color:var(--mut2); color:var(--ink); }
[data-testid="stButtonGroup"] button[kind$="Active"]{ background:var(--accent-soft); border-color:var(--crimson); color:var(--ink); }
[data-testid="stPopover"] button,[data-testid="stLinkButton"] a,[data-testid="stPopoverButton"]{ background:var(--panel);
  color:var(--ink); border-color:var(--line); }
[data-testid="stPopover"] button p,[data-testid="stPopover"] button span,[data-testid="stPopoverButton"] span{ color:inherit; }
[data-testid="stPopoverBody"],[role="dialog"]{ background:var(--panel); color:var(--ink); }
[data-testid="stPopoverBody"] > div{ background:transparent; color:inherit; }
[data-testid="stSelectbox"] [data-baseweb="select"] > div,[data-testid="stMultiSelect"] [data-baseweb="select"] > div,
[data-baseweb="base-input"],[data-baseweb="base-input"] input,[data-baseweb="textarea"] textarea{ background:var(--panel);
  color:var(--ink); border-color:var(--line); }
[data-baseweb="select"] svg{ color:var(--muted); fill:currentColor; }
[data-testid="stMultiSelect"] [data-baseweb="select"] div{ color:var(--muted); }
[data-testid="stMultiSelect"] [data-baseweb="tag"]{ background:var(--panel2); } [data-testid="stMultiSelect"] [data-baseweb="tag"] *{ color:var(--ink); }
[data-testid="stExpander"] summary svg,[data-testid="stExpander"] summary [data-testid="stIconMaterial"],
[data-testid="stMainMenu"] button{ color:var(--muted); }
[data-baseweb="popover"] [role="listbox"],[data-baseweb="popover"] ul{ background:var(--panel); }
[data-baseweb="popover"] [role="option"]{ background:var(--panel); color:var(--ink); }
[data-baseweb="popover"] [role="option"]:hover,[data-baseweb="popover"] [role="option"][aria-selected="true"]{ background:var(--panel2); }

/* tables: hairlines between rows and nothing else; a figure sits under its heading */
.stApp table.ws-t,.stApp table.ws-t th,.stApp table.ws-t td{ border:0; }
.stApp table.ws-t th{ border-bottom:1px solid var(--line); font-size:12px; font-weight:500; color:var(--muted); padding:8px; }
.stApp table.ws-t td{ border-bottom:1px solid var(--line2); }
.stApp table.ws-t td.r{ text-align:right; }
.st-key-navbar_more [role="radiogroup"],.st-key-navbar_draft [role="radiogroup"]{ border-bottom:0; }

/* Home, under the inbox: the sweep and a row a league. The dots and the words
   carry the state; the coloured edges said it twice */
.sw-h b{ font-family:'Oswald',sans-serif; font-weight:500; font-size:15px; color:var(--ink); }
.sw-l{ font-size:14px; }
.sw-c,.sw-c.hot,.sw-c.wx{ box-shadow:none; padding:2px 8px; }
.lg{ grid-template-columns:200px 1fr 184px; border-left:1px solid var(--line); }
.lg.go,.lg.warn,.lg.bad,.lg.live{ border-left-color:var(--line); }
.lg .nm b{ font-size:15px; } .lg .nm span{ line-height:16px; }
@media (max-width:760px){ .lg{ grid-template-columns:1fr; } }

/* ==== Icons (ui/icons.py) ================================================= */
.ic{ display:inline-block; flex:none; vertical-align:-3px; } .ic-s{ vertical-align:-1.5px; }
.ic-d{ white-space:nowrap; } .ic-d .ic-s{ margin-right:2px; }
/* the to-do list's icons: a quiet column, no box around each */
.ws2-act{ grid-template-columns:16px 1fr auto; gap:12px; padding:12px 16px; border-radius:12px; }
.ws2-act .ws2-ic,.ws2-act.go .ws2-ic,.ws2-act.warn .ws2-ic,.ws2-act.bad .ws2-ic,.ws2-act.live .ws2-ic,.ws2-act.info .ws2-ic,.ws2-act .ws2-ic .ic{
  width:16px; height:16px; border:0 !important; background:none; }
.ws2-act.hot .ws2-ic{ background:none; }
.la-alert .ic{ animation:none; } .la-alert div.ic{ width:16px; height:16px; border:0; display:grid; }
.ws-ext a{ display:inline-flex; align-items:center; gap:4px; font-size:13px; line-height:20px; padding:3px 10px; border-radius:8px; }
.ws-ext a.on{ color:var(--muted); border-color:var(--line); background:none; } .ws-ext a.on:hover{ color:var(--ink); border-color:var(--mut2); }
.ws-ext span{ color:inherit; margin:0; }
details.ws-why summary{ align-items:center; }
[class*="st-key-cbctl_"] .stButton button{ min-height:32px; }
[class*="st-key-la_wrap_"] .stButton button{ min-height:32px; }
/*btn-icons*/

/* ==== One red block =======================================================
   The brick block is the signature, so a screen gets ONE: the thing that needs
   him first. These are the places that used to add a second, a third and a
   ninth. A row that changed carries a thin marker; a bar is neutral unless it is
   the one the page is about. */
.ws2-act,.ws2-act.go,.ws2-act.warn,.ws2-act.bad,.ws2-act.live,.ws2-act.info{ border-left:1px solid var(--line); }
.xl.in,.xl.mv{ background:none; border-radius:0; margin:0; border-bottom:1px solid var(--line); }
.xl.in{ box-shadow:inset 3px 0 0 var(--brick); } .xl.mv{ box-shadow:inset 3px 0 0 var(--mut2); }
.xl.in .xl-s,.xl.in .xl-n i,.xl.mv .xl-s,.xl.mv .xl-n i{ color:var(--muted); }
.xl.in .xl-f,.xl.mv .xl-f{ filter:none; box-shadow:none; }
.xl.in .xl-b,.xl.mv .xl-b{ background:var(--panel2); }
.xl.mv .xl-b i{ background:var(--bar); } .xl.in .xl-b i{ background:var(--brick); }
.xl.in .xl-n i b.xl-q,.xl.mv .xl-n i b.xl-q{ color:var(--red); }
.xl.mv .xl-n b em{ background:none; color:var(--muted); box-shadow:inset 0 0 0 1px var(--mut2); }
.xl-pill,.xl-pill.red{ background:none; border:0; padding:0; }
.xt,.sa-must{ border-left-width:1px; } .xt{ border-left-color:var(--line); }
.xc{ border-left-width:1px; border-left-color:var(--line); }
.xc.red{ background:var(--panel); border:1px solid var(--line); color:var(--muted); } .xc.red b{ color:var(--ink); }
.ib-item .ib-kind{ color:var(--muted) !important; } .ib-item.ib-lock .ib-kind{ color:var(--amber) !important; }
/* the odds' biggest week is outlined; the card under it says why, and is the block */
.sa-wk.must{ background:var(--panel2); border-color:var(--num); }
.sa-wk.must span,.sa-wk.must em{ color:var(--muted); } .sa-wk.must b{ color:var(--num) !important; } .sa-wk.must i{ background:var(--num) !important; }
.sa-wk i,.sa-wk i.g,.sa-wk i.a,.sa-wk i.d{ background:var(--bar); opacity:1; }
.xs-h.l i{ background:var(--num); } .xs-e span.g{ color:var(--num); }
.h2h-rail .dot{ background:var(--num); } .h2h-side.on .h2h-rail i{ background:var(--num); }
.h2h-side.on{ background:var(--panel2); border-color:var(--mut2); }
.h2h-swing.me{ color:var(--num); } .h2h-swing.op{ color:var(--mut2); }
.xw-w b.g{ color:var(--num); }
/* start or sit: both men on the board's black, the one starting at full strength */
.xd-s.me{ background:#1d1a1b; box-shadow:inset 0 0 0 1px var(--coal-line); }
.xd-s.me .xd-ph{ mix-blend-mode:normal; -webkit-mask-image:radial-gradient(ellipse 56% 92% at 50% 100%,#000 62%,transparent 100%);
  mask-image:radial-gradient(ellipse 56% 92% at 50% 100%,#000 62%,transparent 100%); }
.xd-t span,.xd-t small{ color:var(--coal-mut); }
.nbl-mark{ background:var(--panel2); box-shadow:inset 3px 0 0 var(--brick); }
.nbl-mark span{ color:var(--num); } .nbl-mark i{ color:var(--muted); }
.kl-st.now{ border-color:var(--num); background:var(--panel); }
.cb-bar .queued,.cb-l i.q{ background:var(--num); }
.cb-go{ background:var(--cream); color:#141314 !important; }
/* the cover on black: labels in grey, not pink on maroon */
.bh.ink .bh-grid{ background:none; }
.bh.ink::after{ width:4px; }
/* buttons: cream leads on the dark board, ink on the light one */
.stButton>button[kind="primary"],.stButton>button[kind="primaryFormSubmit"]{ background:#1f1d1e; color:#fff; }
@media (prefers-reduced-motion:reduce){
  .m3-fl .lt, .m3-fl .lb, .m3-pr, .m3-cube{ animation:none !important; }
  .m3-fl .lt{ display:none; }
}
</style>

"""


CSS = CSS.replace("/*btn-icons*/", "".join(IC.button_css(k, i) for k, i in (
    ("cb_up_", "arrow-up"), ("cb_dn_", "arrow-down"), ("cb_rm_", "x"),
    ("la_t_shut_", "chevron-right"), ("la_t_open_", "chevron-down"))))


def crt(key: str = "top") -> str:
    return ""


def headshot(pid: str) -> str:
    return SLEEPER_IMG.format(pid=pid)


def headshot_src(pid: str) -> str:
    """Best headshot URL for a player (ESPN if known, else Sleeper thumb)."""
    eid = _ESPN_BY_PID.get(str(pid))
    return ESPN_IMG.format(eid=eid) if eid else headshot(pid)


def img_tag(pid: str, cls: str = "hs") -> str:
    return f'<img class="{cls}" src="{headshot_src(pid)}" loading="lazy">'


def cherry_svg(size: int = 22) -> str:
    """The Bloody Sunday mark. Inline SVG rather than a file so it inherits the
    theme and never 404s on Cloud; swap in the real asset when you want the exact
    artwork."""
    h = int(size * 38 / 34)
    return (f'<svg class="bs-mark" width="{size}" height="{h}" viewBox="0 0 34 38" '
            f'aria-hidden="true"><rect width="34" height="38" rx="6" fill="var(--brand)"/>'
            f'<circle cx="15" cy="26" r="7" fill="#fff"/>'
            f'<path d="M16 19 C17 13,20 11,21 10" stroke="#fff" stroke-width="2.2" '
            f'fill="none" stroke-linecap="round"/></svg>')


def logo_html(size: int = 30, tag: str | None = None) -> str:
    """Wordmark for the topbar. The BADGE is not used here on purpose — at 16-22px
    the cherry reads as a red smudge, so the mark earns its keep as the favicon
    where it sits alone, and the set wordmark carries the bar."""
    t = f'<div class="neon-tag">{tag}</div>' if tag else ""
    return (f'<span class="bs-logo" style="font-size:{size}px;">'
            f'{cherry_svg(max(16, int(size * 0.72)))}'
            f'<span class="bs-word">Bloody<em>Sunday</em></span></span>{t}')


DARK = """
<style>
/*bs-theme*/
/* ===== War room — the dark side of the SAME identity, not an inversion.
   The badge set already contains this near-black, so dark is first-class. ===== */
:root{
  --bar-lab:#4d4548; --bar-me:var(--brick); --pos-ink:#161415; --bg:#161415; --panel:#232022; --panel2:#2c282a; --line:#332e30; --line2:#2c282a;
  --ink:#f2eef0; --muted:#a2989c; --mut2:#95898e;
  /* TWO crimsons on dark, because one colour cannot do both jobs: --accent must
     read bright ON the dark panel, while a button FILL must be deep enough to
     carry white text. Chasing one value made one of the two fail AA every time. */
  --brand:#ff336c; --crimson:#e8545f; --crimson-d:#a52733; --num:#f3ead8; --bar:#8d8487;
  --blue:#e8545f; --green:#7fd8b4; --amber:#f0b357; --red:#f08a84; --violet:#c98fbb;
  --accent:#e8545f; --accent-fill:#a52733; --accent-soft:#2d1b1d; --accent-line:#55292e;
  --qb:#c98fbb; --rb:#7fd8b4; --wr:#6aa6f0; --te:#f0b357; --dst:#8fb8f5; --k:#95898e;
  --green-bg:#12312a; --amber-bg:#33231a; --red-bg:#3a1d22;
  --shadow:0 2px 8px rgba(0,0,0,.4); --shadow-lg:0 8px 22px rgba(0,0,0,.55);
}
.stApp{ background:var(--bg); }
/* keep the Streamlit header transparent in dark too — painting it solid made it
   overlap & clip the topbar logo that sits pulled-up beneath it. */
[data-testid="stHeader"]{ background:transparent !important; }
/* big light surfaces → dark panels (board player cards keep their colour tints) */
.sc-card,.lb,.rs,.pcard,.dr-status,.dr-avail,.dr-predict,.dr-grid,
.dr-lastpick,.dr-queue,[class*="dr_panel_"],[class*="dr_topbar"],.dr-plan,.dr-grade{
  background:var(--panel) !important; border-color:var(--line) !important; }
.dr-cell.empty{ background:var(--panel2) !important; border-color:var(--line) !important; }
.dr-cell.onclk{ background:var(--blue) !important; }
.dr-colhead{ background:var(--panel2) !important; color:var(--muted) !important; }
.dr-colhead.me{ background:var(--green) !important; color:#fff !important; }
.dr-colhead.rd,.dr-rdlabel{ background:var(--blue) !important; color:#fff !important; }
.tk-chip,.lb-pc{ background:var(--panel2) !important; }
[class*="_brow_"] .stButton button,[class*="_qrow_"] .stButton button{
  background:var(--panel) !important; color:var(--ink) !important; border-color:var(--line) !important; }
.dr-status .now,.dr-cell.me{ background:#1d2c20 !important; }
/* streamlit widgets */
[data-baseweb="select"]>div,[data-testid="stTextInput"] input,
[data-baseweb="popover"] [role="listbox"],[data-baseweb="menu"]{
  background:var(--panel) !important; color:var(--ink) !important; border-color:var(--line) !important; }
[data-testid="stRadio"] [role="radiogroup"]{ background:var(--panel2) !important; }
[data-testid="stRadio"] [role="radiogroup"] label:has(input:checked){
  background:var(--panel) !important; color:var(--ink) !important; }
[data-baseweb="tab"]{ color:var(--muted) !important; }
[data-testid="stExpander"]{ background:var(--panel) !important; border-color:var(--line) !important; }
[data-testid="stExpander"] summary{ color:var(--ink) !important; }
.neon-tag{ color:var(--mut2) !important; }
/* secondary buttons hardcode a white bg in light mode → unreadable in dark
   (e.g. the saved-league buttons on the picker). Repaint them for dark. */
.stButton>button[kind="secondary"]{ background:var(--panel) !important;
  color:var(--ink) !important; border-color:var(--line) !important; }
.stButton>button[kind="secondary"]:hover{ border-color:var(--blue) !important;
  color:var(--blue) !important; }
/* primary: cream with ink, the same cream as the numerals */
.stButton>button[kind="primary"],.stButton>button[kind="primaryFormSubmit"]{
  background:var(--cream) !important; color:#141314 !important; }
.stButton>button[kind="primary"] *{ color:#141314 !important; }
/* text areas + their placeholders were near-invisible on dark */
[data-testid="stTextArea"] textarea,[data-baseweb="textarea"] textarea{
  background:var(--panel) !important; color:var(--ink) !important; border-color:var(--line) !important; }
[data-testid="stTextArea"] textarea::placeholder,
[data-testid="stTextInput"] input::placeholder{ color:var(--mut2) !important; opacity:1; }
[class*="dr_topbar"] .stButton button{ background:var(--panel2) !important;
  color:var(--ink) !important; border-color:var(--line) !important; }
[class*="tb_war"] .stButton button{ background:var(--blue) !important; color:#fff !important;
  border-color:var(--blue) !important; }
/* live Picks feed + intel cards */
.dr-picks .pf-head{ background:var(--panel) !important; }
.pf-card{ background:var(--panel) !important; border-color:var(--line) !important; }
.pf-card.me{ background:#16263f !important; }
.pf-card.yours{ background:var(--blue) !important; }
.pf-img{ background:var(--panel2) !important; }
.pf-pred.pf-warn{ background:#3a1d22 !important; }
.dr-grade,.dr-plan{ background:var(--panel) !important; border-color:var(--line) !important; }
.dr-strategy{ background:#332a12 !important; border-color:#6a5320 !important; color:#e7c172 !important; }
.dr-strategy b{ color:#f3d98a !important; }
.g-pc.g-ok{ background:#173a28 !important; } .g-pc.g-low{ background:#3a1d22 !important; }
.dr-room.wait{ background:#16302a !important; border-color:#1c5a44 !important; color:#7fd8b4 !important; }
.dr-room.lean{ background:#33280f !important; border-color:#6a5320 !important; color:#e7c172 !important; }
.dr-room.grab{ background:#3a1d22 !important; border-color:#7a2e2e !important; color:#f0a3a3 !important; }
.dr-ai{ background:#1a2230 !important; border-color:#2c3b52 !important; border-left-color:#5f82c9 !important; color:#dbe4f0 !important; }
.dr-ai-q{ color:#9fb0c5 !important; }
.dr-ai-a{ background:#171c24 !important; border-color:#2a313c !important; color:#dbe4f0 !important; }
.dr-runban{ background:#33231a !important; border-color:#6a4127 !important; color:#f0b48a !important; }
.dr-runban.grab{ background:#3a1d22 !important; border-color:#7a2e2e !important; color:#f0a3a3 !important; }
/* The star recommendation was the one banner in this family that never got a
   dark counterpart, so it stayed a white card with dark-green text — the
   brightest thing on the panel, sitting directly under the war-room board. */
.dr-rec{ background:linear-gradient(180deg,#14332a,#112c25) !important;
  border-color:#1f5a46 !important; box-shadow:none !important; color:var(--ink) !important; }
.dr-rec b{ color:var(--green) !important; }
.dr-actnow,.dr-buzzlist{ background:#161b22 !important; border-color:#2a313c !important; }
.an-h,.bz-h{ color:#9aa4b0 !important; }
.an-row,.bz-row{ border-top-color:#222831 !important; }
.an-nm,.bz-nm{ color:#e6ebf2 !important; }
.an-tm,.bz-tm{ color:#8a929c !important; }
.an-sv{ color:#f0a585 !important; }
.bz-ct{ color:#f0a585 !important; }
.dr-buzz.up{ background:#33231a !important; color:#f0b48a !important; border-color:#6a4127 !important; }
.dr-buzz.down{ background:#1a2330 !important; color:#9fc0e0 !important; border-color:#2c3f55 !important; }
.dr-rookhist{ background:#1e1830 !important; border-color:#3a2c52 !important; }
.rh-h{ color:#c0a3e6 !important; }
.rh-row{ border-top-color:#2a2140 !important; }
.rh-nm{ color:#e6ebf2 !important; }
.rh-tm,.rh-adp{ color:#9aa4b0 !important; }
.rh-slot{ color:#c0a3e6 !important; }
.rh-up{ background:#33265a !important; color:#cbb0f0 !important; }
.rh-foot{ color:#9a8cb8 !important; }
.dr-needs{ background:#161b22 !important; border-color:#2a313c !important; }
.ns-h{ color:#9aa4b0 !important; }
.ns-fill{ background:#21272f !important; color:#717b86 !important; border-color:#2a313c !important; }
.ns-open{ background:#33280f !important; color:#e7c172 !important; border-color:#6a5320 !important; }
.ns-open.ns-QB{ background:#3a1d22 !important; color:#f0a3a3 !important; border-color:#7a2e2e !important; }
.ns-open.ns-RB{ background:#16302a !important; color:#7fd8b4 !important; border-color:#1c5a44 !important; }
.ns-open.ns-WR{ background:#1a2330 !important; color:#9fc0e0 !important; border-color:#2c3f55 !important; }
.ns-open.ns-TE{ background:#33280f !important; color:#e7c172 !important; border-color:#6a5320 !important; }
/* keeper/empty board tints that read on dark */
.dr-cell.empty .pk{ color:var(--mut2) !important; }
[data-testid="stToggle"]{ color:var(--ink) !important; }
/* spotlight inner surfaces: the stat cells + chips used hardcoded light
   backgrounds (#f7f9fb / #f1f5f9) — invisible under dark text overrides. Re-tint
   them so GAMES / RUSH YDS / Snap% etc. stay readable in war-room mode. */
.pc-stat{ background:var(--panel2) !important; border-color:var(--line) !important; }
.pc-v{ color:var(--ink) !important; } .pc-k{ color:var(--mut2) !important; }
.pc-ochip{ background:var(--panel2) !important; border-color:var(--line) !important;
  color:var(--muted) !important; } .pc-ochip b{ color:var(--ink) !important; }
.pc-marg{ background:#2a2247 !important; color:#c8b3f5 !important; }
.pc-syn{ background:#241d3a !important; color:#c8b3f5 !important; }
.pc-fc{ color:var(--muted) !important; } .pc-fc b{ color:var(--ink) !important; }
.pc-img{ background:var(--panel2) !important; border-color:var(--line) !important; }
/* text-input wrapper (search): the <input> goes dark but its baseweb wrapper
   stayed white, leaving a white frame around the field. */
[data-baseweb="base-input"],[data-testid="stTextInputRootElement"]{
  background:var(--panel) !important; border-color:var(--line) !important; }
/* draft-recap card was a bare light surface */
.recap{ background:var(--panel) !important; border-color:var(--line) !important; }
.recap .rc-row,.recap td,.recap th{ border-color:var(--line2) !important; }
/* ---- dark sweep: granular surfaces that hardcoded white in light mode ---- */
.dr-lineup .slot,.neonwrap,.cs-col,.cheat-col,.cheat-row,.dr-needs .need,
.dr-onclock .tk-chip{ background:var(--panel) !important; border-color:var(--line) !important; }
.dr-lineup .slot .nm{ color:var(--ink) !important; }
.dr-lineup .slot.empty .nm,.empty-pill,.cs-tm,.cheat-tm{ color:var(--mut2) !important; }
.cs-head,.cheat-head{ color:#fff !important; }
.cs-row,.cheat-row{ border-top-color:var(--line2) !important; }
.cs-nm,.cheat-nm{ color:var(--ink) !important; }
.mk-src,.pc-stat{ background:var(--panel2) !important; color:var(--muted) !important; }
.st-row.steal{ background:#16302a !important; } .st-row.trap{ background:#3a1d22 !important; }
.dr-needs .need{ color:var(--ink) !important; }
/* draft grid: light pastel cells + dark text → dark position-tinted cells + light text */
.dr-cell.pos-QB{ background:#2a2138 !important; }
.dr-cell.pos-RB{ background:#16302a !important; }
.dr-cell.pos-WR{ background:#16263f !important; }
.dr-cell.pos-TE{ background:#33271a !important; }
.dr-cell.pos-K,.dr-cell.pos-DST,.dr-cell.pos-D{ background:var(--panel2) !important; }
.dr-cell.me{ background:#16302a !important; }
.dr-cell .c-name span{ color:var(--ink) !important; }
.dr-cell .c-meta{ color:var(--muted) !important; }
/* intel alert chips (Tier cliff / position run / needs) */
.alert{ background:var(--panel2) !important; border-color:var(--line) !important;
  color:var(--ink) !important; }
.alert.cliff{ background:#3a1d22 !important; border-color:#7a2e2e !important; color:#f0a3a3 !important; }
.alert.run{ background:#33280f !important; border-color:#6a5320 !important; color:#e7c172 !important; }
.alert.need{ background:#16263f !important; border-color:#2f5a8c !important; color:#9cc4f5 !important; }
/* spotlight semantic chips: re-tint light pastels for dark */
.pc-flag.ok,.pc-boom{ background:#173a28 !important; color:#7fd8b4 !important; }
.pc-flag.ques{ background:#33280f !important; color:#e7c172 !important; }
.pc-flag.out,.pc-bust{ background:#3a1d22 !important; color:#f0a3a3 !important; }
.pc-verdict.grab{ background:#3a1d22 !important; color:#f0a3a3 !important; }
.pc-verdict.lean{ background:#33280f !important; color:#e7c172 !important; }
.pc-verdict.wait{ background:#16263f !important; color:#9cc4f5 !important; }
.pc-verdict.ok{ background:var(--panel2) !important; color:var(--muted) !important; }
/* Streamlit ':gray[…]' text (ADP · team · bye · #rank in the ranking rows) is
   hardcoded to a dark slate (rgba(49,51,63,…)) meant for light mode — unreadable
   on dark. Lighten just that gray (other colored chips keep their colour). */
.stMarkdownColoredText[style*="49, 51, 63"]{ color:var(--muted) !important; }
.bal-chip.bal-ok{ background:#173a28 !important; color:#7fd8b4 !important; }
.bal-chip.bal-warn{ background:#33280f !important; color:#e7c172 !important; }
.mk-tag.mk-ok{ background:var(--panel2) !important; color:var(--muted) !important; }
.mk-tag.mk-split{ background:#33280f !important; color:#e7c172 !important; }
.mk-src{ background:var(--panel2) !important; border-color:var(--line) !important; }
.cs-head{ color:#fff !important; }

/* tone scale, dark half — same classes, darker grounds, lighter ink */
:root{ --tone-red:#e8545f; --tone-amber:#f0b357; --tone-ok:#7fd8b4; --tone-nil:#847a7e; }
.tone-red{ background:#2d1b1d !important; color:#f08a84 !important; }
.tone-amber{ background:#33280f !important; color:#f5c87d !important; }
.tone-ok{ background:#12312a !important; color:#7fd8b4 !important; }
.tone-nil{ background:#2c282a !important; color:#a2989c !important; }
/* prep-desk note tints predate the tone scale and are hardcoded light */
.pk-ok{ background:#12312a !important; color:#7fd8b4 !important; }
.pk-amb{ background:#33280f !important; color:#f5c87d !important; }
.pk-red{ background:#2d1b1d !important; color:#f08a84 !important; }
.pk-nil{ background:#2c282a !important; color:#a2989c !important; }
.hm-note i{ }

</style>
"""


# Copies the theme <style> blocks out of the Streamlit body into the page <head>,
# where they outlive the rerun that sent them. Waits for the expected number of
# blocks to land (the markdown can paint after the iframe), then replaces the
# head copy wholesale, so a light/dark switch can't leave the other one behind.
_HOIST = """<script>(function(){try{var d=window.parent.document,want=%d;
function go(n){var s=[].filter.call(d.querySelectorAll('body style'),function(x){
return x.textContent.indexOf('/*bs-theme*/')>=0});
if(s.length<want){if(n<60)setTimeout(function(){go(n+1)},100);return;}
var h=d.getElementById('bs-theme-head');if(!h){h=d.createElement('style');
h.id='bs-theme-head';d.head.appendChild(h);}
h.setAttribute('data-v','%s');h.textContent=s.map(function(x){return x.textContent}).join('\\n');}
go(0);}catch(e){}})();</script>"""


def inject(st, dark: bool = False) -> None:
    """The stylesheet goes down once per browser session, not once per rerun.

    It's 157KB, and as an st.markdown it was re-sent on every tab, every rerun
    and every refresh — most of the bytes of every page (measured: 182–206KB
    a tab, 157KB of it this). Now the first run sends it and a zero-height
    component copies it into <head>, where it outlives the rerun; later runs in
    the same session send nothing. A reload is a new session, so it's sent again.
    Static file serving can't do this: Streamlit serves .css as text/plain."""
    key = f"{fingerprint()}:{int(bool(dark))}"
    if st.session_state.get("_bs_css") == key:
        return
    st.markdown(CSS, unsafe_allow_html=True)
    if dark:
        st.markdown(DARK, unsafe_allow_html=True)
    import streamlit.components.v1 as _cmp
    _cmp.html(_HOIST % (2 if dark else 1, key), height=0)
    st.session_state["_bs_css"] = key


def fingerprint() -> str:
    """First 6 chars of a sha1 over the injected stylesheet.

    Streamlit Cloud re-runs app.py on a new commit but KEEPS already-imported
    modules, so an edited theme.py can go on serving its old CSS indefinitely and
    the page looks unchanged no matter how many times you push. The fix is Reboot
    app, not another commit — but the failure is invisible, which is the actual
    problem. Surfacing this makes it diagnosable: if the page looks wrong and this
    hasn't moved, it's a stale process rather than a bad stylesheet.

    Ported from seven-half-men, where this exact failure cost real time twice."""
    import hashlib
    return hashlib.sha1((CSS + DARK).encode()).hexdigest()[:6]
