"""The app's one icon set: lucide line icons (lucide.dev, ISC licence) as inline SVG.

Typed glyphs (▲ ⇄ ⚕ ✕) come from whatever font the machine falls back to, so the
same mark was a different size, weight and baseline on every screen. These are one
grid and one stroke, and take the colour of the text they sit in.

`icon("arrow-up")` for a mark on its own, `icon("trending-up", small=True)` for one
that rides inside a line of text. `button_css` draws one on a Streamlit button,
which can only hold text: the words stay for a screen reader, the icon is painted.
"""
from __future__ import annotations

from urllib.parse import quote

PATHS = {
    "activity": '<path d="M22 12h-2.48a2 2 0 0 0-1.93 1.46l-2.35 8.36a.25.25 0 0 1-.48 0L9.24 2.18a.25.25 0 0 0-.48 0'
                'l-2.35 8.36A2 2 0 0 1 4.49 12H2"/>',
    "arrow-down": '<path d="M12 5v14"/><path d="m19 12-7 7-7-7"/>',
    "arrow-left-right": '<path d="M8 3 4 7l4 4"/><path d="M4 7h16"/><path d="m16 21 4-4-4-4"/><path d="M20 17H4"/>',
    "arrow-right": '<path d="M5 12h14"/><path d="m12 5 7 7-7 7"/>',
    "arrow-up": '<path d="m5 12 7-7 7 7"/><path d="M12 19V5"/>',
    "arrow-up-right": '<path d="M7 7h10v10"/><path d="M7 17 17 7"/>',
    "ban": '<circle cx="12" cy="12" r="10"/><path d="m4.9 4.9 14.2 14.2"/>',
    "calendar": '<path d="M8 2v4"/><path d="M16 2v4"/><rect width="18" height="18" x="3" y="4" rx="2"/><path d="M3 10h18"/>',
    "check": '<path d="M20 6 9 17l-5-5"/>',
    "chevron-down": '<path d="m6 9 6 6 6-6"/>',
    "chevron-right": '<path d="m9 18 6-6-6-6"/>',
    "circle-dot": '<circle cx="12" cy="12" r="10"/><circle cx="12" cy="12" r="1"/>',
    "clock": '<circle cx="12" cy="12" r="10"/><path d="M12 6v6l4 2"/>',
    "dollar": '<path d="M12 2v20"/><path d="M17 5H9.5a3.5 3.5 0 0 0 0 7h5a3.5 3.5 0 0 1 0 7H6"/>',
    "equal": '<path d="M5 9h14"/><path d="M5 15h14"/>',
    "help": '<circle cx="12" cy="12" r="10"/><path d="M9.09 9a3 3 0 0 1 5.83 1c0 2-3 3-3 3"/><path d="M12 17h.01"/>',
    "info": '<circle cx="12" cy="12" r="10"/><path d="M12 16v-4"/><path d="M12 8h.01"/>',
    "percent": '<path d="M19 5 5 19"/><circle cx="6.5" cy="6.5" r="2.5"/><circle cx="17.5" cy="17.5" r="2.5"/>',
    "plus": '<path d="M5 12h14"/><path d="M12 5v14"/>',
    "star": '<path d="M11.525 2.295a.53.53 0 0 1 .95 0l2.31 4.679a2.123 2.123 0 0 0 1.595 1.16l5.166.756a.53.53 0 0 1 '
            '.294.904l-3.736 3.638a2.123 2.123 0 0 0-.611 1.878l.882 5.14a.53.53 0 0 1-.771.56l-4.618-2.428a2.122 '
            '2.122 0 0 0-1.973 0L6.396 21.01a.53.53 0 0 1-.77-.56l.881-5.139a2.122 2.122 0 0 0-.611-1.879L2.16 '
            '9.795a.53.53 0 0 1 .294-.906l5.165-.755a2.122 2.122 0 0 0 1.597-1.16z"/>',
    "target": '<circle cx="12" cy="12" r="10"/><circle cx="12" cy="12" r="6"/><circle cx="12" cy="12" r="2"/>',
    "trending-down": '<path d="M16 17h6v-6"/><path d="m22 17-8.5-8.5-5 5L2 7"/>',
    "trending-up": '<path d="M16 7h6v6"/><path d="m22 7-8.5 8.5-5-5L2 17"/>',
    "triangle-alert": '<path d="m21.73 18-8-14a2 2 0 0 0-3.48 0l-8 14A2 2 0 0 0 4 21h16a2 2 0 0 0 1.73-3"/>'
                      '<path d="M12 9v4"/><path d="M12 17h.01"/>',
    "x": '<path d="M18 6 6 18"/><path d="m6 6 12 12"/>',
}

SIZE, SMALL = 16, 12


def icon(name: str, small: bool = False, label: str = "") -> str:
    """One icon. Decorative by default (hidden from a screen reader); pass `label`
    when the icon is the only thing saying it."""
    px = SMALL if small else SIZE
    a11y = f'role="img" aria-label="{label}"' if label else 'aria-hidden="true"'
    return (f'<svg class="ic{" ic-s" if small else ""}" width="{px}" height="{px}" viewBox="0 0 24 24" fill="none" '
            f'stroke="currentColor" stroke-width="{2 if small else 1.5}" stroke-linecap="round" stroke-linejoin="round" '
            f'{a11y}>{PATHS[name]}</svg>')


def delta(d: float, text: str = "") -> str:
    """A rise or a fall inline with its number: the small arrow, then the text."""
    up = d > 0
    return (f'<span class="ic-d">{icon("arrow-up" if up else "arrow-down", small=True, label="up" if up else "down")}'
            f'{text or f"{abs(d):.0f}"}</span>')


def button_css(key_prefix: str, name: str) -> str:
    """CSS that paints an icon over a text-only Streamlit button, found by its key.
    The label stays in the page, so the button keeps its name."""
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#000" stroke-width="1.5" '
           f'stroke-linecap="round" stroke-linejoin="round">{PATHS[name]}</svg>')
    url = f'url("data:image/svg+xml,{quote(svg)}")'
    sel = f'[class*="st-key-{key_prefix}"] button'
    return (f'{sel}{{ position:relative; min-width:32px; }}\n'
            f'{sel} p{{ font-size:0 !important; }}\n'
            f'{sel}::after{{ content:""; position:absolute; inset:0; margin:auto; width:{SIZE}px; height:{SIZE}px; '
            f'background:currentColor; -webkit-mask:{url} center/contain no-repeat; mask:{url} center/contain no-repeat; }}\n')
