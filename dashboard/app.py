
import sys
import logging
import html
import streamlit.components.v1 as components

from decimal import Decimal
from pathlib import Path

import streamlit as st
import plotly.graph_objects as go
import psycopg2


# =========================================================
# 1. PROJECT CONFIGURATION
# =========================================================

BASE_DIR = Path(__file__).resolve().parents[1]

if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

LOG_DIR = BASE_DIR / "logs"
LOG_DIR.mkdir(exist_ok=True)

logging.basicConfig(
    filename=LOG_DIR / "dashboard.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    encoding="utf-8"
)

logger = logging.getLogger(__name__)

from config.database import DB_CONFIG


# =========================================================
# 2. STREAMLIT PAGE CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="Food Analytics Dashboard",
    page_icon="🍽️",
    layout="wide",
    initial_sidebar_state="expanded"
)


# =========================================================
# 3. CUSTOM CSS
# =========================================================

st.markdown("""
<style>

    .stApp {
        background-color: #111827;
        color: #F8FAFC;
    }

    [data-testid="stSidebar"] {
        background-color: #172033;
        border-right: 1px solid #29364D;
    }

    [data-testid="stSidebar"] h1,
    [data-testid="stSidebar"] h2,
    [data-testid="stSidebar"] h3 {
        color: #F8FAFC;
    }

    h1, h2, h3 {
        color: #F8FAFC;
    }

    p, label {
        color: #CBD5E1;
    }

    [data-testid="stMetric"] {
        background-color: #1E293B;
        border: 1px solid #334155;
        padding: 18px;
        border-radius: 12px;
    }

    [data-testid="stMetricLabel"] {
        color: #94A3B8;
    }

    [data-testid="stMetricValue"] {
        color: #60A5FA;
    }

    [data-testid="stMetricDelta"] {
        color: #34D399;
    }

    div[data-testid="stPlotlyChart"] {
        background-color: #1E293B;
        border: 1px solid #334155;
        border-radius: 12px;
        padding: 8px;
    }

    .dashboard-subtitle {
        color: #94A3B8;
        font-size: 14px;
    }

    .section-caption {
        color: #94A3B8;
        font-size: 13px;
    }

    hr {
        border-color: #334155;
    }

</style>
""", unsafe_allow_html=True)


# =========================================================
# 4. DATABASE CONNECTION
# =========================================================

@st.cache_data(ttl=300, show_spinner=False)
def get_data(query, params=()):

    connection = None

    try:
        connection = psycopg2.connect(**DB_CONFIG)

        with connection.cursor() as cursor:

            cursor.execute(query, params)

            columns = [
                description[0]
                for description in cursor.description
            ]

            rows = cursor.fetchall()

            result = [
                dict(zip(columns, row))
                for row in rows
            ]

        return result

    except Exception as error:

        logger.exception("Database query gagal")

        st.error(
            "Terjadi kesalahan saat mengambil data dari PostgreSQL."
        )

        with st.expander("Detail kesalahan"):
            st.code(str(error))

        return []

    finally:

        if connection:
            connection.close()


# =========================================================
# 5. HELPER FUNCTIONS
# =========================================================

def to_number(value):

    if value is None:
        return 0

    return float(value)


def format_number(value):

    return f"{value:,.0f}"


def format_decimal(value):

    return f"{value:,.2f}"


# =========================================================
# SCROLLABLE HTML TABLE
# =========================================================

