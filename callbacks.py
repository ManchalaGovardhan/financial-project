from __future__ import annotations

from dash import Dash, Input, Output
import pandas as pd
import plotly.graph_objects as go

from components import COLORS, empty_figure
from data import (
    build_account_summary,
    build_category_summary,
    build_time_series,
    calculate_kpis,
    filter_financial_data,
)


def _currency(value: float) -> str:
    return f"${value:,.0f}"


def _base_layout(title: str) -> dict:
    return {
        "height": 330,
        "margin": {"l": 48, "r": 18, "t": 22, "b": 42},
        "paper_bgcolor": "rgba(0,0,0,0)",
        "plot_bgcolor": "rgba(0,0,0,0)",
        "font": {"family": "IBM Plex Sans, sans-serif", "color": COLORS["muted"]},
        "hoverlabel": {"bgcolor": COLORS["ink"]},
        "xaxis": {"gridcolor": "#EDF1F3", "zeroline": False},
        "yaxis": {"gridcolor": "#EDF1F3", "zeroline": False},
        "legend": {
            "orientation": "h",
            "x": 0,
            "xanchor": "left",
            "y": 1.12,
            "yanchor": "top",
        },
        "title": {"text": title, "font": {"size": 12, "color": COLORS["muted"]}},
    }


def _time_series_figure(data: pd.DataFrame) -> dict:
    series = build_time_series(data)
    if series.empty:
        return empty_figure()

    figure = go.Figure()
    figure.add_trace(
        go.Scatter(
            x=series["date"],
            y=series["income"],
            mode="lines",
            name="Income",
            line={"color": COLORS["income"], "width": 3},
            fill="tozeroy",
            fillcolor="rgba(23,124,102,0.10)",
        )
    )
    figure.add_trace(
        go.Scatter(
            x=series["date"],
            y=series["expenses"],
            mode="lines",
            name="Expenses",
            line={"color": COLORS["expense"], "width": 3},
        )
    )
    figure.update_layout(**_base_layout("Daily cash movement"))
    figure.update_yaxes(tickprefix="$", tickformat="~s")
    return figure


def _category_figure(data: pd.DataFrame) -> dict:
    summary = build_category_summary(data)
    if summary.empty:
        return empty_figure("No category activity to display")

    figure = go.Figure()
    for transaction_type, color in (
        ("income", COLORS["income"]),
        ("expense", COLORS["expense"]),
    ):
        subset = summary[summary["type"] == transaction_type]
        figure.add_trace(
            go.Bar(
                x=subset["category"],
                y=subset["amount"],
                name=transaction_type.title(),
                marker={"color": color},
            )
        )

    figure.update_layout(**_base_layout("Amount by category"))
    figure.update_layout(barmode="group")
    figure.update_yaxes(tickprefix="$", tickformat="~s")
    return figure


def _account_figure(data: pd.DataFrame) -> dict:
    summary = build_account_summary(data)
    if summary.empty:
        return empty_figure("No account activity to display")

    figure = go.Figure(
        go.Bar(
            x=summary["net"],
            y=summary["account"],
            orientation="h",
            marker={
                "color": [
                    COLORS["income"] if value >= 0 else COLORS["expense"]
                    for value in summary["net"]
                ]
            },
        )
    )
    figure.update_layout(**_base_layout("Net cash flow by account"))
    figure.update_xaxes(tickprefix="$", tickformat="~s")
    return figure


def _period_change(
    data: pd.DataFrame,
    start_date: str,
    end_date: str,
    account: str | None,
    category: str | None,
    currency: str | None,
) -> tuple[float, str]:
    if not start_date or not end_date:
        return 0.0, "Select a date range"

    start = pd.to_datetime(start_date)
    end = pd.to_datetime(end_date)
    duration = end - start
    previous_end = start - pd.Timedelta(days=1)
    previous_start = previous_end - duration

    previous = filter_financial_data(
        data,
        previous_start,
        previous_end,
        account=account,
        category=category,
        currency=currency,
    )
    prior_kpis = calculate_kpis(previous)
    current = filter_financial_data(
        data,
        start,
        end,
        account=account,
        category=category,
        currency=currency,
    )
    current_kpis = calculate_kpis(current)

    if prior_kpis["net_cash_flow"] == 0:
        return 0.0, "No prior-period baseline"

    change = (
        (current_kpis["net_cash_flow"] - prior_kpis["net_cash_flow"])
        / abs(prior_kpis["net_cash_flow"])
        * 100
    )
    return change, f"{change:+.1f}% vs previous period"


def register_callbacks(app: Dash, data: pd.DataFrame) -> None:
    @app.callback(
        Output("kpi-income", "children"),
        Output("kpi-income-detail", "children"),
        Output("kpi-expenses", "children"),
        Output("kpi-expenses-detail", "children"),
        Output("kpi-net", "children"),
        Output("kpi-net-detail", "children"),
        Output("kpi-change", "children"),
        Output("kpi-change-detail", "children"),
        Output("time-series-chart", "figure"),
        Output("category-chart", "figure"),
        Output("account-chart", "figure"),
        Output("transaction-table", "data"),
        Input("date-range", "start_date"),
        Input("date-range", "end_date"),
        Input("account-filter", "value"),
        Input("category-filter", "value"),
        Input("currency-filter", "value"),
    )
    def update_dashboard(start_date, end_date, account, category, currency):
        filtered = filter_financial_data(
            data,
            start_date=start_date,
            end_date=end_date,
            account=account,
            category=category,
            currency=currency,
        )
        kpis = calculate_kpis(filtered)
        change, change_detail = _period_change(
            data,
            start_date,
            end_date,
            account,
            category,
            currency,
        )

        table_data = filtered.sort_values("date", ascending=False).copy()
        table_data["date"] = table_data["date"].dt.strftime("%b %d, %Y")
        table_data["amount"] = table_data["amount"].map(_currency)
        table_data = table_data.to_dict("records")

        return (
            _currency(kpis["income"]),
            f"{len(filtered[filtered['type'] == 'income'])} income records",
            _currency(kpis["expenses"]),
            f"{len(filtered[filtered['type'] == 'expense'])} expense records",
            _currency(kpis["net_cash_flow"]),
            "Income minus expenses",
            f"{change:+.1f}%",
            change_detail,
            _time_series_figure(filtered),
            _category_figure(filtered),
            _account_figure(filtered),
            table_data,
        )
