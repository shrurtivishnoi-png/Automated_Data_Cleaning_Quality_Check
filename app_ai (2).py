
import streamlit as st
import pandas as pd
import numpy as np
import io
import re
from google import genai

# ==========================================
# 1. PAGE CONFIGURATION
# ==========================================


def show_dataframe(data, **kwargs):

    display_data = data.copy()

    for column in display_data.columns:

        if display_data[column].dtype == "object":

            display_data[column] = (
                display_data[column].astype("string")
            )

    return st.dataframe(display_data, **kwargs)


st.set_page_config(
    page_title="DataClean Pro",
    page_icon="🧹",
    layout="wide"
)


# ==========================================
# SIDEBAR NAVIGATION
# ==========================================

st.sidebar.title("🧹 DataClean Pro")

st.sidebar.caption(
    "Automated Data Quality Platform"
)

st.sidebar.divider()

st.sidebar.markdown("### Quick Navigation")

st.sidebar.markdown("""
- [Home](#dataclean-pro)
- [Upload Dataset](#1-upload-your-dataset)
- [Dataset Overview](#2-dataset-overview)
- [Quality Dashboard](#3-data-quality-analysis)
- [Issue Explorer](#3-data-quality-analysis)
- [Cleaning Studio](#4-cleaning-studio)
- [Cleaning Results](#5-before-vs-after-cleaning)
- [Download Center](#6-download-center)
""")

st.sidebar.divider()

st.sidebar.markdown("### How It Works")

st.sidebar.markdown("""
**Step 1:** Upload your CSV or Excel file.

**Step 2:** Analyze data quality issues.

**Step 3:** Select cleaning operations.

**Step 4:** Review your cleaned dataset.

**Step 5:** Download your cleaned data.
""")

st.sidebar.divider()

with st.sidebar.expander("Need Help?"):
    st.write(
        "Upload your dataset first. "
        "Then review the quality report, "
        "select cleaning options and apply them."
    )

st.sidebar.success("Ready to clean your data!")


st.title("🧹 DataClean Pro")
st.subheader("Automated Data Quality & Cleaning Platform")

st.write(
    "Upload your dataset, identify data quality issues, "
    "select cleaning operations and download your cleaned data."
)

# ==========================================
# WELCOME PAGE AND BEGINNER GUIDE
# ==========================================

st.markdown("## 👋 Welcome to DataClean Pro!")

st.write(
    "Your simple workspace for analyzing, cleaning "
    "and improving dataset quality."
)

st.markdown("### Get Started in 3 Easy Steps")

step1, step2, step3 = st.columns(3)

with step1:
    st.markdown("### 📁 1. Upload")
    st.write(
        "Upload your CSV or Excel dataset "
        "from your computer."
    )

with step2:
    st.markdown("### 🔍 2. Analyze")
    st.write(
        "Find missing values, duplicates, "
        "incorrect data and other issues."
    )

with step3:
    st.markdown("### 🧹 3. Clean & Download")
    st.write(
        "Select cleaning options, review "
        "the results and download your cleaned file."
    )

st.info(
    "💡 Beginner Tip: Always review detected issues "
    "before removing or changing any data."
)

with st.expander("❓ Understand your Data Quality Score"):

    st.write(
        "**Data Completeness Score:** This measures "
        "the percentage of non-missing cells in your dataset. "
        "It does not represent every aspect of data quality."
    )

    st.write(
        "**Missing Values:** Empty or unavailable cells."
    )

    st.write(
        "**Duplicate Rows:** Completely repeated records."
    )

    st.write(
        "**Invalid Values:** Values that do not match "
        "the selected validation rules."
    )

st.caption(
    "Supported file formats: CSV and Excel (.xlsx)"
)

st.divider()


# ==========================================
# 2. HELPER FUNCTIONS
# ==========================================

def read_dataset(uploaded_file):

    file_name = uploaded_file.name.lower()

    if file_name.endswith(".csv"):
        return pd.read_csv(uploaded_file, low_memory=False)

    elif file_name.endswith(".xlsx"):
        return pd.read_excel(uploaded_file, engine="openpyxl")

    else:
        raise ValueError("Please upload a CSV or XLSX file.")


def get_text_columns(data):

    return list(
        data.select_dtypes(include=["object", "string"]).columns
    )


def get_numeric_candidates(data):

    candidates = []

    for col in get_text_columns(data):

        name = str(col).lower()

        # Do not convert IDs, phone numbers or postal codes
        if any(word in name for word in [
            "id", "phone", "mobile", "postal",
            "pincode", "zip", "code", "email"
        ]):
            continue

        values = data[col].dropna().astype("string").str.strip()

        if len(values) == 0:
            continue

        values = (
            values
            .str.replace(",", "", regex=False)
            .str.replace(r"[₹$€£]", "", regex=True)
        )

        converted = pd.to_numeric(values, errors="coerce")

        success_rate = converted.notna().mean()

        if success_rate >= 0.80:
            candidates.append(col)

    return candidates


def parse_dates(series, day_first):

    try:
        return pd.to_datetime(
            series,
            format="mixed",
            errors="coerce",
            dayfirst=day_first
        )

    except (TypeError, ValueError):
        return pd.to_datetime(
            series,
            errors="coerce",
            dayfirst=day_first
        )


def get_date_candidates(data, day_first):

    candidates = []

    for col in get_text_columns(data):

        values = data[col].dropna().astype("string").str.strip()

        if len(values) == 0:
            continue

        parsed = parse_dates(values, day_first)

        success_rate = parsed.notna().mean()

        name = str(col).lower()

        has_date_name = (
            "date" in name or "time" in name
        )

        if success_rate >= 0.80 or (
            has_date_name and success_rate > 0
        ):
            candidates.append(col)

    return candidates


def get_completeness_score(data):

    total_cells = data.shape[0] * data.shape[1]

    if total_cells == 0:
        return 0.0

    missing = int(data.isna().sum().sum())

    return round(
        ((total_cells - missing) / total_cells) * 100,
        2
    )


# ==========================================
# 3. FILE UPLOAD
# ==========================================

st.header("1. Upload Your Dataset")

uploaded_file = st.file_uploader(
    "📁 Choose your CSV or Excel file",
    type=["csv", "xlsx"],
    help="Upload a CSV or Excel file from your computer. "
         "Your original file will remain unchanged."
)

