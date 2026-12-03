"""Modal dialogs for Admin product CRUD, User product details, and Checkout."""

import reflex as rx

from shopcart import styles
from shopcart.components.badges import stock_status_badge
from shopcart.components.quantity_stepper import quantity_stepper
from shopcart.components.safe_image import product_img
from shopcart.state.inventory_state import InventoryState
from shopcart.state.storefront_state import StorefrontState


def product_form_modal() -> rx.Component:
    """Admin modal for creating or editing a product."""
    return rx.dialog.root(
        rx.dialog.content(
            rx.dialog.title(
                rx.cond(InventoryState.is_editing, "Edit Product", "Add New Product"),
                color=styles.INK,
                font_weight="700",
            ),
            rx.dialog.description(
                "Configure product details, pricing, stock quantity, and stock status tag.",
                color=styles.MUTED,
                font_size="13px",
                margin_bottom="12px",
            ),
            rx.vstack(
                rx.cond(
                    InventoryState.form_error != "",
                    rx.callout(
                        InventoryState.form_error,
                        icon="triangle_alert",
                        color_scheme="red",
                        width="100%",
                    ),
                    rx.fragment(),
                ),
                rx.vstack(
                    rx.text("Product Name *", font_size="12px", font_weight="600", color=styles.INK2),
                    rx.input(
                        value=InventoryState.form_name,
                        on_change=InventoryState.set_form_name,
                        placeholder="e.g., Wireless Mechanical Keyboard",
                        width="100%",
                        style=styles.INPUT_STYLE,
                    ),
                    spacing="1",
                    width="100%",
                ),
                rx.grid(
                    rx.vstack(
                        rx.text("Category *", font_size="12px", font_weight="600", color=styles.INK2),
                        rx.select.root(
                            rx.select.trigger(width="100%"),
                            rx.select.content(
                                rx.foreach(
                                    InventoryState.categories,
                                    lambda c: rx.select.item(c.name, value=c.id.to_string()),
                                )
                            ),
                            value=InventoryState.form_category_id,
                            on_change=InventoryState.set_form_category_id,
                        ),
                        spacing="1",
                        width="100%",
                    ),
                    rx.vstack(
                        rx.text("Stock Status Tag", font_size="12px", font_weight="600", color=styles.INK2),
                        rx.select(
                            ["Auto", "Available", "Low Stock", "Overstock", "Out of Stock"],
                            value=InventoryState.form_manual_status,
                            on_change=InventoryState.set_form_manual_status,
                            width="100%",
                        ),
                        spacing="1",
                        width="100%",
                    ),
                    columns="2",
                    spacing="3",
                    width="100%",
                ),
                rx.grid(
                    rx.vstack(
                        rx.text("Price (PHP) *", font_size="12px", font_weight="600", color=styles.INK2),
                        rx.input(
                            value=InventoryState.form_price,
                            on_change=InventoryState.set_form_price,
                            placeholder="0.00",
                            type="number",
                            width="100%",
                            style=styles.INPUT_STYLE,
                        ),
                        spacing="1",
                        width="100%",
                    ),
                    rx.vstack(
                        rx.text("Stock Quantity *", font_size="12px", font_weight="600", color=styles.INK2),
                        rx.input(
                            value=InventoryState.form_stock_qty,
                            on_change=InventoryState.set_form_stock_qty,
                            placeholder="0",
                            type="number",
                            width="100%",
                            style=styles.INPUT_STYLE,
                        ),
                        spacing="1",
                        width="100%",
                    ),
                    columns="2",
                    spacing="3",
                    width="100%",
                ),
                rx.vstack(
                    rx.text("Product Image URL (optional)", font_size="12px", font_weight="600", color=styles.INK2),
                    rx.input(
                        value=InventoryState.form_image_url,
                        on_change=InventoryState.set_form_image_url,
                        placeholder="https://...",
                        width="100%",
                        style=styles.INPUT_STYLE,
                    ),
                    spacing="1",
                    width="100%",
                ),
                rx.vstack(
                    rx.text("Description", font_size="12px", font_weight="600", color=styles.INK2),
                    rx.text_area(
                        value=InventoryState.form_description,
                        on_change=InventoryState.set_form_description,
                        placeholder="Describe product specifications and key features...",
                        width="100%",
                        rows="3",
                    ),
                    spacing="1",
                    width="100%",
                ),
                rx.hstack(
                    rx.button(
                        "Cancel",
                        on_click=InventoryState.close_product_modal,
                        style=styles.SECONDARY_BUTTON_STYLE,
                        padding="8px 16px",
                    ),
                    rx.button(
                        rx.cond(InventoryState.is_editing, "Save Changes", "Create Product"),
                        on_click=InventoryState.save_product,
                        style=styles.PRIMARY_BUTTON_STYLE,
                        padding="8px 18px",
                    ),
                    justify="end",
                    spacing="2",
                    width="100%",
                    padding_top="8px",
                ),
                spacing="3",
                width="100%",
            ),
            max_width="520px",
            background_color=styles.SURFACE,
            border=f"1px solid {styles.LINE}",
            border_radius="12px",
        ),
        open=InventoryState.product_modal_open,
        on_open_change=lambda open: rx.cond(open, rx.noop(), InventoryState.close_product_modal()),
    )


