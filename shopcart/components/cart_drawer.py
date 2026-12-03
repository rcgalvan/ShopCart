"""Slide-over Mini-Cart Drawer component."""

import reflex as rx

from shopcart import styles
from shopcart.components.quantity_stepper import quantity_stepper
from shopcart.components.safe_image import product_img
from shopcart.db.models import CartItemRecord
from shopcart.state.storefront_state import StorefrontState


def _drawer_item(item: CartItemRecord) -> rx.Component:
    show_thumb = (item.image_url != "") & (
        ~StorefrontState.failed_image_ids.contains(item.product_id)
    )
    return rx.hstack(
        rx.cond(
            show_thumb,
            rx.center(
                product_img(
                    src=item.image_url,
                    alt=item.product_name,
                    on_error=lambda: StorefrontState.mark_image_failed(item.product_id),
                ),
                width="48px",
                height="48px",
                padding="4px",
                border_radius="6px",
                background_color="var(--image-bg, #f8fafc)",
                border="1px solid var(--line2, #edf0f5)",
                flex_shrink="0",
            ),
            rx.center(
                rx.icon(tag="package", size=18, color=styles.PRIMARY),
                width="48px",
                height="48px",
                border_radius="6px",
                background_color="var(--primary-soft, #e6edf8)",
                flex_shrink="0",
            ),
        ),
        rx.vstack(
            rx.text(
                item.product_name,
                font_size="13px",
                font_weight="600",
                color="var(--ink, #142440)",
                line_height="1.25",
            ),
            rx.hstack(
                rx.text(
                    item.line_total_display,
                    font_family=styles.FONT_MONO,
                    font_size="13px",
                    font_weight="700",
                    color="var(--ink, #142440)",
                    class_name="sc-price",
                ),
                rx.text(
                    f"({item.available_stock} avail)",
                    font_size="11px",
                    color="var(--muted, #52637d)",
                ),
                spacing="2",
                align="center",
            ),
            quantity_stepper(
                quantity=item.quantity,
                max_qty=item.available_stock,
                on_decrement=lambda: StorefrontState.decrement_cart_item(
                    item.product_id, item.quantity
                ),
                on_increment=lambda: StorefrontState.increment_cart_item(
                    item.product_id, item.quantity
                ),
                compact=True,
            ),
            spacing="1",
            align="start",
            flex="1",
        ),
        rx.button(
            rx.icon(tag="trash-2", size=14),
            on_click=lambda: StorefrontState.remove_cart_item(item.product_id),
            style=styles.DANGER_BUTTON_STYLE,
            padding="6px",
            aria_label=f"Remove {item.product_name}",
        ),
        spacing="3",
        align="start",
        width="100%",
        padding_y="10px",
        border_bottom="1px solid var(--line2, #edf0f5)",
    )


def cart_drawer() -> rx.Component:
    """Render an accessible slide-over mini-cart drawer."""
    return rx.drawer.root(
        rx.drawer.overlay(background_color="rgba(10, 23, 40, 0.45)"),
        rx.drawer.portal(
            rx.drawer.content(
                rx.vstack(
                    # Header
                    rx.hstack(
                        rx.hstack(
                            rx.icon(tag="shopping-cart", size=18, color=styles.PRIMARY),
                            rx.drawer.title(
                                "Your Cart (",
                                StorefrontState.cart_count,
                                ")",
                                font_size="18px",
                                font_weight="700",
                                color="var(--ink, #142440)",
                            ),
                            spacing="2",
                            align="center",
                        ),
                        rx.drawer.close(
                            rx.button(
                                rx.icon(tag="x", size=16),
                                on_click=StorefrontState.close_cart_drawer,
                                style=styles.SECONDARY_BUTTON_STYLE,
                                padding="6px",
                                aria_label="Close cart drawer",
                            )
                        ),
                        justify="between",
                        align="center",
                        width="100%",
                        padding_bottom="12px",
                        border_bottom="1px solid var(--line, #dbe1ea)",
                    ),
                    # Items or empty state
                    rx.cond(
                        StorefrontState.cart_items.length() > 0,
                        rx.vstack(
                            rx.foreach(StorefrontState.cart_items, _drawer_item),
                            spacing="0",
                            width="100%",
                            flex="1",
                            overflow_y="auto",
                        ),
                        rx.center(
                            rx.vstack(
                                rx.icon(tag="shopping-cart", size=32, color="var(--muted, #52637d)"),
                                rx.text(
                                    "Your cart is empty",
                                    font_size="14px",
                                    font_weight="600",
                                    color="var(--ink, #142440)",
                                ),
                                rx.text(
                                    "Add items from the storefront to get started.",
                                    font_size="12px",
                                    color="var(--muted, #52637d)",
                                ),
                                spacing="2",
                                align="center",
                            ),
                            flex="1",
                            width="100%",
                            padding="32px",
                        ),
                    ),
                    # Footer Subtotal + Actions
                    rx.vstack(
                        rx.hstack(
                            rx.text("Subtotal", font_size="14px", font_weight="600", color="var(--ink2, #3b4d68)"),
                            rx.text(
                                StorefrontState.cart_subtotal_display,
                                font_family=styles.FONT_MONO,
                                font_size="18px",
                                font_weight="700",
                                color="var(--ink, #142440)",
                                class_name="sc-price",
                            ),
                            justify="between",
                            width="100%",
                        ),
                        rx.hstack(
                            rx.link(
                                rx.button(
                                    "View Cart",
                                    on_click=StorefrontState.close_cart_drawer,
                                    style=styles.SECONDARY_BUTTON_STYLE,
                                    width="100%",
                                    height="44px",
                                ),
                                href="/cart",
                                underline="none",
                                flex="1",
                            ),
                            rx.button(
                                "Checkout",
                                on_click=StorefrontState.open_checkout_modal,
                                disabled=StorefrontState.cart_count <= 0,
                                style=styles.PRIMARY_BUTTON_STYLE,
                                height="44px",
                                flex="1",
                            ),
                            spacing="2",
                            width="100%",
                        ),
                        spacing="3",
                        width="100%",
                        padding_top="12px",
                        border_top="1px solid var(--line, #dbe1ea)",
                    ),
                    height="100%",
                    width="100%",
                    padding="20px",
                    background_color="var(--surface, #ffffff)",
                    align="stretch",
                ),
                top="0",
                right="0",
                height="100%",
                width=rx.breakpoints(initial="100%", sm="390px"),
                position="fixed",
                z_index="50",
            )
        ),
        direction="right",
        open=StorefrontState.cart_drawer_open,
        on_open_change=lambda o: rx.cond(o, StorefrontState.open_cart_drawer(), StorefrontState.close_cart_drawer()),
    )
