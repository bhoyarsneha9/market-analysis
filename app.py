"""
Marketing Campaign Performance Dashboard
=========================================
A Dash + Plotly rebuild of the original Streamlit app.

Two pages:
  /            Overview  - KPIs, filters, 2D charts, data table
  /3d-gallery  3D Gallery - all 3D visualizations from the notebook,
               browsable via tab buttons, sharing their own filter set.

Run locally:
    pip install -r requirements.txt
    python app.py
Then open http://127.0.0.1:8050
"""

import os
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from dash import Dash, dcc, html, Input, Output, State, ALL, ctx, dash_table
from dash.exceptions import PreventUpdate

# ----------------------------------------------------------------------
# Config
# ----------------------------------------------------------------------
CSV_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "45_cleaned.csv")

TEAL = "#33C9B0"
BLUE = "#5B9BFF"
CORAL = "#FF8A5B"
AMBER = "#F2C94C"
VIOLET = "#B18CFF"
GRID_COLOR = "#1E2731"
TEXT_MUTED = "#8B96A3"
TEXT_PRIMARY = "#EDF1F5"
PANEL_BG = "#10161D"

DISCRETE_SEQUENCE = [TEAL, BLUE, CORAL, AMBER, VIOLET, "#4DD0E1"]
CONTINUOUS_SCALE = [BLUE, TEAL, AMBER, CORAL]
PLOTLY_TEMPLATE = "plotly_dark"


def style_fig(fig, height=360, legend=True):
    """Apply consistent dark-theme styling to a 2D figure."""
    fig.update_layout(
        template=PLOTLY_TEMPLATE,
        paper_bgcolor=PANEL_BG,
        plot_bgcolor=PANEL_BG,
        font=dict(family="Inter, sans-serif", color=TEXT_PRIMARY, size=12),
        title=dict(font=dict(family="Space Grotesk, sans-serif", size=14, color=TEXT_PRIMARY)),
        margin=dict(l=40, r=20, t=50, b=40),
        height=height,
        showlegend=legend,
        legend=dict(bgcolor="rgba(0,0,0,0)", font=dict(size=11)),
        hoverlabel=dict(bgcolor="#1A222B", font_family="Inter, sans-serif"),
    )
    fig.update_xaxes(gridcolor=GRID_COLOR, zerolinecolor=GRID_COLOR)
    fig.update_yaxes(gridcolor=GRID_COLOR, zerolinecolor=GRID_COLOR)
    return fig


def style_fig_3d(fig, height=620):
    """Apply consistent dark-theme styling to a 3D figure."""
    fig.update_layout(
        template=PLOTLY_TEMPLATE,
        paper_bgcolor=PANEL_BG,
        font=dict(family="Inter, sans-serif", color=TEXT_PRIMARY, size=12),
        title=dict(font=dict(family="Space Grotesk, sans-serif", size=15, color=TEXT_PRIMARY)),
        margin=dict(l=0, r=0, t=55, b=0),
        height=height,
        legend=dict(bgcolor="rgba(0,0,0,0)", font=dict(size=11)),
        hoverlabel=dict(bgcolor="#1A222B", font_family="Inter, sans-serif"),
        scene=dict(
            xaxis=dict(backgroundcolor=PANEL_BG, gridcolor=GRID_COLOR, color=TEXT_MUTED),
            yaxis=dict(backgroundcolor=PANEL_BG, gridcolor=GRID_COLOR, color=TEXT_MUTED),
            zaxis=dict(backgroundcolor=PANEL_BG, gridcolor=GRID_COLOR, color=TEXT_MUTED),
        ),
    )
    return fig


def empty_fig_2d():
    return style_fig(go.Figure())


def empty_fig_3d(msg="No data for the selected filters"):
    fig = go.Figure()
    fig.update_layout(title=msg)
    return style_fig_3d(fig)


# ----------------------------------------------------------------------
# Data load (once, at startup)
# ----------------------------------------------------------------------
df = pd.read_csv(CSV_PATH)
df["Date"] = pd.to_datetime(df["Date"], errors="coerce")

