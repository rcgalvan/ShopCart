"""Shared formatting utilities for ShopCart."""


def format_php(amount: float) -> str:
    """Format a numeric amount in Philippine pesos (e.g., ₱22,500.00)."""
    return f"₱{amount:,.2f}"
