"""Customer Storefront & Product Catalog page."""

import reflex as rx

from shopcart import styles
from shopcart.components import (
    app_shell,
    cart_drawer,
    checkout_confirm_modal,
    hero_carousel,
    product_card,
    product_carousel,
    product_detail_modal,
    product_list_row,
)
from shopcart.state.storefront_state import StorefrontState


def _category_pill(cat_name: str) -> rx.Component:
    is_selected = StorefrontState.selected_category == cat_name
    return rx.button(
        cat_name,
        on_click=lambda: StorefrontState.set_selected_category(cat_name),
        padding_x="14px",
        padding_y="8px",
        border_radius="9999px",
        font_size="12px",
        font_weight="600",
        min_height="36px",
        background_color=rx.cond(is_selected, styles.PRIMARY, "var(--surface, #ffffff)"),
        color=rx.cond(is_selected, "#ffffff", "var(--ink2, #3b4d68)"),
        border=rx.cond(
            is_selected,
            f"1px solid {styles.PRIMARY}",
            "1px solid var(--line, #dbe1ea)",
        ),
        box_shadow=rx.cond(is_selected, "0 2px 6px rgba(44, 92, 158, 0.25)", "none"),
        _hover={
            "border_color": styles.PRIMARY,
            "background_color": rx.cond(is_selected, styles.PRIMARY, "var(--primary-soft, #e6edf8)"),
        },
        cursor="pointer",
        white_space="nowrap",
    )


def _pill_search_bar() -> rx.Component:
    """Single-border rounded pill search bar with '/', clear (x), and suggestions."""
    return rx.box(
        rx.hstack(
            rx.icon(tag="search", size=16, color="var(--muted, #52637d)", flex_shrink="0"),
            rx.el.input(
                id="sc-search-input",
                value=StorefrontState.search_query,
                on_change=StorefrontState.set_search_query,
                on_focus=lambda: StorefrontState.set_search_focused(True),
                on_blur=lambda: StorefrontState.set_search_focused(False),
                placeholder="Search products (press /)",
                aria_label="Search products",
                style={
                    "border": "none",
                    "outline": "none",
                    "background": "transparent",
                    "fontSize": "14px",
                    "color": "var(--ink, #142440)",
                    "width": "100%",
                    "minWidth": "120px",
                },
            ),
            rx.cond(
                StorefrontState.search_query != "",
                rx.button(
                    rx.icon(tag="x", size=14),
                    on_click=StorefrontState.clear_search,
                    variant="ghost",
                    padding="4px",
                    color="var(--muted, #52637d)",
                    cursor="pointer",
                    aria_label="Clear search",
                ),
                rx.fragment(),
            ),
            rx.button(
                "Search",
                on_click=StorefrontState.submit_search,
                style=styles.PRIMARY_BUTTON_STYLE,
                border_radius="9999px",
                padding="6px 16px",
                font_size="13px",
                height="34px",
                flex_shrink="0",
            ),
            spacing="2",
            align="center",
            padding_left="14px",
            padding_right="4px",
            padding_y="4px",
            border_radius="9999px",
            background_color="var(--surface, #ffffff)",
            border=f"1.5px solid {styles.PRIMARY}",
            width="100%",
        ),
        # Autocomplete / Recent searches dropdown
        rx.cond(
            StorefrontState.search_focused
            & (
                (StorefrontState.search_suggestions.length() > 0)
                | (StorefrontState.recent_searches.length() > 0)
            ),
            rx.box(
                rx.vstack(
                    rx.cond(
                        StorefrontState.search_suggestions.length() > 0,
                        rx.vstack(
                            rx.text("Suggestions", font_size="11px", font_weight="600", color="var(--muted, #52637d)"),
                            rx.foreach(
                                StorefrontState.search_suggestions,
                                lambda s: rx.button(
                                    rx.hstack(rx.icon(tag="search", size=12), rx.text(s, font_size="13px"), spacing="2"),
                                    on_mouse_down=lambda: StorefrontState.select_search_suggestion(s),
                                    variant="ghost",
                                    width="100%",
                                    justify_content="flex-start",
                                    color="var(--ink, #142440)",
                                    cursor="pointer",
                                ),
                            ),
                            spacing="1",
                            width="100%",
                        ),
                        rx.vstack(
                            rx.text("Recent Searches", font_size="11px", font_weight="600", color="var(--muted, #52637d)"),
                            rx.foreach(
                                StorefrontState.recent_searches,
                                lambda r: rx.button(
                                    rx.hstack(rx.icon(tag="clock", size=12), rx.text(r, font_size="13px"), spacing="2"),
                                    on_mouse_down=lambda: StorefrontState.select_search_suggestion(r),
                                    variant="ghost",
                                    width="100%",
                                    justify_content="flex-start",
                                    color="var(--ink, #142440)",
                                    cursor="pointer",
                                ),
                            ),
                            spacing="1",
                            width="100%",
                        ),
                    ),
                    spacing="2",
                    width="100%",
                ),
                position="absolute",
                top="46px",
                left="0",
                right="0",
                z_index="45",
                padding="10px 12px",
                border_radius="10px",
                background_color="var(--surface, #ffffff)",
                border="1px solid var(--line, #dbe1ea)",
                box_shadow="0 10px 24px rgba(15, 31, 58, 0.12)",
            ),
            rx.fragment(),
        ),
        position="relative",
        width="100%",
        max_width="460px",
    )


