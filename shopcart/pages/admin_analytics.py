"""Admin Analytics page with date-range filtering, KPIs, Recharts, tables, and CSV export."""

import reflex as rx

from shopcart import styles
from shopcart.components import app_shell, kpi_card
from shopcart.db.models import CustomerSpendRow, ProductSalesRow
from shopcart.state.analytics_state import AnalyticsState


def _range_button(label: str, key: str) -> rx.Component:
    is_active = AnalyticsState.date_range == key
    return rx.button(
        label,
        on_click=lambda: AnalyticsState.set_date_range(key),
        padding_x="12px",
        padding_y="6px",
        border_radius="7px",
        font_size="12px",
        font_weight="600",
        background_color=rx.cond(is_active, styles.BRAND, styles.SURFACE),
        color=rx.cond(is_active, "#ffffff", styles.INK2),
        border=rx.cond(
            is_active,
            f"1px solid {styles.BRAND}",
            f"1px solid {styles.LINE}",
        ),
        cursor="pointer",
    )


def _empty_chart_state(message: str) -> rx.Component:
    return rx.center(
        rx.vstack(
            rx.icon(tag="bar-chart-3", size=26, color=styles.MUTED),
            rx.text(message, font_size="13px", color=styles.MUTED),
            spacing="2",
            align="center",
        ),
        height="240px",
        width="100%",
    )


def _best_seller_row(row: ProductSalesRow) -> rx.Component:
    return rx.table.row(
        rx.table.cell(
            rx.vstack(
                rx.text(row.product_name, font_size="13px", font_weight="600", color=styles.INK),
                rx.text(row.category_name, font_size="11px", color=styles.MUTED),
                spacing="0",
                align="start",
            )
        ),
        rx.table.cell(
            rx.text(
                row.units_sold,
                font_family=styles.FONT_MONO,
                font_size="13px",
                color=styles.INK,
            )
        ),
        rx.table.cell(
            rx.text(
                row.revenue_display,
                font_family=styles.FONT_MONO,
                font_size="13px",
                font_weight="600",
                color=styles.INK,
            )
        ),
        _hover={"background_color": "#f8fafd"},
    )


def _zero_sales_row(row: ProductSalesRow) -> rx.Component:
    return rx.table.row(
        rx.table.cell(
            rx.text(row.product_name, font_size="13px", font_weight="600", color=styles.INK)
        ),
        rx.table.cell(
            rx.text(row.category_name, font_size="12px", color=styles.INK2)
        ),
        rx.table.cell(
            rx.text(
                row.revenue_display,
                font_family=styles.FONT_MONO,
                font_size="13px",
                color=styles.MUTED,
            )
        ),
        _hover={"background_color": "#f8fafd"},
    )


def _top_customer_row(row: CustomerSpendRow) -> rx.Component:
    return rx.table.row(
        rx.table.cell(
            rx.vstack(
                rx.text(row.customer_name, font_size="13px", font_weight="600", color=styles.INK),
                rx.text(row.customer_email, font_size="11px", color=styles.MUTED),
                spacing="0",
                align="start",
            )
        ),
        rx.table.cell(
            rx.text(
                row.orders_count,
                font_family=styles.FONT_MONO,
                font_size="13px",
                color=styles.INK,
            )
        ),
        rx.table.cell(
            rx.text(
                row.total_spend_display,
                font_family=styles.FONT_MONO,
                font_size="13px",
                font_weight="600",
                color=styles.INK,
            )
        ),
        _hover={"background_color": "#f8fafd"},
    )