FILTER_COLUMNS = {
    "company": "Company",
    "campaign": "Campaign_Type",
    "channel": "Channel_Used",
    "location": "Location",
}

FILTER_OPTIONS = {
    key: sorted(df[col].dropna().unique().tolist())
    for key, col in FILTER_COLUMNS.items()
}


def apply_filters(company, campaign, channel, location):
    company = company or []
    campaign = campaign or []
    channel = channel or []
    location = location or []
    return df[
        df["Company"].isin(company)
        & df["Campaign_Type"].isin(campaign)
        & df["Channel_Used"].isin(channel)
        & df["Location"].isin(location)
    ]


# ----------------------------------------------------------------------
# 3D Gallery definitions (pulled straight from the notebook)
# ----------------------------------------------------------------------
GALLERY_VIZ = {
    "intel": {
        "label": "Marketing Intelligence",
        "icon": "🧬",
        "description": "Acquisition cost vs. ROI vs. engagement rate. Bubble size is click volume, "
                        "color is conversion rate — spot the campaigns that are cheap, high-ROI, "
                        "and still converting well.",
    },
    "flow": {
        "label": "Performance Flow",
        "icon": "🌊",
        "description": "A 3D path through acquisition cost, ROI and engagement rate, colored by "
                        "campaign type, ordered by spend — shows how performance drifts as cost rises.",
    },
    "bubble": {
        "label": "Bubble Intelligence",
        "icon": "🫧",
        "description": "Clicks vs. impressions vs. ROI, bubble size mapped to conversion rate — "
                        "see which campaign types turn reach into real results.",
    },
}


def build_gallery_figure(key, fdf):
    if fdf.empty:
        return empty_fig_3d()

    if key == "intel":
        sample = fdf.sample(n=min(len(fdf), 3000), random_state=42)
        fig = px.scatter_3d(
            sample, x="Acquisition_Cost", y="ROI", z="Engagement Rate",
            color="Conversion_Rate", size="Clicks",
            hover_data=["Campaign_Type", "Channel_Used", "Customer_Segment"],
            color_continuous_scale=CONTINUOUS_SCALE,
            title="Interactive 3D Marketing Intelligence",
        )
    elif key == "flow":
        sample = fdf.sample(n=min(len(fdf), 2000), random_state=42).sort_values("Acquisition_Cost")
        fig = px.line_3d(
            sample, x="Acquisition_Cost", y="ROI", z="Engagement Rate",
            color="Campaign_Type", color_discrete_sequence=DISCRETE_SEQUENCE,
            title="3D Campaign Performance Flow",
        )
    else:  # bubble
        sample = fdf.sample(n=min(len(fdf), 3000), random_state=42)
        fig = px.scatter_3d(
            sample, x="Clicks", y="Impressions", z="ROI",
            color="Campaign_Type", size="Conversion_Rate", hover_name="Channel_Used",
            color_discrete_sequence=DISCRETE_SEQUENCE,
            title="3D Bubble Campaign Intelligence",
        )

    return style_fig_3d(fig)


# ----------------------------------------------------------------------
# App
# ----------------------------------------------------------------------
app = Dash(__name__, title="Marketing Campaign Dashboard", suppress_callback_exceptions=True)
server = app.server


def make_dropdown(id_, label, options):
    return html.Div(
        [
            html.Div(label, className="filter-label"),
            dcc.Dropdown(
                id=id_,
                options=[{"label": o, "value": o} for o in options],
                value=options,
                multi=True,
                placeholder=f"Select {label.lower()}...",
                style={"fontSize": "13px"},
            ),
        ]
    )


