"""Semantic status badges using HemoPatH color tokens and Lucide icons."""

import reflex as rx

from shopcart import styles


def _pill(
    icon_name: str,
    label: str,
    fg: str,
    bg: str,
    border: str,
) -> rx.Component:
    return rx.hstack(
        rx.icon(tag=icon_name, size=13, color=fg),
        rx.text(
            label,
            font_size="12px",
            font_weight="600",
            color=fg,
            line_height="1",
            white_space="nowrap",
        ),
        spacing="1",
        align="center",
        padding_x="8px",
        padding_y="4px",
        border_radius="9999px",
        background_color=bg,
        border=f"1px solid {border}",
        display="inline-flex",
        width="fit-content",
    )


def stock_status_badge(status: rx.Var[str] | str) -> rx.Component:
    """Render a semantic badge for Available, Low Stock, Overstock, or Out of Stock."""
    return rx.match(
        status,
        (
            "Available",
            _pill("circle-check", "Available", styles.OK, styles.OK_TINT, styles.OK_LINE),
        ),
        (
            "Low Stock",
            _pill("triangle-alert", "Low Stock", styles.WARN, styles.WARN_TINT, styles.WARN_LINE),
        ),
        (
            "Overstock",
            _pill("trending-up", "Overstock", styles.BRAND, styles.TINT, "#c3d4ee"),
        ),
        (
            "Out of Stock",
            _pill("circle-x", "Out of Stock", styles.CRIT, styles.CRIT_TINT, styles.CRIT_LINE),
        ),
        _pill("info", status, styles.INK2, styles.PAPER, styles.LINE),
    )


def archived_badge(is_archived: rx.Var[bool] | bool) -> rx.Component:
    """Render an Archived badge when a product is archived."""
    return rx.cond(
        is_archived,
        _pill("archive", "Archived", styles.MUTED, styles.PAPER, styles.LINE),
        rx.fragment(),
    )


def order_status_badge(status: rx.Var[str] | str) -> rx.Component:
    """Render a semantic badge for order status."""
    return rx.match(
        status,
        (
            "Completed",
            _pill("circle-check", "Completed", styles.OK, styles.OK_TINT, styles.OK_LINE),
        ),
        (
            "Processing",
            _pill("clock", "Processing", styles.WARN, styles.WARN_TINT, styles.WARN_LINE),
        ),
        _pill("package-check", status, styles.BRAND, styles.TINT, "#c3d4ee"),
    )
