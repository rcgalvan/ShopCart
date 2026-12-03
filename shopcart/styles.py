"""HemoPatH-inspired visual design system tokens and reusable style dictionaries."""

# Color palette derived from HemoPatH design system
NAVY = "#0f1f3a"
NAVY_DK = "#0a1728"
NAVY_LINE = "#243c61"
INK = "#142440"
INK2 = "#41546f"
MUTED = "#7a8aa3"
LINE = "#dbe1ea"
LINE2 = "#edf0f5"
PAPER = "#eff2f7"
SURFACE = "#ffffff"
BRAND = "#2c5c9e"
BRAND_DK = "#224a83"
TINT = "#e6edf8"

# Semantic status colors
OK = "#2e7a64"
OK_TINT = "#f1f9f6"
OK_LINE = "#bddacf"

WARN = "#a87a1e"
WARN_TINT = "#fcf9ef"
WARN_LINE = "#e8dbb6"

CRIT = "#b8453c"
CRIT_TINT = "#fcf4f3"
CRIT_LINE = "#ebc8c4"

FONT_SANS = '"IBM Plex Sans", -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif'
FONT_MONO = '"IBM Plex Mono", ui-monospace, "SF Mono", Menlo, monospace'

GLOBAL_STYLESHEET = [
    "https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500;600&family=IBM+Plex+Sans:wght@400;500;600;700&display=swap",
]

BASE_STYLE: dict = {
    "font_family": FONT_SANS,
    "background_color": PAPER,
    "color": INK,
    "font_size": "15px",
    "line_height": "1.55",
}

CARD_STYLE: dict = {
    "background_color": SURFACE,
    "border": f"1px solid {LINE}",
    "border_radius": "10px",
    "box_shadow": "0 1px 2px rgba(15, 31, 58, 0.04)",
    "padding": "20px",
    "transition": "box-shadow 0.15s ease, border-color 0.15s ease",
}

PRIMARY_BUTTON_STYLE: dict = {
    "background_color": BRAND,
    "color": SURFACE,
    "font_weight": "600",
    "border_radius": "8px",
    "cursor": "pointer",
    "transition": "background-color 0.15s ease",
    "_hover": {"background_color": BRAND_DK},
}

SECONDARY_BUTTON_STYLE: dict = {
    "background_color": SURFACE,
    "color": INK,
    "border": f"1px solid {LINE}",
    "font_weight": "500",
    "border_radius": "8px",
    "cursor": "pointer",
    "transition": "background-color 0.15s ease, border-color 0.15s ease",
    "_hover": {"background_color": PAPER, "border_color": MUTED},
}

DANGER_BUTTON_STYLE: dict = {
    "background_color": CRIT_TINT,
    "color": CRIT,
    "border": f"1px solid {CRIT_LINE}",
    "font_weight": "600",
    "border_radius": "8px",
    "cursor": "pointer",
    "_hover": {"background_color": "#f8e6e4"},
}

INPUT_STYLE: dict = {
    "background_color": SURFACE,
    "border": f"1px solid {LINE}",
    "border_radius": "8px",
    "color": INK,
    "font_size": "14px",
    "_focus": {"border_color": BRAND, "outline": "none"},
}
