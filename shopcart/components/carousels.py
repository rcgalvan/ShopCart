"""Hero promo carousel and horizontal product carousel components."""

import reflex as rx

from shopcart import styles
from shopcart.components.product_card import product_card


def _hero_slide(
    index: int,
    eyebrow: str,
    title: str,
    subtitle: str,
    icon_name: str,
    gradient: str,
) -> rx.Component:
    return rx.box(
        rx.hstack(
            rx.vstack(
                rx.hstack(
                    rx.icon(tag=icon_name, size=14, color="#ffffff"),
                    rx.text(
                        eyebrow,
                        font_size="11px",
                        font_weight="700",
                        letter_spacing="0.08em",
                        text_transform="uppercase",
                        color="rgba(255, 255, 255, 0.9)",
                    ),
                    spacing="1",
                    align="center",
                    padding_x="10px",
                    padding_y="4px",
                    border_radius="9999px",
                    background_color="rgba(255, 255, 255, 0.16)",
                ),
                rx.heading(
                    title,
                    font_size=rx.breakpoints(initial="20px", sm="26px"),
                    font_weight="700",
                    color="#ffffff",
                    line_height="1.2",
                ),
                rx.text(
                    subtitle,
                    font_size=rx.breakpoints(initial="12px", sm="14px"),
                    color="rgba(255, 255, 255, 0.88)",
                    max_width="540px",
                ),
                spacing="2",
                align="start",
            ),
            rx.spacer(),
            rx.center(
                rx.icon(tag=icon_name, size=48, color="rgba(255, 255, 255, 0.9)"),
                width="96px",
                height="96px",
                border_radius="20px",
                background_color="rgba(255, 255, 255, 0.12)",
                display=rx.breakpoints(initial="none", md="flex"),
                flex_shrink="0",
            ),
            align="center",
            width="100%",
        ),
        class_name="sc-hero-slide is-active" if index == 0 else "sc-hero-slide",
        style={"background": gradient},
        custom_attrs={"data-slide-index": str(index), "aria-hidden": "false" if index == 0 else "true"},
    )


def hero_carousel() -> rx.Component:
    """3-slide promotional hero carousel with auto-advance, pause on hover, arrows, and dots."""
    arrow_style = {
        "position": "absolute",
        "top": "50%",
        "transform": "translateY(-50%)",
        "z_index": "4",
        "width": "34px",
        "height": "34px",
        "padding": "0",
        "border_radius": "9999px",
        "background_color": "rgba(15, 31, 58, 0.55)",
        "color": "#ffffff",
        "border": "1px solid rgba(255, 255, 255, 0.28)",
        "cursor": "pointer",
        "_hover": {"background_color": "rgba(15, 31, 58, 0.82)"},
    }

    return rx.box(
        _hero_slide(
            0,
            "Limited Offer",
            "Free delivery over ₱1,000",
            "Shop workspace upgrades and everyday tech with fast, reliable doorstep shipping.",
            "truck",
            f"linear-gradient(135deg, {styles.PRIMARY_DARK} 0%, {styles.PRIMARY} 100%)",
        ),
        _hero_slide(
            1,
            "Just Dropped",
            "New arrivals",
            "Discover our latest mechanical keyboards, audio gear, and modular desk organizers.",
            "sparkles",
            "linear-gradient(135deg, #102a4e 0%, #0d7490 100%)",
        ),
        _hero_slide(
            2,
            "Save More",
            "Weekly deals",
            "Grab trending picks with live stock synchronization and instant checkout.",
            "tag",
            "linear-gradient(135deg, #1e293b 0%, #ea580c 100%)",
        ),
        rx.button(
            rx.icon(tag="chevron-left", size=18),
            id="sc-hero-prev",
            aria_label="Previous slide",
            style=arrow_style,
            left="10px",
        ),
        rx.button(
            rx.icon(tag="chevron-right", size=18),
            id="sc-hero-next",
            aria_label="Next slide",
            style=arrow_style,
            right="10px",
        ),
        rx.hstack(
            rx.el.button(
                class_name="sc-hero-dot is-active",
                custom_attrs={"data-hero-dot": "0", "aria-label": "Go to slide 1", "type": "button"},
            ),
            rx.el.button(
                class_name="sc-hero-dot",
                custom_attrs={"data-hero-dot": "1", "aria-label": "Go to slide 2", "type": "button"},
            ),
            rx.el.button(
                class_name="sc-hero-dot",
                custom_attrs={"data-hero-dot": "2", "aria-label": "Go to slide 3", "type": "button"},
            ),
            spacing="2",
            align="center",
            position="absolute",
            bottom="12px",
            left="50%",
            transform="translateX(-50%)",
            z_index="4",
        ),
        id="sc-hero-carousel",
        class_name="sc-hero-carousel",
        custom_attrs={
            "role": "region",
            "aria-roledescription": "carousel",
            "aria-label": "Storefront promotions",
            "tabIndex": "0",
        },
    )


def product_carousel(products) -> rx.Component:
    """Horizontal sliding product carousel (4 desktop, 2 tablet, 1 mobile) with arrows & swipe."""
    return rx.vstack(
        rx.hstack(
            rx.hstack(
                rx.icon(tag="flame", size=16, color=styles.ACCENT),
                rx.text(
                    "Featured Products",
                    font_size="16px",
                    font_weight="700",
                    color="var(--ink, #142440)",
                ),
                spacing="2",
                align="center",
            ),
            rx.hstack(
                rx.button(
                    rx.icon(tag="chevron-left", size=16),
                    id="sc-prod-prev",
                    style=styles.SECONDARY_BUTTON_STYLE,
                    width="34px",
                    height="34px",
                    padding="0",
                    aria_label="Previous products",
                ),
                rx.button(
                    rx.icon(tag="chevron-right", size=16),
                    id="sc-prod-next",
                    style=styles.SECONDARY_BUTTON_STYLE,
                    width="34px",
                    height="34px",
                    padding="0",
                    aria_label="Next products",
                ),
                spacing="2",
                align="center",
            ),
            justify="between",
            align="center",
            width="100%",
        ),
        rx.box(
            rx.foreach(products, product_card),
            id="sc-product-carousel-track",
            class_name="sc-product-carousel-track",
            width="100%",
        ),
        id="sc-product-carousel",
        spacing="2",
        width="100%",
        custom_attrs={
            "role": "region",
            "aria-roledescription": "carousel",
            "aria-label": "Featured products carousel",
            "tabIndex": "0",
        },
    )