def admin_analytics_page() -> rx.Component:
    """Render the Admin Analytics page with KPIs, Recharts graphs, tables, and CSV export."""
    header_actions = rx.hstack(
        rx.button(
            rx.hstack(
                rx.icon(tag="download", size=14),
                rx.text("Download CSV", font_size="13px"),
                spacing="1",
                align="center",
            ),
            on_click=AnalyticsState.download_sales_csv,
            style=styles.SECONDARY_BUTTON_STYLE,
            padding="7px 12px",
        ),
        rx.button(
            rx.hstack(
                rx.icon(tag="refresh-cw", size=14),
                rx.text("Refresh", font_size="13px"),
                spacing="1",
                align="center",
            ),
            on_click=AnalyticsState.refresh_analytics,
            style=styles.PRIMARY_BUTTON_STYLE,
            padding="7px 14px",
        ),
        spacing="2",
    )

    return rx.box(
        app_shell(
            "Analytics",
            "Completed-order revenue, product performance, and customer spend insights",
            "admin",
            "/admin/analytics",
            # Date Range Filter Bar
            rx.box(
                rx.flex(
                    rx.hstack(
                        rx.icon(tag="calendar", size=16, color=styles.BRAND),
                        rx.text("Date Range", font_size="14px", font_weight="600", color=styles.INK),
                        spacing="2",
                        align="center",
                    ),
                    rx.hstack(
                        _range_button("Today", "today"),
                        _range_button("7 days", "7d"),
                        _range_button("30 days", "30d"),
                        _range_button("All time", "all"),
                        spacing="2",
                        flex_wrap="wrap",
                    ),
                    justify="between",
                    align="center",
                    gap="12px",
                    flex_wrap="wrap",
                    width="100%",
                ),
                style=styles.CARD_STYLE,
                padding="14px 18px",
            ),
            # Loading indicator or Content
            rx.cond(
                AnalyticsState.is_loading,
                rx.box(
                    rx.center(
                        rx.hstack(
                            rx.spinner(size="3"),
                            rx.text("Loading analytics...", font_size="14px", color=styles.INK2),
                            spacing="3",
                            align="center",
                        ),
                        padding="48px",
                        width="100%",
                    ),
                    style=styles.CARD_STYLE,
                ),
                rx.vstack(
                    # KPI Grid (reusing kpi_card)
                    rx.grid(
                        kpi_card(
                            "Total Revenue",
                            AnalyticsState.total_revenue_display,
                            AnalyticsState.revenue_change_label,
                            "banknote",
                            styles.OK,
                            styles.OK_TINT,
                        ),
                        kpi_card(
                            "Orders",
                            AnalyticsState.orders_count,
                            AnalyticsState.orders_change_label,
                            "receipt-text",
                            styles.BRAND,
                            styles.TINT,
                        ),
                        kpi_card(
                            "Average Order Value",
                            AnalyticsState.avg_order_value_display,
                            AnalyticsState.aov_change_label,
                            "trending-up",
                            styles.INFO,
                            styles.INFO_TINT,
                        ),
                        kpi_card(
                            "Items Sold",
                            AnalyticsState.items_sold,
                            AnalyticsState.items_change_label,
                            "package-check",
                            styles.BRAND,
                            styles.TINT,
                        ),
                        columns=rx.breakpoints(initial="1", sm="2", lg="4"),
                        spacing="4",
                        width="100%",
                    ),
                    # Revenue Per Day Chart
                    rx.box(
                        rx.vstack(
                            rx.text(
                                "Revenue Per Day (₱)",
                                font_size="16px",
                                font_weight="700",
                                color=styles.INK,
                            ),
                            rx.cond(
                                AnalyticsState.daily_revenue_chart.length() > 0,
                                rx.recharts.area_chart(
                                    rx.recharts.area(
                                        data_key="revenue",
                                        stroke=styles.BRAND,
                                        fill=styles.TINT,
                                        type_="monotone",
                                    ),
                                    rx.recharts.x_axis(data_key="date"),
                                    rx.recharts.y_axis(),
                                    rx.recharts.cartesian_grid(stroke_dasharray="3 3"),
                                    rx.recharts.tooltip(),
                                    data=AnalyticsState.daily_revenue_chart,
                                    width="100%",
                                    height=260,
                                ),
                                _empty_chart_state("No completed orders in this date range."),
                            ),
                            spacing="3",
                            width="100%",
                        ),
                        style=styles.CARD_STYLE,
                        width="100%",
                    ),
                    # Two-column Charts: Top 5 Products + Revenue by Category
                    rx.grid(
                        rx.box(
                            rx.vstack(
                                rx.text(
                                    "Top 5 Products by Units Sold",
                                    font_size="16px",
                                    font_weight="700",
                                    color=styles.INK,
                                ),
                                rx.cond(
                                    AnalyticsState.top_products_chart.length() > 0,
                                    rx.recharts.bar_chart(
                                        rx.recharts.bar(
                                            data_key="units",
                                            fill=styles.BRAND,
                                            radius=[6, 6, 0, 0],
                                        ),
                                        rx.recharts.x_axis(data_key="product"),
                                        rx.recharts.y_axis(),
                                        rx.recharts.cartesian_grid(stroke_dasharray="3 3"),
                                        rx.recharts.tooltip(),
                                        data=AnalyticsState.top_products_chart,
                                        width="100%",
                                        height=250,
                                    ),
                                    _empty_chart_state("No product sales recorded in this period."),
                                ),
                                spacing="3",
                                width="100%",
                            ),
                            style=styles.CARD_STYLE,
                        ),
                        rx.box(
                            rx.vstack(
                                rx.text(
                                    "Revenue by Category (₱)",
                                    font_size="16px",
                                    font_weight="700",
                                    color=styles.INK,
                                ),
                                rx.cond(
                                    AnalyticsState.category_revenue_chart.length() > 0,
                                    rx.recharts.bar_chart(
                                        rx.recharts.bar(
                                            data_key="revenue",
                                            fill=styles.OK,
                                            radius=[6, 6, 0, 0],
                                        ),
                                        rx.recharts.x_axis(data_key="category"),
                                        rx.recharts.y_axis(),
                                        rx.recharts.cartesian_grid(stroke_dasharray="3 3"),
                                        rx.recharts.tooltip(),
                                        data=AnalyticsState.category_revenue_chart,
                                        width="100%",
                                        height=250,
                                    ),
                                    _empty_chart_state("No category revenue in this period."),
                                ),
                                spacing="3",
                                width="100%",
                            ),
                            style=styles.CARD_STYLE,
                        ),
                        columns=rx.breakpoints(initial="1", lg="2"),
                        spacing="4",
                        width="100%",
                    ),
                    # Tables: Best Sellers + Top 5 Customers
                    rx.grid(
                        rx.box(
                            rx.vstack(
                                rx.hstack(
                                    rx.text("Best Sellers", font_size="16px", font_weight="700", color=styles.INK),
                                    rx.button(
                                        rx.hstack(
                                            rx.icon(tag="download", size=13),
                                            rx.text("CSV", font_size="12px"),
                                            spacing="1",
                                            align="center",
                                        ),
                                        on_click=AnalyticsState.download_sales_csv,
                                        style=styles.SECONDARY_BUTTON_STYLE,
                                        padding="5px 10px",
                                    ),
                                    justify="between",
                                    align="center",
                                    width="100%",
                                ),
                                rx.cond(
                                    AnalyticsState.best_sellers.length() > 0,
                                    rx.box(
                                        rx.table.root(
                                            rx.table.header(
                                                rx.table.row(
                                                    rx.table.column_header_cell("Product"),
                                                    rx.table.column_header_cell("Units"),
                                                    rx.table.column_header_cell("Revenue"),
                                                )
                                            ),
                                            rx.table.body(
                                                rx.foreach(AnalyticsState.best_sellers, _best_seller_row)
                                            ),
                                            width="100%",
                                            variant="surface",
                                        ),
                                        overflow_x="auto",
                                        width="100%",
                                    ),
                                    _empty_chart_state("No product sales in this period."),
                                ),
                                spacing="3",
                                width="100%",
                            ),
                            style=styles.CARD_STYLE,
                        ),
                        rx.box(
                            rx.vstack(
                                rx.text(
                                    "Top 5 Customers by Spend",
                                    font_size="16px",
                                    font_weight="700",
                                    color=styles.INK,
                                ),
                                rx.cond(
                                    AnalyticsState.top_customers.length() > 0,
                                    rx.box(
                                        rx.table.root(
                                            rx.table.header(
                                                rx.table.row(
                                                    rx.table.column_header_cell("Customer"),
                                                    rx.table.column_header_cell("Orders"),
                                                    rx.table.column_header_cell("Total Spend"),
                                                )
                                            ),
                                            rx.table.body(
                                                rx.foreach(AnalyticsState.top_customers, _top_customer_row)
                                            ),
                                            width="100%",
                                            variant="surface",
                                        ),
                                        overflow_x="auto",
                                        width="100%",
                                    ),
                                    _empty_chart_state("No customer orders in this period."),
                                ),
                                spacing="3",
                                width="100%",
                            ),
                            style=styles.CARD_STYLE,
                        ),
                        columns=rx.breakpoints(initial="1", lg="2"),
                        spacing="4",
                        width="100%",
                    ),
                    # Zero Sales Products Table
                    rx.box(
                        rx.vstack(
                            rx.text(
                                "Products with Zero Sales",
                                font_size="16px",
                                font_weight="700",
                                color=styles.INK,
                            ),
                            rx.cond(
                                AnalyticsState.zero_sales_products.length() > 0,
                                rx.box(
                                    rx.table.root(
                                        rx.table.header(
                                            rx.table.row(
                                                rx.table.column_header_cell("Product"),
                                                rx.table.column_header_cell("Category"),
                                                rx.table.column_header_cell("Revenue"),
                                            )
                                        ),
                                        rx.table.body(
                                            rx.foreach(AnalyticsState.zero_sales_products, _zero_sales_row)
                                        ),
                                        width="100%",
                                        variant="surface",
                                    ),
                                    overflow_x="auto",
                                    width="100%",
                                ),
                                rx.center(
                                    rx.text(
                                        "Every active product recorded at least one sale in this period.",
                                        font_size="13px",
                                        color=styles.OK,
                                    ),
                                    padding="24px",
                                    width="100%",
                                ),
                            ),
                            spacing="3",
                            width="100%",
                        ),
                        style=styles.CARD_STYLE,
                        width="100%",
                    ),
                    spacing="4",
                    width="100%",
                ),
            ),
            header_action=header_actions,
        ),
        on_mount=AnalyticsState.load_analytics_data,
    )
