import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

# Page Setup
st.set_page_config(page_title="Bank Customers Analysis", layout="wide")
st.title("🏦 Bank Customers Data Analysis Dashboard")

# 1. Load & Clean Data
@st.cache_data
def load_and_clean_data(file_path):
    df = pd.read_csv(file_path)
    st.sidebar.header("🧹 Data Cleaning Options")

# 1. Option to remove duplicate IDs
remove_dups = st.sidebar.checkbox("Remove duplicate IDs")

# 2. Option to handle missing values
handle_missing = st.sidebar.checkbox("Clean missing values")

if remove_dups:
    before = len(df)
    df = df.drop_duplicates()
    st.sidebar.success(f"Removed {before - len(df)} duplicate rows!")

if handle_missing:
    for col in df.columns:
        if df[col].dtype in ['int64', 'float64']:
            df[col] = df[col].fillna(df[col].median())
        else:
            df[col] = df[col].fillna("Unknown")
    st.sidebar.success("Missing values cleaned!")

# Button to download the cleaned CSV
csv_clean = df.to_csv(index=False).encode('utf-8')
st.sidebar.download_button(
    label="⬇️ Download Clean CSV",
    data=csv_clean,
    file_name="cleaned_bank_customers.csv",
    mime="text/csv"
)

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
    st.sidebar.header("🧹 Data Cleaning Options")

# 1. Duplicate IDs hatane ka option
remove_dups = st.sidebar.checkbox("Duplicate IDs remove karein")

# 2. Missing values handle karne ka option
handle_missing = st.sidebar.checkbox("Missing values clean karein")

if remove_dups:
    before = len(df)
    # Agar column ka naam Customer_ID hai to wo rakhein, warna apna column naam likhein
    df = df.drop_duplicates()
    st.sidebar.success(f"{before - len(df)} duplicate rows hata di gayin!")

if handle_missing:
    # Numeric columns ko median se aur text columns ko 'Unknown' se fill karega
    for col in df.columns:
        if df[col].dtype in ['int64', 'float64']:
            df[col] = df[col].fillna(df[col].median())
        else:
            df[col] = df[col].fillna("Unknown")
    st.sidebar.success("Missing values clean ho gayin!")

# Cleaned CSV download karne ka button
csv_clean = df.to_csv(index=False).encode('utf-8')
st.sidebar.download_button(
    label="⬇️ Clean CSV Download karein",
    data=csv_clean,
    file_name="cleaned_bank_customers.csv",
    mime="text/csv"
)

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
File "/mount/src/bank_project_100/app (4).py", line 46
  df['city_clean'] = df['city'].astype(str).str.strip().str.title()
IndentationError: unexpected indent