def build_sidebar(active, prefix):
    """active: 'overview' | 'gallery'.  prefix: id prefix for the filter set ('' or 'g-')."""
    nav = html.Div(
        [
            dcc.Link(
                [html.Span("📊"), html.Span("Overview")],
                href="/", className="nav-pill active" if active == "overview" else "nav-pill",
            ),
            dcc.Link(
                [html.Span("🧊"), html.Span("3D Gallery")],
                href="/3d-gallery", className="nav-pill active" if active == "gallery" else "nav-pill",
            ),
        ],
        className="nav-pills",
    )

    filters = html.Div(
        [
            make_dropdown(f"{prefix}filter-company", "Company", FILTER_OPTIONS["company"]),
            make_dropdown(f"{prefix}filter-campaign", "Campaign Type", FILTER_OPTIONS["campaign"]),
            make_dropdown(f"{prefix}filter-channel", "Channel", FILTER_OPTIONS["channel"]),
            make_dropdown(f"{prefix}filter-location", "Location", FILTER_OPTIONS["location"]),
        ]
    )

    return [
        html.Div(
            [html.Div(className="sidebar-brand-mark"), html.Div("CAMPAIGN OS", className="sidebar-brand-text")],
            className="sidebar-brand",
        ),
        html.Div("Marketing intelligence, filtered live", className="sidebar-sub"),
        nav,
        html.Div(className="sidebar-divider"),
        html.Div(
            [filters, html.Button("Reset filters", id=f"{prefix}reset-btn", className="reset-btn")],
            className="sidebar-filters-block",
        ),
    ]


def kpi_card(label, value_id, variant=""):
    return html.Div(
        [
            html.Div(label, className="kpi-label"),
            html.Div(id=value_id, className="kpi-value"),
        ],
        className=f"kpi-card {variant}".strip(),
    )


kpi_grid = html.Div(
    [
        kpi_card("Total Campaigns", "kpi-campaigns"),
        kpi_card("Total Clicks", "kpi-clicks"),
        kpi_card("Total Impressions", "kpi-impressions", "alt"),
        kpi_card("Average ROI", "kpi-roi", "alt"),
        kpi_card("Avg Conversion Rate", "kpi-conversion", "warn"),
        kpi_card("Avg Engagement", "kpi-engagement", "warn"),
    ],
    className="kpi-grid",
)


def chart_card(graph_id):
    return html.Div(dcc.Graph(id=graph_id, config={"displayModeBar": False}), className="chart-card")


def insight_card(icon, label, value_id):
    return html.Div(
        [
            html.Div(icon, className="insight-icon"),
            html.Div(
                [
                    html.Div(label, className="insight-label"),
                    html.Div(id=value_id, className="insight-value"),
                ]
            ),
        ],
        className="insight-card",
    )


# ----------------------------------------------------------------------
# Page layouts
# ----------------------------------------------------------------------
def overview_page():
    return html.Div(
        [
            html.Div(
                [
                    html.H1("Marketing Campaign Performance Dashboard", className="page-title"),
                    html.Div(
                        "Analyze campaign performance across companies, channels and audiences.",
                        className="page-subtitle",
                    ),
                ],
                className="header-row",
            ),
            html.Div(className="pulse-bar"),

            html.Div("Key Performance Indicators", className="section-title"),
            kpi_grid,

            html.Div(id="empty-state-wrapper"),

            html.Div(
                id="charts-wrapper",
                children=[
                    html.Div([html.Span("Campaign Performance"), html.Span("overview", className="tag")], className="section-title"),
                    html.Div([chart_card("chart-roi-by-type"), chart_card("chart-channel-pie")], className="chart-grid-2"),

                    html.Div([html.Span("Marketing Analysis"), html.Span("distribution", className="tag")], className="section-title"),
                    html.Div([chart_card("chart-clicks-by-location"), chart_card("chart-roi-hist")], className="chart-grid-2"),
                    html.Div([chart_card("chart-clicks-vs-conversion"), chart_card("chart-roi-box")], className="chart-grid-2"),

                    html.Div([html.Span("Customer Insights"), html.Span("segments", className="tag")], className="section-title"),
                    html.Div([chart_card("chart-engagement-segment"), chart_card("chart-top-companies")], className="chart-grid-2"),
                    html.Div([chart_card("chart-cost-by-type"), chart_card("chart-conversion-by-audience")], className="chart-grid-2"),

                    html.Div([html.Span("Time Series"), html.Span("trend", className="tag")], className="section-title"),
                    html.Div(chart_card("chart-monthly-trend"), className="chart-grid-2", style={"gridTemplateColumns": "1fr"}),

                    html.Div([html.Span("Advanced Analytics"), html.Span("3D", className="tag")], className="section-title"),
                    dcc.Link(
                        html.Div(
                            [
                                html.Div("🧊", className="cta-icon"),
                                html.Div(
                                    [
                                        html.Div("Explore the 3D Gallery", className="cta-title"),
                                        html.Div(
                                            "Three interactive 3D views of this data — cost, ROI, engagement, "
                                            "clicks and impressions, all navigable in one place.",
                                            className="cta-sub",
                                        ),
                                    ]
                                ),
                                html.Div("Open →", className="cta-btn"),
                            ],
                            className="cta-card",
                        ),
                        href="/3d-gallery",
                        style={"textDecoration": "none"},
                    ),

                    html.Div("Dashboard Insights", className="section-title"),
                    html.Div(
                        [
                            insight_card("🏆", "Highest ROI Campaign Type", "insight-roi"),
                            insight_card("📢", "Best Converting Channel", "insight-channel"),
                            insight_card("📍", "Top Location by Clicks", "insight-location"),
                        ],
                        className="insight-grid",
                    ),

                    html.Div("Filtered Dataset", className="section-title"),
                    html.Div(
                        [
                            html.Span(id="row-count", className="row-count"),
                            html.Button("⬇ Download CSV", id="download-btn", className="download-btn"),
                            dcc.Download(id="download-data"),
                        ],
                        className="table-toolbar",
                    ),
                    html.Div(id="table-wrapper"),
                ],
            ),
        ]
    )


