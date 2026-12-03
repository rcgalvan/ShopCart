"""Alibaba-inspired dense storefront product card component using ShopCart's HemoPatH palette."""

import reflex as rx

from shopcart import styles
from shopcart.components.badges import stock_status_badge
from shopcart.components.safe_image import product_img
from shopcart.db.models import ProductRecord
from shopcart.state.storefront_state import StorefrontState


def _fallback_banner(category_name: rx.Var[str] | str) -> rx.Component:
    return rx.center(
        rx.vstack(
            rx.icon(tag="package", size=28, color=styles.BRAND),
            rx.text(
                category_name,
                font_size="10px",
                font_weight="600",
                color=styles.BRAND,
                text_transform="uppercase",
                letter_spacing="0.05em",
            ),
            spacing="1",
            align="center",
        ),
        width="100%",
        style={"aspectRatio": "1 / 1"},
        border_radius="6px",
        background=f"linear-gradient(135deg, {styles.TINT} 0%, {styles.PAPER} 100%)",
        border=f"1px solid {styles.LINE2}",
    )


def product_card(product: ProductRecord) -> rx.Component:
    """Render a compact, Alibaba-layout product card with ShopCart colors and PHP pricing."""
    show_image = (product.image_url != "") & (
        ~StorefrontState.failed_image_ids.contains(product.id)
    )
    return rx.box(
        rx.vstack(
            # Square product image on top
            rx.cond(
                show_image,
                rx.center(
                    product_img(
                        src=product.image_url,
                        alt=product.name,
                        on_error=lambda: StorefrontState.mark_image_failed(product.id),
                    ),
                    width="100%",
                    style={"aspectRatio": "1 / 1"},
                    padding="8px",
                    border_radius="6px",
                    background_color="#f8fafc",
                    border=f"1px solid {styles.LINE2}",
                    overflow="hidden",
                ),
                _fallback_banner(product.category_name),
            ),
            # 2-line clamped product title
            rx.text(
                product.name,
                font_size="13px",
                font_weight="500",
                color=styles.INK,
                line_height="1.35",
                min_height="35px",
                style={
                    "display": "-webkit-box",
                    "-webkit-line-clamp": "2",
                    "-webkit-box-orient": "vertical",
                    "overflow": "hidden",
                },
            ),
            # Bold large PHP price
            rx.text(
                product.price_display,
                font_family=styles.FONT_MONO,
                font_size="17px",
                font_weight="700",
                color=styles.INK,
                line_height="1.2",
                white_space="nowrap",
            ),
            # Small gray stock + category line (replacing MOQ/sold)
            rx.text(
                product.stock_qty,
                " in stock · ",
                product.category_name,
                font_size="11px",
                color=styles.MUTED,
                white_space="nowrap",
                overflow="hidden",
                text_overflow="ellipsis",
                width="100%",
            ),
            # Tiny stock status badge under the price/stock line
            rx.box(
                stock_status_badge(product.stock_status),
                transform="scale(0.88)",
                transform_origin="left center",
            ),
            # Compact action buttons
            rx.hstack(
                rx.button(
                    rx.hstack(
                        rx.icon(tag="shopping-cart", size=13),
                        rx.text(
                            rx.cond(product.stock_qty > 0, "Add to Cart", "Unavailable"),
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
                    height="32px",
                    flex="1",
                ),
                rx.button(
                    rx.icon(tag="eye", size=14),
                    on_click=lambda: StorefrontState.open_product_detail(product),
                    style=styles.SECONDARY_BUTTON_STYLE,
                    padding="6px 8px",
                    height="32px",
                    title="View details",
                    aria_label="View details",
                ),
                spacing="2",
                width="100%",
                padding_top="2px",
            ),
            spacing="2",
            align="stretch",
            width="100%",
        ),
        background_color=styles.SURFACE,
        border=f"1px solid {styles.LINE}",
        border_radius="8px",
        padding="10px",
        transition="box-shadow 0.15s ease, border-color 0.15s ease",
        _hover={
            "border_color": "#b9c7da",
            "box_shadow": "0 4px 14px rgba(15, 31, 58, 0.08)",
        },
        width="100%",
    )