def delete_confirm_modal() -> rx.Component:
    """Admin confirmation modal for deleting or archiving a product."""
    return rx.dialog.root(
        rx.dialog.content(
            rx.dialog.title("Remove Product", color=styles.INK, font_weight="700"),
            rx.dialog.description(
                rx.text(
                    "Are you sure you want to remove ",
                    rx.text(InventoryState.delete_target_name, as_="span", font_weight="600"),
                    "? Products with past order history will be archived automatically to preserve order records.",
                    font_size="14px",
                    color=styles.INK2,
                ),
                margin_y="10px",
            ),
            rx.hstack(
                rx.button(
                    "Cancel",
                    on_click=InventoryState.close_delete_modal,
                    style=styles.SECONDARY_BUTTON_STYLE,
                    padding="8px 16px",
                ),
                rx.button(
                    "Confirm Remove",
                    on_click=InventoryState.confirm_delete_product,
                    style=styles.DANGER_BUTTON_STYLE,
                    padding="8px 16px",
                ),
                justify="end",
                spacing="2",
                width="100%",
            ),
            max_width="440px",
            background_color=styles.SURFACE,
            border_radius="12px",
        ),
        open=InventoryState.delete_modal_open,
    )


def product_detail_modal() -> rx.Component:
    """User Quick View modal displaying larger image, description, price, stock, and qty selector."""
    prod = StorefrontState.selected_product
    return rx.dialog.root(
        rx.dialog.content(
            rx.cond(
                prod,
                rx.vstack(
                    rx.hstack(
                        rx.text(
                            prod.category_name,
                            font_size="12px",
                            font_weight="600",
                            color=styles.PRIMARY,
                            text_transform="uppercase",
                        ),
                        stock_status_badge(prod.stock_status, prod.stock_qty),
                        justify="between",
                        width="100%",
                    ),
                    rx.dialog.title(prod.name, color="var(--ink, #142440)", font_weight="700"),
                    rx.cond(
                        (prod.image_url != "") & (~StorefrontState.failed_image_ids.contains(prod.id)),
                        rx.center(
                            product_img(
                                src=prod.image_url,
                                alt=f"{prod.name} quick view photo",
                                on_error=lambda: StorefrontState.mark_image_failed(prod.id),
                            ),
                            width="100%",
                            height="220px",
                            padding="12px",
                            border_radius="8px",
                            background_color="var(--image-bg, #f8fafc)",
                            border="1px solid var(--line2, #edf0f5)",
                            overflow="hidden",
                        ),
                        rx.fragment(),
                    ),
                    rx.text(
                        prod.description,
                        font_size="14px",
                        color="var(--ink2, #3b4d68)",
                        line_height="1.6",
                    ),
                    rx.hstack(
                        rx.vstack(
                            rx.text("Unit Price", font_size="11px", color="var(--muted, #52637d)"),
                            rx.text(
                                prod.price_display,
                                font_family=styles.FONT_MONO,
                                font_size="22px",
                                font_weight="700",
                                color="var(--ink, #142440)",
                                class_name="sc-price",
                            ),
                            spacing="0",
                            align="start",
                        ),
                        rx.vstack(
                            rx.text("Available Stock", font_size="11px", color="var(--muted, #52637d)"),
                            rx.text(
                                prod.stock_qty,
                                " units",
                                font_family=styles.FONT_MONO,
                                font_size="15px",
                                font_weight="600",
                                color="var(--ink2, #3b4d68)",
                            ),
                            spacing="0",
                            align="end",
                        ),
                        justify="between",
                        width="100%",
                        padding="12px",
                        border_radius="8px",
                        background_color="var(--paper, #eff2f7)",
                        border="1px solid var(--line, #dbe1ea)",
                    ),
                    rx.hstack(
                        rx.cond(
                            prod.stock_qty > 0,
                            quantity_stepper(
                                quantity=StorefrontState.quick_view_qty,
                                max_qty=prod.stock_qty,
                                on_decrement=StorefrontState.decrement_quick_view_qty,
                                on_increment=StorefrontState.increment_quick_view_qty,
                            ),
                            rx.fragment(),
                        ),
                        rx.spacer(),
                        rx.button(
                            "Close",
                            on_click=StorefrontState.close_product_detail,
                            style=styles.SECONDARY_BUTTON_STYLE,
                            padding="8px 16px",
                        ),
                        rx.button(
                            rx.hstack(
                                rx.icon(tag="shopping-cart", size=15),
                                rx.text(
                                    rx.cond(prod.stock_qty > 0, "Add to Cart", "Out of stock")
                                ),
                                spacing="2",
                                align="center",
                            ),
                            on_click=StorefrontState.add_quick_view_to_cart,
                            disabled=prod.stock_qty <= 0,
                            style=styles.PRIMARY_BUTTON_STYLE,
                            padding="8px 18px",
                        ),
                        align="center",
                        spacing="2",
                        width="100%",
                    ),
                    spacing="3",
                    width="100%",
                ),
                rx.fragment(),
            ),
            max_width="500px",
            background_color="var(--surface, #ffffff)",
            border_radius="12px",
        ),
        open=StorefrontState.detail_modal_open,
        on_open_change=lambda o: rx.cond(o, rx.noop(), StorefrontState.close_product_detail()),
    )