def gallery_page():
    tabs = html.Div(
        [
            html.Button(
                [html.Span(v["icon"], className="g3d-tab-icon"), html.Span(v["label"])],
                id={"type": "g3d-tab-btn", "index": k},
                n_clicks=0,
                className="g3d-tab-btn active" if k == "intel" else "g3d-tab-btn",
            )
            for k, v in GALLERY_VIZ.items()
        ],
        className="g3d-tabs-row",
    )

    return html.Div(
        [
            html.Div(
                [
                    html.H1("3D Analytics Gallery", className="page-title"),
                    html.Div(
                        "Every 3D visualization from the analysis notebook, in one browsable gallery.",
                        className="page-subtitle",
                    ),
                ],
                className="header-row",
            ),
            html.Div(className="pulse-bar"),

            dcc.Store(id="g3d-selected", data="intel"),
            tabs,

            html.Div(id="g3d-empty"),

            html.Div(
                dcc.Graph(id="g3d-graph", config={"displayModeBar": True}, style={"height": "640px"}),
                className="gallery-chart-card",
            ),

            html.Div(
                [
                    html.Div(id="g3d-description", className="gallery-description"),
                    html.Span(id="g3d-row-count", className="row-count"),
                ],
                className="gallery-meta-row",
            ),
        ]
    )


# ----------------------------------------------------------------------
# Root layout + routing
# ----------------------------------------------------------------------
app.layout = html.Div(
    [
        dcc.Location(id="url", refresh=False),
        dcc.Store(id="sidebar-collapsed", data=False),
        html.Div(
            [
                html.Div(
                    html.Button("‹", id="sidebar-toggle-btn", className="sidebar-toggle-btn", title="Collapse sidebar"),
                    className="sidebar-toggle-row",
                ),
                html.Div(id="sidebar-content"),
            ],
            id="sidebar-outer",
            className="sidebar",
        ),
        html.Div(id="page-content", className="main-content"),
    ],
    className="app-shell",
)


@app.callback(
    Output("sidebar-content", "children"),
    Output("page-content", "children"),
    Input("url", "pathname"),
)
def route(pathname):
    if pathname == "/3d-gallery":
        return build_sidebar("gallery", "g-"), gallery_page()
    return build_sidebar("overview", ""), overview_page()


@app.callback(
    Output("sidebar-collapsed", "data"),
    Input("sidebar-toggle-btn", "n_clicks"),
    State("sidebar-collapsed", "data"),
    prevent_initial_call=True,
)
def toggle_sidebar(_, collapsed):
    return not collapsed


