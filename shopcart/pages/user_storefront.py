"""Customer Storefront & Product Catalog page (Alibaba-inspired dense grid layout)."""

import reflex as rx

from shopcart import styles
from shopcart.components import app_shell, product_card, product_detail_modal
from shopcart.state.storefront_state import StorefrontState


def _category_pill(cat_name: str) -> rx.Component:
    is_selected = StorefrontState.selected_category == cat_name
    return rx.button(
        cat_name,
        on_click=lambda: StorefrontState.set_selected_category(cat_name),
        padding_x="14px",
        padding_y="6px",
        border_radius="9999px",
        font_size="12px",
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


def _pill_search_bar() -> rx.Component:
    """Rounded pill search bar in the storefront top bar."""
    return rx.hstack(
        rx.icon(tag="search", size=16, color=styles.MUTED, flex_shrink="0"),
        rx.el.input(
            value=StorefrontState.search_query,
            on_change=StorefrontState.set_search_query,
            placeholder="Search products",
            style={
                "border": "none",
                "outline": "none",
                "background": "transparent",
                "fontSize": "14px",
                "color": styles.INK,
                "width": "100%",
                "minWidth": "140px",
            },
        ),
        rx.button(
            "Search",
            on_click=lambda: StorefrontState.set_search_query(StorefrontState.search_query),
            style=styles.PRIMARY_BUTTON_STYLE,
            border_radius="9999px",
            padding="6px 16px",
            font_size="13px",
            height="32px",
            flex_shrink="0",
        ),
        spacing="2",
        align="center",
        padding_left="14px",
        padding_right="4px",
        padding_y="4px",
        border_radius="9999px",
        background_color=styles.SURFACE,
        border=f"1.5px solid {styles.BRAND}",
        flex="1",
        max_width="460px",
        min_width="240px",
    )


def user_storefront_page() -> rx.Component:
    """Render the User Product Storefront with Alibaba-inspired dense listing grid."""
    return rx.box(
        app_shell(
            "Product Storefront",
            "Browse available products and live stock",
            "user",
            "/store",
            # Category Filter Pill Row above the grid
            rx.hstack(
                rx.foreach(StorefrontState.category_options, _category_pill),
                spacing="2",
                flex_wrap="wrap",
                width="100%",
            ),
            # Dense Responsive Product Grid (2 on mobile, 4-6 on wide screens)
            rx.cond(
                StorefrontState.filtered_products.length() > 0,
                rx.grid(
                    rx.foreach(StorefrontState.filtered_products, product_card),
                    columns=rx.breakpoints(
                        initial="2",
                        sm="3",
                        md="4",
                        lg="5",
                        xl="6",
                    ),
                    spacing="3",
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
            header_center=_pill_search_bar(),
        ),
        on_mount=StorefrontState.load_storefront_data,
    )
