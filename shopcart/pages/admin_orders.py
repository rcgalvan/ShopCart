"""Admin Order Management and Checkout History page."""

import reflex as rx

from shopcart import styles
from shopcart.components import app_shell, order_status_badge
from shopcart.db.models import OrderRecord
from shopcart.state.inventory_state import InventoryState


def _order_table_row(order: OrderRecord) -> rx.Component:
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
            rx.vstack(
                rx.text(order.customer_name, font_weight="600", font_size="13px", color=styles.INK),
                rx.text(order.customer_email, font_size="12px", color=styles.MUTED),
                spacing="0",
                align="start",
            )
        ),
        rx.table.cell(
            rx.text(order.items_summary, font_size="13px", color=styles.INK2, max_width="320px")
        ),
        rx.table.cell(
            rx.text(
                order.item_count,
                font_family=styles.FONT_MONO,
                font_size="13px",
                color=styles.INK,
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


def admin_orders_page() -> rx.Component:
    """Render the Admin Order Management and checkout log table."""
    sync_btn = rx.button(
        rx.hstack(
            rx.icon(tag="refresh-cw", size=14),
            rx.text("Sync Orders", font_size="13px"),
            spacing="2",
            align="center",
        ),
        on_click=InventoryState.refresh_all,
        style=styles.SECONDARY_BUTTON_STYLE,
        padding="7px 14px",
    )

    return rx.box(
        app_shell(
            "Order Management",
            "Complete customer checkout history and order fulfillment records",
            "admin",
            "/admin/orders",
            rx.box(
                rx.cond(
                    InventoryState.orders.length() > 0,
                    rx.box(
                        rx.table.root(
                            rx.table.header(
                                rx.table.row(
                                    rx.table.column_header_cell("Order ID"),
                                    rx.table.column_header_cell("Customer"),
                                    rx.table.column_header_cell("Ordered Products"),
                                    rx.table.column_header_cell("Qty"),
                                    rx.table.column_header_cell("Total Amount"),
                                    rx.table.column_header_cell("Order Date"),
                                    rx.table.column_header_cell("Status"),
                                )
                            ),
                            rx.table.body(
                                rx.foreach(InventoryState.orders, _order_table_row)
                            ),
                            width="100%",
                            variant="surface",
                        ),
                        overflow_x="auto",
                        width="100%",
                    ),
                    rx.center(
                        rx.vstack(
                            rx.icon(tag="receipt-text", size=28, color=styles.MUTED),
                            rx.text("No orders placed yet.", font_size="14px", font_weight="600", color=styles.INK),
                            rx.text("Completed customer checkouts will appear here automatically.", font_size="13px", color=styles.MUTED),
                            spacing="2",
                            align="center",
                        ),
                        padding="44px",
                        width="100%",
                    ),
                ),
                style=styles.CARD_STYLE,
                padding="0",
                overflow="hidden",
            ),
            header_action=sync_btn,
        ),
        on_mount=InventoryState.load_admin_data,
    )
