"""Customer Shopping Cart and Checkout page."""

import reflex as rx

from shopcart import styles
from shopcart.components import app_shell, checkout_confirm_modal, stock_status_badge
from shopcart.components.safe_image import product_img
from shopcart.db.models import CartItemRecord
from shopcart.state.storefront_state import StorefrontState


def _cart_item_row(item: CartItemRecord) -> rx.Component:
    show_thumb = (item.image_url != "") & (
        ~StorefrontState.failed_image_ids.contains(item.product_id)
    )
    return rx.box(
        rx.flex(
            rx.hstack(
                rx.cond(
                    show_thumb,
                    rx.center(
                        product_img(
                            src=item.image_url,
                            alt=item.product_name,
                            on_error=lambda: StorefrontState.mark_image_failed(item.product_id),
                        ),
                        width="52px",
                        height="52px",
                        padding="4px",
                        border_radius="8px",
                        background_color=styles.SURFACE,
                        border=f"1px solid {styles.LINE2}",
                        flex_shrink="0",
                    ),
                    rx.center(
                        rx.icon(tag="package", size=20, color=styles.BRAND),
                        width="52px",
                        height="52px",
                        border_radius="8px",
                        background_color=styles.TINT,
                        border=f"1px solid {styles.LINE2}",
                        flex_shrink="0",
                    ),
                ),
                rx.vstack(
                    rx.hstack(
                        rx.text(item.product_name, font_size="15px", font_weight="600", color=styles.INK),
                        stock_status_badge(item.stock_status),
                        spacing="2",
                        align="center",
                        flex_wrap="wrap",
                    ),
                    rx.text(
                        item.category_name,
                        " · ",
                        item.unit_price_display,
                        " each · ",
                        item.available_stock,
                        " available in stock",
                        font_size="12px",
                        color=styles.MUTED,
                    ),
                    spacing="1",
                    align="start",
                ),
                spacing="3",
                align="center",
            ),
            rx.hstack(
                # Quantity controls
                rx.hstack(
                    rx.button(
                        rx.icon(tag="minus", size=13),
                        on_click=lambda: StorefrontState.decrement_cart_item(
                            item.product_id, item.quantity
                        ),
                        style=styles.SECONDARY_BUTTON_STYLE,
                        padding="6px 8px",
                    ),
                    rx.text(
                        item.quantity,
                        font_family=styles.FONT_MONO,
                        font_size="14px",
                        font_weight="600",
                        color=styles.INK,
                        min_width="28px",
                        text_align="center",
                    ),
                    rx.button(
                        rx.icon(tag="plus", size=13),
                        on_click=lambda: StorefrontState.increment_cart_item(
                            item.product_id, item.quantity
                        ),
                        disabled=item.quantity >= item.available_stock,
                        style=styles.SECONDARY_BUTTON_STYLE,
                        padding="6px 8px",
                    ),
                    spacing="1",
                    align="center",
                ),
                rx.text(
                    item.line_total_display,
                    font_family=styles.FONT_MONO,
                    font_size="15px",
                    font_weight="600",
                    color=styles.INK,
                    min_width="108px",
                    white_space="nowrap",
                    text_align="right",
                ),
                rx.button(
                    rx.icon(tag="trash-2", size=14),
                    on_click=lambda: StorefrontState.remove_cart_item(item.product_id),
                    style=styles.DANGER_BUTTON_STYLE,
                    padding="6px 9px",
                    title="Remove item",
                ),
                spacing="3",
                align="center",
            ),
            justify="between",
            align="center",
            gap="14px",
            flex_wrap="wrap",
            width="100%",
        ),
        padding_y="14px",
        border_bottom=f"1px solid {styles.LINE2}",
        width="100%",
    )


