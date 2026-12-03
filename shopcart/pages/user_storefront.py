"""Customer Storefront & Product Catalog page."""

import reflex as rx

from shopcart import styles
from shopcart.components import app_shell, kpi_card, product_card, product_detail_modal
from shopcart.state.storefront_state import StorefrontState


def _category_pill(cat_name: str) -> rx.Component:
    is_selected = StorefrontState.selected_category == cat_name
    return rx.button(
        cat_name,
        on_click=lambda: StorefrontState.set_selected_category(cat_name),
        padding_x="14px",
        padding_y="7px",
        border_radius="9999px",
        font_size="13px",
        font_weight="600",
        background_color=rx.cond(is_selected, styles.BRAND, styles.SURFACE),
        color=rx.cond(is_selected, "#ffffff", styles.INK2),
        border=rx.cond(
            is_selected,
            f"1px solid {styles.BRAND}",
            f"1px solid {styles.LINE}",
        ),
        cursor="pointer",
        white_space="nowrap",
    )


def user_storefront_page() -> rx.Component:
    """Render the User Dashboard and Product Storefront."""
    return rx.box(
        app_shell(
            "Product Storefront",
            "Browse available products, check live stock, and add items to your cart",
            "user",
            "/store",
            # User Dashboard Summary Strip
            rx.grid(
                kpi_card(
                    "Active Catalog",
                    StorefrontState.active_products_count,
                    "Products available to browse",
                    "store",
                    styles.BRAND,
                    styles.TINT,
                ),
                kpi_card(
                    "Shopping Cart",
                    StorefrontState.cart_count,
                    "Subtotal: " + StorefrontState.cart_subtotal_display,
                    "shopping-cart",
                    styles.OK,
                    styles.OK_TINT,
                ),
                kpi_card(
                    "My Orders",
                    StorefrontState.user_orders_count,
                    "Completed purchases",
                    "package-check",
                    styles.BRAND,
                    styles.TINT,
                ),
                columns=rx.breakpoints(initial="1", sm="3"),
                spacing="4",
                width="100%",
            ),
            # Search & Category Filter Bar
            rx.box(
                rx.vstack(
                    rx.input(
                        value=StorefrontState.search_query,
                        on_change=StorefrontState.set_search_query,
                        placeholder="Search products by name, category, or description...",
                        width="100%",
                        style=styles.INPUT_STYLE,
                    ),
                    rx.hstack(
                        rx.foreach(StorefrontState.category_options, _category_pill),
                        spacing="2",
                        flex_wrap="wrap",
                        width="100%",
                    ),
                    spacing="3",
                    width="100%",
                ),
                style=styles.CARD_STYLE,
                padding="16px 18px",
            ),
            # Product Grid
            rx.cond(
                StorefrontState.filtered_products.length() > 0,
                rx.grid(
                    rx.foreach(StorefrontState.filtered_products, product_card),
                    columns=rx.breakpoints(initial="1", sm="2", lg="3", xl="4"),
                    spacing="4",
                    width="100%",
                ),
                rx.box(
                    rx.center(
                        rx.vstack(
                            rx.icon(tag="package-search", size=28, color=styles.MUTED),
                            rx.text("No products match your search.", font_size="14px", font_weight="600", color=styles.INK),
                            rx.text("Try clearing your search query or selecting 'All' categories.", font_size="13px", color=styles.MUTED),
                            spacing="2",
                            align="center",
                        ),
                        padding="44px",
                        width="100%",
                    ),
                    style=styles.CARD_STYLE,
                ),
            ),
            product_detail_modal(),
        ),
        on_mount=StorefrontState.load_storefront_data,
    )