def render_scrollable_table(
    data,
    height=400,
    column_labels=None
):

    if not data:
        st.info("Tidak ada data untuk ditampilkan.")
        return

    columns = list(data[0].keys())

    table_html = f"""
    <!DOCTYPE html>
    <html>
    <head>
    <meta charset="UTF-8">

    <style>

        * {{
            box-sizing: border-box;
        }}

        body {{
            margin: 0;
            padding: 0;
            background: #111827;
            font-family: Arial, sans-serif;
        }}

        .table-container {{
            height: {height}px;
            width: 100%;
            overflow: auto;
            border: 1px solid #334155;
            border-radius: 10px;
            background: #1E293B;
        }}

        table {{
            width: 100%;
            border-collapse: separate;
            border-spacing: 0;
            color: #CBD5E1;
            font-size: 13px;
            white-space: nowrap;
        }}

        th {{
            position: sticky;
            top: 0;
            z-index: 2;
            background: #172033;
            color: #60A5FA;
            padding: 13px 15px;
            text-align: left;
            border-bottom: 1px solid #475569;
        }}

        td {{
            padding: 11px 15px;
            border-bottom: 1px solid #334155;
        }}

        tr:nth-child(even) td {{
            background: #172033;
        }}

        tr:nth-child(odd) td {{
            background: #1E293B;
        }}

        ::-webkit-scrollbar {{
            width: 9px;
            height: 9px;
        }}

        ::-webkit-scrollbar-track {{
            background: #172033;
        }}

        ::-webkit-scrollbar-thumb {{
            background: #475569;
            border-radius: 10px;
        }}

        ::-webkit-scrollbar-thumb:hover {{
            background: #64748B;
        }}

    </style>
    </head>

    <body>

    <div class="table-container">

    <table>

        <thead>
            <tr>
    """

    for column in columns:

        label = (
            column_labels.get(column, column)
            if column_labels
            else column
        )

        table_html += (
            f"<th>{html.escape(str(label))}</th>"
        )

    table_html += """
            </tr>
        </thead>

        <tbody>
    """

    for row in data:

        table_html += "<tr>"

        for column in columns:

            value = row.get(column)

            if value is None:

                display_value = "-"

            elif isinstance(value, Decimal):

                if value == value.to_integral_value():
                    display_value = f"{value:,.0f}"
                else:
                    display_value = f"{value:,.2f}"

            elif isinstance(value, float):

                display_value = f"{value:,.2f}"

            elif isinstance(value, int):

                display_value = f"{value:,}"

            else:

                display_value = str(value)

            table_html += (
                f"<td>{html.escape(display_value)}</td>"
            )

        table_html += "</tr>"

    table_html += """
        </tbody>

    </table>

    </div>

    </body>
    </html>
    """

    components.html(
        table_html,
        height=height + 5,
        scrolling=False
    )


# =========================================================
# CHART FUNCTIONS
# =========================================================

def make_chart_layout(
    fig,
    title,
    x_title,
    y_title,
    height=400
):

    fig.update_layout(
        title=dict(
            text=title,
            font=dict(size=17, color="#F8FAFC")
        ),
        xaxis_title=x_title,
        yaxis_title=y_title,
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(
            color="#CBD5E1",
            family="Arial"
        ),
        height=height,
        margin=dict(l=25, r=25, t=65, b=45),
        hovermode="closest"
    )

    return fig


def create_bar_chart(
    labels,
    values,
    title,
    x_title,
    y_title,
    horizontal=False
):

    fig = go.Figure()

    if horizontal:

        fig.add_trace(
            go.Bar(
                x=values,
                y=labels,
                orientation="h",
                marker_color="#3B82F6",
                hovertemplate=(
                    "%{y}<br>"
                    "Pesanan: %{x:,.0f}"
                    "<extra></extra>"
                )
            )
        )

        fig.update_layout(
            yaxis=dict(categoryorder="total ascending")
        )

    else:

        fig.add_trace(
            go.Bar(
                x=labels,
                y=values,
                marker_color="#3B82F6",
                hovertemplate=(
                    "%{x}<br>"
                    "Pesanan: %{y:,.0f}"
                    "<extra></extra>"
                )
            )
        )

    return make_chart_layout(
        fig,
        title,
        x_title,
        y_title
    )


def get_demand_filter(
    week_start,
    week_end,
    category,
    cuisine
):

    conditions = [
        "f.data_split = 'train'",
        "f.num_orders IS NOT NULL",
        "f.week_key BETWEEN %s AND %s"
    ]

    params = [
        week_start,
        week_end
    ]

    if category != "Semua":

        conditions.append("m.category = %s")
        params.append(category)

    if cuisine != "Semua":

        conditions.append("m.cuisine = %s")
        params.append(cuisine)

    return " AND ".join(conditions), tuple(params)


# =========================================================
# 6. LOAD FILTER OPTIONS
# =========================================================

week_data = get_data("""
    SELECT
        MIN(week_key) AS min_week,
        MAX(week_key) AS max_week
    FROM mart_weekly_demand
""")

category_options = get_data("""
    SELECT DISTINCT category
    FROM dim_meal
    WHERE category IS NOT NULL
    ORDER BY category
""")

cuisine_options = get_data("""
    SELECT DISTINCT cuisine
    FROM dim_meal
    WHERE cuisine IS NOT NULL
    ORDER BY cuisine
""")

if not week_data or week_data[0]["min_week"] is None:

    st.error("Data minggu tidak ditemukan di database.")
    st.stop()


min_week = int(week_data[0]["min_week"])
max_week = int(week_data[0]["max_week"])


