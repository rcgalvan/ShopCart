"""Customer Order Confirmation & Purchase History page."""

import reflex as rx

from shopcart import styles
from shopcart.components import app_shell, order_status_badge
from shopcart.db.models import OrderRecord
from shopcart.state.storefront_state import StorefrontState


def _user_order_row(order: OrderRecord) -> rx.Component:
    return rx.table.row(
        rx.table.cell(
            rx.text(
                order.order_code,
                font_family=styles.FONT_MONO,
                font_weight="600",
                font_size="13px",
                color=styles.BRAND,
            )
        ),
        rx.table.cell(
            rx.text(order.items_summary, font_size="13px", color=styles.INK, max_width="360px")
        ),
        rx.table.cell(
            rx.text(
                order.item_count,
                font_family=styles.FONT_MONO,
                font_size="13px",
                color=styles.INK2,
            )
        ),
        rx.table.cell(
            rx.text(
                order.total_display,
                font_family=styles.FONT_MONO,
                font_weight="600",
                font_size="13px",
                color=styles.INK,
            )
        ),
        rx.table.cell(
            rx.text(
                order.created_at,
                font_family=styles.FONT_MONO,
                font_size="12px",
                color=styles.MUTED,
            )
        ),
        rx.table.cell(order_status_badge(order.status)),
        _hover={"background_color": "#f8fafd"},
    )


def user_orders_page() -> rx.Component:
    """Render the customer's completed order history."""
    return rx.box(
        app_shell(
            "My Orders",
            "Track your confirmed purchases and order receipts",
            "user",
            "/orders",
            rx.box(
                rx.cond(
                    StorefrontState.orders.length() > 0,
                    rx.box(
                        rx.table.root(
                            rx.table.header(
                                rx.table.row(
                                    rx.table.column_header_cell("Order ID"),
                                    rx.table.column_header_cell("Items Purchased"),
                                    rx.table.column_header_cell("Qty"),
                                    rx.table.column_header_cell("Total"),
                                    rx.table.column_header_cell("Order Date"),
                                    rx.table.column_header_cell("Status"),
                                )
                            ),
                            rx.table.body(
                                rx.foreach(StorefrontState.orders, _user_order_row)
                            ),
                            width="100%",
                            variant="surface",
                        ),
                        overflow_x="auto",
                        width="100%",
                    ),
                    rx.center(
                        rx.vstack(
                            rx.icon(tag="package-check", size=30, color=styles.MUTED),
                            rx.text("No orders yet.", font_size="15px", font_weight="600", color=styles.INK),
                            rx.text("Your completed checkouts will appear here.", font_size="13px", color=styles.MUTED),
                            rx.link(
                                rx.button(
                                    "Go to Storefront",
                                    style=styles.PRIMARY_BUTTON_STYLE,
                                    padding="8px 16px",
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
                ),
                style=styles.CARD_STYLE,
                padding="0",
                overflow="hidden",
            ),
        ),
        on_mount=StorefrontState.load_storefront_data,
    )
