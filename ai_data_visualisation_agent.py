import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.figure_factory as ff

# ---------------- PAGE CONFIG ---------------- #

st.set_page_config(
    page_title="AI Data Visualization Dashboard",
    page_icon="📊",
    layout="wide"
)

# ---------------- SIDEBAR ---------------- #

st.sidebar.title("⚙ Dashboard Settings")

theme = st.sidebar.radio(
    "Choose Theme",
    ["Dark", "Light"]
)

# ---------------- THEME ---------------- #

if theme == "Dark":
    background = "#0E1117"
    text_color = "white"
    card_bg = "#1E1E2F"

else:
    background = "#FFFFFF"
    text_color = "#000000"
    card_bg = "#F3F4F6"

# ---------------- CUSTOM CSS ---------------- #

st.markdown(
    f"""
    <style>

    .stApp {{
        background-color: {background};
        color: {text_color};
    }}

    html, body, [class*="css"] {{
        color: {text_color};
    }}

    h1, h2, h3, h4, h5, h6, p, label, div, span {{
        color: {text_color} !important;
    }}

    section[data-testid="stSidebar"] {{
        background-color: #1E1E2F;
    }}

    .metric-card {{
        background-color: {card_bg};
        padding: 20px;
        border-radius: 15px;
        text-align: center;
        box-shadow: 0px 4px 10px rgba(0,0,0,0.2);
        margin-bottom: 10px;
    }}

    </style>
    """,
    unsafe_allow_html=True
)

# ---------------- TITLE ---------------- #

st.title("📊 AI Data Visualization Dashboard")
st.write("Upload your dataset and explore insights interactively!")

## ---------------- FILE UPLOAD ---------------- #

uploaded_file = st.file_uploader(
    "Upload CSV File",
    type=["csv"]
)

if uploaded_file is not None:

    # RESET POINTER
    uploaded_file.seek(0)

    # TRY MULTIPLE ENCODINGS
    encodings = ["utf-8", "latin1", "ISO-8859-1", "cp1252"]

    df = None

    for enc in encodings:
        try:
            uploaded_file.seek(0)

            df = pd.read_csv(
                uploaded_file,
                encoding=enc,
                on_bad_lines="skip"
            )

            # SUCCESS
            break

        except Exception:
            continue

    # IF STILL FAILED
    if df is None:
        st.error("❌ Could not read this CSV file.")
        st.stop()

    # EMPTY FILE CHECK
    if df.empty:
        st.error("❌ Uploaded CSV is empty.")
        st.stop()

    # NO COLUMNS CHECK
    if len(df.columns) == 0:
        st.error("❌ CSV contains no columns.")
        st.stop()

    st.success("✅ Dataset Loaded Successfully")

    # SHOW PREVIEW
    st.subheader("📄 Dataset Preview")
    st.dataframe(df.head())

# ---------------- MAIN APP ---------------- #

