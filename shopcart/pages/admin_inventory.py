"""Admin Inventory Management CRUD, filtering, sorting, and stock thresholds page."""

import reflex as rx

from shopcart import styles
from shopcart.components import (
    app_shell,
    archived_badge,
    delete_confirm_modal,
    product_form_modal,
    stock_status_badge,
)
from shopcart.db.models import ProductRecord
from shopcart.state.inventory_state import InventoryState


def _inventory_row(product: ProductRecord) -> rx.Component:
    return rx.table.row(
        rx.table.cell(
            rx.vstack(
                rx.hstack(
                    rx.text(product.name, font_weight="600", font_size="14px", color=styles.INK),
                    archived_badge(product.is_archived),
                    spacing="2",
                    align="center",
                ),
                rx.text(
                    product.description,
                    font_size="12px",
                    color=styles.MUTED,
                    max_width="300px",
                    truncate=True,
                ),
                spacing="0",
                align="start",
            )
        ),
        rx.table.cell(
            rx.text(product.category_name, font_size="13px", color=styles.INK2),
        ),
        rx.table.cell(
            rx.text(
                product.price_display,
                font_family=styles.FONT_MONO,
                font_size="13px",
                font_weight="600",
                color=styles.INK,
            ),
        ),
        rx.table.cell(
            rx.text(
                product.stock_qty,
                font_family=styles.FONT_MONO,
                font_size="13px",
                font_weight="600",
                color=styles.INK,
            ),
        ),
        rx.table.cell(
            rx.vstack(
                stock_status_badge(product.stock_status),
                rx.select(
                    ["Auto", "Available", "Low Stock", "Overstock", "Out of Stock"],
                    value=rx.cond(product.manual_status != "", product.manual_status, "Auto"),
                    on_change=lambda val: InventoryState.change_manual_status(product.id, val),
                    size="1",
                ),
                spacing="1",
                align="start",
            )
        ),
        rx.table.cell(
            rx.hstack(
                rx.button(
                    rx.icon(tag="pencil", size=14),
                    on_click=lambda: InventoryState.open_edit_modal(product),
                    style=styles.SECONDARY_BUTTON_STYLE,
                    padding="6px 9px",
                    title="Edit product",
                ),
                rx.button(
                    rx.icon(
                        tag=rx.cond(product.is_archived, "rotate-ccw", "archive"),
                        size=14,
                    ),
                    on_click=lambda: InventoryState.toggle_archive_product(
                        product.id, product.is_archived
                    ),
                    style=styles.SECONDARY_BUTTON_STYLE,
                    padding="6px 9px",
                    title="Archive or restore",
                ),
                rx.button(
                    rx.icon(tag="trash-2", size=14),
                    on_click=lambda: InventoryState.open_delete_modal(product),
                    style=styles.DANGER_BUTTON_STYLE,
                    padding="6px 9px",
                    title="Remove product",
                ),
                spacing="1",
            )
        ),
        _hover={"background_color": "#f8fafd"},
    )