# =========================================================
# 7. SIDEBAR NAVIGATION AND FILTERS
# =========================================================

st.sidebar.markdown(
    """
    <h2 style="color:#60A5FA;">🍽️ Food Analytics</h2>
    <p style="color:#94A3B8; font-size:13px;">
    Enterprise Data Systems Project
    </p>
    """,
    unsafe_allow_html=True
)

st.sidebar.divider()

page = st.sidebar.radio(
    "NAVIGASI",
    [
        "Ringkasan",
        "Analisis Permintaan",
        "Promosi & Harga",
        "Resep & Nutrisi"
    ]
)

st.sidebar.divider()

st.sidebar.markdown("### Filter Data")

category_list = ["Semua"] + [
    row["category"]
    for row in category_options
]

cuisine_list = ["Semua"] + [
    row["cuisine"]
    for row in cuisine_options
]


# Reset filter
if "reset_filters" not in st.session_state:
    st.session_state.reset_filters = False

if st.session_state.reset_filters:

    st.session_state.week_range = (min_week, max_week)
    st.session_state.selected_category = "Semua"
    st.session_state.selected_cuisine = "Semua"

    st.session_state.reset_filters = False


week_range = st.sidebar.slider(
    "Rentang Minggu",
    min_value=min_week,
    max_value=max_week,
    value=(min_week, max_week),
    key="week_range"
)

selected_category = st.sidebar.selectbox(
    "Kategori Makanan",
    category_list,
    key="selected_category"
)

selected_cuisine = st.sidebar.selectbox(
    "Cuisine",
    cuisine_list,
    key="selected_cuisine"
)

st.sidebar.divider()

if st.sidebar.button(
    "Reset Filter",
    use_container_width=True
):

    st.session_state.reset_filters = True
    st.rerun()

st.sidebar.caption(
    "Sumber data: Food Demand Forecasting, "
    "Food.com Recipes, dan USDA FoodData Central."
)

week_start, week_end = week_range

where_clause, filter_params = get_demand_filter(
    week_start,
    week_end,
    selected_category,
    selected_cuisine
)


# =========================================================
# 8. LOAD FILTERED FOOD DEMAND DATA
# =========================================================

kpi_data = get_data(f"""
    SELECT
        COALESCE(SUM(f.num_orders), 0) AS total_orders,
        COUNT(*) AS total_records,
        COALESCE(AVG(f.num_orders), 0) AS average_orders
    FROM fact_food_demand f
    JOIN dim_meal m
        ON f.meal_key = m.meal_key
    WHERE {where_clause}
""", filter_params)


weekly_data = get_data(f"""
    SELECT
        f.week_key,
        SUM(f.num_orders) AS total_orders,
        AVG(f.num_orders) AS average_orders,
        COUNT(*) AS total_records
    FROM fact_food_demand f
    JOIN dim_meal m
        ON f.meal_key = m.meal_key
    WHERE {where_clause}
    GROUP BY f.week_key
    ORDER BY f.week_key
""", filter_params)


category_data = get_data(f"""
    SELECT
        m.category,
        SUM(f.num_orders) AS total_orders,
        AVG(f.num_orders) AS average_orders,
        COUNT(*) AS total_records
    FROM fact_food_demand f
    JOIN dim_meal m
        ON f.meal_key = m.meal_key
    WHERE {where_clause}
    GROUP BY m.category
    ORDER BY total_orders DESC
""", filter_params)


cuisine_data = get_data(f"""
    SELECT
        m.cuisine,
        SUM(f.num_orders) AS total_orders,
        AVG(f.num_orders) AS average_orders,
        COUNT(*) AS total_records
    FROM fact_food_demand f
    JOIN dim_meal m
        ON f.meal_key = m.meal_key
    WHERE {where_clause}
    GROUP BY m.cuisine
    ORDER BY total_orders DESC
""", filter_params)


center_data = get_data(f"""
    SELECT
        f.center_key,
        SUM(f.num_orders) AS total_orders,
        AVG(f.num_orders) AS average_orders,
        COUNT(*) AS total_records
    FROM fact_food_demand f
    JOIN dim_meal m
        ON f.meal_key = m.meal_key
    WHERE {where_clause}
    GROUP BY f.center_key
    ORDER BY total_orders DESC
    LIMIT 10
""", filter_params)


# =========================================================
# 9. DASHBOARD HEADER
# =========================================================

st.title("Food Demand & Inventory Analytics")

