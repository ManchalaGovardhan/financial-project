from __future__ import annotations

import pandas as pd
import pytest

from data import (
    build_account_summary,
    build_category_summary,
    build_time_series,
    calculate_kpis,
    filter_financial_data,
    validate_financial_data,
)


@pytest.fixture
def financial_data() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "date": ["2026-01-03", "2026-01-08", "2026-01-12"],
            "account": ["Operating", "Operating", "Reserve"],
            "category": ["Client Payments", "Rent", "Interest"],
            "type": ["income", "expense", "income"],
            "amount": [1000, 300, 200],
            "currency": ["usd", "USD", "USD"],
        }
    )


def test_validate_normalizes_dates_types_and_currency(financial_data):
    normalized = validate_financial_data(financial_data)

    assert pd.api.types.is_datetime64_any_dtype(normalized["date"])
    assert normalized["currency"].tolist() == ["USD", "USD", "USD"]
    assert normalized["type"].tolist() == ["income", "expense", "income"]


def test_validate_rejects_missing_required_column(financial_data):
    with pytest.raises(ValueError, match="missing required columns"):
        validate_financial_data(financial_data.drop(columns="amount"))


def test_validate_rejects_invalid_transaction_type(financial_data):
    financial_data.loc[0, "type"] = "refund"

    with pytest.raises(ValueError, match="unsupported transaction types"):
        validate_financial_data(financial_data)


def test_calculate_kpis_and_filter(financial_data):
    normalized = validate_financial_data(financial_data)
    filtered = filter_financial_data(normalized, account="Operating")

    assert calculate_kpis(filtered) == {
        "income": 1000.0,
        "expenses": 300.0,
        "net_cash_flow": 700.0,
    }


def test_build_analytics_summaries(financial_data):
    normalized = validate_financial_data(financial_data)

    time_series = build_time_series(normalized)
    category_summary = build_category_summary(normalized)
    account_summary = build_account_summary(normalized)

    assert time_series["income"].sum() == 1200
    assert time_series["expenses"].sum() == 300
    assert category_summary.loc[
        category_summary["category"] == "Rent", "amount"
    ].iloc[0] == 300
    assert account_summary.loc[
        account_summary["account"] == "Operating", "net"
    ].iloc[0] == 700
