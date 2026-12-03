"""Reusable QuantityStepper component for cards, Quick View, and CartDrawer."""

import reflex as rx

from shopcart import styles


def quantity_stepper(
    quantity: rx.Var[int] | int,
    max_qty: rx.Var[int] | int,
    on_decrement,
    on_increment,
    compact: bool = False,
) -> rx.Component:
    """Render an accessible - qty + stepper."""
    btn_size = "32px" if compact else "38px"
    return rx.hstack(
        rx.button(
            rx.icon(tag="minus", size=13),
            on_click=on_decrement,
            style=styles.SECONDARY_BUTTON_STYLE,
            width=btn_size,
            height=btn_size,
            padding="0",
            aria_label="Decrease quantity",
        ),
        rx.text(
            quantity,
            font_family=styles.FONT_MONO,
            font_size="13px",
            font_weight="600",
            color="var(--ink, #142440)",
            min_width="24px",
            text_align="center",
            class_name="sc-price",
        ),
        rx.button(
            rx.icon(tag="plus", size=13),
            on_click=on_increment,
            disabled=quantity >= max_qty,
            style=styles.SECONDARY_BUTTON_STYLE,
            width=btn_size,
            height=btn_size,
            padding="0",
            aria_label="Increase quantity",
        ),
        spacing="1",
        align="center",
    )
