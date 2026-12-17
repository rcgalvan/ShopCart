"""Admin Analytics state and CSV export handler."""

import csv
import io

import reflex as rx
from reflex.config import get_config

from shopcart.db.database import init_db
from shopcart.db.models import CustomerSpendRow, ProductSalesRow
from shopcart.db.repository import get_analytics_summary
from shopcart.realtime import create_stream_token
from shopcart.state.auth_state import AuthState


class AnalyticsState(rx.State):
    """Manages Admin Analytics date-range filtering, KPIs, charts, tables, and CSV export."""

    date_range: str = "30d"  # "today" | "7d" | "30d" | "all"
    is_loading: bool = False

    # KPI values & % change labels
    total_revenue_display: str = "₱0.00"
    orders_count: int = 0
    avg_order_value_display: str = "₱0.00"
    items_sold: int = 0
    revenue_change_label: str = "0.0% vs prev period"
    orders_change_label: str = "0.0% vs prev period"
    aov_change_label: str = "0.0% vs prev period"
    items_change_label: str = "0.0% vs prev period"

    # Recharts datasets
    daily_revenue_chart: list[dict[str, str | float | int]] = []
    top_products_chart: list[dict[str, str | float | int]] = []
    category_revenue_chart: list[dict[str, str | float | int]] = []

    # Tables
    best_sellers: list[ProductSalesRow] = []
    zero_sales_products: list[ProductSalesRow] = []
    top_customers: list[CustomerSpendRow] = []

    async def load_analytics_data(self):
        """Verify admin access, connect SSE, and load analytics metrics."""
        auth = await self.get_state(AuthState)
        guard = auth.require_admin()
        if guard is not None:
            return guard
        self.refresh_analytics()
        token = create_stream_token(auth.current_user_id, auth.current_role)
        api_url = (get_config().api_url or "http://localhost:8000").rstrip("/")
        return rx.call_script(
            f"window.__SC_PENDING_RT={{token:'{token}',apiUrl:'{api_url}'}};"
            f"window.shopcartRealtime && window.shopcartRealtime.connect('{token}','{api_url}');"
        )

    def set_date_range(self, range_key: str) -> None:
        """Update active date range and recompute analytics."""
        if range_key in ("today", "7d", "30d", "all"):
            self.date_range = range_key
            self.refresh_analytics()

    def refresh_analytics(self) -> None:
        """Query aggregate SQL metrics for the selected date range."""
        self.is_loading = True
        try:
            init_db()
            summary = get_analytics_summary(self.date_range)
            self.total_revenue_display = summary.total_revenue_display
            self.orders_count = summary.orders_count
            self.avg_order_value_display = summary.avg_order_value_display
            self.items_sold = summary.items_sold
            self.revenue_change_label = summary.revenue_change_label
            self.orders_change_label = summary.orders_change_label
            self.aov_change_label = summary.aov_change_label
            self.items_change_label = summary.items_change_label

            self.daily_revenue_chart = [
                {"date": pt.date[5:], "revenue": pt.revenue, "orders": pt.orders}
                for pt in summary.daily_revenue
            ]
            self.top_products_chart = [
                {
                    "product": p.product_name[:18] + ("…" if len(p.product_name) > 18 else ""),
                    "units": p.units_sold,
                    "revenue": p.revenue,
                }
                for p in summary.top_products
            ]
            self.category_revenue_chart = [
                {
                    "category": c.category,
                    "revenue": c.revenue,
                    "units": c.units_sold,
                }
                for c in summary.category_revenue
            ]

            self.best_sellers = summary.best_sellers
            self.zero_sales_products = summary.zero_sales_products
            self.top_customers = summary.top_customers
        finally:
            self.is_loading = False

    def download_sales_csv(self):
        """Download the sales-by-product table as a CSV file."""
        output = io.StringIO()
        writer = csv.writer(output)
        writer.writerow(["Product", "Category", "Units Sold", "Revenue (PHP)"])
        for row in self.best_sellers:
            writer.writerow([row.product_name, row.category_name, row.units_sold, f"{row.revenue:.2f}"])
        for row in self.zero_sales_products:
            writer.writerow([row.product_name, row.category_name, 0, "0.00"])
        return rx.download(
            data=output.getvalue(),
            filename=f"shopcart_sales_by_product_{self.date_range}.csv",
        )
