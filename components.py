from __future__ import annotations

from dash import dcc, html


COLORS = {
    "ink": "#17202A",
    "muted": "#68737D",
    "income": "#177C66",
    "expense": "#C94F36",
    "net": "#2D5B9A",
    "border": "#DCE2E7",
    "surface": "#FFFFFF",
    "canvas": "#F4F6F7",
}


def kpi_card(title: str, value_id: str, detail_id: str, accent: str) -> html.Div:
    return html.Div(
        className="kpi-card",
        style={
            "borderTop": f"4px solid {accent}",
            "background": COLORS["surface"],
            "padding": "20px",
            "minHeight": "126px",
        },
        children=[
            html.P(title, className="kpi-label"),
            html.H2(id=value_id, className="kpi-value", children="--"),
            html.P(id=detail_id, className="kpi-detail", children="Waiting for data"),
        ],
    )


def chart_panel(title: str, chart_id: str, subtitle: str) -> html.Section:
    return html.Section(
        className="chart-panel",
        children=[
            html.Div(
                className="panel-heading",
                children=[
                    html.H3(title),
                    html.P(subtitle),
                ],
            ),
            dcc.Graph(id=chart_id, className="chart", config={"displayModeBar": False}),
        ],
    )


def empty_figure(message: str = "No transactions match the selected filters") -> dict:
    return {
        "data": [],
        "layout": {
            "autosize": True,
            "height": 330,
            "paper_bgcolor": "rgba(0,0,0,0)",
            "plot_bgcolor": "rgba(0,0,0,0)",
            "font": {"family": "IBM Plex Sans, sans-serif", "color": COLORS["muted"]},
            "xaxis": {"visible": False},
            "yaxis": {"visible": False},
            "annotations": [
                {
                    "text": message,
                    "xref": "paper",
                    "yref": "paper",
                    "x": 0.5,
                    "y": 0.5,
                    "showarrow": False,
                    "font": {"size": 15, "color": COLORS["muted"]},
                }
            ],
            "margin": {"l": 20, "r": 20, "t": 20, "b": 20},
        },
    }