def _filter_drawer() -> rx.Component:
    """Collapsible advanced filter drawer (hidden by default)."""
    return rx.drawer.root(
        rx.drawer.overlay(background_color="rgba(10, 23, 40, 0.45)"),
        rx.drawer.portal(
            rx.drawer.content(
                rx.vstack(
                    rx.hstack(
                        rx.drawer.title("Filters", font_size="18px", font_weight="700", color="var(--ink, #142440)"),
                        rx.drawer.close(
                            rx.button(
                                rx.icon(tag="x", size=16),
                                on_click=lambda: StorefrontState.set_filter_drawer_open(False),
                                style=styles.SECONDARY_BUTTON_STYLE,
                                padding="6px",
                                aria_label="Close filters",
                            )
                        ),
                        justify="between",
                        width="100%",
                        padding_bottom="12px",
                        border_bottom="1px solid var(--line, #dbe1ea)",
                    ),
                    rx.hstack(
                        rx.checkbox(
                            checked=StorefrontState.in_stock_only,
                            on_change=StorefrontState.set_in_stock_only,
                        ),
                        rx.text("In-stock items only", font_size="14px", color="var(--ink, #142440)"),
                        spacing="2",
                        align="center",
                    ),
                    rx.vstack(
                        rx.text("Price Range (₱)", font_size="12px", font_weight="600", color="var(--ink2, #3b4d68)"),
                        rx.hstack(
                            rx.input(
                                value=StorefrontState.min_price_input,
                                on_change=StorefrontState.set_min_price_input,
                                placeholder="Min ₱",
                                type="number",
                                style=styles.INPUT_STYLE,
                            ),
                            rx.input(
                                value=StorefrontState.max_price_input,
                                on_change=StorefrontState.set_max_price_input,
                                placeholder="Max ₱",
                                type="number",
                                style=styles.INPUT_STYLE,
                            ),
                            spacing="2",
                            width="100%",
                        ),
                        spacing="1",
                        width="100%",
                    ),
                    rx.spacer(),
                    rx.hstack(
                        rx.button(
                            "Reset",
                            on_click=StorefrontState.clear_filters,
                            style=styles.SECONDARY_BUTTON_STYLE,
                            flex="1",
                            height="44px",
                        ),
                        rx.button(
                            "Apply Filters",
                            on_click=lambda: StorefrontState.set_filter_drawer_open(False),
                            style=styles.PRIMARY_BUTTON_STYLE,
                            flex="1",
                            height="44px",
                        ),
                        spacing="2",
                        width="100%",
                    ),
                    height="100%",
                    padding="20px",
                    background_color="var(--surface, #ffffff)",
                    spacing="4",
                    align="stretch",
                ),
                top="0",
                right="0",
                height="100%",
                width=rx.breakpoints(initial="100%", sm="340px"),
                position="fixed",
                z_index="50",
            )
        ),
        direction="right",
        open=StorefrontState.filter_drawer_open,
        on_open_change=StorefrontState.set_filter_drawer_open,
    )


def _skeleton_card() -> rx.Component:
    return rx.box(
        rx.vstack(
            rx.box(width="100%", style={"aspectRatio": "1 / 1"}, class_name="sc-skeleton"),
            rx.box(width="75%", height="16px", class_name="sc-skeleton"),
            rx.box(width="45%", height="22px", class_name="sc-skeleton"),
            rx.box(width="100%", height="34px", class_name="sc-skeleton"),
            spacing="2",
        ),
        class_name="sc-product-card",
    )


