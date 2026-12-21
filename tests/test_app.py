from __future__ import annotations

from app import app


def test_app_layout_contains_dashboard_ids():
    layout = app.layout.to_plotly_json()
    serialized = repr(layout)

    for component_id in (
        "date-range",
        "account-filter",
        "category-filter",
        "currency-filter",
        "kpi-income",
        "time-series-chart",
        "category-chart",
        "account-chart",
        "transaction-table",
    ):
        assert component_id in serialized


def test_app_registers_dashboard_callback():
    assert any(
        "kpi-income.children" in callback_key
        for callback_key in app.callback_map
    )
