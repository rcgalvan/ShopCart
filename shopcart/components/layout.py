"""HemoPatH-inspired responsive application shell with navy sidebar and sticky top bar."""

import reflex as rx

from shopcart import styles
from shopcart.state.auth_state import AuthState
from shopcart.state.storefront_state import StorefrontState


def _nav_link(label: str, href: str, icon_name: str, active_path: str) -> rx.Component:
    is_active = active_path == href
    return rx.link(
        rx.hstack(
            rx.icon(
                tag=icon_name,
                size=17,
                color="#ffffff" if is_active else "#9db0cc",
            ),
            rx.text(
                label,
                font_size="14px",
                font_weight="600" if is_active else "500",
                color="#ffffff" if is_active else "#cbd6e6",
            ),
            spacing="3",
            align="center",
            width="100%",
            padding_x="12px",
            padding_y="10px",
            border_radius="8px",
            background_color=styles.BRAND if is_active else "transparent",
            _hover={
                "background_color": styles.BRAND if is_active else styles.NAVY_LINE,
                "color": "#ffffff",
            },
            transition="background-color 0.15s ease",
        ),
        href=href,
        underline="none",
        width="100%",
    )


def _sidebar_content(role: str, active_path: str) -> rx.Component:
    nav_items = (
        [
            ("Dashboard", "/admin", "layout-dashboard"),
            ("Inventory", "/admin/inventory", "boxes"),
            ("Orders", "/admin/orders", "receipt-text"),
        ]
        if role == "admin"
        else [
            ("Storefront", "/store", "store"),
            ("Shopping Cart", "/cart", "shopping-cart"),
            ("My Orders", "/orders", "package-check"),
        ]
    )

    portal_label = "ADMIN PORTAL" if role == "admin" else "CUSTOMER PORTAL"

    return rx.vstack(
        # Brand header
        rx.hstack(
            rx.center(
                rx.icon(tag="shopping-bag", size=20, color="#ffffff"),
                width="36px",
                height="36px",
                border_radius="8px",
                background_color=styles.BRAND,
            ),
            rx.vstack(
                rx.text(
                    "ShopCart",
                    font_size="17px",
                    font_weight="700",
                    color="#ffffff",
                    line_height="1.1",
                ),
                rx.text(
                    portal_label,
                    font_size="10px",
                    font_weight="600",
                    letter_spacing="0.08em",
                    color="#8ea3c2",
                ),
                spacing="0",
                align="start",
            ),
            spacing="3",
            align="center",
            padding_x="8px",
            padding_bottom="16px",
            border_bottom=f"1px solid {styles.NAVY_LINE}",
            width="100%",
        ),
        # Nav links
        rx.vstack(
            *[_nav_link(lbl, href, ic, active_path) for lbl, href, ic in nav_items],
            spacing="1",
            width="100%",
            padding_top="8px",
        ),
        rx.spacer(),
        # User info & Logout
        rx.vstack(
            rx.box(
                rx.vstack(
                    rx.text(
                        AuthState.current_user_name,
                        font_size="13px",
                        font_weight="600",
                        color="#ffffff",
                        truncate=True,
                    ),
                    rx.text(
                        AuthState.current_user_email,
                        font_size="11px",
                        color="#8ea3c2",
                        truncate=True,
                    ),
                    spacing="0",
                    align="start",
                    width="100%",
                ),
                padding="10px 12px",
                border_radius="8px",
                background_color=styles.NAVY_DK,
                border=f"1px solid {styles.NAVY_LINE}",
                width="100%",
            ),
            rx.button(
                rx.hstack(
                    rx.icon(tag="log-out", size=15),
                    rx.text("Sign Out", font_size="13px", font_weight="600"),
                    spacing="2",
                    align="center",
                ),
                on_click=AuthState.handle_logout,
                width="100%",
                background_color="transparent",
                color="#cbd6e6",
                border=f"1px solid {styles.NAVY_LINE}",
                border_radius="8px",
                padding_y="8px",
                cursor="pointer",
                _hover={"background_color": styles.NAVY_LINE, "color": "#ffffff"},
            ),
            spacing="2",
            width="100%",
        ),
        height="100%",
        width="100%",
        padding="18px 14px",
        align="stretch",
    )


