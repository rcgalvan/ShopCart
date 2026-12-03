"""Storefront product card component."""

import reflex as rx

from shopcart import styles
from shopcart.components.badges import stock_status_badge
from shopcart.components.safe_image import product_img
from shopcart.db.models import ProductRecord
from shopcart.state.storefront_state import StorefrontState


def _fallback_banner(category_name: rx.Var[str] | str) -> rx.Component:
    return rx.center(
        rx.vstack(
            rx.icon(tag="package", size=32, color=styles.BRAND),
            rx.text(
                category_name,
                font_size="11px",
                font_weight="600",
                color=styles.BRAND,
                text_transform="uppercase",
                letter_spacing="0.05em",
            ),
            spacing="2",
            align="center",
        ),
        width="100%",
        height="156px",
        border_radius="8px",
        background=f"linear-gradient(135deg, {styles.TINT} 0%, {styles.PAPER} 100%)",
        border=f"1px solid {styles.LINE2}",
    )


def product_card(product: ProductRecord) -> rx.Component:
    """Render a responsive HemoPatH-styled product card for the customer storefront."""
    show_image = (product.image_url != "") & (
        ~StorefrontState.failed_image_ids.contains(product.id)
    )
    return rx.box(
        rx.vstack(
            # Product image or clean fallback icon banner
            rx.cond(
                show_image,
                rx.center(
                    product_img(
                        src=product.image_url,
                        alt=product.name,
                        on_error=lambda: StorefrontState.mark_image_failed(product.id),
                    ),
                    width="100%",
                    height="156px",
                    padding="10px",
                    border_radius="8px",
                    background_color=styles.SURFACE,
                    border=f"1px solid {styles.LINE2}",
                    overflow="hidden",
                ),
                _fallback_banner(product.category_name),
            ),
            # Category & Stock Status
            rx.hstack(
                rx.text(
                    product.category_name,
                    font_size="11px",
                    font_weight="600",
                    color=styles.MUTED,
                    text_transform="uppercase",
                    letter_spacing="0.04em",
                ),
                stock_status_badge(product.stock_status),
                justify="between",
                align="center",
                width="100%",
            ),
            # Name & Description
            rx.vstack(
                rx.text(
                    product.name,
                    font_size="16px",
                    font_weight="600",
                    color=styles.INK,
                    line_height="1.3",
                ),
                rx.text(
                    product.description,
                    font_size="13px",
                    color=styles.INK2,
                    line_height="1.45",
                    style={
                        "display": "-webkit-box",
                        "-webkit-line-clamp": "2",
                        "-webkit-box-orient": "vertical",
                        "overflow": "hidden",
                    },
                ),
                spacing="1",
                align="start",
                width="100%",
                min_height="64px",
            ),
            # Price & Stock Count
            rx.hstack(
                rx.text(
                    product.price_display,
                    font_family=styles.FONT_MONO,
                    font_size="17px",
                    font_weight="600",
                    color=styles.INK,
                    white_space="nowrap",
                    flex_shrink="0",
                ),
                rx.text(
                    product.stock_qty,
                    " in stock",
                    font_family=styles.FONT_MONO,
                    font_size="12px",
                    color=styles.MUTED,
                    white_space="nowrap",
                ),
                justify="between",
                align="center",
                width="100%",
                padding_top="6px",
                border_top=f"1px solid {styles.LINE2}",
            ),
            # Actions
            rx.hstack(
                rx.button(
                    rx.hstack(
                        rx.icon(tag="eye", size=14),
                        rx.text("Details", font_size="13px"),
                        spacing="1",
                        align="center",
                    ),
                    on_click=lambda: StorefrontState.open_product_detail(product),
                    style=styles.SECONDARY_BUTTON_STYLE,
                    padding="8px 12px",
                ),
                rx.button(
                    rx.hstack(
                        rx.icon(tag="shopping-cart", size=14),
                        rx.text(
                            rx.cond(product.stock_qty > 0, "Add to Cart", "Unavailable"),
                            font_size="13px",
                        ),
                        spacing="1",
                        align="center",
                    ),
                    on_click=lambda: StorefrontState.add_product_to_cart(product.id),
                    disabled=product.stock_qty <= 0,
                    style=styles.PRIMARY_BUTTON_STYLE,
                    padding="8px 14px",
                    flex="1",
                ),
                spacing="2",
                width="100%",
            ),
            spacing="3",
            align="stretch",
            width="100%",
        ),
        style=styles.CARD_STYLE,
        _hover={
            "border_color": "#b9c7da",
            "box_shadow": "0 6px 18px rgba(15, 31, 58, 0.07)",
        },
        width="100%",
    )
