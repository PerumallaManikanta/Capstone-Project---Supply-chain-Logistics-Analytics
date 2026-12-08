import calendar
import os
from pathlib import Path
import re

import matplotlib.pyplot as plt  # pyright: ignore[reportMissingModuleSource]
import pandas as pd  # pyright: ignore[reportMissingImports, reportMissingModuleSource]
import seaborn as sns  # pyright: ignore[reportMissingImports, reportMissingModuleSource]
import streamlit as st  # pyright: ignore[reportMissingImports]
from matplotlib.ticker import FuncFormatter  # pyright: ignore[reportMissingModuleSource]


ROOT_DIR = Path(__file__).resolve().parent
DATA_DIR_CANDIDATES = [
    ROOT_DIR / "Supply chain & Logistics Analytics cleaned datasets",
    ROOT_DIR.parent / "Supply chain & Logistics Analytics cleaned datasets",
]
DATA_DIR = next(
    (path for path in DATA_DIR_CANDIDATES if path.is_dir()),
    DATA_DIR_CANDIDATES[0],
)
DATASETS = {
    "Carriers": "carriers.csv",
    "Customer complaints": "customer_complaints.csv",
    "Inventory": "inventory.csv",
    "Orders": "orders.csv",
    "Products": "products.csv",
    "Shipments": "shipments.csv",
    "Suppliers": "suppliers.csv",
    "Warehouses": "warehouses.csv",
}
MYSQL_TABLES = {
    label: (
        ("customers_complaints", "customer_complaints")
        if label == "Customer complaints"
        else (Path(filename).stem,)
    )
    for label, filename in DATASETS.items()
}

THEMES = {
    "Premium Light": {
        "canvas": "#F3F6FB",
        "surface": "#FFFFFF",
        "ink": "#152A43",
        "body": "#33465E",
        "muted": "#4B5B70",
        "grid": "#E2E8F0",
        "sidebar_start": "#172B4D",
        "sidebar_end": "#203B61",
        "control": "#FFFFFF",
        "control_text": "#152A43",
        "shadow": "rgba(23, 43, 77, 0.06)",
        "chart_colors": [
            "#356AE6",
            "#168C87",
            "#A87312",
            "#C95648",
            "#7056A5",
            "#287A5A",
        ],
    },
    "Midnight Dark": {
        "canvas": "#0B1220",
        "surface": "#121E30",
        "ink": "#F4F7FB",
        "body": "#D4DEEA",
        "muted": "#AAB8C8",
        "grid": "#2B3A50",
        "sidebar_start": "#080F1A",
        "sidebar_end": "#13243A",
        "control": "#1C2A3D",
        "control_text": "#F4F7FB",
        "shadow": "rgba(0, 0, 0, 0.22)",
        "chart_colors": [
            "#78A9FF",
            "#48D6C1",
            "#F2C46D",
            "#FF8A7A",
            "#B39DFF",
            "#65D6A4",
        ],
    },
}
COLORS: dict[str, str] = {}
CHART_COLORS: list[str] = []

st.set_page_config(
    page_title="Supply Chain | Operations Intelligence",
    page_icon="📦",
    layout="wide",
    initial_sidebar_state="expanded",
)

