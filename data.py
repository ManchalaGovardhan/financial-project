from __future__ import annotations

from pathlib import Path

import pandas as pd


REQUIRED_COLUMNS = {
    "date",
    "account",
    "category",
    "type",
    "amount",
    "currency",
}
VALID_TYPES = {"income", "expense"}
DEFAULT_DATA_PATH = Path(__file__).parent / "data" / "financial_data.csv"


def validate_financial_data(data: pd.DataFrame) -> pd.DataFrame:
    """Validate and normalize a financial DataFrame."""
    missing = REQUIRED_COLUMNS.difference(data.columns)
    if missing:
        raise ValueError(
            "Financial data is missing required columns: " + ", ".join(sorted(missing))
        )

    normalized = data.copy()
    normalized["date"] = pd.to_datetime(normalized["date"], errors="coerce")
    normalized["amount"] = pd.to_numeric(normalized["amount"], errors="coerce")

    for column in ("account", "category", "type", "currency"):
        normalized[column] = normalized[column].astype("string").str.strip()

    normalized["type"] = normalized["type"].str.lower()
    normalized["currency"] = normalized["currency"].str.upper()

    invalid_type = normalized.loc[
        ~normalized["type"].isin(VALID_TYPES), "type"
    ].unique()
    if len(invalid_type):
        raise ValueError(
            "Financial data contains unsupported transaction types: "
            + ", ".join(str(value) for value in invalid_type)
        )

    invalid_rows = normalized[
        normalized[["date", "account", "category", "type", "amount", "currency"]]
        .isna()
        .any(axis=1)
    ]
    if not invalid_rows.empty:
        raise ValueError(
            f"Financial data contains {len(invalid_rows)} row(s) with missing or invalid values"
        )

    normalized["amount"] = normalized["amount"].abs()
    normalized = normalized.sort_values("date").reset_index(drop=True)
    return normalized


def load_financial_data(path: str | Path = DEFAULT_DATA_PATH) -> pd.DataFrame:
    """Load and validate the local financial dataset."""
    data_path = Path(path)
    if not data_path.exists():
        raise FileNotFoundError(f"Financial data file was not found: {data_path}")

    try:
        data = pd.read_csv(data_path)
    except Exception as exc:
        raise ValueError(f"Could not read financial data from {data_path}: {exc}") from exc

    return validate_financial_data(data)


def filter_financial_data(
    data: pd.DataFrame,
    start_date: pd.Timestamp | str | None = None,
    end_date: pd.Timestamp | str | None = None,
    account: str | None = None,
    category: str | None = None,
    currency: str | None = None,
) -> pd.DataFrame:
    """Apply dashboard filters to a validated financial dataset."""
    filtered = data.copy()

    if start_date:
        filtered = filtered[filtered["date"] >= pd.to_datetime(start_date)]
    if end_date:
        filtered = filtered[filtered["date"] <= pd.to_datetime(end_date)]
    if account and account != "All":
        filtered = filtered[filtered["account"] == account]
    if category and category != "All":
        filtered = filtered[filtered["category"] == category]
    if currency and currency != "All":
        filtered = filtered[filtered["currency"] == currency]

    return filtered


def calculate_kpis(data: pd.DataFrame) -> dict[str, float]:
    """Calculate core financial metrics for the selected records."""
    income = data.loc[data["type"] == "income", "amount"].sum()
    expenses = data.loc[data["type"] == "expense", "amount"].sum()
    return {
        "income": float(income),
        "expenses": float(expenses),
        "net_cash_flow": float(income - expenses),
    }


def build_time_series(data: pd.DataFrame) -> pd.DataFrame:
    """Build a daily income-versus-expense time series."""
    if data.empty:
        return pd.DataFrame(columns=["date", "income", "expenses"])

    result = (
        data.assign(
            income=data["amount"].where(data["type"] == "income", 0.0),
            expenses=data["amount"].where(data["type"] == "expense", 0.0),
        )
        .groupby("date", as_index=False)[["income", "expenses"]]
        .sum()
        .sort_values("date")
    )
    result["net"] = result["income"] - result["expenses"]
    return result


def build_category_summary(data: pd.DataFrame) -> pd.DataFrame:
    """Aggregate amounts by category and transaction type."""
    if data.empty:
        return pd.DataFrame(columns=["category", "type", "amount"])

    return (
        data.groupby(["category", "type"], as_index=False)["amount"]
        .sum()
        .sort_values("amount", ascending=False)
    )


def build_account_summary(data: pd.DataFrame) -> pd.DataFrame:
    """Aggregate net cash flow by account."""
    if data.empty:
        return pd.DataFrame(columns=["account", "net"])

    signed = data.assign(
        signed_amount=data["amount"].where(data["type"] == "income", -data["amount"])
    )
    return (
        signed.groupby("account", as_index=False)["signed_amount"]
        .sum()
        .rename(columns={"signed_amount": "net"})
        .sort_values("net", ascending=False)
    )
