"""Responsive application shell with collapsible sidebar, user dropdown, cart badge, and bottom mobile tabs."""

import reflex as rx

from shopcart import styles
from shopcart.state.auth_state import AuthState
from shopcart.state.inventory_state import InventoryState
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
            min_height="44px",
            background_color=styles.PRIMARY if is_active else "transparent",
            _hover={
                "background_color": styles.PRIMARY if is_active else styles.NAVY_LINE,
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
            ("Analytics", "/admin/analytics", "bar-chart-3"),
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
        rx.hstack(
            rx.center(
                rx.icon(tag="shopping-bag", size=20, color="#ffffff"),
                width="36px",
                height="36px",
                border_radius="8px",
                background_color=styles.PRIMARY,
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
        rx.vstack(
            *[_nav_link(lbl, href, ic, active_path) for lbl, href, ic in nav_items],
            spacing="1",
            width="100%",
            padding_top="8px",
        ),
        rx.spacer(),
        # Keep Admin sidebar card ("Rica Ilao") intact; user profile moved to header dropdown
        rx.cond(
            role == "admin",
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
            rx.box(
                rx.hstack(
                    rx.box(
                        id="sc-live-dot",
                        width="8px",
                        height="8px",
                        border_radius="9999px",
                        background_color=styles.SUCCESS,
                    ),
                    rx.text(
                        "Live Inventory Sync",
                        id="sc-live-label",
                        font_size="12px",
                        color="#cbd6e6",
                    ),
                    spacing="2",
                    align="center",
                ),
                padding="10px 12px",
                border_radius="8px",
                background_color=styles.NAVY_DK,
                border=f"1px solid {styles.NAVY_LINE}",
                width="100%",
            ),
        ),
        height="100%",
        width="100%",
        padding="18px 14px",
        align="stretch",
    )


def _user_dropdown() -> rx.Component:
    return rx.menu.root(
        rx.menu.trigger(
            rx.button(
                rx.hstack(
                    rx.center(
                        rx.icon(tag="user", size=14, color=styles.PRIMARY),
                        width="28px",
                        height="28px",
                        border_radius="9999px",
                        background_color="var(--primary-soft, #e6edf8)",
                    ),
                    rx.text(
                        AuthState.current_user_name,
                        font_size="13px",
                        font_weight="600",
                        color="var(--ink, #142440)",
                        white_space="nowrap",
                        display=rx.breakpoints(initial="none", sm="block"),
                    ),
                    rx.icon(tag="chevron-down", size=14, color="var(--muted, #52637d)"),
                    spacing="2",
                    align="center",
                ),
                style=styles.SECONDARY_BUTTON_STYLE,
                padding="4px 10px",
                min_height="44px",
                aria_label="User account menu",
            )
        ),
        rx.menu.content(
            rx.text(
                AuthState.current_user_email,
                font_size="12px",
                color="var(--muted, #52637d)",
                padding_x="10px",
                padding_y="4px",
            ),
            rx.menu.separator(),
            rx.menu.item(
                rx.hstack(rx.icon(tag="package-check", size=14), rx.text("My Orders"), spacing="2"),
                on_click=lambda: rx.redirect("/orders"),
            ),
            rx.menu.item(
                rx.hstack(
                    rx.icon(tag=rx.cond(StorefrontState.dark_mode, "sun", "moon"), size=14),
                    rx.text(rx.cond(StorefrontState.dark_mode, "Light Mode", "Dark Mode")),
                    spacing="2",
                ),
                on_click=StorefrontState.toggle_dark_mode,
            ),
            rx.menu.separator(),
            rx.menu.item(
                rx.hstack(rx.icon(tag="log-out", size=14), rx.text("Sign Out"), spacing="2"),
                color="red",
                on_click=AuthState.handle_logout,
            ),
        ),
    )


def _header_cart_button() -> rx.Component:
    return rx.button(
        rx.box(
            rx.icon(tag="shopping-cart", size=19, color="var(--ink, #142440)"),
            rx.box(
                rx.text(
                    StorefrontState.cart_count,
                    font_family=styles.FONT_MONO,
                    font_size="11px",
                    font_weight="700",
                    color="#ffffff",
                    line_height="1",
                ),
                position="absolute",
                top="-6px",
                right="-8px",
                min_width="20px",
                height="20px",
                padding_x="5px",
                border_radius="9999px",
                background_color=styles.PRIMARY,
                display="flex",
                align_items="center",
                justify_content="center",
                custom_attrs={"data-sc-cart-badge": "true"},
            ),
            position="relative",
            display="inline-flex",
        ),
        id="sc-cart-target-header",
        on_click=StorefrontState.open_cart_drawer,
        style=styles.SECONDARY_BUTTON_STYLE,
        padding="8px 14px",
        min_height="44px",
        min_width="44px",
        aria_label="Open shopping cart",
    )


def _mobile_bottom_tabs(active_path: str) -> rx.Component:
    return rx.hstack(
        rx.link(
            rx.vstack(
                rx.icon(
                    tag="store",
                    size=18,
                    color=styles.PRIMARY if active_path == "/store" else "var(--muted, #52637d)",
                ),
                rx.text(
                    "Store",
                    font_size="11px",
                    font_weight="600",
                    color=styles.PRIMARY if active_path == "/store" else "var(--muted, #52637d)",
                ),
                spacing="1",
                align="center",
            ),
            href="/store",
            underline="none",
            flex="1",
            padding_y="6px",
        ),
        rx.link(
            rx.vstack(
                rx.box(
                    rx.icon(
                        tag="shopping-cart",
                        size=18,
                        color=styles.PRIMARY if active_path == "/cart" else "var(--muted, #52637d)",
                    ),
                    rx.cond(
                        StorefrontState.cart_count > 0,
                        rx.box(
                            rx.text(
                                StorefrontState.cart_count,
                                font_size="10px",
                                font_weight="700",
                                color="#ffffff",
                            ),
                            position="absolute",
                            top="-5px",
                            right="-8px",
                            min_width="16px",
                            height="16px",
                            padding_x="4px",
                            border_radius="9999px",
                            background_color=styles.PRIMARY,
                            display="flex",
                            align_items="center",
                            justify_content="center",
                            custom_attrs={"data-sc-cart-badge": "true"},
                        ),
                        rx.fragment(),
                    ),
                    position="relative",
                    id="sc-cart-target-mobile",
                ),
                rx.text(
                    "Cart",
                    font_size="11px",
                    font_weight="600",
                    color=styles.PRIMARY if active_path == "/cart" else "var(--muted, #52637d)",
                ),
                spacing="1",
                align="center",
            ),
            href="/cart",
            underline="none",
            flex="1",
            padding_y="6px",
        ),
        rx.link(
            rx.vstack(
                rx.icon(
                    tag="package-check",
                    size=18,
                    color=styles.PRIMARY if active_path == "/orders" else "var(--muted, #52637d)",
                ),
                rx.text(
                    "Orders",
                    font_size="11px",
                    font_weight="600",
                    color=styles.PRIMARY if active_path == "/orders" else "var(--muted, #52637d)",
                ),
                spacing="1",
                align="center",
            ),
            href="/orders",
            underline="none",
            flex="1",
            padding_y="6px",
        ),
        display=rx.breakpoints(initial="flex", md="none"),
        position="fixed",
        bottom="0",
        left="0",
        right="0",
        z_index="40",
        background_color="var(--surface, #ffffff)",
        border_top="1px solid var(--line, #dbe1ea)",
        padding_y="4px",
        padding_x="12px",
        justify="between",
        align="center",
    )


def app_shell(
    title: str,
    subtitle: str,
    role: str,
    active_path: str,
    *children: rx.Component,
    header_action: rx.Component | None = None,
    header_center: rx.Component | None = None,
    title_badge: rx.Component | None = None,
) -> rx.Component:
    """Responsive shell with collapsible drawer below 1024px, sticky header, and realtime hooks."""
    return rx.box(
        rx.hstack(
            # Desktop Sidebar (>= 1024px)
            rx.box(
                _sidebar_content(role, active_path),
                display=rx.breakpoints(initial="none", lg="block"),
                width="248px",
                min_width="248px",
                height="100vh",
                position="sticky",
                top="0",
                background_color=styles.PRIMARY_DARK,
                border_right=f"1px solid {styles.NAVY_LINE}",
            ),
            # Hamburger Sidebar Drawer (< 1024px)
            rx.drawer.root(
                rx.drawer.overlay(background_color="rgba(10, 23, 40, 0.5)"),
                rx.drawer.portal(
                    rx.drawer.content(
                        _sidebar_content(role, active_path),
                        width="260px",
                        height="100%",
                        background_color=styles.PRIMARY_DARK,
                        position="fixed",
                        top="0",
                        left="0",
                        z_index="60",
                    )
                ),
                direction="left",
                open=StorefrontState.mobile_nav_open,
                on_open_change=StorefrontState.set_mobile_nav_open,
            ),
            # Main Content Column
            rx.vstack(
                # Sticky Header
                rx.box(
                    rx.vstack(
                        rx.hstack(
                            rx.hstack(
                                rx.button(
                                    rx.icon(tag="menu", size=20),
                                    on_click=lambda: StorefrontState.set_mobile_nav_open(True),
                                    display=rx.breakpoints(initial="inline-flex", lg="none"),
                                    style=styles.SECONDARY_BUTTON_STYLE,
                                    min_width="44px",
                                    min_height="44px",
                                    padding="8px",
                                    aria_label="Open navigation menu",
                                ),
                                rx.vstack(
                                    rx.heading(
                                        title,
                                        font_size=rx.breakpoints(initial="18px", md="20px"),
                                        font_weight="700",
                                        color="var(--ink, #142440)",
                                        line_height="1.2",
                                    ),
                                    title_badge
                                    if title_badge is not None
                                    else rx.text(
                                        subtitle,
                                        font_size="12px",
                                        color="var(--muted, #52637d)",
                                        display=rx.breakpoints(initial="none", sm="block"),
                                    ),
                                    spacing="0",
                                    align="start",
                                ),
                                spacing="3",
                                align="center",
                            ),
                            rx.box(
                                header_center if header_center is not None else rx.fragment(),
                                display=rx.breakpoints(initial="none", md="flex"),
                                flex="1",
                                justify_content="center",
                            ),
                            rx.hstack(
                                header_action if header_action is not None else rx.fragment(),
                                rx.cond(
                                    role == "user",
                                    rx.hstack(
                                        _header_cart_button(),
                                        _user_dropdown(),
                                        spacing="2",
                                        align="center",
                                    ),
                                    rx.button(
                                        rx.icon(tag="log-out", size=16),
                                        on_click=AuthState.handle_logout,
                                        display=rx.breakpoints(initial="inline-flex", lg="none"),
                                        style=styles.SECONDARY_BUTTON_STYLE,
                                        min_width="44px",
                                        min_height="44px",
                                        padding="8px",
                                        aria_label="Sign out",
                                    ),
                                ),
                                spacing="2",
                                align="center",
                            ),
                            justify="between",
                            align="center",
                            gap="12px",
                            width="100%",
                        ),
                        # Mobile own-row search bar
                        rx.box(
                            header_center if header_center is not None else rx.fragment(),
                            display=rx.breakpoints(initial="flex", md="none"),
                            width="100%",
                        )
                        if header_center is not None
                        else rx.fragment(),
                        spacing="2",
                        width="100%",
                    ),
                    position="sticky",
                    top="0",
                    z_index="30",
                    width="100%",
                    padding_x=rx.breakpoints(initial="16px", md="24px"),
                    padding_y="12px",
                    background_color="var(--surface, #ffffff)",
                    border_bottom="1px solid var(--line2, #edf0f5)",
                ),
                # Page Body
                rx.box(
                    rx.vstack(
                        *children,
                        spacing="4",
                        width="100%",
                        max_width="1360px",
                        margin_x="auto",
                    ),
                    width="100%",
                    padding=rx.breakpoints(initial="16px", md="24px"),
                    padding_bottom=rx.breakpoints(initial="80px", md="32px"),
                ),
                spacing="0",
                width="100%",
                min_height="100vh",
                background_color="var(--paper, #eff2f7)",
                align="stretch",
            ),
            spacing="0",
            width="100%",
            min_height="100vh",
            align="stretch",
        ),
        # Mobile bottom tab bar for User portal
        rx.cond(role == "user", _mobile_bottom_tabs(active_path), rx.fragment()),
        # Aria-live region for screen readers
        rx.box(
            StorefrontState.live_announcement,
            custom_attrs={"aria-live": "polite", "role": "status"},
            position="absolute",
            width="1px",
            height="1px",
            overflow="hidden",
            clip="rect(0, 0, 0, 0)",
        ),
        # Hidden realtime sync trigger buttons wired to SSE events
        rx.cond(
            role == "admin",
            rx.button(
                "sync",
                id="sc-admin-sync-btn",
                on_click=InventoryState.refresh_all,
                display="none",
            ),
            rx.button(
                "sync",
                id="sc-realtime-sync-btn",
                on_click=lambda: StorefrontState.sync_from_realtime(""),
                display="none",
            ),
        ),
        # Client scripts for Fly-to-Cart WAAPI + SSE Realtime Sync + Carousels
        rx.script(src="/fly_to_cart.js"),
        rx.script(src="/realtime.js"),
        rx.script(src="/carousels.js"),
    )