@app.callback(
    Output("sidebar-outer", "className"),
    Output("sidebar-toggle-btn", "children"),
    Input("sidebar-collapsed", "data"),
)
def apply_sidebar_collapse(collapsed):
    if collapsed:
        return "sidebar collapsed", "›"
    return "sidebar", "‹"


# ----------------------------------------------------------------------
# Reset filters (overview + gallery, separately)
# ----------------------------------------------------------------------
@app.callback(
    Output("filter-company", "value"),
    Output("filter-campaign", "value"),
    Output("filter-channel", "value"),
    Output("filter-location", "value"),
    Input("reset-btn", "n_clicks"),
    prevent_initial_call=True,
)
def reset_filters_overview(_):
    return (
        FILTER_OPTIONS["company"], FILTER_OPTIONS["campaign"],
        FILTER_OPTIONS["channel"], FILTER_OPTIONS["location"],
    )


@app.callback(
    Output("g-filter-company", "value"),
    Output("g-filter-campaign", "value"),
    Output("g-filter-channel", "value"),
    Output("g-filter-location", "value"),
    Input("g-reset-btn", "n_clicks"),
    prevent_initial_call=True,
)
def reset_filters_gallery(_):
    return (
        FILTER_OPTIONS["company"], FILTER_OPTIONS["campaign"],
        FILTER_OPTIONS["channel"], FILTER_OPTIONS["location"],
    )


