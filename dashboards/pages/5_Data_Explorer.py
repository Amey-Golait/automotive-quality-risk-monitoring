
import streamlit as st
import pandas as pd
import plotly.express as px

from shared import load_data

st.set_page_config(
    page_title="Data Explorer",
    page_icon="🔎",
    layout="wide"
)

st.title("🔎 Data Explorer")
st.caption(
    "Explore, search, inspect, and download the datasets used in this project."
)

# Load all datasets
production, inspections, defects, suppliers, warranty = load_data()

datasets = {
    "Production": production,
    "Inspections": inspections,
    "Defects": defects,
    "Suppliers": suppliers,
    "Warranty": warranty
}

# Dataset selection
st.sidebar.header("Data Explorer")

selected_dataset = st.sidebar.selectbox(
    "Select Dataset",
    options=list(datasets.keys())
)

df = datasets[selected_dataset].copy()

if df.empty:
    st.warning(f"The {selected_dataset} dataset is empty.")
    st.stop()

st.subheader(f"{selected_dataset} Dataset")

# Dataset overview
col1, col2, col3 = st.columns(3)

col1.metric("Total Records", f"{len(df):,}")
col2.metric("Total Columns", f"{len(df.columns):,}")
col3.metric(
    "Memory Usage",
    f"{df.memory_usage(deep=True).sum() / 1024:.1f} KB"
)

st.divider()

# Search
st.subheader("Search Records")

search_term = st.text_input(
    "Search across all columns",
    placeholder="Enter a vehicle ID, model, supplier, status, or keyword..."
)

filtered_df = df.copy()

if search_term.strip():
    search_mask = filtered_df.astype(str).apply(
        lambda column: column.str.contains(
            search_term.strip(),
            case=False,
            na=False,
            regex=False
        )
    ).any(axis=1)

    filtered_df = filtered_df[search_mask]

st.write(f"**Matching records:** {len(filtered_df):,}")

# Display controls
col1, col2 = st.columns([1, 2])

with col1:
    max_rows = min(5000, max(10, len(filtered_df)))

    rows_to_display = st.slider(
        "Rows to display",
        min_value=10,
        max_value=max_rows,
        value=min(100, max_rows),
        step=10
    )

with col2:
    st.caption(
        "The table preview is limited by the row selector. "
        "The download includes all records matching your search."
    )

# Data table
st.subheader("Dataset Records")

st.dataframe(
    filtered_df.head(rows_to_display),
    use_container_width=True,
    hide_index=True
)

# Download filtered data
csv_data = filtered_df.to_csv(index=False).encode("utf-8")

st.download_button(
    label="📥 Download Filtered Dataset",
    data=csv_data,
    file_name=f"{selected_dataset.lower()}_filtered.csv",
    mime="text/csv"
)

st.divider()

# Column information
st.subheader("Column Information")

column_info = pd.DataFrame({
    "Column Name": df.columns,
    "Data Type": [str(df[column].dtype) for column in df.columns],
    "Non-Null Values": [df[column].notna().sum() for column in df.columns],
    "Missing Values": [df[column].isna().sum() for column in df.columns],
    "Unique Values": [df[column].nunique() for column in df.columns]
})

st.dataframe(
    column_info,
    use_container_width=True,
    hide_index=True
)

st.divider()

# Numeric analysis
numeric_columns = df.select_dtypes(include="number").columns.tolist()

if numeric_columns:
    st.subheader("Numerical Column Analysis")

    selected_numeric = st.selectbox(
        "Select a numerical column",
        options=numeric_columns
    )

    numeric_data = df[selected_numeric].dropna()

    col1, col2, col3, col4 = st.columns(4)

    if not numeric_data.empty:
        col1.metric("Average", f"{numeric_data.mean():,.2f}")
        col2.metric("Minimum", f"{numeric_data.min():,.2f}")
        col3.metric("Maximum", f"{numeric_data.max():,.2f}")
        col4.metric("Median", f"{numeric_data.median():,.2f}")

        fig_numeric = px.histogram(
            df,
            x=selected_numeric,
            nbins=30,
            title=f"Distribution of {selected_numeric}"
        )

        st.plotly_chart(
            fig_numeric,
            use_container_width=True
        )

        with st.expander("View Full Numerical Summary"):
            st.dataframe(
                df[numeric_columns].describe().T,
                use_container_width=True
            )

st.divider()

# Categorical analysis
categorical_columns = df.select_dtypes(
    include=["object", "category", "bool"]
).columns.tolist()

if categorical_columns:
    st.subheader("Categorical Column Analysis")

    selected_category = st.selectbox(
        "Select a categorical column",
        options=categorical_columns
    )

    category_counts = (
        df[selected_category]
        .fillna("Missing")
        .astype(str)
        .value_counts()
        .head(15)
        .reset_index()
    )

    category_counts.columns = ["Category", "Record Count"]

    fig_category = px.bar(
        category_counts,
        x="Category",
        y="Record Count",
        text="Record Count",
        title=f"Top Categories in {selected_category}"
    )

    fig_category.update_layout(
        xaxis_title=selected_category,
        yaxis_title="Number of Records"
    )

    st.plotly_chart(
        fig_category,
        use_container_width=True
    )

# Footer
st.divider()

st.caption(
    "Automotive Quality & Risk Monitoring System | "
    "All datasets are simulated for educational and portfolio purposes."
)
