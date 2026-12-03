"""Dual Admin / Customer login and registration page."""

import reflex as rx

from shopcart import styles
from shopcart.state.auth_state import AuthState


def _mode_button(label: str, mode: str, icon_name: str) -> rx.Component:
    is_active = AuthState.login_mode == mode
    return rx.button(
        rx.hstack(
            rx.icon(tag=icon_name, size=15),
            rx.text(label, font_size="13px", font_weight="600"),
            spacing="2",
            align="center",
        ),
        on_click=lambda: AuthState.set_login_mode(mode),
        flex="1",
        padding_y="9px",
        border_radius="7px",
        background_color=rx.cond(is_active, styles.SURFACE, "transparent"),
        color=rx.cond(is_active, styles.INK, styles.INK2),
        box_shadow=rx.cond(is_active, "0 1px 2px rgba(15, 31, 58, 0.08)", "none"),
        cursor="pointer",
    )


def login_page() -> rx.Component:
    """Render the HemoPatH-inspired dual login portal."""
    return rx.center(
        rx.box(
            rx.grid(
                # Left brand panel
                rx.vstack(
                    rx.hstack(
                        rx.center(
                            rx.icon(tag="shopping-bag", size=22, color="#ffffff"),
                            width="40px",
                            height="40px",
                            border_radius="10px",
                            background_color=styles.BRAND,
                        ),
                        rx.vstack(
                            rx.text("ShopCart", font_size="20px", font_weight="700", color="#ffffff"),
                            rx.text(
                                "INVENTORY & COMMERCE",
                                font_size="10px",
                                font_weight="600",
                                letter_spacing="0.09em",
                                color="#8ea3c2",
                            ),
                            spacing="0",
                            align="start",
                        ),
                        spacing="3",
                        align="center",
                    ),
                    rx.spacer(),
                    rx.vstack(
                        rx.heading(
                            "Real-time inventory control & seamless checkout.",
                            size="6",
                            font_weight="700",
                            color="#ffffff",
                            line_height="1.25",
                        ),
                        rx.text(
                            "Manage product catalogs, monitor stock thresholds, and synchronize customer orders in real time with transactional precision.",
                            font_size="14px",
                            color="#cbd6e6",
                            line_height="1.6",
                        ),
                        spacing="3",
                        align="start",
                    ),
                    rx.vstack(
                        rx.hstack(
                            rx.icon(tag="shield-check", size=16, color="#8ea3c2"),
                            rx.text("Role-based Admin & Customer portals", font_size="13px", color="#cbd6e6"),
                            spacing="2",
                            align="center",
                        ),
                        rx.hstack(
                            rx.icon(tag="database", size=16, color="#8ea3c2"),
                            rx.text("Atomic stock deduction on checkout", font_size="13px", color="#cbd6e6"),
                            spacing="2",
                            align="center",
                        ),
                        rx.hstack(
                            rx.icon(tag="activity", size=16, color="#8ea3c2"),
                            rx.text("Live Low Stock & Overstock monitoring", font_size="13px", color="#cbd6e6"),
                            spacing="2",
                            align="center",
                        ),
                        spacing="2",
                        align="start",
                        padding_top="16px",
                        border_top=f"1px solid {styles.NAVY_LINE}",
                        width="100%",
                    ),
                    padding="36px",
                    background_color=styles.NAVY,
                    display=rx.breakpoints(initial="none", md="flex"),
                    min_height="520px",
                    align="start",
                ),
                # Right authentication form
                rx.vstack(
                    rx.vstack(
                        rx.text(
                            "Sign in to ShopCart",
                            font_size="22px",
                            font_weight="700",
                            color=styles.INK,
                        ),
                        rx.text(
                            "Select your account portal to continue.",
                            font_size="13px",
                            color=styles.MUTED,
                        ),
                        spacing="1",
                        align="start",
                        width="100%",
                    ),
                    # Role switcher
                    rx.hstack(
                        _mode_button("Customer", "user", "user"),
                        _mode_button("Administrator", "admin", "shield"),
                        spacing="1",
                        padding="4px",
                        border_radius="9px",
                        background_color=styles.PAPER,
                        border=f"1px solid {styles.LINE}",
                        width="100%",
                    ),
                    # Sign in / Register toggle for Customer
                    rx.cond(
                        AuthState.login_mode == "user",
                        rx.hstack(
                            rx.button(
                                "Sign In",
                                on_click=lambda: AuthState.set_auth_tab("login"),
                                variant="ghost",
                                font_weight=rx.cond(AuthState.auth_tab == "login", "700", "500"),
                                color=rx.cond(AuthState.auth_tab == "login", styles.BRAND, styles.MUTED),
                                border_bottom=rx.cond(
                                    AuthState.auth_tab == "login",
                                    f"2px solid {styles.BRAND}",
                                    "2px solid transparent",
                                ),
                                border_radius="0",
                                padding_x="4px",
                                cursor="pointer",
                            ),
                            rx.button(
                                "Create Account",
                                on_click=lambda: AuthState.set_auth_tab("register"),
                                variant="ghost",
                                font_weight=rx.cond(AuthState.auth_tab == "register", "700", "500"),
                                color=rx.cond(AuthState.auth_tab == "register", styles.BRAND, styles.MUTED),
                                border_bottom=rx.cond(
                                    AuthState.auth_tab == "register",
                                    f"2px solid {styles.BRAND}",
                                    "2px solid transparent",
                                ),
                                border_radius="0",
                                padding_x="4px",
                                cursor="pointer",
                            ),
                            spacing="4",
                            width="100%",
                            border_bottom=f"1px solid {styles.LINE2}",
                        ),
                        rx.fragment(),
                    ),
                    # Error callout
                    rx.cond(
                        AuthState.auth_error != "",
                        rx.callout(
                            AuthState.auth_error,
                            icon="triangle_alert",
                            color_scheme="red",
                            width="100%",
                        ),
                        rx.fragment(),
                    ),
                    # Full name (register only)
                    rx.cond(
                        (AuthState.login_mode == "user") & (AuthState.auth_tab == "register"),
                        rx.vstack(
                            rx.text("Full Name", font_size="12px", font_weight="600", color=styles.INK2),
                            rx.input(
                                value=AuthState.full_name_input,
                                on_change=AuthState.set_full_name_input,
                                placeholder="Jordan Lee",
                                width="100%",
                                style=styles.INPUT_STYLE,
                            ),
                            spacing="1",
                            width="100%",
                        ),
                        rx.fragment(),
                    ),
                    rx.vstack(
                        rx.text("Email Address", font_size="12px", font_weight="600", color=styles.INK2),
                        rx.input(
                            value=AuthState.email_input,
                            on_change=AuthState.set_email_input,
                            placeholder="name@shopcart.local",
                            type="email",
                            width="100%",
                            style=styles.INPUT_STYLE,
                        ),
                        spacing="1",
                        width="100%",
                    ),
                    rx.vstack(
                        rx.text("Password", font_size="12px", font_weight="600", color=styles.INK2),
                        rx.input(
                            value=AuthState.password_input,
                            on_change=AuthState.set_password_input,
                            placeholder="Enter your password",
                            type="password",
                            width="100%",
                            style=styles.INPUT_STYLE,
                        ),
                        spacing="1",
                        width="100%",
                    ),
                    rx.cond(
                        (AuthState.login_mode == "user") & (AuthState.auth_tab == "register"),
                        rx.button(
                            "Create Customer Account",
                            on_click=AuthState.handle_register,
                            style=styles.PRIMARY_BUTTON_STYLE,
                            width="100%",
                            padding_y="10px",
                        ),
                        rx.button(
                            rx.cond(
                                AuthState.login_mode == "admin",
                                "Sign In to Admin Portal",
                                "Sign In to Storefront",
                            ),
                            on_click=AuthState.handle_login,
                            style=styles.PRIMARY_BUTTON_STYLE,
                            width="100%",
                            padding_y="10px",
                        ),
                    ),
                    # Quick demo credentials bar
                    rx.vstack(
                        rx.text(
                            "Demo Credentials",
                            font_size="11px",
                            font_weight="600",
                            color=styles.MUTED,
                            text_transform="uppercase",
                            letter_spacing="0.05em",
                        ),
                        rx.hstack(
                            rx.button(
                                "Fill Customer Demo",
                                on_click=AuthState.fill_demo_user,
                                style=styles.SECONDARY_BUTTON_STYLE,
                                font_size="12px",
                                padding="6px 10px",
                                flex="1",
                            ),
                            rx.button(
                                "Fill Admin Demo",
                                on_click=AuthState.fill_demo_admin,
                                style=styles.SECONDARY_BUTTON_STYLE,
                                font_size="12px",
                                padding="6px 10px",
                                flex="1",
                            ),
                            spacing="2",
                            width="100%",
                        ),
                        spacing="2",
                        width="100%",
                        padding_top="10px",
                        border_top=f"1px solid {styles.LINE2}",
                    ),
                    padding=rx.breakpoints(initial="24px", md="36px"),
                    background_color=styles.SURFACE,
                    spacing="4",
                    width="100%",
                    justify="center",
                ),
                columns=rx.breakpoints(initial="1", md="2"),
                width="100%",
            ),
            width="100%",
            max_width="880px",
            border_radius="14px",
            overflow="hidden",
            border=f"1px solid {styles.LINE}",
            box_shadow="0 12px 32px rgba(15, 31, 58, 0.08)",
            background_color=styles.SURFACE,
        ),
        min_height="100vh",
        width="100%",
        padding="20px",
        background_color=styles.PAPER,
        on_mount=AuthState.redirect_if_authenticated,
    )
