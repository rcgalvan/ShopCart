"""Storefront ProductCard and ProductListRow components."""

import reflex as rx

from shopcart import styles
from shopcart.components.badges import stock_status_badge
from shopcart.components.quantity_stepper import quantity_stepper
from shopcart.components.safe_image import product_img
from shopcart.db.models import ProductRecord
from shopcart.state.storefront_state import StorefrontState


def _fallback_banner(category_name: rx.Var[str] | str) -> rx.Component:
    return rx.center(
        rx.vstack(
            rx.icon(tag="package", size=28, color=styles.PRIMARY),
            rx.text(
                category_name,
                font_size="10px",
                font_weight="600",
                color=styles.PRIMARY,
                text_transform="uppercase",
                letter_spacing="0.05em",
            ),
            spacing="1",
            align="center",
        ),
        width="100%",
        style={"aspectRatio": "1 / 1"},
        border_radius="8px",
        background=f"linear-gradient(135deg, {styles.PRIMARY_SOFT} 0%, {styles.PAPER} 100%)",
        border="1px solid var(--line2, #edf0f5)",
    )


def _wishlist_button(product: ProductRecord) -> rx.Component:
    is_saved = StorefrontState.wishlist_ids.contains(product.id)
    return rx.button(
        rx.icon(
            tag="heart",
            size=15,
            color=rx.cond(is_saved, styles.DANGER, "var(--muted, #52637d)"),
            fill=rx.cond(is_saved, styles.DANGER, "none"),
        ),
        on_click=lambda: StorefrontState.toggle_wishlist_item(product.id),
        aria_label=rx.cond(is_saved, "Remove from wishlist", "Add to wishlist"),
        title=rx.cond(is_saved, "Saved to wishlist", "Save to wishlist"),
        position="absolute",
        top="8px",
        right="8px",
        z_index="2",
        width="34px",
        height="34px",
        padding="0",
        border_radius="9999px",
        background_color="rgba(255, 255, 255, 0.92)",
        border="1px solid var(--line, #dbe1ea)",
        cursor="pointer",
        class_name="sc-secondary-action",
        _hover={"background_color": "#ffffff", "border_color": styles.PRIMARY},
    )


def _rating_row(product: ProductRecord) -> rx.Component:
    """Render star rating + review count only when real review data exists."""
    return rx.cond(
        product.review_count > 0,
        rx.hstack(
            rx.icon(tag="star", size=12, color=styles.ACCENT, fill=styles.ACCENT),
            rx.text(
                product.rating,
                font_size="12px",
                font_weight="600",
                color="var(--ink, #142440)",
            ),
            rx.text(
                "(",
                product.review_count,
                ")",
                font_size="11px",
                color="var(--muted, #52637d)",
            ),
            spacing="1",
            align="center",
        ),
        rx.fragment(),
    )


def _card_action_controls(product: ProductRecord) -> rx.Component:
    in_cart_qty = StorefrontState.cart_qty_by_product.get(product.id, 0)
    return rx.hstack(
        rx.cond(
            in_cart_qty > 0,
            rx.box(
                quantity_stepper(
                    quantity=in_cart_qty,
                    max_qty=product.stock_qty,
                    on_decrement=lambda: StorefrontState.decrement_cart_item(
                        product.id, in_cart_qty
                    ),
                    on_increment=lambda: StorefrontState.increment_cart_item(
                        product.id, in_cart_qty
                    ),
                    compact=True,
                ),
                flex="1",
            ),
            rx.button(
                rx.hstack(
                    rx.icon(tag="shopping-cart", size=14),
                    rx.text(
                        rx.cond(product.stock_qty > 0, "Add to Cart", "Out of stock"),
                        font_size="12px",
                        white_space="nowrap",
                    ),
                    spacing="1",
                    align="center",
                ),
                on_click=lambda: StorefrontState.add_product_to_cart(product.id),
                disabled=product.stock_qty <= 0,
                style=styles.PRIMARY_BUTTON_STYLE,
                padding="6px 10px",
                height="36px",
                flex="1",
            ),
        ),
        rx.button(
            rx.hstack(
                rx.icon(tag="eye", size=13),
                rx.text("Quick view", font_size="11px", white_space="nowrap"),
                spacing="1",
                align="center",
            ),
            on_click=lambda: StorefrontState.open_product_detail(product),
            style=styles.SECONDARY_BUTTON_STYLE,
            padding="6px 8px",
            height="36px",
            title="Quick view product details",
            aria_label=f"Quick view {product.name}",
            class_name="sc-secondary-action",
        ),
        spacing="2",
        width="100%",
        align="center",
    )