if uploaded_file is not None:

    # Data already loaded and validated above.
    # ---------------- AUTO CLEAN ---------------- #

    for col in df.columns:

        try:
            df[col] = pd.to_numeric(df[col])

        except:
            pass

    # ---------------- DETECT COLUMN TYPES ---------------- #

    numeric_columns = df.select_dtypes(
        include=['number']
    ).columns.tolist()

    categorical_columns = df.select_dtypes(
        include=['object']
    ).columns.tolist()

    # ---------------- FILTERS ---------------- #

    st.sidebar.header("🔍 Dynamic Filters")

    filtered_df = df.copy()

    for col in categorical_columns[:5]:

        options = st.sidebar.multiselect(
            f"Filter by {col}",
            df[col].dropna().unique()
        )

        if options:

            filtered_df = filtered_df[
                filtered_df[col].isin(options)
            ]

    # ---------------- KPI SECTION ---------------- #

    st.subheader("📈 Key Performance Indicators")

    kpi1, kpi2, kpi3, kpi4 = st.columns(4)

    # KPI 1

    with kpi1:

        if numeric_columns:

            total_value = round(
                filtered_df[numeric_columns[0]].sum(),
                2
            )

            st.markdown(
                f"""
                <div class="metric-card">
                <h4>Total {numeric_columns[0]}</h4>
                <h2>{total_value}</h2>
                </div>
                """,
                unsafe_allow_html=True
            )

    # KPI 2

    with kpi2:

        if numeric_columns:

            avg_value = round(
                filtered_df[numeric_columns[0]].mean(),
                2
            )

            st.markdown(
                f"""
                <div class="metric-card">
                <h4>Average {numeric_columns[0]}</h4>
                <h2>{avg_value}</h2>
                </div>
                """,
                unsafe_allow_html=True
            )

    # KPI 3

    with kpi3:

        st.markdown(
            f"""
            <div class="metric-card">
            <h4>Total Rows</h4>
            <h2>{filtered_df.shape[0]}</h2>
            </div>
            """,
            unsafe_allow_html=True
        )

    # KPI 4

    with kpi4:

        st.markdown(
            f"""
            <div class="metric-card">
            <h4>Total Columns</h4>
            <h2>{filtered_df.shape[1]}</h2>
            </div>
            """,
            unsafe_allow_html=True
        )

    # ---------------- DATA PREVIEW ---------------- #

    st.subheader("📄 Dataset Preview")

    st.dataframe(
        filtered_df,
        use_container_width=True
    )

    # ---------------- DATASET INFO ---------------- #

    st.subheader("📊 Dataset Information")

    info1, info2, info3 = st.columns(3)

    with info1:
        st.metric("Rows", filtered_df.shape[0])

    with info2:
        st.metric("Columns", filtered_df.shape[1])

    with info3:
        st.metric(
            "Missing Values",
            filtered_df.isnull().sum().sum()
        )

    # ---------------- VISUALIZATION SECTION ---------------- #

    st.subheader("📉 Interactive Visualizations")

    chart_type = st.selectbox(
        "Select Chart Type",
        [
            "Histogram",
            "Bar Chart",
            "Line Chart",
            "Pie Chart",
            "Scatter Plot",
            "Box Plot",
            "Area Chart",
            "Violin Plot",
            "Density Heatmap"
        ]
    )

    # ---------------- HISTOGRAM ---------------- #

    if chart_type == "Histogram":

        if numeric_columns:

            col = st.selectbox(
                "Select Numeric Column",
                numeric_columns
            )

            fig = px.histogram(
                filtered_df,
                x=col,
                template="plotly_dark" if theme == "Dark" else "plotly"
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

    # ---------------- BAR CHART ---------------- #

    elif chart_type == "Bar Chart":

        if categorical_columns:

            col = st.selectbox(
                "Select Category Column",
                categorical_columns
            )

            counts = (
                filtered_df[col]
                .value_counts()
                .reset_index()
            )

            counts.columns = [col, "Count"]

            fig = px.bar(
                counts,
                x=col,
                y="Count",
                template="plotly_dark" if theme == "Dark" else "plotly"
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

    # ---------------- LINE CHART ---------------- #

    elif chart_type == "Line Chart":

        if numeric_columns:

            col = st.selectbox(
                "Select Numeric Column",
                numeric_columns
            )

            fig = px.line(
                filtered_df,
                y=col,
                template="plotly_dark" if theme == "Dark" else "plotly"
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

    # ---------------- PIE CHART ---------------- #

    elif chart_type == "Pie Chart":

        if categorical_columns:

            col = st.selectbox(
                "Select Category Column",
                categorical_columns
            )

            counts = (
                filtered_df[col]
                .value_counts()
                .reset_index()
            )

            counts.columns = [col, "Count"]

            fig = px.pie(
                counts,
                names=col,
                values="Count",
                template="plotly_dark" if theme == "Dark" else "plotly"
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

    # ---------------- SCATTER ---------------- #

    elif chart_type == "Scatter Plot":

        if len(numeric_columns) >= 2:

            x_col = st.selectbox(
                "X Axis",
                numeric_columns
            )

            y_col = st.selectbox(
                "Y Axis",
                numeric_columns,
                index=1
            )

            fig = px.scatter(
                filtered_df,
                x=x_col,
                y=y_col,
                template="plotly_dark" if theme == "Dark" else "plotly"
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

    # ---------------- BOX PLOT ---------------- #

    elif chart_type == "Box Plot":

        if numeric_columns:

            col = st.selectbox(
                "Select Column",
                numeric_columns
            )

            fig = px.box(
                filtered_df,
                y=col,
                template="plotly_dark" if theme == "Dark" else "plotly"
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

    # ---------------- AREA CHART ---------------- #

    elif chart_type == "Area Chart":

        if numeric_columns:

            col = st.selectbox(
                "Select Column",
                numeric_columns
            )

            fig = px.area(
                filtered_df,
                y=col,
                template="plotly_dark" if theme == "Dark" else "plotly"
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

    # ---------------- VIOLIN ---------------- #

    elif chart_type == "Violin Plot":

        if numeric_columns:

            col = st.selectbox(
                "Select Column",
                numeric_columns
            )

            fig = px.violin(
                filtered_df,
                y=col,
                box=True,
                template="plotly_dark" if theme == "Dark" else "plotly"
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

    # ---------------- DENSITY HEATMAP ---------------- #

    elif chart_type == "Density Heatmap":

        if len(numeric_columns) >= 2:

            x_col = st.selectbox(
                "X Axis",
                numeric_columns
            )

            y_col = st.selectbox(
                "Y Axis",
                numeric_columns,
                index=1
            )

            fig = px.density_heatmap(
                filtered_df,
                x=x_col,
                y=y_col,
                template="plotly_dark" if theme == "Dark" else "plotly"
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

    # ---------------- CORRELATION HEATMAP ---------------- #

    st.subheader("🔥 Correlation Heatmap")

    if len(numeric_columns) >= 2:

        corr = filtered_df[numeric_columns].corr()

        fig = px.imshow(
            corr,
            text_auto=True,
            aspect="auto",
            color_continuous_scale="Blues"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    # ---------------- AI INSIGHTS ---------------- #

    st.subheader("🧠 AI Insights")

    insights = []

    important_numeric = None

    priority_keywords = [
        "sales",
        "revenue",
        "amount",
        "price",
        "score",
        "runs",
        "wickets",
        "quantity",
        "profit",
        "income",
        "total",
        "marks",
        "salary"
    ]

    for col in numeric_columns:

        for keyword in priority_keywords:

            if keyword.lower() in col.lower():

                important_numeric = col
                break

        if important_numeric:
            break

    if important_numeric is None and numeric_columns:
        important_numeric = numeric_columns[0]

    # Numeric Insights

    if important_numeric:

        avg_value = round(
            filtered_df[important_numeric].mean(),
            2
        )

        max_value = filtered_df[important_numeric].max()

        min_value = filtered_df[important_numeric].min()

        insights.append(
            f"📊 Average {important_numeric} is {avg_value}"
        )

        insights.append(
            f"📈 Maximum {important_numeric} is {max_value}"
        )

        insights.append(
            f"📉 Minimum {important_numeric} is {min_value}"
        )

    # Categorical Insights

    if categorical_columns:

        important_cat = categorical_columns[0]

        for col in categorical_columns:

            if filtered_df[col].nunique() > 1:

                important_cat = col
                break

        top_value = (
            filtered_df[important_cat]
            .mode()[0]
        )

        top_count = (
            filtered_df[important_cat]
            .value_counts()
            .iloc[0]
        )

        insights.append(
            f"🔥 Most frequent {important_cat} is '{top_value}' ({top_count} times)"
        )

    # Missing Values

    missing_values = filtered_df.isnull().sum().sum()

    if missing_values > 0:

        insights.append(
            f"⚠ Dataset contains {missing_values} missing values"
        )

    else:

        insights.append(
            "✅ Dataset contains no missing values"
        )

    # Dataset Size

    rows = filtered_df.shape[0]
    cols = filtered_df.shape[1]

    insights.append(
        f"📁 Dataset contains {rows} rows and {cols} columns"
    )

    # Show Insights

    for insight in insights:

        st.success(insight)

    # ---------------- DOWNLOAD SECTION ---------------- #

    st.subheader("⬇ Download Dataset")

    csv = filtered_df.to_csv(index=False).encode('utf-8')

    st.download_button(
        label="Download Processed CSV",
        data=csv,
        file_name='processed_dataset.csv',
        mime='text/csv'
    )

# ---------------- NO FILE ---------------- #

else:

    st.info("📁 Upload a CSV file to begin analysis.")