def user_cart_page() -> rx.Component:
    """Render the User Shopping Cart and Checkout summary page."""
    return rx.box(
        app_shell(
            "Shopping Cart",
            "Review quantities against live stock and complete your checkout",
            "user",
            "/cart",
            # Order confirmation banner after checkout
            rx.cond(
                StorefrontState.last_confirmed_order,
                rx.box(
                    rx.hstack(
                        rx.hstack(
                            rx.center(
                                rx.icon(tag="circle-check", size=20, color=styles.OK),
                                width="38px",
                                height="38px",
                                border_radius="8px",
                                background_color="#dcf2ea",
                            ),
                            rx.vstack(
                                rx.text(
                                    "Order ",
                                    StorefrontState.last_confirmed_order.order_code,
                                    " Confirmed!",
                                    font_size="15px",
                                    font_weight="700",
                                    color=styles.OK,
                                ),
                                rx.text(
                                    "Total charged: ",
                                    StorefrontState.last_confirmed_order.total_display,
                                    " · Inventory has been updated in real time.",
                                    font_size="13px",
                                    color=styles.INK2,
                                ),
                                spacing="0",
                                align="start",
                            ),
                            spacing="3",
                            align="center",
                        ),
                        rx.hstack(
                            rx.link(
                                rx.button(
                                    "View Order History",
                                    style=styles.SECONDARY_BUTTON_STYLE,
                                    padding="7px 12px",
                                    font_size="12px",
                                ),
                                href="/orders",
                                underline="none",
                            ),
                            rx.button(
                                rx.icon(tag="x", size=14),
                                on_click=StorefrontState.dismiss_order_confirmation,
                                variant="ghost",
                                color=styles.MUTED,
                                cursor="pointer",
                            ),
                            spacing="2",
                            align="center",
                        ),
                        justify="between",
                        align="center",
                        width="100%",
                        flex_wrap="wrap",
                        gap="10px",
                    ),
                    padding="16px 20px",
                    border_radius="10px",
                    background_color=styles.OK_TINT,
                    border=f"1px solid {styles.OK_LINE}",
                    width="100%",
                ),
                rx.fragment(),
            ),
            # Cart & Order Summary Grid
            rx.cond(
                StorefrontState.cart_items.length() > 0,
                rx.grid(
                    # Left: Cart Items
                    rx.box(
                        rx.vstack(
                            rx.hstack(
                                rx.text("Cart Items", font_size="16px", font_weight="700", color=styles.INK),
                                rx.text(
                                    StorefrontState.cart_count,
                                    " units",
                                    font_family=styles.FONT_MONO,
                                    font_size="13px",
                                    color=styles.MUTED,
                                ),
                                justify="between",
                                width="100%",
                                padding_bottom="10px",
                                border_bottom=f"1px solid {styles.LINE}",
                            ),
                            rx.foreach(StorefrontState.cart_items, _cart_item_row),
                            spacing="0",
                            width="100%",
                        ),
                        style=styles.CARD_STYLE,
                        grid_column=rx.breakpoints(initial="span 1", lg="span 2"),
                    ),
                    # Right: Order Summary
                    rx.box(
                        rx.vstack(
                            rx.text("Order Summary", font_size="16px", font_weight="700", color=styles.INK),
                            rx.divider(color=styles.LINE2),
                            rx.hstack(
                                rx.text("Subtotal", font_size="14px", color=styles.INK2),
                                rx.text(
                                    StorefrontState.cart_subtotal_display,
                                    font_family=styles.FONT_MONO,
                                    font_size="14px",
                                    font_weight="600",
                                    color=styles.INK,
                                ),
                                justify="between",
                                width="100%",
                            ),
                            rx.hstack(
                                rx.text("Shipping", font_size="14px", color=styles.INK2),
                                rx.text("Free", font_size="14px", font_weight="600", color=styles.OK),
                                justify="between",
                                width="100%",
                            ),
                            rx.divider(color=styles.LINE),
                            rx.hstack(
                                rx.text("Total", font_size="16px", font_weight="700", color=styles.INK),
                                rx.text(
                                    StorefrontState.cart_total_display,
                                    font_family=styles.FONT_MONO,
                                    font_size="20px",
                                    font_weight="700",
                                    color=styles.BRAND,
                                ),
                                justify="between",
                                width="100%",
                            ),
                            rx.button(
                                rx.hstack(
                                    rx.icon(tag="shield-check", size=16),
                                    rx.text("Proceed to Checkout", font_size="14px"),
                                    spacing="2",
                                    align="center",
                                ),
                                on_click=StorefrontState.open_checkout_modal,
                                style=styles.PRIMARY_BUTTON_STYLE,
                                width="100%",
                                padding_y="11px",
                            ),
                            rx.link(
                                rx.button(
                                    "Continue Shopping",
                                    style=styles.SECONDARY_BUTTON_STYLE,
                                    width="100%",
                                    padding_y="9px",
                                ),
                                href="/store",
                                underline="none",
                                width="100%",
                            ),
                            spacing="3",
                            width="100%",
                        ),
                        style=styles.CARD_STYLE,
                        height="fit-content",
                    ),
                    columns=rx.breakpoints(initial="1", lg="3"),
                    spacing="4",
                    width="100%",
                ),
                rx.box(
                    rx.center(
                        rx.vstack(
                            rx.icon(tag="shopping-cart", size=34, color=styles.MUTED),
                            rx.text("Your shopping cart is empty.", font_size="16px", font_weight="600", color=styles.INK),
                            rx.text("Explore our catalog and add products to begin checkout.", font_size="13px", color=styles.MUTED),
                            rx.link(
                                rx.button(
                                    "Browse Storefront",
                                    style=styles.PRIMARY_BUTTON_STYLE,
                                    padding="9px 18px",
                                    margin_top="6px",
                                ),
                                href="/store",
                                underline="none",
                            ),
                            spacing="2",
                            align="center",
                        ),
                        padding="48px",
                        width="100%",
                    ),
                    style=styles.CARD_STYLE,
                ),
            ),
            checkout_confirm_modal(),
        ),
        on_mount=StorefrontState.load_storefront_data,
    )
