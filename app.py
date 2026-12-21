from __future__ import annotations

from dash import Dash, dcc, html, dash_table

from callbacks import register_callbacks
from components import COLORS, kpi_card, chart_panel
from data import load_financial_data


DATA = load_financial_data()
MIN_DATE = DATA["date"].min().date()
MAX_DATE = DATA["date"].max().date()
ACCOUNTS = ["All", *sorted(DATA["account"].unique())]
CATEGORIES = ["All", *sorted(DATA["category"].unique())]
CURRENCIES = ["All", *sorted(DATA["currency"].unique())]

app = Dash(__name__, title="Financial Analytics")
server = app.server

app.layout = html.Main(
    className="dashboard",
    children=[
        html.Header(
            className="dashboard-header",
            children=[
                html.Div(
                    children=[
                        html.P("FINANCE OPERATIONS", className="eyebrow"),
                        html.H1("Financial Analytics"),
                        html.P(
                            "Cash flow, category mix, and account performance",
                            className="header-subtitle",
                        ),
                    ]
                ),
                html.Div(
                    className="refresh-note",
                    children=[
                        html.Span(className="status-dot"),
                        html.Span(f"Dataset through {MAX_DATE.strftime('%b %d, %Y')}"),
                    ],
                ),
            ],
        ),
        html.Section(
            className="filter-bar",
            children=[
                html.Div(
                    className="filter-control date-control",
                    children=[
                        html.Label("Date range", htmlFor="date-range"),
                        dcc.DatePickerRange(
                            id="date-range",
                            min_date_allowed=MIN_DATE,
                            max_date_allowed=MAX_DATE,
                            start_date=MIN_DATE,
                            end_date=MAX_DATE,
                            display_format="MMM D, YYYY",
                            clearable=False,
                        ),
                    ],
                ),
                html.Div(
                    className="filter-control",
                    children=[
                        html.Label("Account", htmlFor="account-filter"),
                        dcc.Dropdown(
                            id="account-filter",
                            options=ACCOUNTS,
                            value="All",
                            clearable=False,
                        ),
                    ],
                ),
                html.Div(
                    className="filter-control",
                    children=[
                        html.Label("Category", htmlFor="category-filter"),
                        dcc.Dropdown(
                            id="category-filter",
                            options=CATEGORIES,
                            value="All",
                            clearable=False,
                        ),
                    ],
                ),
                html.Div(
                    className="filter-control",
                    children=[
                        html.Label("Currency", htmlFor="currency-filter"),
                        dcc.Dropdown(
                            id="currency-filter",
                            options=CURRENCIES,
                            value="All",
                            clearable=False,
                        ),
                    ],
                ),
            ],
        ),
        html.Section(
            className="kpi-grid",
            children=[
                kpi_card("Total income", "kpi-income", "kpi-income-detail", COLORS["income"]),
                kpi_card("Total expenses", "kpi-expenses", "kpi-expenses-detail", COLORS["expense"]),
                kpi_card("Net cash flow", "kpi-net", "kpi-net-detail", COLORS["net"]),
                kpi_card("Period change", "kpi-change", "kpi-change-detail", "#D19B2A"),
            ],
        ),
        html.Section(
            className="chart-grid",
            children=[
                chart_panel(
                    "Cash flow trend",
                    "time-series-chart",
                    "Income and expenses across the selected period",
                ),
                chart_panel(
                    "Category mix",
                    "category-chart",
                    "Income and expense amount by category",
                ),
                chart_panel(
                    "Account performance",
                    "account-chart",
                    "Net cash flow by account",
                ),
            ],
        ),
        html.Section(
            className="transactions-panel",
            children=[
                html.Div(
                    className="panel-heading",
                    children=[
                        html.H3("Recent transactions"),
                        html.P("Filtered records, newest first"),
                    ],
                ),
                dash_table.DataTable(
                    id="transaction-table",
                    columns=[
                        {"name": "Date", "id": "date"},
                        {"name": "Account", "id": "account"},
                        {"name": "Category", "id": "category"},
                        {"name": "Type", "id": "type"},
                        {"name": "Amount", "id": "amount"},
                        {"name": "Currency", "id": "currency"},
                    ],
                    data=[],
                    page_size=8,
                    sort_action="native",
                    style_as_list_view=True,
                    style_header={
                        "backgroundColor": "#F4F6F7",
                        "fontWeight": "700",
                        "color": COLORS["ink"],
                        "border": "none",
                        "padding": "12px 16px",
                    },
                    style_cell={
                        "fontFamily": "IBM Plex Sans, sans-serif",
                        "fontSize": "14px",
                        "color": COLORS["ink"],
                        "borderBottom": f"1px solid {COLORS['border']}",
                        "padding": "12px 16px",
                        "textAlign": "left",
                    },
                    style_data_conditional=[
                        {
                            "if": {"filter_query": "{type} contains 'income'"},
                            "color": COLORS["income"],
                        },
                        {
                            "if": {"filter_query": "{type} contains 'expense'"},
                            "color": COLORS["expense"],
                        },
                    ],
                ),
            ],
        ),
        html.Footer(
            className="dashboard-footer",
            children="Local CSV source · Values shown in USD",
        ),
    ],
)

