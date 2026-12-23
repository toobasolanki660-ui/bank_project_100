import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.express as px

# Page Setup
st.set_page_config(page_title="Bank Customers Analysis", layout="wide")
st.title("🏦 Bank Customers Data Analysis Dashboard")

# 1. Load & Clean Data
@st.cache_data
def load_and_clean_data(file_path):
    df = pd.read_csv(file_path)
    # ==========================================================
    # 🧹 INDUSTRY-LEVEL DATA CLEANING & BEFORE/AFTER REPORT
    # ==========================================================
    st.sidebar.header("🧹 Data Cleaning Controls")

    clean_dups = st.sidebar.checkbox("1. Duplicate Rows Remove karein", value=True)
    clean_missing = st.sidebar.checkbox("2. Missing Values Fill karein", value=True)
    clean_spaces = st.sidebar.checkbox("3. Extra Spaces & Text Format Fix karein", value=True)

    # Original (Gande) data ka record save karna
    orig_rows = len(df)
    orig_dups = df.duplicated().sum()
    orig_missing_total = df.isnull().sum().sum()
    orig_missing_cols = df.isnull().sum()
    orig_missing_cols = orig_missing_cols[orig_missing_cols > 0]  # Sirf kharab columns

    cleaning_log = []  # Ismein saari saaf ki hui cheezein save hongi

    # Step 1: Duplicates Remove karna
    if clean_dups and orig_dups > 0:
        df = df.drop_duplicates()
        cleaning_log.append(f"✅ **{orig_dups} Duplicate Rows** hata di gayin (Rows: {orig_rows:,} → {len(df):,}).")

    # Step 2: Text Columns mein Extra Spaces aur Capitalization theek karna
    spaces_fixed = 0
    if clean_spaces:
        text_cols = df.select_dtypes(include=['object']).columns
        for col in text_cols:
            before_vals = df[col].astype(str)
            df[col] = df[col].astype(str).str.strip().str.title()
            # 'Nan' ko wapis actual NaN banana taake missing values sahi count hon
            df[col] = df[col].replace({'Nan': None, 'None': None, '': None})
            diff = (before_vals != df[col].astype(str)).sum()
            if diff > 0:
                spaces_fixed += diff
        if spaces_fixed > 0:
            cleaning_log.append(f"✅ **{spaces_fixed} Text Cells** mein extra spaces aur formatting (Title Case) theek ki gayi.")

    # Step 3: Missing Values Clean karna
    missing_fixed = 0
    if clean_missing and orig_missing_total > 0:
        for col in df.columns:
            null_count = df[col].isnull().sum()
            if null_count > 0:
                if pd.api.types.is_numeric_dtype(df[col]):
                    fill_val = df[col].median()
                    df[col] = df[col].fillna(fill_val)
                    cleaning_log.append(f"✅ **{col}** ki **{null_count} missing values** ko median (`{fill_val:,.0f}`) se fill kiya gaya.")
                elif pd.api.types.is_datetime64_any_dtype(df[col]):
                    df[col] = df[col].ffill().bfill()
                    cleaning_log.append(f"✅ **{col}** (Date) ki **{null_count} missing values** ko fill kiya gaya.")
                else:
                    df[col] = df[col].fillna("Unknown")
                    cleaning_log.append(f"✅ **{col}** ki **{null_count} missing values** ko `'Unknown'` se fill kiya gaya.")
                missing_fixed += null_count

    # --- Dashboard par "Data Cleaning Summary Report" Dikhana ---
    st.markdown("## 🧼 Data Cleaning Summary Report")

    col_c1, col_c2, col_c3, col_c4 = st.columns(4)
    col_c1.metric("Original Rows", f"{orig_rows:,}")
    col_c2.metric("Rows After Cleaning", f"{len(df):,}", delta=f"-{orig_rows - len(df)} duplicates")
    col_c3.metric("Missing Values Fixed", f"{missing_fixed:,}", delta=f"Remaining: {df.isnull().sum().sum()}")
    col_c4.metric("Text Cells Formatted", f"{spaces_fixed:,}")

    # Detail Box: Kya kya cheez thi jo saaf hui
    with st.expander("📋 Dekhein: Is data mein kya kya kharabi thi aur kya saaf hua? (Click to open)", expanded=True):
        if len(cleaning_log) > 0:
            for item in cleaning_log:
                st.write(item)
        else:
            st.success("🎉 Data bilkul saaf hai! Koi issue nahi mila ya cleaning options unchecked hain.")

    # Clean CSV Download Button
    csv_clean = df.to_csv(index=False).encode('utf-8')
    st.sidebar.download_button(
        label="⬇️ Cleaned CSV Download karein",
        data=csv_clean,
        file_name="cleaned_bank_customers.csv",
        mime="text/csv"
    )
    st.markdown("---")

    # Text columns clean karein
    df['city_clean'] = df['city'].astype(str).str.strip().str.title()
    df.loc[df['city'].isna(), 'city_clean'] = np.nan

    df['account_type_clean'] = df['account_type'].astype(str).str.strip().str.title()
    df['status_clean'] = df['status'].astype(str).str.strip().str.title()

    df['loan_type_clean'] = df['loan_type'].astype(str).str.strip().str.title()
    df.loc[df['loan_type'].isna(), 'loan_type_clean'] = np.nan

    # Numeric columns clean karein (Rs., PKR, commas hata kar)
    num_cols = ['age', 'monthly_income', 'account_balance', 'credit_score', 'loan_amount', 'num_transactions']
    for col in num_cols:
        df[f'{col}_clean'] = pd.to_numeric(
            df[col].astype(str).str.replace(r'[^0-9.-]', '', regex=True),
            errors='coerce'
        )

    # Date column clean karein
    df['open_date'] = pd.to_datetime(df['account_open_date'], errors='coerce')
    df['open_year'] = df['open_date'].dt.year
    df['open_month'] = df['open_date'].dt.month_name()

    return df

