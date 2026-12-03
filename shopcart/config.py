"""Centralized application configuration constants for ShopCart."""

import os

# Stock status thresholds (single source of truth)
DEFAULT_LOW_STOCK_THRESHOLD: int = int(os.getenv("SHOPCART_LOW_STOCK_THRESHOLD", "10"))
DEFAULT_OVERSTOCK_THRESHOLD: int = int(os.getenv("SHOPCART_OVERSTOCK_THRESHOLD", "100"))

# Realtime sync & animation timings (milliseconds)
SEARCH_DEBOUNCE_MS: int = 220
FLY_TO_CART_DURATION_MS: int = 780
SSE_RECONNECT_BASE_MS: int = 1000
SSE_RECONNECT_MAX_MS: int = 30000
POLL_FALLBACK_INTERVAL_MS: int = 12000

# Responsive breakpoints (px)
BP_MOBILE_XS: int = 480
BP_TABLET: int = 768
BP_DESKTOP_NAV: int = 1024