# ----------------------------------------------------------------------
# Overview page: main filter -> everything callback
# ----------------------------------------------------------------------
@app.callback(
    Output("kpi-campaigns", "children"),
    Output("kpi-clicks", "children"),
    Output("kpi-impressions", "children"),
    Output("kpi-roi", "children"),
    Output("kpi-conversion", "children"),
    Output("kpi-engagement", "children"),
    Output("charts-wrapper", "style"),
    Output("empty-state-wrapper", "children"),
    Output("chart-roi-by-type", "figure"),
    Output("chart-channel-pie", "figure"),
    Output("chart-clicks-by-location", "figure"),
    Output("chart-roi-hist", "figure"),
    Output("chart-clicks-vs-conversion", "figure"),
    Output("chart-roi-box", "figure"),
    Output("chart-engagement-segment", "figure"),
    Output("chart-top-companies", "figure"),
    Output("chart-cost-by-type", "figure"),
    Output("chart-conversion-by-audience", "figure"),
    Output("chart-monthly-trend", "figure"),
    Output("insight-roi", "children"),
    Output("insight-channel", "children"),
    Output("insight-location", "children"),
    Output("row-count", "children"),
    Output("table-wrapper", "children"),
    Input("filter-company", "value"),
    Input("filter-campaign", "value"),
    Input("filter-channel", "value"),
    Input("filter-location", "value"),
)
def update_dashboard(company, campaign, channel, location):
    fdf = apply_filters(company, campaign, channel, location)

    if fdf.empty:
        empty_msg = html.Div(
            "No data available for the selected filters. Try widening your selection.",
            className="empty-state",
        )
        blank = ("—",) * 6
        return (
            *blank,
            {"display": "none"},
            empty_msg,
            *([empty_fig_2d()] * 11),
            "—", "—", "—",
            "0 rows",
            None,
        )

    # ---- KPIs ----
    kpi_campaigns = f"{fdf['Campaign_ID'].nunique():,}"
    kpi_clicks = f"{fdf['Clicks'].sum():,}"
    kpi_impressions = f"{fdf['Impressions'].sum():,}"
    kpi_roi = f"{fdf['ROI'].mean():.2f}"
    kpi_conversion = f"{fdf['Conversion_Rate'].mean():.2%}"
    kpi_engagement = f"{fdf['Engagement_Score'].mean():.2f}"

    # ---- Campaign Performance ----
    roi_by_type = fdf.groupby("Campaign_Type", as_index=False)["ROI"].mean()
    fig_roi_type = style_fig(px.bar(
        roi_by_type, x="Campaign_Type", y="ROI", color="Campaign_Type",
        title="Average ROI by Campaign Type", color_discrete_sequence=DISCRETE_SEQUENCE,
    ), legend=False)

    fig_channel_pie = style_fig(px.pie(
        fdf, names="Channel_Used", title="Campaign Distribution by Channel",
        color_discrete_sequence=DISCRETE_SEQUENCE, hole=0.45,
    ))

    # ---- Marketing Analysis ----
    clicks_by_loc = fdf.groupby("Location", as_index=False)["Clicks"].sum()
    fig_clicks_loc = style_fig(px.bar(
        clicks_by_loc, x="Location", y="Clicks", color="Location",
        title="Total Clicks by Location", color_discrete_sequence=DISCRETE_SEQUENCE,
    ), legend=False)

    fig_roi_hist = style_fig(px.histogram(
        fdf, x="ROI", nbins=20, title="ROI Distribution", color_discrete_sequence=[TEAL],
    ), legend=False)

    scatter_sample = fdf.sample(n=min(len(fdf), 4000), random_state=42)
    fig_scatter = style_fig(px.scatter(
        scatter_sample, x="Clicks", y="Conversion_Rate", color="Campaign_Type",
        size="Engagement_Score", hover_name="Company",
        title="Clicks vs Conversion Rate", color_discrete_sequence=DISCRETE_SEQUENCE,
    ))

    fig_box = style_fig(px.box(
        fdf, x="Campaign_Type", y="ROI", color="Campaign_Type",
        title="ROI Distribution by Campaign Type", color_discrete_sequence=DISCRETE_SEQUENCE,
    ), legend=False)

    # ---- Customer Insights ----
    engagement_seg = fdf.groupby("Customer_Segment", as_index=False)["Engagement_Score"].mean()
    fig_engagement = style_fig(px.bar(
        engagement_seg, x="Customer_Segment", y="Engagement_Score", color="Customer_Segment",
        title="Average Engagement Score by Customer Segment", color_discrete_sequence=DISCRETE_SEQUENCE,
    ), legend=False)

    top_companies = (
        fdf.groupby("Company", as_index=False)["Impressions"].sum()
        .sort_values("Impressions", ascending=False).head(10)
    )
    fig_top_companies = style_fig(px.bar(
        top_companies, x="Company", y="Impressions", color="Company",
        title="Top Companies by Impressions", color_discrete_sequence=DISCRETE_SEQUENCE,
    ), legend=False)

    cost_by_type = fdf.groupby("Campaign_Type", as_index=False)["Acquisition_Cost"].mean()
    fig_cost = style_fig(px.bar(
        cost_by_type, x="Campaign_Type", y="Acquisition_Cost", color="Campaign_Type",
        title="Average Acquisition Cost by Campaign Type", color_discrete_sequence=DISCRETE_SEQUENCE,
    ), legend=False)

    conv_by_audience = fdf.groupby("Target_Audience", as_index=False)["Conversion_Rate"].mean()
    fig_conv_audience = style_fig(px.bar(
        conv_by_audience, x="Target_Audience", y="Conversion_Rate", color="Target_Audience",
        title="Average Conversion Rate by Target Audience", color_discrete_sequence=DISCRETE_SEQUENCE,
    ), legend=False)

    # ---- Time Series ----
    if fdf["Date"].notna().any():
        monthly = fdf.groupby(fdf["Date"].dt.to_period("M")).agg(ROI=("ROI", "mean")).reset_index()
        monthly["Date"] = monthly["Date"].astype(str)
        fig_monthly = px.line(
            monthly, x="Date", y="ROI", markers=True, title="Monthly Average ROI Trend",
            color_discrete_sequence=[TEAL],
        )
    else:
        fig_monthly = go.Figure()
        fig_monthly.update_layout(title="Monthly Average ROI Trend — no valid dates")
    fig_monthly = style_fig(fig_monthly, legend=False)

    # ---- Insights ----
    insight_roi = fdf.groupby("Campaign_Type")["ROI"].mean().idxmax()
    insight_channel = fdf.groupby("Channel_Used")["Conversion_Rate"].mean().idxmax()
    insight_location = fdf.groupby("Location")["Clicks"].sum().idxmax()

    # ---- Table ----
    row_count_text = f"{len(fdf):,} rows"
    table_cols = [c for c in fdf.columns if c not in
                  ["Average Conversion Rate", "Engagement Rate", "Total Acquisition Cost",
                   "Cost Per Click (CPC)", "Cost Per Acquisition", "Total Conversions"]]
    table_df = fdf[table_cols].copy()
    table_df["Date"] = table_df["Date"].dt.strftime("%Y-%m-%d")
    table = dash_table.DataTable(
        data=table_df.head(500).to_dict("records"),
        columns=[{"name": c, "id": c} for c in table_cols],
        page_size=12,
        style_table={"overflowX": "auto"},
        style_header={
            "backgroundColor": "#171F28", "color": TEXT_MUTED, "fontWeight": "600",
            "fontSize": "11px", "textTransform": "uppercase", "border": "1px solid #232C37",
            "fontFamily": "Inter, sans-serif",
        },
        style_cell={
            "backgroundColor": PANEL_BG, "color": TEXT_PRIMARY, "border": "1px solid #1B232C",
            "fontSize": "12px", "fontFamily": "Inter, sans-serif", "padding": "8px 10px",
        },
        style_data_conditional=[{"if": {"row_index": "odd"}, "backgroundColor": "#131A22"}],
    )

    return (
        kpi_campaigns, kpi_clicks, kpi_impressions, kpi_roi, kpi_conversion, kpi_engagement,
        {"display": "block"},
        None,
        fig_roi_type, fig_channel_pie,
        fig_clicks_loc, fig_roi_hist,
        fig_scatter, fig_box,
        fig_engagement, fig_top_companies,
        fig_cost, fig_conv_audience,
        fig_monthly,
        insight_roi, insight_channel, insight_location,
        row_count_text,
        table,
    )


