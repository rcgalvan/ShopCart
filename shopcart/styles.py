"""Design tokens, typography scale, spacing scale, and reusable styles for ShopCart."""

# Core Brand & Surface Tokens
PRIMARY = "#2c5c9e"
PRIMARY_DARK = "#0f1f3a"  # Navy sidebar
PRIMARY_HOVER = "#224a83"
PRIMARY_SOFT = "#e6edf8"  # Hover / tint

NAVY = PRIMARY_DARK
NAVY_DK = "#0a1728"
NAVY_LINE = "#243c61"

INK = "#142440"
INK2 = "#3b4d68"  # >= 7:1 contrast on white / #eff2f7 (WCAG AA compliant)
MUTED = "#52637d"  # >= 4.5:1 contrast on white / #eff2f7 (WCAG AA compliant)

LINE = "#dbe1ea"
LINE2 = "#edf0f5"
PAPER = "#eff2f7"
SURFACE = "#ffffff"
IMAGE_BG = "#f8fafc"

# Semantic Colors
SUCCESS = "#1f7a58"
SUCCESS_TINT = "#ecfdf5"
SUCCESS_LINE = "#a7f3d0"

INFO = "#0d7490"  # Teal/blue for Overstock
INFO_TINT = "#ecfeff"
INFO_LINE = "#a5f3fc"

WARNING = "#b45309"  # Amber for Low stock ("Only N left")
WARNING_TINT = "#fffbeb"
WARNING_LINE = "#fde68a"

DANGER = "#b91c1c"  # Red for Out of stock
DANGER_TINT = "#fef2f2"
DANGER_LINE = "#fecaca"

ACCENT = "#ea580c"  # Warm coral/orange for deals/highlights
ACCENT_TINT = "#fff7ed"

# Legacy aliases kept for compatibility with admin pages
BRAND = PRIMARY
BRAND_DK = PRIMARY_HOVER
TINT = PRIMARY_SOFT
OK = SUCCESS
OK_TINT = SUCCESS_TINT
OK_LINE = SUCCESS_LINE
WARN = WARNING
WARN_TINT = WARNING_TINT
WARN_LINE = WARNING_LINE
CRIT = DANGER
CRIT_TINT = DANGER_TINT
CRIT_LINE = DANGER_LINE

# Spacing Scale (4/8px system)
SPACE_1 = "4px"
SPACE_2 = "8px"
SPACE_3 = "12px"
SPACE_4 = "16px"
SPACE_6 = "24px"
SPACE_8 = "32px"

# Typography Scale (12 / 14 / 16 / 20 / 28)
TEXT_XS = "12px"
TEXT_SM = "14px"
TEXT_BASE = "16px"
TEXT_LG = "20px"
TEXT_XL = "28px"

FONT_SANS = '"Inter", -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif'
FONT_MONO = '"IBM Plex Mono", ui-monospace, "SF Mono", Menlo, monospace'

GLOBAL_STYLESHEET = [
    "https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@500;600;700&family=Inter:wght@400;500;600;700&display=swap",
    "/storefront.css",
]

BASE_STYLE: dict = {
    "font_family": FONT_SANS,
    "background_color": "var(--paper, #eff2f7)",
    "color": "var(--ink, #142440)",
    "font_size": TEXT_SM,
    "line_height": "1.5",
}

CARD_STYLE: dict = {
    "background_color": "var(--surface, #ffffff)",
    "border": "1px solid var(--line, #dbe1ea)",
    "border_radius": "10px",
    "box_shadow": "0 1px 2px rgba(15, 31, 58, 0.04)",
    "padding": SPACE_4,
    "transition": "box-shadow 0.15s ease, border-color 0.15s ease, transform 0.15s ease",
}

PRIMARY_BUTTON_STYLE: dict = {
    "background_color": PRIMARY,
    "color": "#ffffff",
    "font_weight": "600",
    "border_radius": "8px",
    "cursor": "pointer",
    "transition": "background-color 0.15s ease, transform 0.1s ease",
    "_hover": {"background_color": PRIMARY_HOVER},
}

SECONDARY_BUTTON_STYLE: dict = {
    "background_color": "var(--surface, #ffffff)",
    "color": "var(--ink, #142440)",
    "border": "1px solid var(--line, #dbe1ea)",
    "font_weight": "500",
    "border_radius": "8px",
    "cursor": "pointer",
    "transition": "background-color 0.15s ease, border-color 0.15s ease",
    "_hover": {"background_color": "var(--paper, #eff2f7)", "border_color": MUTED},
}

DANGER_BUTTON_STYLE: dict = {
    "background_color": DANGER_TINT,
    "color": DANGER,
    "border": f"1px solid {DANGER_LINE}",
    "font_weight": "600",
    "border_radius": "8px",
    "cursor": "pointer",
    "_hover": {"background_color": "#fee2e2"},
}

INPUT_STYLE: dict = {
    "background_color": "var(--surface, #ffffff)",
    "border": "1px solid var(--line, #dbe1ea)",
    "border_radius": "8px",
    "color": "var(--ink, #142440)",
    "font_size": TEXT_SM,
    "_focus": {"border_color": PRIMARY, "outline": "none"},
}
