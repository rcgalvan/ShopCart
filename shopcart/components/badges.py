"""Semantic status badges using ShopCart design tokens and Lucide icons."""

import reflex as rx

from shopcart import styles


def _pill(
    icon_name: str,
    label: rx.Var[str] | str,
    fg: str,
    bg: str,
    border: str,
) -> rx.Component:
    return rx.hstack(
        rx.icon(tag=icon_name, size=12, color=fg),
        rx.text(
            label,
            font_size="11px",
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


def stock_status_badge(
    status: rx.Var[str] | str,
    stock_qty: rx.Var[int] | int | None = None,
) -> rx.Component:
    """Render a distinct semantic badge for Out of stock, Only N left, Available, or Overstock."""
    low_label: rx.Var[str] | str = (
        rx.cond(stock_qty is not None, f"Only {stock_qty} left", "Low Stock")
        if stock_qty is not None
        else "Low Stock"
    )
    return rx.match(
        status,
        (
            "Available",
            _pill("circle-check", "Available", styles.SUCCESS, styles.SUCCESS_TINT, styles.SUCCESS_LINE),
        ),
        (
            "Low Stock",
            _pill("triangle-alert", low_label, styles.WARNING, styles.WARNING_TINT, styles.WARNING_LINE),
        ),
        (
            "Overstock",
            _pill("trending-up", "Overstock", styles.INFO, styles.INFO_TINT, styles.INFO_LINE),
        ),
        (
            "Out of Stock",
            _pill("circle-x", "Out of stock", styles.DANGER, styles.DANGER_TINT, styles.DANGER_LINE),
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
            _pill("circle-check", "Completed", styles.SUCCESS, styles.SUCCESS_TINT, styles.SUCCESS_LINE),
        ),
        (
            "Processing",
            _pill("clock", "Processing", styles.WARNING, styles.WARNING_TINT, styles.WARNING_LINE),
        ),
        _pill("package-check", status, styles.INFO, styles.INFO_TINT, styles.INFO_LINE),
    )