@app.callback(
    Output("download-data", "data"),
    Input("download-btn", "n_clicks"),
    State("filter-company", "value"),
    State("filter-campaign", "value"),
    State("filter-channel", "value"),
    State("filter-location", "value"),
    prevent_initial_call=True,
)
def download_filtered(n_clicks, company, campaign, channel, location):
    fdf = apply_filters(company, campaign, channel, location)
    return dcc.send_data_frame(fdf.to_csv, "filtered_campaign_data.csv", index=False)


# ----------------------------------------------------------------------
# Gallery page: tab selection + filters -> figure
# ----------------------------------------------------------------------
@app.callback(
    Output("g3d-selected", "data"),
    Input({"type": "g3d-tab-btn", "index": ALL}, "n_clicks"),
    prevent_initial_call=True,
)
def select_gallery_tab(_):
    trig = ctx.triggered_id
    if trig is None:
        raise PreventUpdate
    return trig["index"]


@app.callback(
    Output({"type": "g3d-tab-btn", "index": ALL}, "className"),
    Input("g3d-selected", "data"),
    State({"type": "g3d-tab-btn", "index": ALL}, "id"),
)
def highlight_gallery_tab(selected, ids):
    return ["g3d-tab-btn active" if i["index"] == selected else "g3d-tab-btn" for i in ids]


@app.callback(
    Output("g3d-graph", "figure"),
    Output("g3d-description", "children"),
    Output("g3d-row-count", "children"),
    Output("g3d-empty", "children"),
    Input("g3d-selected", "data"),
    Input("g-filter-company", "value"),
    Input("g-filter-campaign", "value"),
    Input("g-filter-channel", "value"),
    Input("g-filter-location", "value"),
)
def update_gallery(selected, company, campaign, channel, location):
    fdf = apply_filters(company, campaign, channel, location)
    viz = GALLERY_VIZ.get(selected, GALLERY_VIZ["intel"])

    if fdf.empty:
        empty_msg = html.Div(
            "No data available for the selected filters. Try widening your selection.",
            className="empty-state",
        )
        return empty_fig_3d(), viz["description"], "0 rows", empty_msg

    fig = build_gallery_figure(selected, fdf)
    return fig, viz["description"], f"{len(fdf):,} rows", None


if __name__ == "__main__":
    app.run(debug=True)
