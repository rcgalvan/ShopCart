"""Authentication and role-based access control state for ShopCart."""

import reflex as rx

from shopcart.db.database import init_db
from shopcart.db.repository import authenticate_user, register_customer


class AuthState(rx.State):
    """Manages user authentication, active session, and route protection."""

    current_user_id: int = 0
    current_user_email: str = ""
    current_user_name: str = ""
    current_role: str = ""  # "admin" | "user" | ""
    is_authenticated: bool = False

    # Login / Register form fields
    login_mode: str = "user"  # "user" | "admin"
    auth_tab: str = "login"  # "login" | "register"
    email_input: str = ""
    password_input: str = ""
    full_name_input: str = ""
    auth_error: str = ""
    is_submitting: bool = False

    def ensure_db_ready(self) -> None:
        """Ensure database schema and seed data exist."""
        init_db()

    def set_email_input(self, value: str) -> None:
        self.email_input = value

    def set_password_input(self, value: str) -> None:
        self.password_input = value

    def set_full_name_input(self, value: str) -> None:
        self.full_name_input = value

    def set_login_mode(self, mode: str) -> None:
        """Switch between User and Admin login tabs."""
        self.login_mode = mode
        self.auth_tab = "login"
        self.auth_error = ""

    def set_auth_tab(self, tab: str) -> None:
        """Switch between Sign In and Create Account for customers."""
        self.auth_tab = tab
        self.auth_error = ""

    def fill_demo_admin(self) -> None:
        """Populate demo Admin credentials for quick evaluation."""
        self.login_mode = "admin"
        self.auth_tab = "login"
        self.email_input = "admin@shopcart.local"
        self.password_input = "Admin123!"
        self.auth_error = ""

    def fill_demo_user(self) -> None:
        """Populate demo Customer credentials for quick evaluation."""
        self.login_mode = "user"
        self.auth_tab = "login"
        self.email_input = "customer@shopcart.local"
        self.password_input = "User123!"
        self.auth_error = ""

    def handle_login(self):
        """Authenticate against the database and redirect by role."""
        init_db()
        self.auth_error = ""
        if not self.email_input.strip() or not self.password_input:
            self.auth_error = "Please enter both email and password."
            return

        expected_role = "admin" if self.login_mode == "admin" else "user"
        user = authenticate_user(self.email_input, self.password_input, expected_role=expected_role)
        if not user:
            if self.login_mode == "admin":
                self.auth_error = "Invalid administrator credentials."
            else:
                self.auth_error = "Invalid customer email or password."
            return

        self.current_user_id = user.id
        self.current_user_email = user.email
        self.current_user_name = user.full_name
        self.current_role = user.role
        self.is_authenticated = True
        self.password_input = ""
        self.auth_error = ""

        if user.role == "admin":
            return [
                rx.toast.success(f"Welcome back, {user.full_name}."),
                rx.redirect("/admin"),
            ]
        return [
            rx.toast.success(f"Signed in as {user.full_name}."),
            rx.redirect("/store"),
        ]

    def handle_register(self):
        """Register a new customer account and sign in."""
        init_db()
        self.auth_error = ""
        try:
            user = register_customer(
                email=self.email_input,
                full_name=self.full_name_input,
                password=self.password_input,
            )
        except ValueError as exc:
            self.auth_error = str(exc)
            return

        self.current_user_id = user.id
        self.current_user_email = user.email
        self.current_user_name = user.full_name
        self.current_role = user.role
        self.is_authenticated = True
        self.password_input = ""
        self.full_name_input = ""
        return [
            rx.toast.success("Account created! Welcome to ShopCart."),
            rx.redirect("/store"),
        ]

    def handle_logout(self):
        """Clear session state and return to login."""
        self.current_user_id = 0
        self.current_user_email = ""
        self.current_user_name = ""
        self.current_role = ""
        self.is_authenticated = False
        self.password_input = ""
        self.auth_error = ""
        return [
            rx.toast.info("You have been signed out."),
            rx.redirect("/login"),
        ]

    def redirect_if_authenticated(self):
        """Redirect already-signed-in users away from the login page."""
        init_db()
        if self.is_authenticated:
            if self.current_role == "admin":
                return rx.redirect("/admin")
            return rx.redirect("/store")

    def require_admin(self):
        """Guard Admin routes against unauthenticated or non-admin users."""
        init_db()
        if not self.is_authenticated:
            return rx.redirect("/login")
        if self.current_role != "admin":
            return [
                rx.toast.error("Access denied: Administrator privileges required."),
                rx.redirect("/store"),
            ]

    def require_user(self):
        """Guard User storefront routes and keep Admin in Admin portal."""
        init_db()
        if not self.is_authenticated:
            return rx.redirect("/login")
        if self.current_role == "admin":
            return rx.redirect("/admin")
