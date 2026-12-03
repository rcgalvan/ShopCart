"""Reusable KPI summary card component."""

import reflex as rx

from shopcart import styles


def kpi_card(
    title: str,
    value: rx.Var[str] | rx.Var[int] | str | int,
    subtitle: str,
    icon_name: str,
    accent_color: str = styles.BRAND,
    accent_bg: str = styles.TINT,
) -> rx.Component:
    """Render a clean HemoPatH-style dashboard KPI card."""
    return rx.box(
        rx.hstack(
            rx.vstack(
                rx.text(
                    title,
                    font_size="12px",
                    font_weight="600",
                    color=styles.MUTED,
                    text_transform="uppercase",
                    letter_spacing="0.04em",
                ),
                rx.text(
                    value,
                    font_family=styles.FONT_MONO,
                    font_size="24px",
                    font_weight="600",
                    color=styles.INK,
                    line_height="1.2",
                ),
                rx.text(
                    subtitle,
                    font_size="12px",
                    color=styles.INK2,
                ),
                spacing="1",
                align="start",
            ),
            rx.center(
                rx.icon(tag=icon_name, size=20, color=accent_color),
                width="42px",
                height="42px",
                border_radius="10px",
                background_color=accent_bg,
                flex_shrink="0",
            ),
            justify="between",
            align="start",
            width="100%",
        ),
        style=styles.CARD_STYLE,
        _hover={
            "border_color": "#c6d1e0",
            "box_shadow": "0 4px 12px rgba(15, 31, 58, 0.06)",
        },
        width="100%",
    )