app.index_string = """
<!DOCTYPE html>
<html>
    <head>
        {%metas%}
        <title>{%title%}</title>
        {%favicon%}
        {%css%}
        <style>
            :root {
                --ink: #17202A;
                --muted: #68737D;
                --line: #DCE2E7;
                --canvas: #F4F6F7;
                --surface: #FFFFFF;
            }
            * { box-sizing: border-box; }
            body {
                margin: 0;
                background:
                    linear-gradient(120deg, rgba(45,91,154,0.05), transparent 36%),
                    var(--canvas);
                color: var(--ink);
                font-family: "IBM Plex Sans", "Aptos", sans-serif;
            }
            .dashboard { max-width: 1440px; margin: 0 auto; padding: 32px 38px 24px; }
            .dashboard-header {
                display: flex;
                justify-content: space-between;
                align-items: flex-end;
                gap: 24px;
                padding-bottom: 24px;
            }
            .eyebrow {
                margin: 0 0 8px;
                color: #2D5B9A;
                font-size: 12px;
                font-weight: 700;
                letter-spacing: 0;
            }
            h1 { margin: 0; font-size: clamp(32px, 4vw, 48px); line-height: 1.05; }
            .header-subtitle { margin: 8px 0 0; color: var(--muted); font-size: 16px; }
            .refresh-note {
                display: flex;
                align-items: center;
                gap: 8px;
                color: var(--muted);
                font-size: 13px;
                white-space: nowrap;
            }
            .status-dot { width: 8px; height: 8px; border-radius: 50%; background: #177C66; }
            .filter-bar {
                display: grid;
                grid-template-columns: minmax(260px, 1.6fr) repeat(3, minmax(150px, 1fr));
                gap: 14px;
                padding: 18px;
                background: var(--surface);
                border: 1px solid var(--line);
                border-radius: 8px;
                margin-bottom: 18px;
            }
            .filter-control { display: flex; flex-direction: column; gap: 7px; min-width: 0; }
            .filter-control label { color: var(--muted); font-size: 12px; font-weight: 700; }
            .filter-control .DateRangePickerInput { width: 100%; border-radius: 4px; }
            .filter-control .DateInput { width: 46%; }
            .filter-control .DateInput_input { font-family: inherit; font-size: 14px; }
            .kpi-grid {
                display: grid;
                grid-template-columns: repeat(4, minmax(0, 1fr));
                gap: 14px;
                margin-bottom: 18px;
            }
            .kpi-card { border: 1px solid var(--line); border-radius: 8px; }
            .kpi-label { margin: 0 0 10px; color: var(--muted); font-size: 13px; font-weight: 700; }
            .kpi-value { margin: 0; font-size: clamp(28px, 3vw, 38px); line-height: 1; }
            .kpi-detail { margin: 12px 0 0; color: var(--muted); font-size: 12px; }
            .chart-grid {
                display: grid;
                grid-template-columns: 2fr 1fr;
                gap: 14px;
                margin-bottom: 18px;
            }
            .chart-panel, .transactions-panel {
                background: var(--surface);
                border: 1px solid var(--line);
                border-radius: 8px;
                overflow: hidden;
            }
            .chart-panel:first-child { grid-column: 1 / -1; }
            .panel-heading { padding: 18px 20px 0; }
            .panel-heading h3 { margin: 0; font-size: 18px; }
            .panel-heading p { margin: 5px 0 0; color: var(--muted); font-size: 13px; }
            .chart { min-height: 330px; }
            .transactions-panel { margin-bottom: 18px; }
            .transactions-panel .panel-heading { padding-bottom: 15px; }
            .dashboard-footer { color: var(--muted); font-size: 12px; text-align: right; }
            @media (max-width: 900px) {
                .dashboard { padding: 24px 18px; }
                .filter-bar { grid-template-columns: repeat(2, minmax(0, 1fr)); }
                .date-control { grid-column: 1 / -1; }
                .kpi-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
                .chart-grid { grid-template-columns: 1fr; }
                .chart-panel:first-child { grid-column: auto; }
            }
            @media (max-width: 560px) {
                .dashboard { padding: 18px 12px; }
                .dashboard-header { align-items: flex-start; flex-direction: column; }
                .filter-bar, .kpi-grid { grid-template-columns: 1fr; }
                .date-control { grid-column: auto; }
                .kpi-card { min-height: 112px !important; }
                .filter-control .DateInput { width: 48%; }
                h1 { font-size: 34px; }
            }
        </style>
    </head>
    <body>
        {%app_entry%}
        {%config%}
        {%scripts%}
        {%renderer%}
    </body>
</html>
"""

register_callbacks(app, DATA)


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=8050, debug=False)