def app_shell(
    title: str,
    subtitle: str,
    role: str,
    active_path: str,
    *children: rx.Component,
    header_action: rx.Component | None = None,
    header_center: rx.Component | None = None,
) -> rx.Component:
    """Responsive HemoPatH-styled dashboard shell for Admin and User portals."""
    nav_items = (
        [
            ("Dashboard", "/admin", "layout-dashboard"),
            ("Inventory", "/admin/inventory", "boxes"),
            ("Orders", "/admin/orders", "receipt-text"),
        ]
        if role == "admin"
        else [
            ("Storefront", "/store", "store"),
            ("Cart", "/cart", "shopping-cart"),
            ("Orders", "/orders", "package-check"),
        ]
    )

    return rx.hstack(
        # Desktop Sidebar
        rx.box(
            _sidebar_content(role, active_path),
            display=rx.breakpoints(initial="none", md="block"),
            width="248px",
            min_width="248px",
            height="100vh",
            position="sticky",
            top="0",
            background_color=styles.NAVY,
            border_right=f"1px solid {styles.NAVY_LINE}",
        ),
        # Main Column
        rx.vstack(
            # Sticky Top Bar
            rx.box(
                rx.hstack(
                    rx.vstack(
                        rx.heading(
                            title,
                            size="5",
                            font_weight="700",
                            color=styles.INK,
                            line_height="1.2",
                        ),
                        rx.text(
                            subtitle,
                            font_size="13px",
                            color=styles.MUTED,
                            display=rx.breakpoints(initial="none", sm="block"),
                        ),
                        spacing="0",
                        align="start",
                    ),
                    header_center if header_center is not None else rx.fragment(),
                    rx.hstack(
                        header_action if header_action is not None else rx.fragment(),
                        rx.cond(
                            role == "user",
                            rx.hstack(
                                rx.hstack(
                                    rx.icon(tag="user", size=14, color=styles.INK2),
                                    rx.text(
                                        AuthState.current_user_name,
                                        font_size="13px",
                                        font_weight="600",
                                        color=styles.INK,
                                        white_space="nowrap",
                                    ),
                                    spacing="1",
                                    align="center",
                                    display=rx.breakpoints(initial="none", sm="flex"),
                                ),
                                rx.link(
                                    rx.hstack(
                                        rx.icon(tag="shopping-cart", size=16, color=styles.BRAND),
                                        rx.text(
                                            "Cart (",
                                            StorefrontState.cart_count,
                                            ")",
                                            font_family=styles.FONT_MONO,
                                            font_size="13px",
                                            font_weight="600",
                                            color=styles.INK,
                                            white_space="nowrap",
                                        ),
                                        spacing="2",
                                        align="center",
                                        padding_x="12px",
                                        padding_y="7px",
                                        border_radius="8px",
                                        background_color=styles.TINT,
                                        border="1px solid #c3d4ee",
                                    ),
                                    href="/cart",
                                    underline="none",
                                ),
                                spacing="3",
                                align="center",
                            ),
                            rx.fragment(),
                        ),
                        # Mobile Sign Out button
                        rx.button(
                            rx.icon(tag="log-out", size=16),
                            on_click=AuthState.handle_logout,
                            display=rx.breakpoints(initial="inline-flex", md="none"),
                            style=styles.SECONDARY_BUTTON_STYLE,
                            padding="7px 10px",
                            aria_label="Sign out",
                        ),
                        spacing="3",
                        align="center",
                    ),
                    justify="between",
                    align="center",
                    gap="14px",
                    flex_wrap="wrap",
                    width="100%",
                ),
                # Mobile horizontal navigation bar
                rx.hstack(
                    *[
                        rx.link(
                            rx.hstack(
                                rx.icon(tag=ic, size=14),
                                rx.text(lbl, font_size="12px", font_weight="600"),
                                spacing="1",
                                align="center",
                            ),
                            href=href,
                            underline="none",
                            padding_x="10px",
                            padding_y="6px",
                            border_radius="6px",
                            background_color=styles.BRAND if active_path == href else styles.PAPER,
                            color="#ffffff" if active_path == href else styles.INK2,
                        )
                        for lbl, href, ic in nav_items
                    ],
                    display=rx.breakpoints(initial="flex", md="none"),
                    spacing="2",
                    padding_top="10px",
                    overflow_x="auto",
                    width="100%",
                ),
                position="sticky",
                top="0",
                z_index="20",
                width="100%",
                padding_x=rx.breakpoints(initial="16px", md="28px"),
                padding_y="14px",
                background_color="rgba(255, 255, 255, 0.96)",
                backdrop_filter="blur(8px)",
                border_bottom=f"1px solid {styles.LINE2}",
            ),
            # Page Content
            rx.box(
                rx.vstack(
                    *children,
                    spacing="5",
                    width="100%",
                    max_width="1320px",
                    margin_x="auto",
                ),
                width="100%",
                padding=rx.breakpoints(initial="16px", md="28px"),
            ),
            spacing="0",
            width="100%",
            min_height="100vh",
            background_color=styles.PAPER,
            align="stretch",
        ),
        spacing="0",
        width="100%",
        min_height="100vh",
        align="stretch",
    )
