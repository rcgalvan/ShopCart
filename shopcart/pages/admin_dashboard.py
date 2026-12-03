"""Admin Dashboard overview page."""

import reflex as rx

from shopcart import styles
from shopcart.components import app_shell, kpi_card, order_status_badge, stock_status_badge
from shopcart.db.models import OrderRecord, ProductRecord
from shopcart.state.inventory_state import InventoryState


def _alert_product_row(product: ProductRecord) -> rx.Component:
    return rx.hstack(
        rx.vstack(
            rx.text(product.name, font_size="14px", font_weight="600", color=styles.INK),
            rx.text(product.category_name, font_size="12px", color=styles.MUTED),
            spacing="0",
            align="start",
        ),
        rx.hstack(
            rx.text(
                product.stock_qty,
                " units",
                font_family=styles.FONT_MONO,
                font_size="13px",
                font_weight="600",
                color=styles.INK,
            ),
            stock_status_badge(product.stock_status),
            spacing="3",
            align="center",
        ),
        justify="between",
        align="center",
        width="100%",
        padding_y="10px",
        border_bottom=f"1px solid {styles.LINE2}",
    )


def _recent_order_row(order: OrderRecord) -> rx.Component:
    return rx.hstack(
        rx.vstack(
            rx.hstack(
                rx.text(
                    order.order_code,
                    font_family=styles.FONT_MONO,
                    font_size="13px",
                    font_weight="600",
                    color=styles.BRAND,
                ),
                rx.text("·", color=styles.MUTED),
                rx.text(order.customer_name, font_size="13px", font_weight="600", color=styles.INK),
                spacing="2",
                align="center",
            ),
            rx.text(order.items_summary, font_size="12px", color=styles.MUTED, truncate=True),
            spacing="0",
            align="start",
            max_width="60%",
        ),
        rx.hstack(
            rx.text(
                order.total_display,
                font_family=styles.FONT_MONO,
                font_size="14px",
                font_weight="600",
                color=styles.INK,
            ),
            order_status_badge(order.status),
            spacing="3",
            align="center",
        ),
        justify="between",
        align="center",
        width="100%",
        padding_y="10px",
        border_bottom=f"1px solid {styles.LINE2}",
    )


def admin_dashboard_page() -> rx.Component:
    """Render the Admin Dashboard overview with live KPIs and recent orders."""
    sync_btn = rx.button(
        rx.hstack(
            rx.icon(tag="refresh-cw", size=14),
            rx.text("Sync Data", font_size="13px"),
            spacing="2",
            align="center",
        ),
        on_click=InventoryState.refresh_all,
        style=styles.SECONDARY_BUTTON_STYLE,
        padding="7px 14px",
    )

    return rx.box(
        app_shell(
            "Admin Dashboard",
            "Live inventory valuation, stock alerts, and recent customer orders",
            "admin",
            "/admin",
            # KPI Grid
            rx.grid(
                kpi_card(
                    "Total Products",
                    InventoryState.total_products_count,
                    "Active catalog SKUs",
                    "package",
                    styles.BRAND,
                    styles.TINT,
                ),
                kpi_card(
                    "Inventory Value",
                    InventoryState.total_inventory_value_display,
                    "Total active stock valuation",
                    "dollar-sign",
                    styles.OK,
                    styles.OK_TINT,
                ),
                kpi_card(
                    "Available Stock",
                    InventoryState.total_available_units,
                    "Total units on hand",
                    "boxes",
                    styles.BRAND,
                    styles.TINT,
                ),
                kpi_card(
                    "Low Stock Products",
                    InventoryState.low_stock_count,
                    "At or below threshold",
                    "triangle-alert",
                    styles.WARN,
                    styles.WARN_TINT,
                ),
                kpi_card(
                    "Overstock Products",
                    InventoryState.overstock_count,
                    "Above overstock threshold",
                    "trending-up",
                    styles.BRAND,
                    styles.TINT,
                ),
                kpi_card(
                    "Total Orders",
                    InventoryState.total_orders_count,
                    "Revenue: " + InventoryState.total_revenue_display,
                    "receipt-text",
                    styles.OK,
                    styles.OK_TINT,
                ),
                columns=rx.breakpoints(initial="1", sm="2", lg="3"),
                spacing="4",
                width="100%",
            ),
            # Two-column operational overview
            rx.grid(
                # Inventory Overview / Stock Alerts
                rx.box(
                    rx.vstack(
                        rx.hstack(
                            rx.vstack(
                                rx.text("Inventory Overview & Alerts", font_size="16px", font_weight="700", color=styles.INK),
                                rx.text("Items requiring restock attention", font_size="12px", color=styles.MUTED),
                                spacing="0",
                                align="start",
                            ),
                            rx.link(
                                "Manage Inventory →",
                                href="/admin/inventory",
                                font_size="13px",
                                font_weight="600",
                                color=styles.BRAND,
                            ),
                            justify="between",
                            align="center",
                            width="100%",
                            padding_bottom="10px",
                            border_bottom=f"1px solid {styles.LINE}",
                        ),
                        rx.cond(
                            InventoryState.low_or_out_products.length() > 0,
                            rx.vstack(
                                rx.foreach(InventoryState.low_or_out_products, _alert_product_row),
                                spacing="0",
                                width="100%",
                            ),
                            rx.center(
                                rx.vstack(
                                    rx.icon(tag="circle-check", size=24, color=styles.OK),
                                    rx.text("All active products are adequately stocked.", font_size="13px", color=styles.INK2),
                                    spacing="2",
                                    align="center",
                                ),
                                padding="28px",
                                width="100%",
                            ),
                        ),
                        spacing="2",
                        width="100%",
                    ),
                    style=styles.CARD_STYLE,
                ),
                # Recent Orders
                rx.box(
                    rx.vstack(
                        rx.hstack(
                            rx.vstack(
                                rx.text("Recent Orders", font_size="16px", font_weight="700", color=styles.INK),
                                rx.text("Latest customer checkouts", font_size="12px", color=styles.MUTED),
                                spacing="0",
                                align="start",
                            ),
                            rx.link(
                                "View All Orders →",
                                href="/admin/orders",
                                font_size="13px",
                                font_weight="600",
                                color=styles.BRAND,
                            ),
                            justify="between",
                            align="center",
                            width="100%",
                            padding_bottom="10px",
                            border_bottom=f"1px solid {styles.LINE}",
                        ),
                        rx.cond(
                            InventoryState.recent_orders.length() > 0,
                            rx.vstack(
                                rx.foreach(InventoryState.recent_orders, _recent_order_row),
                                spacing="0",
                                width="100%",
                            ),
                            rx.center(
                                rx.vstack(
                                    rx.icon(tag="receipt-text", size=24, color=styles.MUTED),
                                    rx.text("No customer orders recorded yet.", font_size="13px", color=styles.INK2),
                                    spacing="2",
                                    align="center",
                                ),
                                padding="28px",
                                width="100%",
                            ),
                        ),
                        spacing="2",
                        width="100%",
                    ),
                    style=styles.CARD_STYLE,
                ),
                columns=rx.breakpoints(initial="1", lg="2"),
                spacing="4",
                width="100%",
            ),
            header_action=sync_btn,
        ),
        on_mount=InventoryState.load_admin_data,
    )