def user_storefront_page() -> rx.Component:
    """Render the upgraded ShopCart Storefront."""
    result_count_badge = rx.text(
        StorefrontState.filtered_count_label,
        font_size="12px",
        font_weight="500",
        color="var(--muted, #52637d)",
    )

    return rx.box(
        app_shell(
            "Product Storefront",
            "Browse live catalog",
            "user",
            "/store",
            # Hero Promo Carousel
            hero_carousel(),
            # Horizontal Product Carousel (4 desktop, 2 tablet, 1 mobile)
            rx.cond(
                StorefrontState.products.length() > 0,
                product_carousel(StorefrontState.products),
                rx.fragment(),
            ),
            # Controls row: Category pills + Sort + Filter drawer + Grid/List toggle
            rx.flex(
                rx.box(
                    rx.foreach(StorefrontState.category_options, _category_pill),
                    class_name="sc-category-scroll",
                    flex="1",
                ),
                rx.hstack(
                    rx.select(
                        [
                            "Featured",
                            "Price: Low to High",
                            "Price: High to Low",
                            "Newest",
                            "Popular",
                        ],
                        value=StorefrontState.sort_by,
                        on_change=StorefrontState.set_sort_by,
                        size="2",
                        aria_label="Sort products",
                    ),
                    rx.button(
                        rx.hstack(
                            rx.icon(tag="sliders-horizontal", size=14),
                            rx.text("Filters", font_size="12px"),
                            rx.cond(
                                StorefrontState.active_filter_count > 0,
                                rx.text(
                                    "(",
                                    StorefrontState.active_filter_count,
                                    ")",
                                    font_family=styles.FONT_MONO,
                                    font_size="11px",
                                    color=styles.PRIMARY,
                                ),
                                rx.fragment(),
                            ),
                            spacing="1",
                            align="center",
                        ),
                        on_click=lambda: StorefrontState.set_filter_drawer_open(True),
                        style=styles.SECONDARY_BUTTON_STYLE,
                        padding="6px 12px",
                        height="36px",
                        aria_label="Open filter drawer",
                    ),
                    rx.hstack(
                        rx.button(
                            rx.icon(tag="layout-grid", size=15),
                            on_click=lambda: StorefrontState.set_view_mode("grid"),
                            style=rx.cond(
                                StorefrontState.view_mode == "grid",
                                styles.PRIMARY_BUTTON_STYLE,
                                styles.SECONDARY_BUTTON_STYLE,
                            ),
                            padding="6px 9px",
                            height="36px",
                            aria_label="Grid view",
                        ),
                        rx.button(
                            rx.icon(tag="list", size=15),
                            on_click=lambda: StorefrontState.set_view_mode("list"),
                            style=rx.cond(
                                StorefrontState.view_mode == "list",
                                styles.PRIMARY_BUTTON_STYLE,
                                styles.SECONDARY_BUTTON_STYLE,
                            ),
                            padding="6px 9px",
                            height="36px",
                            aria_label="List view",
                        ),
                        spacing="1",
                    ),
                    spacing="2",
                    align="center",
                    flex_shrink="0",
                ),
                justify="between",
                align="center",
                gap="12px",
                flex_wrap="wrap",
                width="100%",
            ),
            # Product Grid / List / Skeleton / Empty State
            rx.cond(
                StorefrontState.is_loading,
                rx.box(
                    _skeleton_card(),
                    _skeleton_card(),
                    _skeleton_card(),
                    _skeleton_card(),
                    class_name="sc-product-grid",
                ),
                rx.cond(
                    StorefrontState.filtered_products.length() > 0,
                    rx.cond(
                        StorefrontState.view_mode == "grid",
                        rx.box(
                            rx.foreach(StorefrontState.filtered_products, product_card),
                            class_name="sc-product-grid",
                        ),
                        rx.vstack(
                            rx.foreach(StorefrontState.filtered_products, product_list_row),
                            spacing="3",
                            width="100%",
                        ),
                    ),
                    rx.box(
                        rx.center(
                            rx.vstack(
                                rx.icon(tag="package-search", size=30, color="var(--muted, #52637d)"),
                                rx.text(
                                    "No products match your search.",
                                    font_size="15px",
                                    font_weight="600",
                                    color="var(--ink, #142440)",
                                ),
                                rx.text(
                                    "Try clearing your search or resetting active filters.",
                                    font_size="13px",
                                    color="var(--muted, #52637d)",
                                ),
                                rx.button(
                                    "Reset Filters",
                                    on_click=StorefrontState.clear_filters,
                                    style=styles.SECONDARY_BUTTON_STYLE,
                                    padding="8px 16px",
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
            ),
            product_detail_modal(),
            cart_drawer(),
            checkout_confirm_modal(),
            _filter_drawer(),
            header_center=_pill_search_bar(),
            title_badge=result_count_badge,
        ),
        on_mount=StorefrontState.load_storefront_data,
    )