if uploaded_file is not None:

    try:

        df = read_dataset(uploaded_file)

        if df.empty:
            st.error("Your uploaded dataset is empty.")
            st.stop()

        st.success("Dataset uploaded successfully!")

        # Original data remains unchanged
        original_df = df.copy()

        # Separate copy for cleaning
        cleaned_df = original_df.copy()

        # ==================================
        # GEMINI AI DATASET ASSISTANT
        # ==================================

        st.divider()
        st.header("🤖 Gemini AI Dataset Assistant")

        st.write(
            "Ask questions about your dataset "
            "and get AI-powered data quality insights."
        )

        user_question = st.text_input(
            "Ask your dataset question:",
            placeholder="Example: How can I improve my data quality?"
        )

        if st.button("✨ Ask Gemini AI"):

            if not user_question.strip():
                st.warning("Please enter a question.")

            else:
                try:
                    api_key = st.secrets["GEMINI_API_KEY"]

                    gemini_client = genai.Client(
                        api_key=api_key
                    )

                    dataset_info = {
                        "rows": int(original_df.shape[0]),
                        "columns": int(original_df.shape[1]),
                        "column_names": list(original_df.columns),
                        "data_types": {
                            str(k): str(v)
                            for k, v in original_df.dtypes.items()
                        },
                        "missing_values": {
                            str(k): int(v)
                            for k, v in original_df.isna().sum().items()
                        },
                        "total_missing_values": int(
                            original_df.isna().sum().sum()
                        ),
                        "duplicate_rows": int(
                            original_df.duplicated().sum()
                        )
                    }

                    prompt = f"""
                    You are a professional Data Analyst
                    and Data Cleaning Assistant.

                    Analyze the following dataset information:

                    {dataset_info}

                    User Question:
                    {user_question}

                    Give a clear, accurate and beginner-friendly
                    answer. Use headings and bullet points where useful.
                    Do not invent dataset values.
                    """

                    with st.spinner("Gemini is analyzing your question..."):

                        response = gemini_client.models.generate_content(
                            model="gemini-3.5-flash-lite",
                            contents=prompt
                        )

                    st.success("Gemini response:")
                    st.markdown(response.text)

                except Exception as e:
                    st.error(f"Gemini AI Error: {e}")


        # ==================================
        # 4. DATASET OVERVIEW
        # ==================================

        st.header("2. Dataset Overview")

        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.metric("Total Rows", original_df.shape[0])

        with col2:
            st.metric("Total Columns", original_df.shape[1])

        with col3:
            st.metric(
                "Missing Values",
                int(original_df.isna().sum().sum())
            )

        with col4:
            st.metric(
                "Duplicate Rows",
                int(original_df.duplicated().sum())
            )

        with st.expander("Preview Original Dataset"):

            show_dataframe(
                original_df.head(20),
                width="stretch"
            )

        # ==================================
        # 5. DATA QUALITY ANALYSIS
        # ==================================

        st.header("3. Data Quality Analysis")

        missing_report = pd.DataFrame({
            "Column": original_df.columns.astype(str),
            "Missing Values": original_df.isna().sum().values,
            "Missing Percentage": (
                original_df.isna().mean().values * 100
            ).round(2),
            "Data Type": original_df.dtypes.astype(str).values,
            "Unique Values": original_df.nunique().values
        })

        st.subheader("Column-wise Quality Report")

        show_dataframe(
            missing_report,
            width="stretch"
        )

        completeness = get_completeness_score(original_df)

        st.metric(
            "Data Completeness Score",
            f"{completeness}%"
        )


        # ==========================================
        # ISSUE EXPLORER
        # ==========================================

        st.header("🔎 Issue Explorer")
        st.caption(
            "Find exactly where common data quality issues occur."
        )

        issue_records = []
        issue_limit = 2000
        issue_counts = {}

        def add_issue(row, column, value, issue_type,
                      severity, suggestion):

            issue_counts[issue_type] = (
                issue_counts.get(issue_type, 0) + 1
            )

            if len(issue_records) < issue_limit:
                issue_records.append({
                    "Record Number": row,
                    "Column": str(column),
                    "Original Value": str(value),
                    "Issue Type": issue_type,
                    "Severity": severity,
                    "Suggested Action": suggestion
                })

        blank_tokens = {
            "", "na", "n/a", "null", "none", "nan"
        }

        # 1. Missing and blank-like values
        for col in original_df.columns:
            for row_num, value in enumerate(
                original_df[col].tolist(), start=1
            ):
                if pd.isna(value):
                    add_issue(
                        row_num, col, "Empty",
                        "Missing value", "High",
                        "Review or fill this value."
                    )
                elif (
                    isinstance(value, str)
                    and value.strip().lower() in blank_tokens
                ):
                    add_issue(
                        row_num, col, value,
                        "Blank-like value", "Medium",
                        "Check whether this represents missing data."
                    )

        # 2. Exact duplicate rows
        duplicate_mask = original_df.duplicated(
            keep=False
        ).tolist()

        for row_num, is_duplicate in enumerate(
            duplicate_mask, start=1
        ):
            if is_duplicate:
                add_issue(
                    row_num, "Entire row", "Repeated record",
                    "Duplicate row", "Medium",
                    "Review the duplicate group before removal."
                )

        # 3. Email validation
        email_columns = [
            col for col in original_df.columns
            if "email" in str(col).lower()
        ]

        email_pattern = re.compile(
            r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$"
        )

        for col in email_columns:
            for row_num, value in enumerate(
                original_df[col].tolist(), start=1
            ):
                if pd.isna(value):
                    continue

                if isinstance(value, str) and (
                    value.strip().lower() in blank_tokens
                ):
                    continue

                if not email_pattern.match(str(value).strip()):
                    add_issue(
                        row_num, col, value,
                        "Invalid email", "High",
                        "Review the email address format."
                    )

        # 4. Phone format review
        phone_columns = [
            col for col in original_df.columns
            if any(
                word in str(col).lower()
                for word in ["phone", "mobile", "telephone"]
            )
        ]

        for col in phone_columns:
            for row_num, value in enumerate(
                original_df[col].tolist(), start=1
            ):
                if pd.isna(value):
                    continue

                if isinstance(value, str) and (
                    value.strip().lower() in blank_tokens
                ):
                    continue

                digits = re.sub(r"\D", "", str(value))

                if len(digits) < 7 or len(digits) > 15:
                    add_issue(
                        row_num, col, value,
                        "Review phone format", "Medium",
                        "Check phone number length and format."
                    )

        # 5. Date validation
        date_columns = [
            col for col in original_df.columns
            if any(
                word in str(col).lower()
                for word in ["date", "dob", "timestamp"]
            )
        ]

        for col in date_columns:
            for row_num, value in enumerate(
                original_df[col].tolist(), start=1
            ):
                if pd.isna(value):
                    continue

                if isinstance(value, str) and (
                    value.strip().lower() in blank_tokens
                ):
                    continue

                try:
                    parsed_date = pd.to_datetime(
                        value,
                        errors="coerce",
                        format="mixed"
                    )
                except (TypeError, ValueError):
                    parsed_date = pd.to_datetime(
                        value, errors="coerce"
                    )

                if pd.isna(parsed_date):
                    add_issue(
                        row_num, col, value,
                        "Invalid date", "High",
                        "Review and correct the date value."
                    )

        # 6. Age validation
        age_columns = [
            col for col in original_df.columns
            if "age" in str(col).lower()
        ]

        for col in age_columns:
            for row_num, value in enumerate(
                original_df[col].tolist(), start=1
            ):
                if pd.isna(value):
                    continue

                numeric_value = pd.to_numeric(
                    value, errors="coerce"
                )

                if (
                    pd.isna(numeric_value)
                    or numeric_value < 0
                    or numeric_value > 120
                ):
                    add_issue(
                        row_num, col, value,
                        "Suspicious age", "High",
                        "Review the age value."
                    )

        # Create issue report
        issue_df = pd.DataFrame(
            issue_records,
            columns=[
                "Record Number", "Column", "Original Value",
                "Issue Type", "Severity", "Suggested Action"
            ]
        )

        # Issue summary
        st.subheader("Detected Issue Summary")

        c1, c2, c3 = st.columns(3)

        with c1:
            st.metric("Total Issues", sum(issue_counts.values()))

        with c2:
            st.metric(
                "Missing Values",
                issue_counts.get("Missing value", 0)
                + issue_counts.get("Blank-like value", 0)
            )

        with c3:
            st.metric(
                "Duplicate Rows",
                issue_counts.get("Duplicate row", 0)
            )

        # Detailed issue table
        if not issue_records:
            st.success("No issues detected by the current checks.")

        else:
            st.subheader("Detailed Issue Report")

            f1, f2 = st.columns(2)

            with f1:
                issue_types = ["All Issues"] + sorted(
                    issue_df["Issue Type"].unique().tolist()
                )

                selected_issue = st.selectbox(
                    "Filter by Issue Type",
                    issue_types,
                    key="issue_type_filter"
                )

            with f2:
                columns_list = ["All Columns"] + sorted(
                    issue_df["Column"].unique().tolist()
                )

                selected_column = st.selectbox(
                    "Filter by Column",
                    columns_list,
                    key="issue_column_filter"
                )

            filtered_issues = issue_df.copy()

            if selected_issue != "All Issues":
                filtered_issues = filtered_issues[
                    filtered_issues["Issue Type"] == selected_issue
                ]

            if selected_column != "All Columns":
                filtered_issues = filtered_issues[
                    filtered_issues["Column"] == selected_column
                ]

            st.write(
                f"Showing {len(filtered_issues)} issue records."
            )

            show_dataframe(
                filtered_issues,
                width="stretch",
                hide_index=True
            )

            if sum(issue_counts.values()) > issue_limit:
                st.warning(
                    "Only the first 2,000 issue records are included "
                    "in the displayed report."
                )

            issue_csv = issue_df.to_csv(
                index=False
            ).encode("utf-8-sig")

            st.download_button(
                "Download Issue Report (CSV)",
                data=issue_csv,
                file_name="DataClean_Pro_Issues.csv",
                mime="text/csv"
            )

        st.caption(
            "These are preliminary rule-based checks. "
            "Review flagged values before changing your data."
        )

        st.divider()

        # ==================================

        # ==========================================
        # ADVANCED DATA PROFILING DASHBOARD
        # ==========================================

        st.header("📊 Advanced Data Profiling Dashboard")

        st.caption(
            "Understand the structure, statistics and "
            "distribution of every dataset column."
        )

        profile_df = original_df.copy()

        # 1. Column-wise profiling
        profile_rows = []

        for col in profile_df.columns:

            series = profile_df[col]

            profile_rows.append({
                "Column": str(col),
                "Data Type": str(series.dtype),
                "Total Values": len(series),
                "Non-Missing Values": int(series.notna().sum()),
                "Missing Values": int(series.isna().sum()),
                "Missing Percentage": round(
                    series.isna().mean() * 100, 2
                ),
                "Unique Values": int(series.nunique(dropna=True))
            })

        profile_summary = pd.DataFrame(profile_rows)

        st.subheader("Column Profile Summary")

        show_dataframe(
            profile_summary,
            width="stretch",
            hide_index=True
        )

        # 2. Numeric statistics
        st.subheader("Numerical Column Statistics")

        numeric_columns = profile_df.select_dtypes(
            include=np.number
        ).columns.tolist()

        if numeric_columns:

            numeric_rows = []

            for col in numeric_columns:

                values = profile_df[col].dropna()

                if len(values) == 0:
                    continue

                modes = values.mode()

                mode_value = (
                    modes.iloc[0]
                    if not modes.empty else None
                )

                numeric_rows.append({
                    "Column": str(col),
                    "Count": int(values.count()),
                    "Mean": round(float(values.mean()), 2),
                    "Median": round(float(values.median()), 2),
                    "Mode": mode_value,
                    "Minimum": values.min(),
                    "Maximum": values.max(),
                    "Standard Deviation": round(
                        float(values.std()), 2
                    ) if len(values) > 1 else 0
                })

            if numeric_rows:

                numeric_report = pd.DataFrame(numeric_rows)

                show_dataframe(
                    numeric_report,
                    width="stretch",
                    hide_index=True
                )

                # Numeric distribution chart
                selected_numeric = st.selectbox(
                    "Choose a numerical column to view its distribution",
                    numeric_columns,
                    key="profile_numeric_chart"
                )

                chart_values = pd.to_numeric(
                    profile_df[selected_numeric],
                    errors="coerce"
                ).dropna()

                if chart_values.nunique() > 1:

                    bin_count = min(
                        10, int(chart_values.nunique())
                    )

                    histogram = pd.cut(
                        chart_values,
                        bins=bin_count
                    ).value_counts(sort=False)

                    histogram_df = histogram.rename_axis(
                        "Value Range"
                    ).reset_index(name="Frequency")

                    histogram_df["Value Range"] = (
                        histogram_df["Value Range"].astype(str)
                    )

                    st.bar_chart(
                        histogram_df,
                        x="Value Range",
                        y="Frequency",
                        x_label="Value Range",
                        y_label="Frequency"
                    )

                else:
                    st.info(
                        "Not enough different numeric values "
                        "to create a distribution chart."
                    )

        else:

            st.info(
                "No numeric columns were detected. "
                "Some numerical values may currently be stored as text."
            )

        # 3. Potential numeric columns stored as text
        st.subheader("Potential Numbers Stored as Text")

        potential_numeric = []

        text_columns = profile_df.select_dtypes(
            include=["object", "string"]
        ).columns

        excluded_words = [
            "id", "phone", "mobile", "email",
            "postal", "pincode", "zip", "code"
        ]

        for col in text_columns:

            column_name = str(col).lower()

            if any(
                word in column_name
                for word in excluded_words
            ):
                continue

            values = (
                profile_df[col]
                .dropna()
                .astype("string")
                .str.strip()
                .str.replace(",", "", regex=False)
                .str.replace(r"[₹$€£]", "", regex=True)
            )

            if len(values) == 0:
                continue

            converted = pd.to_numeric(
                values, errors="coerce"
            )

            success_rate = converted.notna().mean()

            if success_rate >= 0.80 and converted.notna().sum() >= 2:

                potential_numeric.append({
                    "Column": str(col),
                    "Valid Numeric Values": int(converted.notna().sum()),
                    "Conversion Success (%)": round(
                        success_rate * 100, 2
                    )
                })

        if potential_numeric:

            show_dataframe(
                pd.DataFrame(potential_numeric),
                width="stretch",
                hide_index=True
            )

            st.caption(
                "These are suggestions only. Values will not "
                "be converted automatically."
            )

        else:

            st.success(
                "No obvious numeric-looking text columns detected."
            )

        # 4. Categorical value frequency
        st.subheader("Categorical Value Distribution")

        categorical_columns = profile_df.select_dtypes(
            include=["object", "string", "category"]
        ).columns.tolist()

        if categorical_columns:

            selected_category = st.selectbox(
                "Choose a categorical column",
                categorical_columns,
                key="profile_category_chart"
            )

            category_values = (
                profile_df[selected_category]
                .astype("string")
                .fillna("(Missing)")
                .value_counts()
                .head(10)
            )

            frequency_report = (
                category_values
                .rename_axis("Value")
                .reset_index(name="Frequency")
            )

            show_dataframe(
                frequency_report,
                width="stretch",
                hide_index=True
            )

            st.bar_chart(
                category_values,
                x_label="Category",
                y_label="Frequency"
            )

        else:

            st.info(
                "No categorical columns available for profiling."
            )

        # 5. Date column statistics
        st.subheader("Date Column Overview")

        date_columns = [
            col for col in profile_df.columns
            if pd.api.types.is_datetime64_any_dtype(
                profile_df[col]
            )
        ]

        if date_columns:

            date_rows = []

            for col in date_columns:

                valid_dates = profile_df[col].dropna()

                date_rows.append({
                    "Column": str(col),
                    "Valid Dates": len(valid_dates),
                    "Earliest Date": (
                        valid_dates.min()
                        if len(valid_dates) else None
                    ),
                    "Latest Date": (
                        valid_dates.max()
                        if len(valid_dates) else None
                    )
                })

            show_dataframe(
                pd.DataFrame(date_rows),
                width="stretch",
                hide_index=True
            )

        else:

            st.info(
                "No columns are currently stored as date types. "
                "Date-like text columns can be reviewed in Issue Explorer."
            )

        st.divider()


        # ==========================================
        # OUTLIER DETECTION DASHBOARD
        # ==========================================

        st.header("📈 Outlier Detection Dashboard")

        st.caption(
            "Identify unusually high or low numerical values "
            "without automatically deleting any records."
        )

        # Detect numeric and numeric-looking text columns
        excluded_words = [
            "id", "phone", "mobile", "postal",
            "pincode", "zip", "code", "email"
        ]

        outlier_columns = []

        text_numeric_candidates = get_numeric_candidates(
            original_df
        )

        for col in original_df.columns:

            column_name = str(col).lower()

            if any(
                word in column_name
                for word in excluded_words
            ):
                continue

            if pd.api.types.is_numeric_dtype(
                original_df[col]
            ):
                outlier_columns.append(col)

            elif col in text_numeric_candidates:
                outlier_columns.append(col)

        if not outlier_columns:

            st.info(
                "No suitable numerical columns were detected "
                "for outlier analysis."
            )

        else:

            selected_outlier_columns = st.multiselect(
                "Select numerical columns to analyze",
                options=outlier_columns,
                default=outlier_columns,
                key="outlier_columns"
            )

            outlier_method = st.radio(
                "Select Outlier Detection Method",
                ["IQR Method", "Z-Score Method"],
                horizontal=True,
                key="outlier_method"
            )

            z_threshold = 3.0

            if outlier_method == "Z-Score Method":

                z_threshold = st.slider(
                    "Z-Score Threshold",
                    min_value=2.0,
                    max_value=4.0,
                    value=3.0,
                    step=0.5
                )

            outlier_records = []

            if st.button(
                "🔍 Analyze Outliers",
                type="primary"
            ):

                for col in selected_outlier_columns:

                    # Convert a temporary copy to numbers
                    if pd.api.types.is_numeric_dtype(
                        original_df[col]
                    ):

                        numeric_values = pd.to_numeric(
                            original_df[col],
                            errors="coerce"
                        )

                    else:

                        values = (
                            original_df[col]
                            .astype("string")
                            .str.strip()
                            .str.replace(
                                ",", "", regex=False
                            )
                            .str.replace(
                                r"[₹$€£]", "", regex=True
                            )
                        )

                        numeric_values = pd.to_numeric(
                            values,
                            errors="coerce"
                        )

                    valid_values = numeric_values.dropna()

                    if len(valid_values) < 5:
                        continue

                    if valid_values.nunique() < 2:
                        continue

                    # IQR Method
                    if outlier_method == "IQR Method":

                        q1 = valid_values.quantile(0.25)
                        q3 = valid_values.quantile(0.75)

                        iqr = q3 - q1

                        if iqr == 0:
                            st.warning(
                                f"IQR is zero for {col}. "
                                "This column was skipped."
                            )
                            continue

                        lower_limit = q1 - 1.5 * iqr
                        upper_limit = q3 + 1.5 * iqr

                        outlier_mask = (
                            (numeric_values < lower_limit)
                            | (numeric_values > upper_limit)
                        )

                    # Z-Score Method
                    else:

                        mean_value = valid_values.mean()
                        std_value = valid_values.std(ddof=0)

                        if std_value == 0:
                            continue

                        z_scores = (
                            (numeric_values - mean_value)
                            / std_value
                        )

                        outlier_mask = (
                            z_scores.abs() > z_threshold
                        )

                        lower_limit = (
                            mean_value - z_threshold * std_value
                        )

                        upper_limit = (
                            mean_value + z_threshold * std_value
                        )

                    # Handle missing Boolean values safely
                    outlier_mask = pd.Series(
                        outlier_mask,
                        index=original_df.index
                    ).fillna(False).astype(bool)

                    # Save outlier details
                    for position in range(len(original_df)):

                        if outlier_mask.iloc[position]:

                            outlier_records.append({
                                "Row Number": position + 1,
                                "Column": str(col),
                                "Original Value": original_df[
                                    col
                                ].iloc[position],
                                "Numeric Value": numeric_values.iloc[
                                    position
                                ],
                                "Detection Method": outlier_method,
                                "Lower Limit": round(
                                    float(lower_limit), 2
                                ),
                                "Upper Limit": round(
                                    float(upper_limit), 2
                                ),
                                "Suggested Action": (
                                    "Review this value before correction."
                                )
                            })

                # Display results
                st.subheader("Outlier Analysis Results")

                if outlier_records:

                    outlier_df = pd.DataFrame(
                        outlier_records
                    )

                    result1, result2 = st.columns(2)

                    with result1:
                        st.metric(
                            "Total Outliers",
                            len(outlier_df)
                        )

                    with result2:
                        st.metric(
                            "Affected Columns",
                            outlier_df["Column"].nunique()
                        )

                    st.warning(
                        "These values are flagged for review. "
                        "They have not been deleted or modified."
                    )

                    st.dataframe(
                        outlier_df,
                        width="stretch",
                        hide_index=True
                    )

                    outlier_csv = outlier_df.to_csv(
                        index=False
                    ).encode("utf-8-sig")

                    st.download_button(
                        "📥 Download Outlier Report",
                        data=outlier_csv,
                        file_name="DataClean_Pro_Outliers.csv",
                        mime="text/csv"
                    )

                else:

                    st.success(
                        "No outliers were detected using "
                        "the selected method and columns."
                    )

            else:

                st.info(
                    "Select the columns and method, then click "
                    "'Analyze Outliers' to start the analysis."
                )


        # ==========================================
        # CUSTOM BUSINESS VALIDATION RULES
        # ==========================================

        st.header("✅ Custom Business Validation Rules")

        st.caption(
            "Create your own rules to check whether "
            "dataset values follow your business requirements."
        )

        validation_column = st.selectbox(
            "Select a column",
            options=list(original_df.columns),
            format_func=str,
            key="business_validation_column"
        )

        validation_rule = st.selectbox(
            "Choose a validation rule",
            [
                "Number must be between minimum and maximum",
                "Number must be greater than",
                "Number must be less than",
                "Value must be unique",
                "Value must not be empty",
                "Value must match an allowed list"
            ],
            key="business_validation_rule"
        )

        # Rule-specific settings
        lower_limit = 0.0
        upper_limit = 100.0
        threshold = 0.0
        allowed_text = ""

        if validation_rule == (
            "Number must be between minimum and maximum"
        ):

            rule_col1, rule_col2 = st.columns(2)

            with rule_col1:
                lower_limit = st.number_input(
                    "Minimum allowed value",
                    value=0.0,
                    key="business_minimum"
                )

            with rule_col2:
                upper_limit = st.number_input(
                    "Maximum allowed value",
                    value=100.0,
                    key="business_maximum"
                )

        elif validation_rule in [
            "Number must be greater than",
            "Number must be less than"
        ]:

            threshold = st.number_input(
                "Enter comparison value",
                value=0.0,
                key="business_threshold"
            )

        elif validation_rule == (
            "Value must match an allowed list"
        ):

            allowed_text = st.text_input(
                "Enter allowed values separated by commas",
                placeholder="Paid, Pending, Refunded",
                key="business_allowed_values"
            )

            st.caption(
                "Example: Paid, Pending, Refunded"
            )

        st.info(
            "Validation only identifies records that break "
            "the selected rule. It will not modify or delete data."
        )

        if st.button(
            "🔍 Validate Selected Rule",
            type="primary",
            key="run_business_validation"
        ):

            selected_series = original_df[validation_column]

            # Identify empty and blank-like values
            text_values = (
                selected_series.astype("string").str.strip()
            )

            blank_tokens = [
                "", "na", "n/a", "null", "none", "nan"
            ]

            is_empty = (
                selected_series.isna()
                | text_values.str.lower().isin(blank_tokens)
            ).fillna(False)

            violation_mask = pd.Series(
                False,
                index=original_df.index
            )

            suggestion = ""

            # Rule 1: Numeric range
            if validation_rule == (
                "Number must be between minimum and maximum"
            ):

                if lower_limit > upper_limit:

                    st.error(
                        "Minimum value cannot be greater "
                        "than maximum value."
                    )

                else:

                    numeric_values = pd.to_numeric(
                        text_values
                        .str.replace(",", "", regex=False)
                        .str.replace(
                            r"[₹$€£]", "", regex=True
                        ),
                        errors="coerce"
                    )

                    present_values = ~is_empty

                    violation_mask = (
                        present_values
                        & (
                            numeric_values.isna()
                            | (numeric_values < lower_limit)
                            | (numeric_values > upper_limit)
                        )
                    ).fillna(False)

                    suggestion = (
                        f"Enter a numeric value between "
                        f"{lower_limit} and {upper_limit}."
                    )

            # Rule 2: Greater than
            elif validation_rule == (
                "Number must be greater than"
            ):

                numeric_values = pd.to_numeric(
                    text_values
                    .str.replace(",", "", regex=False)
                    .str.replace(
                        r"[₹$€£]", "", regex=True
                    ),
                    errors="coerce"
                )

                violation_mask = (
                    (~is_empty)
                    & (
                        numeric_values.isna()
                        | (numeric_values <= threshold)
                    )
                ).fillna(False)

                suggestion = (
                    f"Enter a numeric value greater than {threshold}."
                )

            # Rule 3: Less than
            elif validation_rule == (
                "Number must be less than"
            ):

                numeric_values = pd.to_numeric(
                    text_values
                    .str.replace(",", "", regex=False)
                    .str.replace(
                        r"[₹$€£]", "", regex=True
                    ),
                    errors="coerce"
                )

                violation_mask = (
                    (~is_empty)
                    & (
                        numeric_values.isna()
                        | (numeric_values >= threshold)
                    )
                ).fillna(False)

                suggestion = (
                    f"Enter a numeric value less than {threshold}."
                )

            # Rule 4: Unique values
            elif validation_rule == "Value must be unique":

                violation_mask = (
                    selected_series.duplicated(keep=False)
                    & (~is_empty)
                ).fillna(False)

                suggestion = (
                    "Review repeated values. "
                    "Check whether each record needs a unique value."
                )

            # Rule 5: Required values
            elif validation_rule == "Value must not be empty":

                violation_mask = is_empty

                suggestion = (
                    "Provide a valid value for this field."
                )

            # Rule 6: Allowed values
            elif validation_rule == (
                "Value must match an allowed list"
            ):

                allowed_values = [
                    value.strip().casefold()
                    for value in allowed_text.split(",")
                    if value.strip()
                ]

                if not allowed_values:

                    st.warning(
                        "Please enter at least one allowed value."
                    )

                    suggestion = None

                else:

                    normalized_values = (
                        text_values.str.casefold()
                    )

                    violation_mask = (
                        (~is_empty)
                        & (~normalized_values.isin(allowed_values))
                    ).fillna(False)

                    suggestion = (
                        "Use one of the allowed values: "
                        + ", ".join(allowed_values)
                    )

            # Display validation results
            if suggestion is not None:

                violation_mask = pd.Series(
                    violation_mask,
                    index=original_df.index
                ).fillna(False).astype(bool)

                violation_positions = [
                    position
                    for position, is_invalid in enumerate(
                        violation_mask.tolist()
                    )
                    if is_invalid
                ]

                validation_records = []

                for position in violation_positions:

                    validation_records.append({
                        "Data Row": position + 1,
                        "Column": str(validation_column),
                        "Original Value": str(
                            selected_series.iloc[position]
                        ),
                        "Violated Rule": validation_rule,
                        "Suggested Action": suggestion
                    })

                validation_report = pd.DataFrame(
                    validation_records
                )

                st.subheader("Validation Results")

                metric1, metric2 = st.columns(2)

                with metric1:
                    st.metric(
                        "Total Records Checked",
                        len(original_df)
                    )

                with metric2:
                    st.metric(
                        "Records Violating Rule",
                        len(validation_report)
                    )

                if validation_report.empty:

                    st.success(
                        "All non-empty values passed this validation rule."
                    )

                else:

                    st.warning(
                        "Some records do not follow your selected rule. "
                        "Please review them before making changes."
                    )

                    st.dataframe(
                        validation_report,
                        width="stretch",
                        hide_index=True
                    )

                    report_csv = validation_report.to_csv(
                        index=False
                    ).encode("utf-8-sig")

                    st.download_button(
                        "📥 Download Validation Report",
                        data=report_csv,
                        file_name="DataClean_Validation_Report.csv",
                        mime="text/csv"
                    )



        # ==========================================
        # ADVANCED DUPLICATE DETECTION
        # ==========================================

        st.header("🔁 Advanced Duplicate Detection")

        st.caption(
            "Find exact duplicates and potential business "
            "duplicates using selected columns."
        )

        st.subheader("1. Select Columns for Matching")

        selected_duplicate_columns = st.multiselect(
            "Choose the columns that should uniquely "
            "identify a record",
            options=list(original_df.columns),
            key="advanced_duplicate_columns"
        )

        ignore_text_variations = st.checkbox(
            "Ignore extra spaces and capitalization "
            "when matching text",
            value=True,
            key="ignore_duplicate_text_variations"
        )

        st.info(
            "Example: Select Customer_Name and Email "
            "to identify potential duplicate customers. "
            "Repeated values are not always errors, "
            "so choose columns carefully."
        )

        if st.button(
            "🔍 Analyze Duplicate Records",
            type="primary",
            key="analyze_advanced_duplicates"
        ):

            # Exact duplicate detection
            exact_mask = original_df.duplicated(
                keep=False
            ).fillna(False)

            exact_positions = (
                np.flatnonzero(exact_mask.to_numpy()) + 1
            )

            exact_records = original_df.loc[
                exact_mask
            ].copy().reset_index(drop=True)

            exact_records.insert(
                0, "Source Row Number", exact_positions
            )

            exact_records.insert(
                1, "Duplicate Type",
                "Exact full-row duplicate"
            )

            # Selected-column duplicate detection
            business_records = pd.DataFrame()
            business_group_count = 0

            if selected_duplicate_columns:

                comparison_df = original_df[
                    selected_duplicate_columns
                ].copy()

                # Normalize text only for matching.
                # Original dataset remains unchanged.
                if ignore_text_variations:

                    for col in selected_duplicate_columns:

                        if (
                            pd.api.types.is_object_dtype(
                                comparison_df[col]
                            )
                            or pd.api.types.is_string_dtype(
                                comparison_df[col]
                            )
                        ):

                            comparison_df[col] = (
                                comparison_df[col].map(
                                    lambda value:
                                    value.strip().casefold()
                                    if isinstance(value, str)
                                    else value
                                )
                            )

                business_mask = comparison_df.duplicated(
                    keep=False
                ).fillna(False)

                business_positions = (
                    np.flatnonzero(
                        business_mask.to_numpy()
                    ) + 1
                )

                if business_mask.any():

                    business_records = original_df.loc[
                        business_mask
                    ].copy().reset_index(drop=True)

                    # Create duplicate group numbers
                    duplicate_keys = (
                        comparison_df.loc[business_mask]
                        .astype("string")
                        .fillna("<MISSING>")
                    )

                    group_keys = duplicate_keys.apply(
                        lambda row: tuple(row.tolist()),
                        axis=1
                    )

                    group_numbers = (
                        pd.factorize(
                            group_keys,
                            sort=False
                        )[0] + 1
                    )

                    business_records.insert(
                        0,
                        "Source Row Number",
                        business_positions
                    )

                    business_records.insert(
                        1,
                        "Duplicate Group",
                        group_numbers
                    )

                    business_records.insert(
                        2,
                        "Duplicate Type",
                        "Selected-column match"
                    )

                    business_group_count = int(
                        len(np.unique(group_numbers))
                    )

            # Results
            st.subheader("2. Duplicate Analysis Results")

            c1, c2, c3 = st.columns(3)

            with c1:
                st.metric(
                    "Exact Duplicate Rows",
                    len(exact_records)
                )

            with c2:
                st.metric(
                    "Business Duplicate Rows",
                    len(business_records)
                )

            with c3:
                st.metric(
                    "Business Duplicate Groups",
                    business_group_count
                )

            # Exact duplicates
            st.subheader("3. Exact Duplicate Records")

            if exact_records.empty:

                st.success(
                    "No exact duplicate rows found."
                )

            else:

                st.dataframe(
                    exact_records,
                    width="stretch",
                    hide_index=True
                )

            # Business duplicates
            st.subheader("4. Selected-Column Duplicate Records")

            if not selected_duplicate_columns:

                st.info(
                    "Select one or more columns above "
                    "to check for business duplicates."
                )

            elif business_records.empty:

                st.success(
                    "No duplicates found for the selected columns."
                )

            else:

                st.warning(
                    "These records match on the selected columns. "
                    "Review them before deciding whether to remove them."
                )

                st.dataframe(
                    business_records,
                    width="stretch",
                    hide_index=True
                )

            # Combined downloadable report
            report_parts = []

            if not exact_records.empty:
                report_parts.append(exact_records)

            if not business_records.empty:
                report_parts.append(business_records)

            if report_parts:

                duplicate_report = pd.concat(
                    report_parts,
                    ignore_index=True,
                    sort=False
                )

                report_csv = duplicate_report.to_csv(
                    index=False
                ).encode("utf-8-sig")

                st.download_button(
                    "📥 Download Duplicate Report",
                    data=report_csv,
                    file_name="DataClean_Pro_Duplicates.csv",
                    mime="text/csv"
                )

            st.caption(
                "This analysis only identifies matching records. "
                "No original records have been deleted or modified."
            )

        # 6. CLEANING STUDIO
        # ==================================

        st.header("4. Cleaning Studio")

        st.write(
            "Select the cleaning operations you want to apply."
        )

        cleaning_options = [
            "Remove duplicate records",
            "Remove extra spaces",
            "Handle missing values",
            "Standardize text capitalization",
            "Convert incorrect data types",
            "Fix date formats",
            "Remove completely empty rows and columns"
        ]

        selected_operations = st.multiselect(
            "🧹 Select Cleaning Operations",
            options=cleaning_options,
            default=[],
            help="Select one or more operations. "
                 "Only selected operations will be applied."
        )

        with st.expander("ℹ️ What does each cleaning option do?"):

            st.markdown("""
            **1. Remove duplicate records**

            Finds and removes repeated records.

            **2. Remove extra spaces**

            Removes unnecessary spaces from text values.

            **3. Handle missing values**

            Lets you remove rows or fill missing values.

            **4. Standardize text capitalization**

            Makes text capitalization consistent.

            **5. Convert incorrect data types**

            Converts suitable text columns into numeric values.

            **6. Fix date formats**

            Converts recognized date values into a standard date type.

            **7. Remove completely empty rows and columns**

            Removes rows and columns containing no data.

            **Tip:** Review your data before applying cleaning.
            """)


        st.info(
            "Only the operations you select will be applied "
            "when you click the cleaning button."
        )

        # ==================================
        # 7. CLEANING SETTINGS
        # ==================================

        st.subheader("Cleaning Settings")

        # Missing value strategy

        missing_strategy = None

        if "Handle missing values" in selected_operations:

            missing_strategy = st.selectbox(
                "How should missing values be handled?",
                [
                    "Drop rows containing missing values",
                    "Fill numeric columns with median "
                    "and text columns with mode",
                    "Replace missing values with a custom value"
                ]
            )

        # Capitalization settings

        capitalization_columns = []

        if "Standardize text capitalization" in selected_operations:

            possible_columns = [
                col for col in get_text_columns(cleaned_df)
                if not any(
                    word in str(col).lower()
                    for word in [
                        "email", "phone", "mobile",
                        "url", "website", "id", "code"
                    ]
                )
            ]

            capitalization_columns = st.multiselect(
                "Select columns for capitalization",
                options=possible_columns
            )

            st.caption(
                "Selected text values will be converted to Title Case."
            )

        # Data type settings

        numeric_columns = []

        if "Convert incorrect data types" in selected_operations:

            numeric_columns = get_numeric_candidates(cleaned_df)

            st.write("Detected numeric-looking columns:")

            st.write(
                [str(col) for col in numeric_columns]
                if numeric_columns else "No numeric columns detected."
            )

        # Date settings

        date_columns = []
        day_first = True

        if "Fix date formats" in selected_operations:

            date_order = st.radio(
                "How should ambiguous dates be interpreted?",
                [
                    "Day first (DD/MM/YYYY)",
                    "Month first (MM/DD/YYYY)"
                ],
                horizontal=True
            )

            day_first = date_order.startswith("Day")

            date_columns = get_date_candidates(
                cleaned_df, day_first
            )

            st.write("Detected date columns:")

            st.write(
                [str(col) for col in date_columns]
                if date_columns else "No date columns detected."
            )

            st.caption(
                "Please verify ambiguous dates manually. "
                "Automatic date detection cannot always determine "
                "the intended date order."
            )

        st.divider()

        # ==================================
        # 8. APPLY CLEANING
        # ==================================

        if st.button(
            "🧹 Clean My Dataset",
            type="primary",
            help="Apply the cleaning operations you selected."
        ):

            cleaned_df = original_df.copy()

            cleaning_log = []

            # --------------------------------
            # A. Remove extra spaces
            # --------------------------------

            if "Remove extra spaces" in selected_operations:

                changed_cells = 0

                for col in get_text_columns(cleaned_df):

                    before = cleaned_df[col].copy()

                    cleaned_df[col] = cleaned_df[col].map(
                        lambda x: x.strip()
                        if isinstance(x, str) else x
                    )

                    cleaned_df[col] = cleaned_df[col].replace(
                        r"^\s*$", pd.NA, regex=True
                    )

                    changed_cells += int(
                        (before.fillna("").astype(str) !=
                         cleaned_df[col].fillna("").astype(str)).sum()
                    )

                cleaning_log.append(
                    f"Extra spaces removed or blank text normalized: "
                    f"{changed_cells} cells checked."
                )

            # --------------------------------
            # B. Remove completely empty rows
            #    and columns
            # --------------------------------

            if (
                "Remove completely empty rows and columns"
                in selected_operations
            ):

                rows_before = len(cleaned_df)
                columns_before = len(cleaned_df.columns)

                cleaned_df = cleaned_df.dropna(
                    axis=0, how="all"
                )

                cleaned_df = cleaned_df.dropna(
                    axis=1, how="all"
                )

                cleaning_log.append(
                    f"Completely empty rows removed: "
                    f"{rows_before - len(cleaned_df)}"
                )

                cleaning_log.append(
                    f"Completely empty columns removed: "
                    f"{columns_before - len(cleaned_df.columns)}"
                )

            # --------------------------------
            # C. Convert numeric data types
            # --------------------------------

            if (
                "Convert incorrect data types"
                in selected_operations
            ):

                converted_count = 0

                for col in numeric_columns:

                    if col not in cleaned_df.columns:
                        continue

                    values = (
                        cleaned_df[col]
                        .astype("string")
                        .str.strip()
                        .str.replace(",", "", regex=False)
                        .str.replace(r"[₹$€£]", "", regex=True)
                    )

                    converted = pd.to_numeric(
                        values, errors="coerce"
                    )

                    non_empty = values.notna() & values.ne("")

                    if non_empty.sum() == 0:
                        continue

                    success_rate = (
                        converted[non_empty].notna().mean()
                    )

                    if success_rate >= 0.80:

                        cleaned_df[col] = converted
                        converted_count += 1

                        cleaning_log.append(
                            f"Numeric data type converted: {col}"
                        )

                cleaning_log.append(
                    f"Numeric columns converted: {converted_count}"
                )

            # --------------------------------
            # D. Fix date formats
            # --------------------------------

            if "Fix date formats" in selected_operations:

                converted_count = 0

                for col in date_columns:

                    if col not in cleaned_df.columns:
                        continue

                    converted = parse_dates(
                        cleaned_df[col], day_first
                    )

                    if converted.notna().sum() > 0:

                        cleaned_df[col] = converted

                        converted_count += 1

                        cleaning_log.append(
                            f"Date format converted: {col}"
                        )

                cleaning_log.append(
                    f"Date columns converted: {converted_count}"
                )

            # --------------------------------
            # E. Standardize capitalization
            # --------------------------------

            if (
                "Standardize text capitalization"
                in selected_operations
            ):

                for col in capitalization_columns:

                    if col in cleaned_df.columns:

                        cleaned_df[col] = cleaned_df[col].map(
                            lambda x: x.title()
                            if isinstance(x, str) else x
                        )

                        cleaning_log.append(
                            f"Text capitalization standardized: {col}"
                        )

            # --------------------------------
            # F. Remove duplicate records
            # --------------------------------

            if "Remove duplicate records" in selected_operations:

                duplicates_before = int(
                    cleaned_df.duplicated().sum()
                )

                cleaned_df = cleaned_df.drop_duplicates(
                    keep="first"
                )

                cleaning_log.append(
                    f"Duplicate rows removed: {duplicates_before}"
                )

            # --------------------------------
            # G. Handle missing values
            # --------------------------------

            if "Handle missing values" in selected_operations:

                missing_before = int(
                    cleaned_df.isna().sum().sum()
                )

                if missing_strategy == (
                    "Drop rows containing missing values"
                ):

                    rows_before = len(cleaned_df)

                    cleaned_df = cleaned_df.dropna(
                        how="any"
                    )

                    cleaning_log.append(
                        f"Rows removed due to missing values: "
                        f"{rows_before - len(cleaned_df)}"
                    )

                elif missing_strategy == (
                    "Fill numeric columns with median "
                    "and text columns with mode"
                ):

                    for col in cleaned_df.columns:

                        if pd.api.types.is_numeric_dtype(
                            cleaned_df[col]
                        ):

                            median_value = cleaned_df[col].median()

                            if pd.notna(median_value):

                                cleaned_df[col] = (
                                    cleaned_df[col].fillna(
                                        median_value
                                    )
                                )

                        elif not pd.api.types.is_datetime64_any_dtype(
                            cleaned_df[col]
                        ):

                            mode_values = cleaned_df[col].mode(
                                dropna=True
                            )

                            if not mode_values.empty:

                                cleaned_df[col] = (
                                    cleaned_df[col].fillna(
                                        mode_values.iloc[0]
                                    )
                                )

                elif missing_strategy == (
                    "Replace missing values with a custom value"
                ):

                    custom_value = st.session_state.get(
                        "custom_missing_value", "Unknown"
                    )

                    for col in cleaned_df.columns:

                        if pd.api.types.is_numeric_dtype(
                            cleaned_df[col]
                        ):

                            numeric_value = pd.to_numeric(
                                custom_value, errors="coerce"
                            )

                            if pd.notna(numeric_value):
                                cleaned_df[col] = (
                                    cleaned_df[col].fillna(
                                        numeric_value
                                    )
                                )

                        elif pd.api.types.is_datetime64_any_dtype(
                            cleaned_df[col]
                        ):

                            date_value = pd.to_datetime(
                                custom_value, errors="coerce"
                            )

                            if pd.notna(date_value):
                                cleaned_df[col] = (
                                    cleaned_df[col].fillna(date_value)
                                )

                        else:

                            cleaned_df[col] = (
                                cleaned_df[col].fillna(custom_value)
                            )

                missing_after = int(
                    cleaned_df.isna().sum().sum()
                )

                cleaning_log.append(
                    f"Missing values before handling: {missing_before}"
                )

                cleaning_log.append(
                    f"Missing values after handling: {missing_after}"
                )

            # ==================================
            # 9. CLEANING RESULTS
            # ==================================

            st.success("Data cleaning completed successfully!")

            st.header("5. Before vs After Cleaning")

            original_duplicates = int(
                original_df.duplicated().sum()
            )

            final_duplicates = int(
                cleaned_df.duplicated().sum()
            )

            original_missing = int(
                original_df.isna().sum().sum()
            )

            final_missing = int(
                cleaned_df.isna().sum().sum()
            )

            result1, result2, result3 = st.columns(3)

            with result1:
                st.metric(
                    "Rows Before",
                    len(original_df)
                )

            with result2:
                st.metric(
                    "Rows After",
                    len(cleaned_df),
                    delta=len(cleaned_df) - len(original_df)
                )

            with result3:
                st.metric(
                    "Missing Values After",
                    final_missing,
                    delta=final_missing - original_missing
                )

            result4, result5, result6 = st.columns(3)

            with result4:
                st.metric(
                    "Duplicates Before",
                    original_duplicates
                )

            with result5:
                st.metric(
                    "Duplicates After",
                    final_duplicates
                )

            with result6:
                st.metric(
                    "Completeness After",
                    f"{get_completeness_score(cleaned_df)}%"
                )

            st.subheader("Cleaning Activity Log")

            for item in cleaning_log:
                st.write("✅", item)

            st.subheader("Cleaned Dataset Preview")

            show_dataframe(
                cleaned_df.head(20),
                width="stretch"
            )

            # ==================================
            # 10. DOWNLOAD CLEANED DATA
            # ==================================

            st.header("6. Download Center")

            csv_data = cleaned_df.to_csv(
                index=False
            ).encode("utf-8-sig")

            st.download_button(
                label="Download Cleaned CSV",
                data=csv_data,
                file_name="Cleaned_Data.csv",
                mime="text/csv"
            )

            # Excel workbook with reports

            column_report = pd.DataFrame({
                "Column": original_df.columns.astype(str),
                "Missing Before": (
                    original_df.isna().sum().values
                ),
                "Missing After": (
                    cleaned_df.reindex(
                        columns=original_df.columns
                    ).isna().sum().values
                )
            })

            summary_report = pd.DataFrame({
                "Metric": [
                    "Original Rows",
                    "Cleaned Rows",
                    "Original Columns",
                    "Cleaned Columns",
                    "Missing Values Before",
                    "Missing Values After",
                    "Duplicates Before",
                    "Duplicates After",
                    "Completeness Before (%)",
                    "Completeness After (%)"
                ],
                "Value": [
                    len(original_df),
                    len(cleaned_df),
                    len(original_df.columns),
                    len(cleaned_df.columns),
                    original_missing,
                    final_missing,
                    original_duplicates,
                    final_duplicates,
                    get_completeness_score(original_df),
                    get_completeness_score(cleaned_df)
                ]
            })

            excel_buffer = io.BytesIO()

            with pd.ExcelWriter(
                excel_buffer,
                engine="openpyxl"
            ) as writer:

                cleaned_df.to_excel(
                    writer,
                    sheet_name="Cleaned Data",
                    index=False
                )

                summary_report.to_excel(
                    writer,
                    sheet_name="Summary",
                    index=False
                )

                column_report.to_excel(
                    writer,
                    sheet_name="Column Details",
                    index=False
                )

                pd.DataFrame({
                    "Cleaning Activity": cleaning_log
                }).to_excel(
                    writer,
                    sheet_name="Cleaning Log",
                    index=False
                )

            st.download_button(
                label="Download Cleaned Excel + Quality Report",
                data=excel_buffer.getvalue(),
                file_name="DataClean_Pro_Report.xlsx",
                mime=(
                    "application/vnd.openxmlformats-officedocument."
                    "spreadsheetml.sheet"
                )
            )

    except Exception as e:

        st.error(f"Something went wrong: {e}")

else:

    st.info(
        "Upload a CSV or Excel file to start data quality analysis."
    )

    st.write(
        "Supported operations include duplicate removal, "
        "missing value handling, text standardization, "
        "data type conversion and date formatting."
    )