def checkout_confirm_modal() -> rx.Component:
    """Order summary & final checkout confirmation modal."""
    return rx.dialog.root(
        rx.dialog.content(
            rx.dialog.title("Confirm Your Order", color=styles.INK, font_weight="700"),
            rx.dialog.description(
                "Review your order summary before finalizing. Inventory will be reserved and deducted immediately.",
                color=styles.MUTED,
                font_size="13px",
                margin_bottom="10px",
            ),
            rx.vstack(
                rx.vstack(
                    rx.foreach(
                        StorefrontState.cart_items,
                        lambda item: rx.hstack(
                            rx.text(
                                item.product_name,
                                " ×",
                                item.quantity,
                                font_size="13px",
                                color=styles.INK,
                            ),
                            rx.text(
                                item.line_total_display,
                                font_family=styles.FONT_MONO,
                                font_size="13px",
                                font_weight="600",
                                color=styles.INK,
                            ),
                            justify="between",
                            width="100%",
                            padding_y="4px",
                            border_bottom=f"1px solid {styles.LINE2}",
                        ),
                    ),
                    spacing="1",
                    width="100%",
                    max_height="220px",
                    overflow_y="auto",
                ),
                rx.hstack(
                    rx.text("Final Total", font_size="15px", font_weight="700", color=styles.INK),
                    rx.text(
                        StorefrontState.cart_total_display,
                        font_family=styles.FONT_MONO,
                        font_size="18px",
                        font_weight="700",
                        color=styles.BRAND,
                    ),
                    justify="between",
                    width="100%",
                    padding="12px",
                    border_radius="8px",
                    background_color=styles.TINT,
                ),
                rx.hstack(
                    rx.button(
                        "Back to Cart",
                        on_click=StorefrontState.close_checkout_modal,
                        style=styles.SECONDARY_BUTTON_STYLE,
                        padding="8px 16px",
                    ),
                    rx.button(
                        rx.hstack(
                            rx.icon(tag="shield-check", size=15),
                            rx.text("Place Order"),
                            spacing="2",
                            align="center",
                        ),
                        on_click=StorefrontState.confirm_checkout,
                        style=styles.PRIMARY_BUTTON_STYLE,
                        padding="8px 18px",
                    ),
                    justify="end",
                    spacing="2",
                    width="100%",
                ),
                spacing="3",
                width="100%",
            ),
            max_width="480px",
            background_color=styles.SURFACE,
            border_radius="12px",
        ),
        open=StorefrontState.checkout_modal_open,
    )