# File Upload ya Local CSV Load
uploaded_file = st.sidebar.file_uploader("Apni CSV file upload karein", type=["csv"])
if uploaded_file is not None:
    df = load_and_clean_data(uploaded_file)
else:
    try:
        df = load_and_clean_data("messy_bank_customers (1).csv")
    except FileNotFoundError:
        st.warning("Left sidebar se 'messy_bank_customers (1).csv' upload karein.")
        st.stop()
        st.sidebar.header("🔍 Filters")
if 'City' in df.columns:
    cities = st.sidebar.multiselect("City select karein", options=df['City'].dropna().unique(), default=df['City'].dropna().unique())
    df = df[df['City'].isin(cities)]

if 'Account_Type' in df.columns:
    acc_types = st.sidebar.multiselect("Account Type", options=df['Account_Type'].dropna().unique(), default=df['Account_Type'].dropna().unique())
    df = df[df['Account_Type'].isin(acc_types)]

# 2. Key Insights (Metrics)
st.subheader("📌 Key Insights")
c1, c2, c3, c4 = st.columns(4)
c1.metric("Total Rows", f"{len(df):,}")
c2.metric("Duplicate IDs", f"{df['customer_id'].duplicated().sum():,}")
c3.metric("Avg Balance (PKR)", f"{df['account_balance_clean'].mean():,.0f}")
c4.metric("Top City", df['city_clean'].value_counts().idxmax())

st.divider()

sns.set_theme(style="whitegrid")

# 3. Row 1: Age & Top 6 Cities
col1, col2 = st.columns(2)
with col1:
    st.markdown("**Age Distribution**")
    fig, ax = plt.subplots(figsize=(6, 4))
    valid_age = df[(df['age_clean'] >= 18) & (df['age_clean'] <= 100)]['age_clean']
    sns.histplot(valid_age, bins=20, kde=True, color='skyblue', ax=ax)
    ax.set_xlabel("Age")
    st.pyplot(fig)

with col2:
    st.markdown("**Top 6 Cities by Customers**")
    fig, ax = plt.subplots(figsize=(6, 4))
    top_cities = df['city_clean'].value_counts().head(6).index
    sns.countplot(data=df[df['city_clean'].isin(top_cities)], x='city_clean', order=top_cities, hue='city_clean', palette='viridis', legend=False, ax=ax)
    ax.set_xlabel("City")
    ax.set_ylabel("Count")
    st.pyplot(fig)

# 4. Row 2: Average Balance & Loan Types
col3, col4 = st.columns(2)
with col3:
    st.markdown("**Average Account Balance by Account Type**")
    fig, ax = plt.subplots(figsize=(6, 4))
    sns.barplot(data=df, x='account_type_clean', y='account_balance_clean', hue='account_type_clean', palette='Set2', estimator='mean', legend=False, ax=ax)
    ax.set_xlabel("Account Type")
    ax.set_ylabel("Avg Balance (PKR)")
    st.pyplot(fig)

with col4:
    st.markdown("**Loan Type Distribution**")
    fig, ax = plt.subplots(figsize=(6, 4))
    sns.countplot(data=df, x='loan_type_clean', hue='loan_type_clean', palette='coolwarm', legend=False, ax=ax)
    ax.set_xlabel("Loan Type")
    ax.set_ylabel("Count")
    st.pyplot(fig)

# 5. Row 3: Yearly & Monthly New Accounts
col5, col6 = st.columns(2)
with col5:
    st.markdown("**Yearly New Accounts Opened**")
    fig, ax = plt.subplots(figsize=(6, 4))
    yearly_counts = df['open_year'].value_counts().sort_index()
    sns.lineplot(x=yearly_counts.index, y=yearly_counts.values, marker='o', linewidth=2.5, color='teal', ax=ax)
    ax.set_xlabel("Year")
    ax.set_ylabel("New Accounts")
    st.pyplot(fig)

with col6:
    st.markdown("**Monthly New Accounts Opened**")
    fig, ax = plt.subplots(figsize=(6, 4))
    month_order = ['January', 'February', 'March', 'April', 'May', 'June',
                   'July', 'August', 'September', 'October', 'November', 'December']
    sns.countplot(data=df, x='open_month', order=month_order, hue='open_month', palette='viridis', legend=False, ax=ax)
    ax.set_xlabel("Month")
    ax.set_ylabel("New Accounts")
    ax.tick_params(axis='x', rotation=45)
    st.pyplot(fig)

# 6. Correlation Heatmap
st.markdown("**Correlation Heatmap of Numeric Columns**")
fig, ax = plt.subplots(figsize=(8, 5))
clean_num_cols = df[['age_clean', 'monthly_income_clean', 'account_balance_clean', 'credit_score_clean', 'loan_amount_clean', 'num_transactions_clean']]
clean_num_cols.columns = ['Age', 'Income', 'Balance', 'Credit Score', 'Loan Amount', 'Transactions']
sns.heatmap(clean_num_cols.corr(), annot=True, cmap='Blues', fmt='.2f', linewidths=0.5, vmin=-1, vmax=1, ax=ax)
st.pyplot(fig)