def admin_inventory_page() -> rx.Component:
    """Render the Admin Inventory CRUD and stock status management page."""
    header_actions = rx.hstack(
        rx.button(
            rx.hstack(
                rx.icon(tag="refresh-cw", size=14),
                rx.text("Sync", font_size="13px"),
                spacing="1",
                align="center",
            ),
            on_click=InventoryState.refresh_all,
            style=styles.SECONDARY_BUTTON_STYLE,
            padding="7px 12px",
        ),
        rx.button(
            rx.hstack(
                rx.icon(tag="plus", size=15),
                rx.text("Add Product", font_size="13px"),
                spacing="1",
                align="center",
            ),
            on_click=InventoryState.open_create_modal,
            style=styles.PRIMARY_BUTTON_STYLE,
            padding="7px 14px",
        ),
        spacing="2",
    )

    return rx.box(
        app_shell(
            "Inventory Management",
            "Create, edit, archive, filter, and monitor product stock levels",
            "admin",
            "/admin/inventory",
            # Threshold Configuration Bar
            rx.box(
                rx.flex(
                    rx.hstack(
                        rx.icon(tag="sliders-horizontal", size=16, color=styles.BRAND),
                        rx.text("Automatic Stock Thresholds", font_size="14px", font_weight="600", color=styles.INK),
                        spacing="2",
                        align="center",
                    ),
                    rx.hstack(
                        rx.hstack(
                            rx.text("Low Stock ≤", font_size="12px", color=styles.INK2),
                            rx.input(
                                value=InventoryState.low_thresh_input,
                                on_change=InventoryState.set_low_thresh_input,
                                type="number",
                                width="74px",
                                size="2",
                            ),
                            spacing="2",
                            align="center",
                        ),
                        rx.hstack(
                            rx.text("Overstock ≥", font_size="12px", color=styles.INK2),
                            rx.input(
                                value=InventoryState.over_thresh_input,
                                on_change=InventoryState.set_over_thresh_input,
                                type="number",
                                width="74px",
                                size="2",
                            ),
                            spacing="2",
                            align="center",
                        ),
                        rx.button(
                            "Apply",
                            on_click=InventoryState.save_thresholds,
                            style=styles.SECONDARY_BUTTON_STYLE,
                            padding="6px 12px",
                            font_size="12px",
                        ),
                        spacing="3",
                        align="center",
                        flex_wrap="wrap",
                    ),
                    justify="between",
                    align="center",
                    gap="12px",
                    flex_wrap="wrap",
                    width="100%",
                ),
                style=styles.CARD_STYLE,
                padding="14px 18px",
            ),
            # Search, Filters & Sort Bar
            rx.box(
                rx.grid(
                    rx.input(
                        value=InventoryState.search_query,
                        on_change=InventoryState.set_search_query,
                        placeholder="Search products by name, category, or description...",
                        width="100%",
                        style=styles.INPUT_STYLE,
                    ),
                    rx.select(
                        InventoryState.category_options,
                        value=InventoryState.category_filter,
                        on_change=InventoryState.set_category_filter,
                        width="100%",
                    ),
                    rx.select(
                        ["All", "Available", "Low Stock", "Overstock", "Out of Stock"],
                        value=InventoryState.status_filter,
                        on_change=InventoryState.set_status_filter,
                        width="100%",
                    ),
                    rx.select(
                        ["Active", "Archived", "All"],
                        value=InventoryState.archive_filter,
                        on_change=InventoryState.set_archive_filter,
                        width="100%",
                    ),
                    rx.select(
                        [
                            "Newest",
                            "Name (A-Z)",
                            "Price (High-Low)",
                            "Price (Low-High)",
                            "Stock (Low-High)",
                            "Stock (High-Low)",
                        ],
                        value=InventoryState.sort_by,
                        on_change=InventoryState.set_sort_by,
                        width="100%",
                    ),
                    columns=rx.breakpoints(initial="1", sm="2", lg="5"),
                    spacing="3",
                    width="100%",
                ),
                style=styles.CARD_STYLE,
                padding="14px 18px",
            ),
            # Inventory Table
            rx.box(
                rx.cond(
                    InventoryState.filtered_products.length() > 0,
                    rx.box(
                        rx.table.root(
                            rx.table.header(
                                rx.table.row(
                                    rx.table.column_header_cell("Product"),
                                    rx.table.column_header_cell("Category"),
                                    rx.table.column_header_cell("Price"),
                                    rx.table.column_header_cell("Stock"),
                                    rx.table.column_header_cell("Status & Tag"),
                                    rx.table.column_header_cell("Actions"),
                                )
                            ),
                            rx.table.body(
                                rx.foreach(InventoryState.filtered_products, _inventory_row)
                            ),
                            width="100%",
                            variant="surface",
                        ),
                        overflow_x="auto",
                        width="100%",
                    ),
                    rx.center(
                        rx.vstack(
                            rx.icon(tag="package-search", size=28, color=styles.MUTED),
                            rx.text("No matching products found.", font_size="14px", font_weight="600", color=styles.INK),
                            rx.text("Try adjusting your search or filter criteria.", font_size="13px", color=styles.MUTED),
                            spacing="2",
                            align="center",
                        ),
                        padding="40px",
                        width="100%",
                    ),
                ),
                style=styles.CARD_STYLE,
                padding="0",
                overflow="hidden",
            ),
            product_form_modal(),
            delete_confirm_modal(),
            header_action=header_actions,
        ),
        on_mount=InventoryState.load_admin_data,
    )