def product_card(product: ProductRecord) -> rx.Component:
    """Render an accessible, responsive ShopCart product card."""
    show_image = (product.image_url != "") & (
        ~StorefrontState.failed_image_ids.contains(product.id)
    )
    return rx.box(
        rx.vstack(
            # Fixed-aspect neutral image container + wishlist heart
            rx.box(
                _wishlist_button(product),
                rx.cond(
                    show_image,
                    rx.center(
                        product_img(
                            src=product.image_url,
                            alt=f"{product.name} product photo",
                            on_error=lambda: StorefrontState.mark_image_failed(product.id),
                        ),
                        width="100%",
                        style={"aspectRatio": "1 / 1"},
                        padding="10px",
                        border_radius="8px",
                        background_color="var(--image-bg, #f8fafc)",
                        border="1px solid var(--line2, #edf0f5)",
                        overflow="hidden",
                    ),
                    _fallback_banner(product.category_name),
                ),
                position="relative",
                width="100%",
                custom_attrs={"data-product-img-id": product.id.to_string()},
            ),
            # Category tag + optional rating
            rx.hstack(
                rx.text(
                    product.category_name,
                    font_size="11px",
                    font_weight="500",
                    color="var(--muted, #52637d)",
                    background_color="var(--paper, #eff2f7)",
                    padding_x="8px",
                    padding_y="2px",
                    border_radius="9999px",
                    white_space="nowrap",
                ),
                _rating_row(product),
                justify="between",
                align="center",
                width="100%",
            ),
            # 2-line clamped title with fixed min-height for row alignment
            rx.text(
                product.name,
                font_size="14px",
                font_weight="600",
                color="var(--ink, #142440)",
                line_height="1.35",
                min_height="38px",
                style={
                    "display": "-webkit-box",
                    "-webkit-line-clamp": "2",
                    "-webkit-box-orient": "vertical",
                    "overflow": "hidden",
                },
            ),
            # Focal point PHP price (monospace, tabular-nums)
            rx.text(
                product.price_display,
                font_family=styles.FONT_MONO,
                font_size="20px",
                font_weight="700",
                color="var(--ink, #142440)",
                line_height="1.2",
                white_space="nowrap",
                class_name="sc-price",
            ),
            # Distinct stock status badge + WCAG AA secondary stock count
            rx.hstack(
                stock_status_badge(product.stock_status, product.stock_qty),
                rx.text(
                    product.stock_qty,
                    " in stock",
                    font_size="12px",
                    font_weight="400",
                    color="var(--muted, #52637d)",
                    white_space="nowrap",
                ),
                justify="between",
                align="center",
                width="100%",
            ),
            # Action row (Add to Cart / Morphing QuantityStepper + Quick view)
            _card_action_controls(product),
            spacing="2",
            align="stretch",
            width="100%",
        ),
        class_name="sc-product-card",
        custom_attrs={"data-product-card-id": product.id.to_string()},
        width="100%",
    )


def product_list_row(product: ProductRecord) -> rx.Component:
    """Render a horizontal list-view row for the Grid/List toggle."""
    show_image = (product.image_url != "") & (
        ~StorefrontState.failed_image_ids.contains(product.id)
    )
    return rx.box(
        rx.flex(
            rx.hstack(
                rx.box(
                    rx.cond(
                        show_image,
                        rx.center(
                            product_img(
                                src=product.image_url,
                                alt=f"{product.name} product photo",
                                on_error=lambda: StorefrontState.mark_image_failed(product.id),
                            ),
                            width="88px",
                            height="88px",
                            padding="6px",
                            border_radius="8px",
                            background_color="var(--image-bg, #f8fafc)",
                            border="1px solid var(--line2, #edf0f5)",
                        ),
                        rx.center(
                            rx.icon(tag="package", size=24, color=styles.PRIMARY),
                            width="88px",
                            height="88px",
                            border_radius="8px",
                            background_color="var(--primary-soft, #e6edf8)",
                        ),
                    ),
                    custom_attrs={"data-product-img-id": product.id.to_string()},
                    flex_shrink="0",
                ),
                rx.vstack(
                    rx.hstack(
                        rx.text(
                            product.category_name,
                            font_size="11px",
                            font_weight="500",
                            color="var(--muted, #52637d)",
                            background_color="var(--paper, #eff2f7)",
                            padding_x="8px",
                            padding_y="2px",
                            border_radius="9999px",
                        ),
                        stock_status_badge(product.stock_status, product.stock_qty),
                        _rating_row(product),
                        spacing="2",
                        align="center",
                        flex_wrap="wrap",
                    ),
                    rx.text(
                        product.name,
                        font_size="16px",
                        font_weight="600",
                        color="var(--ink, #142440)",
                    ),
                    rx.text(
                        product.description,
                        font_size="13px",
                        color="var(--ink2, #3b4d68)",
                        max_width="580px",
                    ),
                    spacing="1",
                    align="start",
                ),
                spacing="4",
                align="center",
            ),
            rx.vstack(
                rx.text(
                    product.price_display,
                    font_family=styles.FONT_MONO,
                    font_size="20px",
                    font_weight="700",
                    color="var(--ink, #142440)",
                    class_name="sc-price",
                ),
                rx.box(_card_action_controls(product), width="220px"),
                spacing="2",
                align="end",
            ),
            justify="between",
            align="center",
            gap="16px",
            flex_wrap="wrap",
            width="100%",
        ),
        class_name="sc-product-card",
        custom_attrs={"data-product-card-id": product.id.to_string()},
        width="100%",
    )