st.markdown(
    '<p class="dashboard-subtitle">'
    'Dashboard analisis permintaan makanan, promosi, '
    'resep, dan informasi nutrisi untuk mendukung '
    'pengambilan keputusan UMKM F&B.'
    '</p>',
    unsafe_allow_html=True
)

st.divider()


# =========================================================
# PAGE 1: RINGKASAN
# =========================================================

if page == "Ringkasan":

    st.subheader("Ringkasan Performa")

    if kpi_data:

        kpi = kpi_data[0]

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Total Pesanan",
            format_number(to_number(kpi["total_orders"]))
        )

        col2.metric(
            "Jumlah Transaksi",
            format_number(to_number(kpi["total_records"]))
        )

        col3.metric(
            "Rata-rata Pesanan",
            format_decimal(to_number(kpi["average_orders"]))
        )

    st.caption(
        f"Week Key: {week_start}–{week_end} | "
        f"Kategori: {selected_category} | "
        f"Cuisine: {selected_cuisine}"
    )

    st.divider()

    col1, col2 = st.columns(2)

    with col1:

        if category_data:

            fig = create_bar_chart(
                [row["category"] for row in category_data],
                [
                    to_number(row["total_orders"])
                    for row in category_data
                ],
                "Permintaan Berdasarkan Kategori",
                "Kategori",
                "Total Pesanan"
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

    with col2:

        if cuisine_data:

            fig = go.Figure(
                go.Pie(
                    labels=[
                        row["cuisine"]
                        for row in cuisine_data
                    ],
                    values=[
                        to_number(row["total_orders"])
                        for row in cuisine_data
                    ],
                    hole=0.55
                )
            )

            fig.update_layout(
                title="Distribusi Pesanan Berdasarkan Cuisine",
                template="plotly_dark",
                paper_bgcolor="rgba(0,0,0,0)",
                height=400
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

    st.divider()

    st.subheader("Tren Permintaan Mingguan")

    if weekly_data:

        fig = go.Figure()

        fig.add_trace(
            go.Scatter(
                x=[
                    row["week_key"]
                    for row in weekly_data
                ],
                y=[
                    to_number(row["total_orders"])
                    for row in weekly_data
                ],
                mode="lines+markers",
                fill="tozeroy",
                line=dict(
                    color="#3B82F6",
                    width=3
                ),
                name="Total Pesanan",
                hovertemplate=(
                    "Minggu: %{x}<br>"
                    "Pesanan: %{y:,.0f}"
                    "<extra></extra>"
                )
            )
        )

        make_chart_layout(
            fig,
            "Tren Total Pesanan per Minggu",
            "Week Key",
            "Total Pesanan"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    st.divider()

    st.subheader("10 Fulfillment Center Teratas")

    if center_data:

        fig = create_bar_chart(
            [
                str(row["center_key"])
                for row in center_data
            ],
            [
                to_number(row["total_orders"])
                for row in center_data
            ],
            "Top 10 Fulfillment Center",
            "Center Key",
            "Total Pesanan"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )


# =========================================================
# PAGE 2: ANALISIS PERMINTAAN
# =========================================================

elif page == "Analisis Permintaan":

    st.subheader("Analisis Permintaan Makanan")

    if kpi_data:

        kpi = kpi_data[0]

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Total Pesanan",
            format_number(to_number(kpi["total_orders"]))
        )

        col2.metric(
            "Jumlah Transaksi",
            format_number(to_number(kpi["total_records"]))
        )

        col3.metric(
            "Rata-rata Pesanan",
            format_decimal(to_number(kpi["average_orders"]))
        )

    st.divider()

    st.subheader("Tren Permintaan Mingguan")

    if weekly_data:

        fig = create_bar_chart(
            [
                str(row["week_key"])
                for row in weekly_data
            ],
            [
                to_number(row["total_orders"])
                for row in weekly_data
            ],
            "Total Pesanan per Minggu",
            "Week Key",
            "Total Pesanan"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    col1, col2 = st.columns(2)

    with col1:

        if category_data:

            fig = create_bar_chart(
                [
                    row["category"]
                    for row in category_data
                ],
                [
                    to_number(row["total_orders"])
                    for row in category_data
                ],
                "Permintaan per Kategori",
                "Total Pesanan",
                "Kategori",
                horizontal=True
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

    with col2:

        if cuisine_data:

            fig = create_bar_chart(
                [
                    row["cuisine"]
                    for row in cuisine_data
                ],
                [
                    to_number(row["total_orders"])
                    for row in cuisine_data
                ],
                "Permintaan per Cuisine",
                "Cuisine",
                "Total Pesanan"
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

    st.divider()

    st.subheader("Detail Permintaan Mingguan")

    render_scrollable_table(
        weekly_data,
        height=400,
        column_labels={
            "week_key": "Minggu",
            "total_orders": "Total Pesanan",
            "average_orders": "Rata-rata Pesanan",
            "total_records": "Jumlah Data"
        }
    )

    st.subheader("Detail Kategori Makanan")

    render_scrollable_table(
        category_data,
        height=350,
        column_labels={
            "category": "Kategori",
            "total_orders": "Total Pesanan",
            "average_orders": "Rata-rata Pesanan",
            "total_records": "Jumlah Data"
        }
    )


# =========================================================
# PAGE 3: PROMOSI & HARGA
# =========================================================

elif page == "Promosi & Harga":

    st.subheader("Analisis Promosi dan Harga")

    st.caption(
        f"Filter aktif: Week Key {week_start}–{week_end} | "
        f"{selected_category} | {selected_cuisine}"
    )

    promotion_data = get_data(f"""

        SELECT
            'Email Promotion' AS promotion_type,
            f.emailer_for_promotion::TEXT AS promotion_status,
            SUM(f.num_orders) AS total_orders,
            AVG(f.num_orders) AS average_orders,
            COUNT(*) AS total_records
        FROM fact_food_demand f
        JOIN dim_meal m
            ON f.meal_key = m.meal_key
        WHERE {where_clause}
        GROUP BY f.emailer_for_promotion

        UNION ALL

        SELECT
            'Homepage Featured' AS promotion_type,
            f.homepage_featured::TEXT AS promotion_status,
            SUM(f.num_orders) AS total_orders,
            AVG(f.num_orders) AS average_orders,
            COUNT(*) AS total_records
        FROM fact_food_demand f
        JOIN dim_meal m
            ON f.meal_key = m.meal_key
        WHERE {where_clause}
        GROUP BY f.homepage_featured

        ORDER BY promotion_type, promotion_status

    """, filter_params + filter_params)

    discount_data = get_data(f"""

        SELECT
            CASE
                WHEN base_price <= 0 THEN 'Unknown'

                WHEN (
                    (base_price - checkout_price)
                    / base_price
                ) * 100 <= 0 THEN 'No Discount'

                WHEN (
                    (base_price - checkout_price)
                    / base_price
                ) * 100 <= 10 THEN 'Low'

                WHEN (
                    (base_price - checkout_price)
                    / base_price
                ) * 100 <= 30 THEN 'Medium'

                ELSE 'High'
            END AS discount_category,

            SUM(num_orders) AS total_orders,
            AVG(num_orders) AS average_orders,

            AVG(
                (
                    (base_price - checkout_price)
                    / NULLIF(base_price, 0)
                ) * 100
            ) AS average_discount_percentage,

            COUNT(*) AS total_records

        FROM fact_food_demand f
        JOIN dim_meal m
            ON f.meal_key = m.meal_key

        WHERE {where_clause}

        GROUP BY discount_category
        ORDER BY total_orders DESC

    """, filter_params)

    st.divider()

    st.subheader("Dampak Promosi terhadap Pesanan")

    if promotion_data:

        fig = go.Figure()

        promotion_types = list(dict.fromkeys(
            row["promotion_type"]
            for row in promotion_data
        ))

        for promotion_type in promotion_types:

            selected = [
                row for row in promotion_data
                if row["promotion_type"] == promotion_type
            ]

            fig.add_trace(
                go.Bar(
                    name=promotion_type,
                    x=[
                        "Tidak Aktif"
                        if row["promotion_status"] == "0"
                        else "Aktif"
                        for row in selected
                    ],
                    y=[
                        to_number(row["average_orders"])
                        for row in selected
                    ]
                )
            )

        fig.update_layout(
            barmode="group",
            title="Rata-rata Pesanan Berdasarkan Promosi",
            xaxis_title="Status Promosi",
            yaxis_title="Rata-rata Pesanan",
            template="plotly_dark",
            paper_bgcolor="rgba(0,0,0,0)",
            height=420
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

        render_scrollable_table(
            promotion_data,
            height=300,
            column_labels={
                "promotion_type": "Jenis Promosi",
                "promotion_status": "Status",
                "total_orders": "Total Pesanan",
                "average_orders": "Rata-rata Pesanan",
                "total_records": "Jumlah Data"
            }
        )

    st.divider()

    st.subheader("Analisis Kategori Diskon")

    if discount_data:

        col1, col2 = st.columns(2)

        with col1:

            fig = create_bar_chart(
                [
                    row["discount_category"]
                    for row in discount_data
                ],
                [
                    to_number(row["total_orders"])
                    for row in discount_data
                ],
                "Total Pesanan per Kategori Diskon",
                "Kategori Diskon",
                "Total Pesanan"
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

        with col2:

            fig = create_bar_chart(
                [
                    row["discount_category"]
                    for row in discount_data
                ],
                [
                    to_number(row["average_orders"])
                    for row in discount_data
                ],
                "Rata-rata Pesanan per Kategori Diskon",
                "Kategori Diskon",
                "Rata-rata Pesanan"
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

        render_scrollable_table(
            discount_data,
            height=300,
            column_labels={
                "discount_category": "Kategori Diskon",
                "total_orders": "Total Pesanan",
                "average_orders": "Rata-rata Pesanan",
                "average_discount_percentage": "Rata-rata Diskon (%)",
                "total_records": "Jumlah Data"
            }
        )


# =========================================================
# PAGE 4: RESEP & NUTRISI
# =========================================================

elif page == "Resep & Nutrisi":

    st.subheader("Analisis Resep dan Nutrisi")

    st.caption(
        "Eksplorasi data Food.com Recipes dan "
        "USDA FoodData Central."
    )

    ingredient_data = get_data("""
        SELECT
            rank,
            ingredient,
            usage_count
        FROM mart_top_ingredients
        ORDER BY rank
    """)

    nutrition_data = get_data("""
        SELECT
            nutrient_name,
            unit_name,
            total_records,
            average_amount,
            minimum_amount,
            maximum_amount
        FROM mart_nutrition_summary
        ORDER BY nutrient_name, unit_name
    """)

    st.divider()

    st.subheader("20 Bahan yang Paling Sering Digunakan")

    if ingredient_data:

        fig = create_bar_chart(
            [
                row["ingredient"]
                for row in ingredient_data
            ],
            [
                to_number(row["usage_count"])
                for row in ingredient_data
            ],
            "Top 20 Ingredients",
            "Jumlah Penggunaan",
            "Bahan",
            horizontal=True
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

        render_scrollable_table(
            ingredient_data,
            height=400,
            column_labels={
                "rank": "Peringkat",
                "ingredient": "Bahan Makanan",
                "usage_count": "Jumlah Penggunaan"
            }
        )

    st.divider()

    st.subheader("Eksplorasi Kandungan Nutrisi USDA")

    if nutrition_data:

        nutrient_options = [
            f'{row["nutrient_name"]} ({row["unit_name"]})'
            for row in nutrition_data
        ]

        selected_nutrient = st.selectbox(
            "Pilih Nutrien dan Satuan",
            nutrient_options
        )

        selected_index = nutrient_options.index(
            selected_nutrient
        )

        selected_row = nutrition_data[selected_index]

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Rata-rata Kandungan",
            format_decimal(
                to_number(selected_row["average_amount"])
            )
        )

        col2.metric(
            "Nilai Minimum",
            format_decimal(
                to_number(selected_row["minimum_amount"])
            )
        )

        col3.metric(
            "Nilai Maksimum",
            format_decimal(
                to_number(selected_row["maximum_amount"])
            )
        )

        st.info(
            f'Satuan: {selected_row["unit_name"]} | '
            f'Jumlah data makanan: {selected_row["total_records"]}'
        )

        st.caption(
            "Informasi ini merupakan ringkasan kandungan nutrien "
            "pada data makanan USDA, bukan nilai nutrisi per porsi resep."
        )

        with st.expander("Lihat seluruh data nutrisi"):

            render_scrollable_table(
                nutrition_data,
                height=400,
                column_labels={
                    "nutrient_name": "Nama Nutrien",
                    "unit_name": "Satuan",
                    "total_records": "Jumlah Data",
                    "average_amount": "Rata-rata",
                    "minimum_amount": "Minimum",
                    "maximum_amount": "Maksimum"
                }
            )

    else:

        st.warning("Data nutrisi belum tersedia.")


# =========================================================
# 10. FOOTER
# =========================================================

st.divider()

st.markdown(
    """
    <div style="text-align:center; color:#64748B; font-size:12px;">
        Food Demand & Inventory Analytics<br>
        Enterprise Data Systems Final Project
    </div>
    """,
    unsafe_allow_html=True
)

logger.info(
    "Dashboard berhasil dirender. Halaman: %s",
    page
)