def apply_theme(name):
    theme = THEMES[name]
    palette = theme["chart_colors"]
    COLORS.update(
        {
            "navy": theme["ink"],
            "blue": palette[0],
            "teal": palette[1],
            "gold": palette[2],
            "coral": palette[3],
            "purple": palette[4],
            "green": palette[5],
            "muted": theme["muted"],
            "grid": theme["grid"],
            "white": theme["surface"],
        }
    )
    CHART_COLORS[:] = palette

    sns.set_theme(
        style="whitegrid",
        rc={
            "axes.facecolor": theme["surface"],
            "figure.facecolor": theme["surface"],
            "axes.edgecolor": theme["grid"],
            "axes.titlecolor": theme["ink"],
            "axes.labelcolor": theme["muted"],
            "grid.color": theme["grid"],
            "text.color": theme["ink"],
            "xtick.color": theme["muted"],
            "ytick.color": theme["muted"],
            "legend.labelcolor": theme["ink"],
            "font.family": "DejaVu Sans",
        },
    )
    st.markdown(
        f"""
        <style>
        :root {{
            --ink: {theme["ink"]};
            --body-ink: {theme["body"]};
            --muted: {theme["muted"]};
            --surface: {theme["surface"]};
            --canvas: {theme["canvas"]};
        }}
        [data-testid="stAppViewContainer"] {{
            background: var(--canvas);
            color: var(--body-ink);
        }}
        [data-testid="stHeader"] {{ background: {theme["canvas"]}; }}
        [data-testid="stSidebar"] {{
            background: linear-gradient(
                180deg, {theme["sidebar_start"]} 0%, {theme["sidebar_end"]} 100%
            );
        }}
        [data-testid="stSidebar"] * {{ color: #F8FAFC !important; }}
        [data-testid="stSidebar"] [data-testid="stCaptionContainer"] * {{
            color: #C7D3E2 !important;
        }}
        [data-testid="stSidebar"] [data-testid="stWidgetLabel"] * {{
            color: #E7EDF5 !important;
        }}
        [data-testid="stSidebar"] [data-baseweb="select"] > div {{
            background: {theme["control"]} !important;
            border-color: {theme["grid"]} !important;
        }}
        [data-testid="stSidebar"] [data-baseweb="select"] * {{
            color: {theme["control_text"]} !important;
        }}
        [data-testid="stSidebar"] [data-baseweb="tag"] {{
            background: {theme["control"]} !important;
        }}
        [data-testid="stSidebar"] [data-baseweb="tag"] * {{
            color: {theme["control_text"]} !important;
        }}
        .block-container {{ padding-top: 1.8rem; padding-bottom: 2.5rem; }}
        h1, h2, h3,
        [data-testid="stMarkdownContainer"] h1,
        [data-testid="stMarkdownContainer"] h2,
        [data-testid="stMarkdownContainer"] h3,
        [data-testid="stSubheader"] {{
            color: var(--ink) !important;
            letter-spacing: -0.025em;
        }}
        [data-testid="stMarkdownContainer"] p,
        [data-testid="stCaptionContainer"] p,
        [data-testid="stWidgetLabel"] *,
        [data-testid="stMarkdownContainer"] li {{
            color: var(--body-ink) !important;
        }}
        [data-testid="stCaptionContainer"] p {{ color: var(--muted) !important; }}
        [data-testid="stMetric"] {{
            background: var(--surface);
            border: 1px solid {theme["grid"]};
            border-radius: 14px;
            padding: 18px 20px;
            box-shadow: 0 5px 18px {theme["shadow"]};
        }}
        [data-testid="stMetricLabel"],
        [data-testid="stMetricLabel"] *,
        [data-testid="stMetricDelta"] {{
            color: var(--muted) !important;
        }}
        [data-testid="stMetricValue"],
        [data-testid="stMetricValue"] * {{
            color: var(--ink) !important;
            font-weight: 700;
        }}
        div[data-testid="stDataFrame"] {{
            border: 1px solid {theme["grid"]};
            border-radius: 12px;
            overflow: hidden;
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )


def clean_dataset_frame(frame, label, source):
    original_column_count = len(frame.columns)
    frame = frame.copy()
    frame.columns = [
        re.sub(
            r"\W+",
            "_",
            str(column)
            .replace("\ufeff", "")
            .replace("\ufffd", "")
            .replace("ï»¿", "")
            .strip(),
        )
        .strip("_")
        .lower()
        for column in frame.columns
    ]
    usable_columns = [
        column
        for column in frame.columns
        if column and not column.startswith("unnamed")
    ]
    frame = frame.loc[:, usable_columns]

    for column in frame.select_dtypes(include=["object", "string"]).columns:
        frame[column] = frame[column].astype("string").str.strip()
        frame[column] = frame[column].replace("", pd.NA)

    blank_rows = int(frame.isna().all(axis=1).sum())
    frame = frame.dropna(how="all")
    duplicate_rows = int(frame.duplicated().sum())
    frame = frame.drop_duplicates().reset_index(drop=True)

    invalid_dates = 0
    for column in frame.columns:
        if "date" in column:
            original_values = frame[column]
            parsed_values = pd.to_datetime(original_values, errors="coerce")
            invalid_dates += int(
                (parsed_values.isna() & original_values.notna()).sum()
            )
            frame[column] = parsed_values

    audit = {
        "Dataset": label,
        "Source": source,
        "Rows": len(frame),
        "Columns": len(frame.columns),
        "Extra columns removed": original_column_count - len(frame.columns),
        "Blank rows removed": blank_rows,
        "Duplicate rows removed": duplicate_rows,
        "Invalid dates": invalid_dates,
        "Missing cells retained": int(frame.isna().sum().sum()),
    }
    return frame, audit


@st.cache_data(show_spinner="Loading and cleaning the supply-chain CSV files...")
def load_datasets():
    frames = {}
    audit = []

    for label, filename in DATASETS.items():
        path = DATA_DIR / filename
        if not path.is_file():
            raise FileNotFoundError(
                f"Dataset not found: {path}. Keep the cleaned datasets folder beside the dashboard."
            )
        raw = pd.read_csv(path, encoding="utf-8-sig", index_col=False)
        frames[label], dataset_audit = clean_dataset_frame(raw, label, "CSV")
        audit.append(dataset_audit)

    return frames, pd.DataFrame(audit)


def load_sql_datasets(connection, source, available_tables=None):
    frames = {}
    audit = []
    available_by_casefold = {
        str(table_name).casefold(): str(table_name)
        for table_name in (available_tables or [])
    }
    for label, table_candidates in MYSQL_TABLES.items():
        table_name = next(
            (
                available_by_casefold[candidate.casefold()]
                for candidate in table_candidates
                if candidate.casefold() in available_by_casefold
            ),
            table_candidates[0],
        )
        raw = pd.read_sql_query(f"SELECT * FROM `{table_name}`", connection)
        if (
            label == "Customer complaints"
            and "complaint_id" not in raw.columns
            and "customer_complaintsid" in raw.columns
        ):
            raw = raw.rename(columns={"customer_complaintsid": "complaint_id"})
        frames[label], dataset_audit = clean_dataset_frame(raw, label, source)
        audit.append(dataset_audit)
    return frames, pd.DataFrame(audit)


@st.cache_data(
    ttl=300,
    show_spinner="Loading and cleaning datasets from MySQL...",
)
def load_mysql_datasets(host, port, username, password, database):
    try:
        from sqlalchemy import create_engine
        from sqlalchemy import inspect as inspect_engine
        from sqlalchemy.engine import URL
        from sqlalchemy.exc import SQLAlchemyError
        import pymysql  # noqa: F401
    except ModuleNotFoundError as exc:
        raise RuntimeError(
            "MySQL mode requires SQLAlchemy and PyMySQL. Install project dependencies "
            "with: python -m pip install -r requirements.txt"
        ) from exc

    database_url = URL.create(
        "mysql+pymysql",
        username=username,
        password=password,
        host=host,
        port=port,
        database=database,
    )
    engine = create_engine(database_url, pool_pre_ping=True)
    try:
        available_tables = inspect_engine(engine).get_table_names()
        with engine.connect() as connection:
            return load_sql_datasets(connection, "MySQL", available_tables)
    except (SQLAlchemyError, pd.errors.DatabaseError) as exc:
        raise RuntimeError(
            "Could not load datasets from MySQL. Check that the server is running, "
            "the DB_* settings are correct, and all required tables exist."
        ) from exc
    finally:
        engine.dispose()


def heading(title, subtitle):
    st.title(title)
    st.caption(subtitle)


def make_dashboard_data(data, years, months, warehouse_ids):
    orders = data["Orders"].copy()
    date_filter = pd.Series(True, index=orders.index)

    if years:
        date_filter &= orders["order_date"].dt.year.isin(years)
    else:
        date_filter &= False
    if months:
        date_filter &= orders["order_date"].dt.month.isin(months)
    else:
        date_filter &= False
    if warehouse_ids:
        date_filter &= orders["warehouse_id"].isin(warehouse_ids)
    else:
        date_filter &= False

    orders = orders.loc[date_filter].copy()
    order_ids = orders["order_id"]
    shipments = data["Shipments"].loc[
        data["Shipments"]["order_id"].isin(order_ids)
    ].copy()
    complaints = data["Customer complaints"].loc[
        data["Customer complaints"]["order_id"].isin(order_ids)
    ].copy()

    order_sales = orders.merge(
        data["Products"][["product_id", "unit_price"]].drop_duplicates("product_id"),
        on="product_id",
        how="left",
    )
    quantity = pd.to_numeric(order_sales["quantity"], errors="coerce")
    unit_price = pd.to_numeric(order_sales["unit_price"], errors="coerce")
    discount = pd.to_numeric(order_sales["discount"], errors="coerce").fillna(0)
    discount_rate = discount.where(discount <= 1, discount / 100)
    unpriced_order_count = int(unit_price.isna().sum())
    order_sales["order_value"] = quantity * unit_price * (1 - discount_rate)
    excluded_statuses = {"cancelled", "returned", "unknown"}
    eligible_sales = ~order_sales["order_status"].astype("string").str.casefold().isin(
        excluded_statuses
    )
    order_sales["sales"] = order_sales["order_value"].where(eligible_sales, 0)

    freight_by_order = shipments.groupby("order_id", as_index=False).agg(
        freight_cost=("freight_cost", "sum")
    )
    financials = order_sales.merge(freight_by_order, on="order_id", how="left")
    financials["freight_cost"] = financials["freight_cost"].fillna(0)
    financials["profit_after_freight"] = financials["sales"].fillna(0) - financials[
        "freight_cost"
    ]

    return {
        "orders": orders,
        "shipments": shipments,
        "complaints": complaints,
        "financials": financials,
        "unpriced_order_count": unpriced_order_count,
    }


def money(value):
    return f"₹{value:,.0f}" if pd.notna(value) else "—"


def chart_height(item_count=0, horizontal=False):
    base_height = 5.4
    if not horizontal:
        return base_height
    return min(8.5, max(base_height, 1.6 + item_count * 0.48))


def show_bar_chart(data, category, value, title, horizontal=False, color=None):
    st.subheader(title)
    if data.empty:
        st.info("No data available for this selection.")
        return

    fig, axis = plt.subplots(
        figsize=(8, chart_height(len(data), horizontal=horizontal))
    )
    bar_color = color or COLORS["blue"]
    if horizontal:
        sns.barplot(
            data=data,
            x=value,
            y=category,
            color=bar_color,
            ax=axis,
            errorbar=None,
        )
        axis.set_xlabel("")
        axis.set_ylabel("")
    else:
        sns.barplot(
            data=data,
            x=category,
            y=value,
            color=bar_color,
            ax=axis,
            errorbar=None,
        )
        axis.set_xlabel("")
        axis.set_ylabel("")
        axis.tick_params(axis="x", rotation=25)

    axis.spines[["top", "right", "left"]].set_visible(False)
    axis.grid(axis="x" if horizontal else "y", alpha=0.45)
    axis.set_axisbelow(True)
    fig.tight_layout()
    st.pyplot(fig, width="stretch", alt=title)
    plt.close(fig)


def show_line_chart(data, x, y, title, color=None):
    st.subheader(title)
    if data.empty:
        st.info("No data available for this selection.")
        return

    fig, axis = plt.subplots(figsize=(8, chart_height()))
    sns.lineplot(
        data=data,
        x=x,
        y=y,
        marker="o",
        linewidth=2.5,
        color=color or COLORS["teal"],
        ax=axis,
    )
    axis.set_xlabel("")
    axis.set_ylabel("")
    axis.tick_params(axis="x", rotation=25)
    axis.spines[["top", "right", "left"]].set_visible(False)
    axis.grid(axis="y", alpha=0.45)
    axis.set_axisbelow(True)
    fig.tight_layout()
    st.pyplot(fig, width="stretch", alt=title)
    plt.close(fig)


def show_grouped_chart(
    data, category, values, title, money_axis=False, horizontal=False
):
    st.subheader(title)
    if data.empty:
        st.info("No data available for this selection.")
        return

    plot_data = data.melt(
        id_vars=category,
        value_vars=values,
        var_name="Measure",
        value_name="Value",
    )
    fig, axis = plt.subplots(
        figsize=(8, chart_height(data[category].nunique(), horizontal=horizontal))
    )
    if horizontal:
        sns.barplot(
            data=plot_data,
            x="Value",
            y=category,
            hue="Measure",
            palette=CHART_COLORS[: len(values)],
            ax=axis,
            errorbar=None,
        )
        axis.set_xlabel("")
        axis.set_ylabel("")
    else:
        sns.barplot(
            data=plot_data,
            x=category,
            y="Value",
            hue="Measure",
            palette=CHART_COLORS[: len(values)],
            ax=axis,
            errorbar=None,
        )
        axis.set_xlabel("")
        axis.set_ylabel("")
        axis.tick_params(axis="x", rotation=25)
    axis.spines[["top", "right", "left"]].set_visible(False)
    axis.grid(axis="x" if horizontal else "y", alpha=0.45)
    axis.set_axisbelow(True)
    if money_axis:
        axis.yaxis.set_major_formatter(
            FuncFormatter(
                lambda value, _: (
                    f"₹{value / 1_000_000:.1f}M"
                    if abs(value) >= 1_000_000
                    else f"₹{value:,.0f}"
                )
            )
        )
    axis.legend(frameon=False, loc="best")
    fig.tight_layout()
    st.pyplot(fig, width="stretch", alt=title)
    plt.close(fig)


def show_donut_chart(frame, category, title):
    st.subheader(title)
    counts = top_counts(frame, category, "Records", limit=12)
    if counts.empty:
        st.info("No data available for this selection.")
        return

    fig, axis = plt.subplots(figsize=(7, chart_height()))
    wedges, _ = axis.pie(
        counts["Records"],
        colors=(CHART_COLORS * 3)[: len(counts)],
        startangle=90,
        wedgeprops={"width": 0.38, "edgecolor": COLORS["white"]},
    )
    axis.legend(
        wedges,
        counts[category],
        loc="center left",
        bbox_to_anchor=(0.93, 0.5),
        frameon=False,
    )
    axis.set_aspect("equal")
    fig.tight_layout()
    st.pyplot(fig, width="stretch", alt=title)
    plt.close(fig)


def top_counts(frame, column, value_name="Records", limit=10):
    if column not in frame.columns:
        return pd.DataFrame(columns=[column, value_name])
    return (
        frame[column]
        .fillna("Unknown")
        .astype(str)
        .value_counts()
        .head(limit)
        .rename_axis(column)
        .reset_index(name=value_name)
    )


def monthly_financials(financials):
    if financials.empty:
        return pd.DataFrame(
            columns=["month", "sales", "freight_cost", "profit_after_freight"]
        )
    return (
        financials.dropna(subset=["order_date"])
        .assign(month=lambda frame: frame["order_date"].dt.to_period("M").astype(str))
        .groupby("month", as_index=False)[
            ["sales", "freight_cost", "profit_after_freight"]
        ]
        .sum()
    )


def build_root_cause_analysis(data):
    orders = data["Orders"]
    available_years = sorted(int(year) for year in orders["order_date"].dt.year.dropna().unique())
    if len(available_years) < 2:
        return None

    previous_year, current_year = available_years[-2:]
    current_latest = orders.loc[
        orders["order_date"].dt.year.eq(current_year), "order_date"
    ].max()
    previous_latest = orders.loc[
        orders["order_date"].dt.year.eq(previous_year), "order_date"
    ].max()
    common_month, common_day = min(
        (current_latest.month, current_latest.day),
        (previous_latest.month, previous_latest.day),
    )
    periods = []
    for year in (previous_year, current_year):
        end_day = min(common_day, calendar.monthrange(year, common_month)[1])
        periods.append(
            (year, pd.Timestamp(year, 1, 1), pd.Timestamp(year, common_month, end_day))
        )

    full_view = make_dashboard_data(
        data,
        available_years,
        list(range(1, 13)),
        data["Warehouses"]["warehouse_id"].tolist(),
    )
    financials = full_view["financials"]
    period_rows = []
    for year, start, end in periods:
        year_orders = financials.loc[financials["order_date"].between(start, end)]
        order_ids = year_orders["order_id"]
        year_shipments = data["Shipments"].loc[
            data["Shipments"]["order_id"].isin(order_ids)
        ]
        year_complaints = data["Customer complaints"].loc[
            data["Customer complaints"]["complaint_date"].between(start, end)
        ]
        shipment_status = year_shipments["shipment_status"].astype("string").str.casefold()
        order_count = len(year_orders)
        order_status = year_orders["order_status"].astype("string").str.casefold()
        period_shipments = data["Shipments"].loc[
            data["Shipments"]["ship_date"].between(start, end)
        ]
        period_inventory = data["Inventory"].loc[
            data["Inventory"]["snapshot_date"].between(start, end)
        ]
        warehouse_complaint_count = len(
            year_complaints.loc[year_complaints["order_id"].isin(order_ids)]
        )
        period_distance = float(period_shipments["distance_km"].sum())
        period_rows.append(
            {
                "Year": year,
                "Comparable period": f"{start:%b %d}–{end:%b %d}",
                "Orders": order_count,
                "Cancellation rate %": (
                    order_status.eq("cancelled").mean() * 100 if order_count else 0
                ),
                "Return rate %": (
                    order_status.eq("returned").mean() * 100 if order_count else 0
                ),
                "Eligible sales": float(year_orders["sales"].sum()),
                "All-status order value": float(year_orders["order_value"].sum()),
                "Freight spend": float(year_orders["freight_cost"].sum()),
                "Freight cost per km": (
                    float(period_shipments["freight_cost"].sum()) / period_distance
                    if period_distance
                    else None
                ),
                "Contribution after freight": float(
                    year_orders["profit_after_freight"].sum()
                ),
                "Complaints": len(year_complaints),
                "Complaints / 100 orders": (
                    len(year_complaints) / order_count * 100 if order_count else 0
                ),
                "Warehouse complaints / 100 orders": (
                    warehouse_complaint_count / order_count * 100 if order_count else 0
                ),
                "Stock-out rate %": (
                    period_inventory["stock_on_hand"].le(0).mean() * 100
                    if len(period_inventory)
                    else None
                ),
                "Inventory snapshots": len(period_inventory),
                "Delayed shipments %": (
                    shipment_status.eq("delayed").mean() * 100
                    if len(year_shipments)
                    else 0
                ),
                "Damaged/lost shipments %": (
                    shipment_status.isin(["damaged", "lost"]).mean() * 100
                    if len(year_shipments)
                    else 0
                ),
            }
        )

    comparison = pd.DataFrame(period_rows)
    if len(comparison) == 2:
        before, after = comparison.iloc[0], comparison.iloc[1]
        sales_change = (
            (after["Eligible sales"] / before["Eligible sales"] - 1) * 100
            if before["Eligible sales"]
            else 0
        )
        contribution_change = (
            (
                after["Contribution after freight"]
                / before["Contribution after freight"]
                - 1
            )
            * 100
            if before["Contribution after freight"]
            else 0
        )
        complaint_rate_change = (
            (
                after["Complaints / 100 orders"]
                / before["Complaints / 100 orders"]
                - 1
            )
            * 100
            if before["Complaints / 100 orders"]
            else 0
        )
        complaint_count_change = int(after["Complaints"] - before["Complaints"])
    else:
        sales_change = contribution_change = complaint_rate_change = 0
        complaint_count_change = 0

    before, after = period_rows
    change_specs = [
        ("Cancellation rate", "Cancellation rate %", "%"),
        ("Return rate", "Return rate %", "%"),
        ("Stock-out rate", "Stock-out rate %", "%"),
        ("Freight cost per km", "Freight cost per km", "₹ / km"),
        ("Supplier lead time", None, "days"),
        (
            "Warehouse complaint rate",
            "Warehouse complaints / 100 orders",
            "complaints / 100 orders",
        ),
    ]
    change_metrics = []
    for label, column, unit in change_specs:
        previous_value = before[column] if column else None
        current_value = after[column] if column else None
        if (
            previous_value is None
            or current_value is None
            or pd.isna(previous_value)
            or pd.isna(current_value)
            or previous_value == 0
        ):
            change_pct = None
        else:
            change_pct = (current_value / previous_value - 1) * 100
        reason = ""
        if label == "Stock-out rate" and (
            before["Inventory snapshots"] == 0 or after["Inventory snapshots"] == 0
        ):
            reason = "No inventory snapshots in one or both comparison periods"
        elif label == "Freight cost per km" and (
            previous_value is None or current_value is None
        ):
            reason = "No shipment distance available in one or both periods"
        elif label == "Supplier lead time":
            reason = "No historical supplier lead-time observations"
        elif change_pct is None and not reason:
            reason = "Percent change is unavailable when the prior value is zero"
        change_metrics.append(
            {
                "Metric": label,
                f"{before['Year']} value": previous_value,
                f"{after['Year']} value": current_value,
                "Change %": change_pct,
                "Availability note": reason,
                "Unit": unit,
            }
        )
    change_metrics = pd.DataFrame(change_metrics)

    complaints = data["Customer complaints"].copy()
    complaint_table = (
        complaints.groupby("complaint_category", dropna=False)
        .agg(
            complaints=("complaint_id", "count"),
            avg_resolution_days=("resolution_days", "mean"),
            high_severity=("severity", lambda values: values.str.casefold().eq("high").sum()),
        )
        .reset_index()
        .rename(columns={"complaint_category": "Complaint category"})
        .sort_values("complaints", ascending=False)
    )
    complaint_table["share_pct"] = (
        complaint_table["complaints"] / max(len(complaints), 1) * 100
    )

    shipments = data["Shipments"].merge(
        data["Carriers"][["carrier_id", "carrier_name"]].drop_duplicates("carrier_id"),
        on="carrier_id",
        how="left",
    )
    shipment_status = shipments["shipment_status"].astype("string").str.casefold()
    shipments = shipments.assign(
        is_delayed=shipment_status.eq("delayed"),
        is_damage_or_loss=shipment_status.isin(["damaged", "lost"]),
    )
    carrier_table = (
        shipments.groupby(["carrier_id", "carrier_name"], as_index=False, dropna=False)
        .agg(
            shipments=("shipment_id", "count"),
            delayed_pct=("is_delayed", "mean"),
            damage_lost_pct=("is_damage_or_loss", "mean"),
            avg_delay_days=("delay_days", "mean"),
            freight_cost=("freight_cost", "sum"),
            distance_km=("distance_km", "sum"),
        )
    )
    carrier_table = carrier_table.loc[carrier_table["shipments"] >= 100].copy()
    carrier_table["delayed_pct"] *= 100
    carrier_table["damage_lost_pct"] *= 100
    carrier_table["freight_per_km"] = (
        carrier_table["freight_cost"] / carrier_table["distance_km"].replace(0, pd.NA)
    )
    carrier_table = carrier_table.sort_values(
        ["damage_lost_pct", "delayed_pct"], ascending=False
    )

    route_table = shipments.assign(
        route=shipments["origin_city"].fillna("Unknown").astype(str)
        + " to "
        + shipments["destination_city"].fillna("Unknown").astype(str)
    )
    route_status = route_table["shipment_status"].astype("string").str.casefold()
    route_table = route_table.assign(
        is_delayed=route_status.eq("delayed"),
        is_damage_or_loss=route_status.isin(["damaged", "lost"]),
    )
    route_table = (
        route_table.groupby("route", as_index=False)
        .agg(
            shipments=("shipment_id", "count"),
            freight_cost=("freight_cost", "sum"),
            distance_km=("distance_km", "sum"),
            delayed_pct=("is_delayed", "mean"),
            damage_lost_pct=("is_damage_or_loss", "mean"),
        )
    )
    route_table = route_table.loc[route_table["shipments"] >= 40].copy()
    route_table["freight_per_km"] = (
        route_table["freight_cost"] / route_table["distance_km"].replace(0, pd.NA)
    )
    route_table["delayed_pct"] *= 100
    route_table["damage_lost_pct"] *= 100
    route_table = route_table.sort_values("freight_per_km", ascending=False)

    warehouse_table = (
        financials.groupby("warehouse_id", as_index=False)
        .agg(
            orders=("order_id", "nunique"),
            eligible_sales=("sales", "sum"),
            freight_cost=("freight_cost", "sum"),
        )
        .merge(
            data["Warehouses"][["warehouse_id", "warehouse_name"]].drop_duplicates(
                "warehouse_id"
            ),
            on="warehouse_id",
            how="left",
        )
    )
    order_warehouses = orders[["order_id", "warehouse_id"]].drop_duplicates("order_id")
    complaint_counts = (
        complaints.merge(order_warehouses, on="order_id", how="left")
        .groupby("warehouse_id")
        .size()
        .rename("complaints")
    )
    warehouse_table = warehouse_table.merge(
        complaint_counts, on="warehouse_id", how="left"
    )
    warehouse_table["complaints"] = warehouse_table["complaints"].fillna(0)
    warehouse_table["complaints_per_100_orders"] = (
        warehouse_table["complaints"] / warehouse_table["orders"].replace(0, pd.NA) * 100
    )
    warehouse_table["freight_per_order"] = (
        warehouse_table["freight_cost"] / warehouse_table["orders"].replace(0, pd.NA)
    )
    warehouse_table = warehouse_table.sort_values(
        "complaints_per_100_orders", ascending=False
    )

    status_counts = orders["order_status"].astype("string").str.casefold().value_counts()
    all_shipments = data["Shipments"]["shipment_status"].astype("string").str.casefold()
    january_orders = orders.loc[orders["order_date"].dt.month.eq(1)]
    january_counts = {
        int(year): int(count)
        for year, count in january_orders.groupby(
            january_orders["order_date"].dt.year
        ).size().items()
    }

    return {
        "comparison": comparison,
        "change_metrics": change_metrics,
        "sales_change_pct": sales_change,
        "contribution_change_pct": contribution_change,
        "complaint_rate_change_pct": complaint_rate_change,
        "complaint_count_change": complaint_count_change,
        "complaint_table": complaint_table,
        "carrier_table": carrier_table,
        "route_table": route_table,
        "warehouse_table": warehouse_table,
        "shipment_count": len(all_shipments),
        "damage_lost_count": int(all_shipments.isin(["damaged", "lost"]).sum()),
        "delayed_count": int(all_shipments.eq("delayed").sum()),
        "complaint_count": len(complaints),
        "unresolved_complaints": int(
            complaints["status"].astype("string").str.casefold().isin(
                ["open", "in progress"]
            ).sum()
        ),
        "cancelled_returned_count": int(
            status_counts.get("cancelled", 0) + status_counts.get("returned", 0)
        ),
        "unknown_status_count": int(status_counts.get("unknown", 0)),
        "unpriced_order_count": full_view["unpriced_order_count"],
        "latest_order_date": orders["order_date"].max(),
        "latest_shipment_date": data["Shipments"]["ship_date"].max(),
        "january_counts": january_counts,
    }


def render_root_cause_analysis(data):
    analysis = build_root_cause_analysis(data)
    if analysis is None:
        st.info("At least two years of order history are required for a trend comparison.")
        return

    st.markdown("---")
    st.subheader("Root-cause investigation")
    st.caption(
        "Year-over-year comparison uses the same January-to-latest-available-day window "
        "and is independent of the sidebar filters. Complaints are counted by complaint "
        "date; the rate denominator is orders placed during that same period."
    )

    comparison = analysis["comparison"].copy()
    previous_year, current_year = comparison["Year"].astype(int).tolist()
    display = comparison[
        [
            "Year",
            "Comparable period",
            "Orders",
            "Cancellation rate %",
            "Return rate %",
            "Eligible sales",
            "Freight spend",
            "Contribution after freight",
            "Complaints",
            "Complaints / 100 orders",
            "Delayed shipments %",
            "Damaged/lost shipments %",
        ]
    ].copy()
    for column in ["Eligible sales", "Freight spend", "Contribution after freight"]:
        display[column] = display[column].map(money)
    for column in [
        "Cancellation rate %",
        "Return rate %",
        "Complaints / 100 orders",
        "Delayed shipments %",
        "Damaged/lost shipments %",
    ]:
        display[column] = display[column].map(lambda value: f"{value:.1f}%")
    st.dataframe(
        display,
        hide_index=True,
        width="stretch",
        alt="Comparable yearly order rates, sales, freight, and complaint outcomes",
    )

    st.subheader("Root-cause rate and cost changes")
    st.caption(
        "Percent change compares the two latest order-year periods shown above. "
        "N/A means the source does not contain a valid historical baseline."
    )
    changes = analysis["change_metrics"].copy()

    def format_change_value(metric, value):
        if value is None or pd.isna(value):
            return "N/A"
        if metric in {"Cancellation rate", "Return rate", "Stock-out rate"}:
            return f"{value:.2f}%"
        if metric == "Freight cost per km":
            return f"₹{value:,.2f} / km"
        if metric == "Warehouse complaint rate":
            return f"{value:.2f} / 100 orders"
        return f"{value:.1f} days"

    for column in [f"{previous_year} value", f"{current_year} value"]:
        changes[column] = changes.apply(
            lambda row: format_change_value(row["Metric"], row[column]), axis=1
        )
    changes["Change %"] = changes["Change %"].map(
        lambda value: f"{value:+.1f}%" if pd.notna(value) else "N/A"
    )
    st.dataframe(
        changes.drop(columns=["Unit"]),
        hide_index=True,
        width="stretch",
        alt="Year-over-year changes in cancellations, returns, stock-outs, freight, suppliers, and warehouse complaints",
    )

    st.info(
        "The stated trend is not supported by this extract: "
        f"eligible sales changed {analysis['sales_change_pct']:+.1f}% and contribution "
        f"after freight changed {analysis['contribution_change_pct']:+.1f}%. "
        f"Complaint count changed by {analysis['complaint_count_change']:+,}, while complaints "
        f"per 100 orders changed {analysis['complaint_rate_change_pct']:+.1f}% as order "
        "volume grew. Contribution after freight is an estimate, not accounting profit."
    )
    st.warning(
        f"Orders end on {analysis['latest_order_date']:%b %d, %Y} and shipments end on "
        f"{analysis['latest_shipment_date']:%b %d, %Y}; the files cannot verify a more "
        "recent rolling-year trend."
    )

    january = analysis["january_counts"]
    previous_year, current_year = comparison["Year"].astype(int).tolist()
    if january.get(previous_year) and january.get(current_year):
        ratio = january[current_year] / january[previous_year]
        if ratio >= 2.5:
            st.warning(
                f"Data-quality check: January {current_year} has "
                f"{january[current_year]:,} orders versus {january[previous_year]:,} "
                f"in January {previous_year} ({ratio:.1f}×). Validate this spike before "
                "using annual totals for decisions."
            )

    total_shipments = analysis["shipment_count"]
    incident_rate = (
        analysis["damage_lost_count"] / total_shipments * 100
        if total_shipments
        else 0
    )
    complaint_table = analysis["complaint_table"]
    top_complaint = (
        f"{complaint_table.iloc[0]['Complaint category']} · "
        f"{int(complaint_table.iloc[0]['complaints'])}"
        if not complaint_table.empty
        else "No complaints recorded"
    )
    metrics = st.columns(4)
    metrics[0].metric(
        "Damaged/lost shipments",
        f"{analysis['damage_lost_count']:,} ({incident_rate:.1f}%)",
    )
    metrics[1].metric(
        "Top complaint",
        top_complaint,
    )
    metrics[2].metric(
        "Late-delivery complaints",
        f"{int(analysis['complaint_table'].loc[analysis['complaint_table']['Complaint category'].eq('Late delivery'), 'complaints'].sum()):,}",
    )
    metrics[3].metric(
        "Open / in-progress complaints",
        f"{analysis['unresolved_complaints']:,}",
    )

    customer_tab, carrier_tab, warehouse_tab = st.tabs(
        ["Customer issues", "Carrier & route hotspots", "Warehouse hotspots"]
    )
    with customer_tab:
        complaint_display = analysis["complaint_table"].rename(
            columns={
                "complaint_category": "Complaint category",
                "complaints": "Complaints",
                "avg_resolution_days": "Avg resolution days",
                "high_severity": "High severity",
                "share_pct": "Share of complaints %",
            }
        ).copy()
        complaint_display["Avg resolution days"] = complaint_display[
            "Avg resolution days"
        ].map(lambda value: f"{value:.1f}")
        complaint_display["Share of complaints %"] = complaint_display[
            "Share of complaints %"
        ].map(lambda value: f"{value:.1f}%")
        st.dataframe(
            complaint_display,
            hide_index=True,
            width="stretch",
            alt="Complaint categories, counts, severity, and resolution times",
        )
        st.markdown(
            "Prioritize packaging and pick/pack checks: damaged goods, wrong items, "
            "and missing items account for the largest complaint groups. "
            "Review open and in-progress cases weekly."
        )

    with carrier_tab:
        carrier_display = analysis["carrier_table"].head(5).copy()
        carrier_display = carrier_display[
            [
                "carrier_id",
                "carrier_name",
                "shipments",
                "damage_lost_pct",
                "delayed_pct",
                "avg_delay_days",
                "freight_per_km",
            ]
        ].rename(
            columns={
                "carrier_id": "Carrier ID",
                "carrier_name": "Carrier",
                "shipments": "Shipments",
                "damage_lost_pct": "Damaged/lost %",
                "delayed_pct": "Delayed %",
                "avg_delay_days": "Avg delay days",
                "freight_per_km": "Freight / km",
            }
        )
        for column in ["Damaged/lost %", "Delayed %"]:
            carrier_display[column] = carrier_display[column].map(
                lambda value: f"{value:.1f}%"
            )
        carrier_display["Avg delay days"] = carrier_display[
            "Avg delay days"
        ].map(lambda value: f"{value:.2f}")
        carrier_display["Freight / km"] = carrier_display["Freight / km"].map(money)
        st.markdown("Carriers with the highest damaged/lost rates (100+ shipments):")
        st.dataframe(
            carrier_display,
            hide_index=True,
            width="stretch",
            alt="Carriers ranked by damaged or lost shipment rates",
        )

        late_display = analysis["carrier_table"].sort_values(
            "delayed_pct", ascending=False
        ).head(5)
        late_display = late_display[
            [
                "carrier_id",
                "carrier_name",
                "shipments",
                "delayed_pct",
                "avg_delay_days",
                "freight_per_km",
            ]
        ].rename(
            columns={
                "carrier_id": "Carrier ID",
                "carrier_name": "Carrier",
                "shipments": "Shipments",
                "delayed_pct": "Delayed %",
                "avg_delay_days": "Avg delay days",
                "freight_per_km": "Freight / km",
            }
        )
        late_display["Delayed %"] = late_display["Delayed %"].map(
            lambda value: f"{value:.1f}%"
        )
        late_display["Avg delay days"] = late_display["Avg delay days"].map(
            lambda value: f"{value:.2f}"
        )
        late_display["Freight / km"] = late_display["Freight / km"].map(money)
        st.markdown("Carriers with the highest delay rates (100+ shipments):")
        st.dataframe(
            late_display,
            hide_index=True,
            width="stretch",
            alt="Carriers ranked by shipment delay rates",
        )

        route_display = analysis["route_table"].head(5).copy()
        route_display = route_display[
            [
                "route",
                "shipments",
                "freight_per_km",
                "delayed_pct",
                "damage_lost_pct",
            ]
        ].rename(
            columns={
                "route": "Route",
                "shipments": "Shipments",
                "freight_per_km": "Freight / km",
                "delayed_pct": "Delayed %",
                "damage_lost_pct": "Damaged/lost %",
            }
        )
        route_display["Freight / km"] = route_display["Freight / km"].map(money)
        for column in ["Delayed %", "Damaged/lost %"]:
            route_display[column] = route_display[column].map(
                lambda value: f"{value:.1f}%"
            )
        st.markdown("Highest freight cost per km (routes with 40+ shipments):")
        st.dataframe(
            route_display,
            hide_index=True,
            width="stretch",
            alt="Routes ranked by freight cost per kilometre",
        )
        carrier_table = analysis["carrier_table"]
        if carrier_table.empty:
            st.info(
                "No carrier has at least 100 shipments, so carrier hotspot rankings "
                "are unavailable."
            )
        else:
            worst_damage = carrier_table.iloc[0]
            worst_late = carrier_table.sort_values(
                "delayed_pct", ascending=False
            ).iloc[0]
            worst_delay = carrier_table.sort_values(
                "avg_delay_days", ascending=False
            ).iloc[0]
            st.caption(
                "Investigation leads (not proof of causation): "
                f"{worst_damage['carrier_name']} has the highest damaged/lost rate; "
                f"{worst_late['carrier_name']} has the highest delay rate; "
                f"{worst_delay['carrier_name']} has the longest average delay."
            )
        st.markdown(
            "Review carrier scorecards with route context before reallocating volume; "
            "the same carrier can perform differently across lanes."
        )

    with warehouse_tab:
        warehouse_display = analysis["warehouse_table"].head(8).copy()
        warehouse_display = warehouse_display[
            [
                "warehouse_id",
                "warehouse_name",
                "orders",
                "complaints_per_100_orders",
                "freight_per_order",
            ]
        ].rename(
            columns={
                "warehouse_id": "Warehouse ID",
                "warehouse_name": "Warehouse",
                "orders": "Orders",
                "complaints_per_100_orders": "Complaints / 100 orders",
                "freight_per_order": "Freight / order",
            }
        )
        warehouse_display["Complaints / 100 orders"] = warehouse_display[
            "Complaints / 100 orders"
        ].map(lambda value: f"{value:.1f}")
        warehouse_display["Freight / order"] = warehouse_display[
            "Freight / order"
        ].map(money)
        st.dataframe(
            warehouse_display,
            hide_index=True,
            width="stretch",
            alt="Warehouse complaint rates and freight cost per order",
        )
        st.markdown(
            "Investigate warehouses that rank highly on both freight per order and "
            "complaints per 100 orders; a single high metric alone does not establish cause."
        )

    excluded = analysis["cancelled_returned_count"]
    status_unknown = analysis["unknown_status_count"]
    unpriced = analysis["unpriced_order_count"]
    st.caption(
        f"Data limitations: {excluded:,} orders are cancelled/returned, "
        f"{status_unknown:,} have unknown status, and {unpriced:,} have no matching "
        "product price. These affect the sales estimate. Product cost, labor, storage, "
        "refunds, and other operating costs are not provided, so true profit cannot be calculated."
    )


def render_supply_chain(view, data):
    orders = view["orders"]
    shipments = view["shipments"]
    complaints = view["complaints"]
    financials = view["financials"]
    monthly = monthly_financials(financials)

    heading(
        "Supply Chain Performance",
        "Eligible order value, freight, delivery reliability, and customer complaints.",
    )
    sales = float(financials["sales"].sum())
    freight = float(financials["freight_cost"].sum())
    shipment_status = shipments["shipment_status"].astype("string")
    on_time_rate = (
        float(shipment_status.str.casefold().eq("on time").mean() * 100)
        if len(shipments)
        else 0
    )
    complaints_per_100 = len(complaints) / len(orders) * 100 if len(orders) else 0

    metrics = st.columns(5)
    metrics[0].metric("Eligible sales", money(sales))
    metrics[1].metric("Freight cost", money(freight))
    metrics[2].metric("Freight cost / sales", f"{freight / sales * 100:.1f}%" if sales else "—")
    metrics[3].metric("On-time delivery", f"{on_time_rate:.1f}%")
    metrics[4].metric("Complaints / 100 orders", f"{complaints_per_100:.1f}")

    first_row, second_row = st.columns(2)
    with first_row:
        show_line_chart(monthly, "month", "sales", "Monthly sales trend", COLORS["blue"])
    with second_row:
        show_line_chart(
            monthly,
            "month",
            "freight_cost",
            "Monthly freight cost trend",
            COLORS["gold"],
        )

    first_row, second_row = st.columns(2)
    with first_row:
        show_grouped_chart(
            monthly,
            "month",
            ["sales", "freight_cost"],
            "Sales vs freight cost",
            money_axis=True,
        )
    with second_row:
        show_donut_chart(shipments, "shipment_status", "Shipment status distribution")

    first_row, second_row = st.columns(2)
    with first_row:
        complaint_counts = top_counts(complaints, "complaint_category", "Complaints")
        show_bar_chart(
            complaint_counts,
            "complaint_category",
            "Complaints",
            "Complaints by category",
            horizontal=True,
            color=COLORS["coral"],
        )
    with second_row:
        show_bar_chart(
            top_counts(orders, "order_status", "Orders"),
            "order_status",
            "Orders",
            "Order status",
            color=COLORS["teal"],
        )
    render_root_cause_analysis(data)


def render_carrier_logistics(data, view):
    shipments = view["shipments"]
    complaints = view["complaints"]
    orders = view["orders"]
    financials = view["financials"]
    carriers = data["Carriers"]
    warehouses = data["Warehouses"]

    heading(
        "Carrier & Logistics Performance",
        "Compare carriers, delays, route efficiency, and warehouse freight costs.",
    )
    carrier_shipments = shipments.merge(
        carriers[["carrier_id", "carrier_name", "on_time_pct"]].drop_duplicates(
            "carrier_id"
        ),
        on="carrier_id",
        how="left",
    )
    carrier_performance = (
        carrier_shipments.groupby("carrier_name", as_index=False, dropna=False)
        .agg(
            shipments=("shipment_id", "count"),
            reported_on_time=("on_time_pct", "mean"),
            actual_on_time=(
                "shipment_status",
                lambda values: values.astype("string")
                .str.casefold()
                .eq("on time")
                .mean()
                * 100,
            ),
            average_delay=("delay_days", "mean"),
            freight_cost=("freight_cost", "sum"),
            distance_km=("distance_km", "sum"),
        )
        .sort_values("shipments", ascending=False)
    )
    carrier_performance["carrier_name"] = carrier_performance[
        "carrier_name"
    ].fillna("Unknown")
    carrier_performance["freight_per_km"] = (
        carrier_performance["freight_cost"]
        / carrier_performance["distance_km"].replace(0, pd.NA)
    )

    total_freight = float(shipments["freight_cost"].sum()) if len(shipments) else 0
    total_distance = float(shipments["distance_km"].sum()) if len(shipments) else 0
    total_orders = int(shipments["order_id"].nunique()) if len(shipments) else 0
    late_rate = (
        float(
            shipments["shipment_status"]
            .astype("string")
            .str.casefold()
            .eq("delayed")
            .mean()
            * 100
        )
        if len(shipments)
        else 0
    )
    average_delay = float(shipments["delay_days"].mean()) if len(shipments) else 0
    average_resolution = (
        float(complaints["resolution_days"].mean()) if len(complaints) else 0
    )

    metrics = st.columns(5)
    metrics[0].metric("Late shipments", f"{late_rate:.1f}%")
    metrics[1].metric("Average delay", f"{average_delay:.1f} days")
    metrics[2].metric(
        "Freight cost / km", money(total_freight / total_distance) if total_distance else "—"
    )
    metrics[3].metric(
        "Freight cost / order",
        money(total_freight / total_orders) if total_orders else "—",
    )
    metrics[4].metric("Avg. complaint resolution", f"{average_resolution:.1f} days")

    first_row, second_row = st.columns(2)
    with first_row:
        show_grouped_chart(
            carrier_performance.head(10),
            "carrier_name",
            ["reported_on_time", "actual_on_time"],
            "Carrier performance comparison",
            horizontal=True,
        )
    with second_row:
        delay_by_carrier = carrier_performance.sort_values(
            "average_delay", ascending=False
        ).head(10)
        show_bar_chart(
            delay_by_carrier,
            "carrier_name",
            "average_delay",
            "Carrier-wise delay (days)",
            horizontal=True,
            color=COLORS["coral"],
        )

    first_row, second_row = st.columns(2)
    with first_row:
        show_bar_chart(
            carrier_performance.sort_values("freight_cost", ascending=False).head(10),
            "carrier_name",
            "freight_cost",
            "Highest freight cost carriers",
            horizontal=True,
            color=COLORS["gold"],
        )
    with second_row:
        route_data = shipments.assign(
            route=shipments["origin_city"].fillna("Unknown").astype(str)
            + " → "
            + shipments["destination_city"].fillna("Unknown").astype(str)
        )
        routes = (
            route_data.groupby("route", as_index=False)
            .agg(
                freight_cost=("freight_cost", "sum"),
                distance_km=("distance_km", "sum"),
            )
        )
        routes["freight_per_km"] = (
            routes["freight_cost"] / routes["distance_km"].replace(0, pd.NA)
        )
        show_bar_chart(
            routes.sort_values("freight_per_km", ascending=False).head(10),
            "route",
            "freight_per_km",
            "Route-wise freight cost per km",
            horizontal=True,
            color=COLORS["purple"],
        )

    shipment_warehouse = shipments.merge(
        orders[["order_id", "warehouse_id"]].drop_duplicates("order_id"),
        on="order_id",
        how="left",
    )
    warehouse_costs = (
        shipment_warehouse.groupby("warehouse_id", as_index=False)
        .agg(
            freight_cost=("freight_cost", "sum"),
            orders=("order_id", "nunique"),
        )
        .merge(
            warehouses[["warehouse_id", "warehouse_name"]].drop_duplicates(
                "warehouse_id"
            ),
            on="warehouse_id",
            how="left",
        )
    )
    warehouse_costs["cost_per_order"] = (
        warehouse_costs["freight_cost"] / warehouse_costs["orders"].replace(0, pd.NA)
    )
    warehouse_costs["warehouse_name"] = warehouse_costs[
        "warehouse_name"
    ].fillna(warehouse_costs["warehouse_id"])
    show_bar_chart(
        warehouse_costs.sort_values("cost_per_order", ascending=False).head(10),
        "warehouse_name",
        "cost_per_order",
        "Warehouse-wise freight cost per order",
        horizontal=True,
        color=COLORS["teal"],
    )

    damaged = shipments.loc[
        shipments["shipment_status"].astype("string").str.casefold().eq("damaged")
        | shipments["condition_on_arrival"]
        .astype("string")
        .str.casefold()
        .eq("damaged")
    ][["order_id"]].drop_duplicates()
    damaged_value = damaged.merge(
        financials[["order_id", "warehouse_id", "sales"]].drop_duplicates("order_id"),
        on="order_id",
        how="left",
    )
    damaged_by_warehouse = (
        damaged_value.groupby("warehouse_id", as_index=False)["sales"]
        .sum()
        .rename(columns={"sales": "estimated_order_sales"})
        .merge(
            warehouses[["warehouse_id", "warehouse_name"]].drop_duplicates(
                "warehouse_id"
            ),
            on="warehouse_id",
            how="left",
        )
    )
    damaged_by_warehouse["warehouse_name"] = damaged_by_warehouse[
        "warehouse_name"
    ].fillna(damaged_by_warehouse["warehouse_id"])
    show_bar_chart(
        damaged_by_warehouse.sort_values(
            "estimated_order_sales", ascending=False
        ).head(10),
        "warehouse_name",
        "estimated_order_sales",
        "Estimated damaged-order sales by warehouse",
        horizontal=True,
        color=COLORS["coral"],
    )


def render_profitability(view, warehouses):
    financials = view["financials"]
    heading(
        "Profitability Analysis",
        "Understand eligible sales, freight burden, and contribution after delivery costs.",
    )
    st.caption(
        "Eligible sales exclude cancelled, returned, and unknown-status orders. "
        "Contribution after freight is not net profit; product, labor, storage, and other costs are unavailable."
    )
    sales = float(financials["sales"].sum())
    freight = float(financials["freight_cost"].sum())
    profit = float(financials["profit_after_freight"].sum())
    freight_pct = freight / sales * 100 if sales else 0
    margin_pct = profit / sales * 100 if sales else 0

    metrics = st.columns(5)
    metrics[0].metric("Eligible sales", money(sales))
    metrics[1].metric("Total freight cost", money(freight))
    metrics[2].metric("Freight cost %", f"{freight_pct:.1f}%")
    metrics[3].metric("Contribution after freight", money(profit))
    metrics[4].metric("Contribution margin", f"{margin_pct:.1f}%")

    monthly = monthly_financials(financials)
    monthly["freight_cost_pct"] = (
        monthly["freight_cost"] / monthly["sales"].replace(0, pd.NA) * 100
    )
    first_row, second_row = st.columns(2)
    with first_row:
        show_line_chart(
            monthly,
            "month",
            "profit_after_freight",
            "Monthly contribution after freight",
            COLORS["teal"],
        )
    with second_row:
        show_line_chart(
            monthly,
            "month",
            "freight_cost_pct",
            "Monthly freight cost % trend",
            COLORS["gold"],
        )

    first_row, second_row = st.columns(2)
    with first_row:
        show_grouped_chart(
            monthly,
            "month",
            ["sales", "freight_cost"],
            "Sales vs freight cost",
            money_axis=True,
        )
    with second_row:
        show_grouped_chart(
            monthly,
            "month",
            ["sales", "profit_after_freight"],
            "Sales vs contribution after freight",
            money_axis=True,
        )

    warehouse_profit = (
        financials.groupby("warehouse_id", as_index=False)[
            ["sales", "freight_cost", "profit_after_freight"]
        ]
        .sum()
        .merge(
            warehouses[["warehouse_id", "warehouse_name"]].drop_duplicates(
                "warehouse_id"
            ),
            on="warehouse_id",
            how="left",
        )
    )
    warehouse_profit["warehouse_name"] = warehouse_profit[
        "warehouse_name"
    ].fillna(warehouse_profit["warehouse_id"])
    show_bar_chart(
        warehouse_profit.sort_values("profit_after_freight", ascending=False).head(10),
        "warehouse_name",
        "profit_after_freight",
        "Contribution after freight by warehouse",
        horizontal=True,
        color=COLORS["blue"],
    )


def show_dashboard_bars(
    frame,
    category,
    values,
    title,
    alt,
    horizontal=False,
):
    if frame.empty:
        st.subheader(title)
        st.info("No data available for this selection.")
        return

    chart_data = frame[[category, *values]].copy()
    chart_data[category] = chart_data[category].fillna("Unknown").astype(str)
    if horizontal:
        spec = {
            "tooltip": {"trigger": "axis", "axisPointer": {"type": "shadow"}},
            "dataset": {"source": chart_data},
            "xAxis": {"type": "value"},
            "yAxis": {"type": "category", "inverse": True},
            "series": [
                {
                    "type": "bar",
                    "name": value.replace("_", " ").title(),
                    "encode": {"x": value, "y": category},
                }
                for value in values
            ],
        }
    else:
        spec = {
            "tooltip": {"trigger": "axis", "axisPointer": {"type": "shadow"}},
            "legend": {},
            "dataset": {"source": chart_data},
            "xAxis": {"type": "category"},
            "yAxis": {"type": "value"},
            "series": [
                {
                    "type": "bar",
                    "name": value.replace("_", " ").title(),
                    "encode": {"x": category, "y": value},
                }
                for value in values
            ],
        }
    st.subheader(title)
    st.echarts_chart(
        spec,
        height=max(350, 60 + 22 * chart_data[category].nunique()),
        alt=alt,
    )


def build_inventory_view(data, warehouse_ids=None):
    inventory = data["Inventory"].copy()
    inventory = inventory.sort_values("snapshot_date").drop_duplicates(
        ["warehouse_id", "product_id"],
        keep="last",
    )
    if warehouse_ids is not None:
        inventory = inventory.loc[inventory["warehouse_id"].isin(warehouse_ids)].copy()

    inventory = inventory.merge(
        data["Products"][["product_id", "product_name", "unit_price"]].drop_duplicates(
            "product_id"
        ),
        on="product_id",
        how="left",
    ).merge(
        data["Warehouses"][["warehouse_id", "warehouse_name"]].drop_duplicates(
            "warehouse_id"
        ),
        on="warehouse_id",
        how="left",
    )
    orders = data["Orders"].copy()
    if not orders.empty:
        order_end = orders["order_date"].max()
        demand_start = order_end - pd.Timedelta(days=89)
        demand_orders = orders.loc[
            orders["order_date"].between(demand_start, order_end)
            & ~orders["order_status"]
            .astype("string")
            .str.casefold()
            .isin(["cancelled", "returned", "unknown"])
        ]
        demand = (
            demand_orders.groupby(["warehouse_id", "product_id"], as_index=False)
            .agg(quantity_90d=("quantity", "sum"))
        )
        demand["average_daily_demand"] = demand["quantity_90d"] / 90
        inventory = inventory.merge(
            demand[["warehouse_id", "product_id", "average_daily_demand"]],
            on=["warehouse_id", "product_id"],
            how="left",
        )
    else:
        order_end = pd.NaT
        demand_start = pd.NaT
        inventory["average_daily_demand"] = pd.NA

    inventory["days_of_cover"] = (
        inventory["stock_on_hand"]
        / inventory["average_daily_demand"].where(
            inventory["average_daily_demand"].gt(0)
        )
    )
    inventory["inventory_value_estimate"] = (
        inventory["stock_on_hand"] * inventory["unit_price"]
    )
    inventory["potential_overstock_units"] = (
        inventory["stock_on_hand"]
        - inventory["reorder_point"]
        - inventory["safety_stock"]
    ).clip(lower=0)
    inventory["potential_overstock_value"] = (
        inventory["potential_overstock_units"] * inventory["unit_price"]
    )
    inventory["days_since_restock"] = (
        inventory["snapshot_date"] - inventory["last_restock_date"]
    ).dt.days.astype("Float64")
    future_restock_dates = int(inventory["days_since_restock"].lt(0).sum())
    inventory.loc[inventory["days_since_restock"] < 0, "days_since_restock"] = pd.NA

    return inventory, demand_start, order_end, future_restock_dates


def render_inventory_intelligence(data, warehouse_ids):
    inventory, demand_start, order_end, future_restock_dates = build_inventory_view(
        data,
        warehouse_ids,
    )
    heading(
        "Inventory intelligence",
        "Monitor replenishment risk, estimated coverage, stock value, and restock timing.",
    )
    st.caption(
        "The page uses the latest snapshot for each product and warehouse. "
        "Inventory value is estimated using product unit price, not acquisition cost. "
        "Days of cover use order quantities from the latest 90 days of available order history."
    )
    if inventory.empty:
        st.info("Select at least one warehouse in the sidebar to view inventory.")
        return
    if pd.notna(order_end):
        latest_inventory_date = inventory["snapshot_date"].max()
        st.caption(
            f"Demand window: {demand_start:%b %d, %Y} to {order_end:%b %d, %Y}. "
            f"Latest inventory snapshot: {latest_inventory_date:%b %d, %Y}."
        )
        history_gap_days = (latest_inventory_date - order_end).days
        if history_gap_days > 90:
            st.warning(
                f"The latest inventory snapshot is {history_gap_days:,} days newer than "
                "the latest order record. Days of cover is a historical estimate and "
                "should not be treated as a current demand forecast."
            )
    below_reorder = inventory["stock_on_hand"].lt(inventory["reorder_point"])
    stockout = inventory["stock_on_hand"].le(0)
    overstock = inventory["potential_overstock_units"].gt(0)
    inventory_value = float(inventory["inventory_value_estimate"].sum())
    median_cover = inventory["days_of_cover"].median()
    metrics = st.columns(5)
    metrics[0].metric("Below reorder point", f"{int(below_reorder.sum()):,}")
    metrics[1].metric(
        "Stock-out risk by current stock",
        f"{int(stockout.sum()):,} ({stockout.mean() * 100:.1f}%)",
    )
    metrics[2].metric("Potential overstock items", f"{int(overstock.sum()):,}")
    metrics[3].metric("Estimated inventory value", money(inventory_value))
    metrics[4].metric(
        "Median days of cover",
        f"{median_cover:.1f} days" if pd.notna(median_cover) else "N/A",
    )
    st.caption(
        "Stock-out means zero or negative on-hand stock. Potential overstock is a screening "
        "proxy: on-hand units above reorder point plus safety stock; the dataset has no "
        "maximum-stock target. Days of cover is unavailable where no recent matching demand exists."
    )
    if future_restock_dates:
        st.warning(
            f"{future_restock_dates:,} inventory records have a last-restock date after "
            "their snapshot date; those records are excluded from restock-age averages."
        )

    at_risk = inventory.loc[below_reorder].copy()
    at_risk["reorder_gap"] = at_risk["stock_on_hand"] - at_risk["reorder_point"]
    stock_vs_reorder = at_risk.nsmallest(15, "reorder_gap").copy()
    stock_vs_reorder["product and warehouse"] = (
        stock_vs_reorder["product_name"].fillna(stock_vs_reorder["product_id"])
        + " · "
        + stock_vs_reorder["warehouse_id"].astype(str)
    )
    warehouse_stock = (
        inventory.assign(
            below_reorder=below_reorder.astype(int),
            stockout=stockout.astype(int),
        )
        .groupby("warehouse_name", as_index=False, dropna=False)
        .agg(
            inventory_items=("product_id", "count"),
            below_reorder=("below_reorder", "sum"),
            stockouts=("stockout", "sum"),
            on_hand_units=("stock_on_hand", "sum"),
        )
    )
    warehouse_stock["below_reorder_pct"] = (
        warehouse_stock["below_reorder"]
        / warehouse_stock["inventory_items"].replace(0, pd.NA)
        * 100
    )
    warehouse_stock["stockout_pct"] = (
        warehouse_stock["stockouts"]
        / warehouse_stock["inventory_items"].replace(0, pd.NA)
        * 100
    )

    abc_distribution = (
        inventory.groupby("abc_class", as_index=False, dropna=False)
        .agg(
            inventory_items=("inventory_id", "count"),
            inventory_value=("inventory_value_estimate", "sum"),
        )
        .sort_values("abc_class")
    )
    overstock_by_product = (
        inventory.groupby("product_name", as_index=False, dropna=False)
        .agg(potential_overstock_value=("potential_overstock_value", "sum"))
        .sort_values("potential_overstock_value", ascending=False)
        .head(12)
    )
    restock_by_warehouse = (
        inventory.groupby("warehouse_name", as_index=False, dropna=False)
        .agg(
            avg_days_since_restock=("days_since_restock", "mean"),
            restock_records=("days_since_restock", "count"),
        )
        .dropna(subset=["avg_days_since_restock"])
        .sort_values("avg_days_since_restock", ascending=False)
    )

    first_row, second_row = st.columns(2)
    with first_row:
        show_dashboard_bars(
            stock_vs_reorder,
            "product and warehouse",
            ["stock_on_hand", "reorder_point"],
            "Stock vs reorder point",
            "Items below their reorder point, comparing on-hand and reorder units",
            horizontal=True,
        )
    with second_row:
        show_dashboard_bars(
            warehouse_stock.sort_values("on_hand_units", ascending=False),
            "warehouse_name",
            ["on_hand_units"],
            "Warehouse stock distribution",
            "Total on-hand units distributed across selected warehouses",
            horizontal=True,
        )

    first_row, second_row = st.columns(2)
    with first_row:
        show_dashboard_bars(
            abc_distribution,
            "abc_class",
            ["inventory_value"],
            "Inventory value by ABC class",
            "Estimated inventory value across A, B, and C classes",
        )
    with second_row:
        show_dashboard_bars(
            overstock_by_product,
            "product_name",
            ["potential_overstock_value"],
            "Potential overstock value by product",
            "Estimated value of stock above reorder point plus safety stock by product",
            horizontal=True,
        )

    show_dashboard_bars(
        restock_by_warehouse,
        "warehouse_name",
        ["avg_days_since_restock"],
        "Average time since last restock",
        "Average days since the most recent restock recorded at each warehouse",
        horizontal=True,
    )
    st.subheader("Warehouse stock-out and reorder risk")
    st.dataframe(
        warehouse_stock.sort_values("below_reorder_pct", ascending=False).rename(
            columns={
                "warehouse_name": "Warehouse",
                "inventory_items": "Inventory items",
                "on_hand_units": "On-hand units",
                "below_reorder": "Below reorder point",
                "below_reorder_pct": "Below reorder point %",
                "stockouts": "Stock-out items",
                "stockout_pct": "Stock-out items %",
            }
        ),
        hide_index=True,
        width="stretch",
        alt="Warehouse stock totals, stock-outs, and the share of items below reorder point",
    )
    st.subheader("Inventory requiring attention")
    inventory_display = at_risk.sort_values("reorder_gap").head(100)[
        [
            "product_id",
            "product_name",
            "warehouse_id",
            "stock_on_hand",
            "reorder_point",
            "safety_stock",
            "days_of_cover",
            "last_restock_date",
        ]
    ].rename(
        columns={
            "product_id": "Product ID",
            "product_name": "Product",
            "warehouse_id": "Warehouse",
            "stock_on_hand": "On hand",
            "reorder_point": "Reorder point",
            "safety_stock": "Safety stock",
            "days_of_cover": "Days of cover",
            "last_restock_date": "Last restock date",
        }
    )
    st.dataframe(
        inventory_display,
        hide_index=True,
        width="stretch",
        alt="Inventory items with on-hand stock below their reorder point",
    )


def build_supplier_view(data):
    products_by_supplier = (
        data["Products"].groupby("supplier_id").size().rename("product_count")
    )
    suppliers = data["Suppliers"].copy().merge(
        products_by_supplier,
        left_on="supplier_id",
        right_index=True,
        how="left",
    )
    suppliers["product_count"] = suppliers["product_count"].fillna(0).astype(int)
    suppliers["supplier_label"] = (
        suppliers["supplier_name"].fillna("Unknown")
        + " · "
        + suppliers["supplier_id"].astype(str)
    )
    lead_time_variability = (
        suppliers.groupby("category", as_index=False, dropna=False)
        .agg(
            supplier_count=("supplier_id", "nunique"),
            average_lead_time=("lead_time_days", "mean"),
            lead_time_std_dev=("lead_time_days", "std"),
        )
        .sort_values("lead_time_std_dev", ascending=False)
    )
    status_distribution = (
        suppliers.assign(
            status=suppliers["status"].fillna("Unknown").astype(str).str.strip()
        )
        .groupby("status", as_index=False)
        .agg(suppliers=("supplier_id", "nunique"))
        .sort_values("suppliers", ascending=False)
    )
    return suppliers, lead_time_variability, status_distribution


def render_supplier_intelligence(data):
    suppliers, lead_time_variability, status_distribution = build_supplier_view(data)
    heading(
        "Supplier intelligence",
        "Compare reported lead times, ratings, supplier status, and product coverage.",
    )
    st.caption(
        "Supplier master data contains one reported lead-time value per supplier. "
        "The variability chart compares suppliers within categories; historical "
        "within-supplier lead-time changes cannot be calculated from this extract."
    )
    if suppliers.empty:
        st.info("No supplier records are available.")
        return

    metrics = st.columns(4)
    metrics[0].metric("Suppliers", f"{suppliers['supplier_id'].nunique():,}")
    metrics[1].metric(
        "Average reported lead time",
        f"{suppliers['lead_time_days'].mean():.1f} days",
    )
    metrics[2].metric("Average supplier rating", f"{suppliers['rating'].mean():.2f} / 5")
    metrics[3].metric("Products linked to suppliers", f"{int(suppliers['product_count'].sum()):,}")

    lead_time_ranking = suppliers.nlargest(15, "lead_time_days")
    rating_comparison = suppliers.nlargest(15, "rating")
    product_ranking = suppliers.nlargest(15, "product_count")

    first_row, second_row = st.columns(2)
    with first_row:
        show_dashboard_bars(
            lead_time_ranking,
            "supplier_label",
            ["lead_time_days"],
            "Reported lead-time ranking",
            "Suppliers with the longest reported lead times",
            horizontal=True,
        )
    with second_row:
        show_dashboard_bars(
            rating_comparison,
            "supplier_label",
            ["rating"],
            "Supplier rating comparison",
            "Highest-rated suppliers in the supplier master data",
            horizontal=True,
        )

    first_row, second_row = st.columns(2)
    with first_row:
        show_dashboard_bars(
            status_distribution,
            "status",
            ["suppliers"],
            "Supplier status distribution",
            "Supplier counts by current recorded status",
        )
    with second_row:
        show_dashboard_bars(
            product_ranking,
            "supplier_label",
            ["product_count"],
            "Supplier-wise product count",
            "Number of products associated with each supplier",
            horizontal=True,
        )

    show_dashboard_bars(
        lead_time_variability.dropna(subset=["lead_time_std_dev"]),
        "category",
        ["lead_time_std_dev"],
        "Lead-time variability across suppliers by category",
        "Standard deviation of reported supplier lead times within each product category",
    )
    st.subheader("Supplier rating vs. reported lead time")
    scatter_data = suppliers[
        ["supplier_label", "lead_time_days", "rating"]
    ].dropna()
    st.echarts_chart(
        {
            "tooltip": {"trigger": "item"},
            "dataset": {"source": scatter_data},
            "xAxis": {"type": "value", "name": "Reported lead time (days)"},
            "yAxis": {"type": "value", "name": "Rating"},
            "series": [
                {
                    "type": "scatter",
                    "encode": {
                        "x": "lead_time_days",
                        "y": "rating",
                        "tooltip": ["supplier_label", "lead_time_days", "rating"],
                    },
                }
            ],
        },
        height=400,
        alt="Supplier ratings compared with reported lead times; each point is one supplier",
    )
    supplier_performance = suppliers[
        [
            "supplier_id",
            "supplier_name",
            "category",
            "status",
            "lead_time_days",
            "rating",
            "product_count",
        ]
    ].sort_values(["lead_time_days", "rating"], ascending=[False, False]).rename(
        columns={
            "supplier_id": "Supplier ID",
            "supplier_name": "Supplier",
            "category": "Category",
            "status": "Status",
            "lead_time_days": "Reported lead time (days)",
            "rating": "Rating",
            "product_count": "Product count",
        }
    )
    st.subheader("Supplier performance table")
    st.dataframe(
        supplier_performance,
        hide_index=True,
        width="stretch",
        alt="Supplier comparison by status, reported lead time, rating, and linked product count",
    )


def render_data_quality(audit, data):
    with st.expander("Data quality, cleaned tables & downloads"):
        st.markdown(
            "The app loads all eight datasets from the selected CSV or MySQL source, "
            "removes blank/`Unnamed` columns, trims text, drops wholly blank and exact "
            "duplicate rows, and parses date columns. "
            "Other missing values are retained and reported instead of silently imputed."
        )
        st.dataframe(
            audit,
            hide_index=True,
            width="stretch",
            alt="Cleaning summary and selected source for all datasets",
        )
        table_tabs = st.tabs(list(data.keys()))
        for tab, (name, frame) in zip(table_tabs, data.items()):
            with tab:
                st.caption(f"{len(frame):,} rows · {len(frame.columns)} columns")
                st.dataframe(
                    frame,
                    hide_index=True,
                    width="stretch",
                    alt=f"Cleaned {name.lower()} dataset",
                )
                st.download_button(
                    label=f"Download cleaned {name.lower()} CSV",
                    data=frame.to_csv(index=False).encode("utf-8-sig"),
                    file_name=f"{name.lower().replace(' ', '_')}_cleaned.csv",
                    mime="text/csv",
                    key=f"download_{name}",
                )


def main():
    source = st.sidebar.selectbox(
        "Data source",
        options=["CSV files", "MySQL database"],
        index=0,
        key="data_source",
    )
    try:
        if source == "MySQL database":
            db_password = os.environ.get("DB_PASSWORD")
            if db_password is None:
                raise RuntimeError(
                    "MySQL mode needs the DB_PASSWORD environment variable. "
                    "Set DB_USER, DB_PASSWORD, DB_HOST, DB_PORT, and DB_NAME "
                    "before starting Streamlit."
                )
            try:
                db_port = int(os.environ.get("DB_PORT", "3306"))
            except ValueError as exc:
                raise RuntimeError("DB_PORT must be a valid port number.") from exc

            db_host = os.environ.get("DB_HOST", "localhost")
            db_name = os.environ.get(
                "DB_NAME",
                "supply_chain_Logistics_Analytics",
            )
            data, audit = load_mysql_datasets(
                db_host,
                db_port,
                os.environ.get("DB_USER", "root"),
                db_password,
                db_name,
            )
        else:
            data, audit = load_datasets()
    except (FileNotFoundError, RuntimeError) as exc:
        st.error(str(exc))
        st.stop()

    pages = [
        "Supply Chain Performance",
        "Carrier & Logistics Performance",
        "Profitability Analysis",
        "Inventory Intelligence",
        "Supplier Intelligence",
    ]
    st.sidebar.markdown("## SUPPLY CHAIN")
    st.sidebar.caption("OPERATIONS INTELLIGENCE")
    if source == "MySQL database":
        st.sidebar.caption(
            f"MySQL · {os.environ.get('DB_HOST', 'localhost')}/"
            f"{os.environ.get('DB_NAME', 'supply_chain_Logistics_Analytics')} "
            "· refreshes every 5 minutes"
        )
    else:
        st.sidebar.caption(f"CSV · {DATA_DIR}")
    appearance = st.sidebar.selectbox(
        "Appearance",
        options=list(THEMES),
        index=0,
    )
    apply_theme(appearance)
    st.sidebar.markdown("---")
    order_dates = data["Orders"]["order_date"].dropna()
    years = sorted(int(year) for year in order_dates.dt.year.unique())
    months = list(range(1, 13))
    warehouse_names = {}
    for row in data["Warehouses"].itertuples(index=False):
        warehouse_names[f"{row.warehouse_name} · {row.warehouse_id}"] = row.warehouse_id
    selected_years = st.sidebar.multiselect("Year", years, default=years)
    selected_months = st.sidebar.multiselect(
        "Month",
        months,
        default=months,
        format_func=lambda month: pd.Timestamp(2000, month, 1).strftime("%B"),
    )
    selected_warehouse_names = st.sidebar.multiselect(
        "Warehouse",
        list(warehouse_names),
        default=list(warehouse_names),
    )
    selected_warehouse_ids = [
        warehouse_names[name] for name in selected_warehouse_names
    ]
    view = make_dashboard_data(
        data,
        selected_years,
        selected_months,
        selected_warehouse_ids,
    )
    if view["unpriced_order_count"]:
        st.warning(
            f"{view['unpriced_order_count']:,} selected orders have no matching product "
            "price; their sales are omitted while any shipment freight remains counted."
        )
    page = st.sidebar.radio("Dashboard", pages, label_visibility="collapsed")

    if page == pages[0]:
        render_supply_chain(view, data)
    elif page == pages[1]:
        render_carrier_logistics(data, view)
    elif page == pages[2]:
        render_profitability(view, data["Warehouses"])
    elif page == pages[3]:
        render_inventory_intelligence(data, selected_warehouse_ids)
    else:
        render_supplier_intelligence(data)

    render_data_quality(audit, data)
    st.sidebar.markdown("---")
    st.sidebar.caption(f"{len(DATASETS)} datasets · cleaned on load")


if __name__ == "__main__":
    main()
