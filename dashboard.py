import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import re

# ------------------------------------------------------------
# Helper functions
# ------------------------------------------------------------
def clean_description(text):
    text = str(text).lower()
    text = re.sub(r'[^a-z0-9\s]', ' ', text)
    return text

CATEGORY_KEYWORDS = {
    'food': ['starbucks','coffee','restaurant','pizza','burger','kfc','subway','diner'],
    'grocery': ['walmart','grocery','supermarket','aldi','costco','store','freshmart'],
    'transport': ['uber','lyft','bus','train','metro','petrol','ride','cab'],
    'entertainment': ['netflix','spotify','movie','cinema','concert','game','theatre'],
    'shopping': ['amazon','flipkart','zara','apple','electronics','marketplace','mall'],
    'bills': ['electricity','water','internet','mobile','rent','bill','recharge'],
    'income': ['salary','bonus','freelance','deposit','dividend','refund'],
    'others': []
}

def categorize(desc):
    desc = clean_description(desc)
    for cat, keywords in CATEGORY_KEYWORDS.items():
        for kw in keywords:
            if kw in desc:
                return cat
    return 'others'


# ------------------------------------------------------------
# Streamlit App
# ------------------------------------------------------------
st.set_page_config(page_title="Smart Spending Analyzer", page_icon="💸", layout="wide")

st.title("💸 Smart Spending Analyzer Dashboard")
st.caption("Upload your transactions.csv file to view detailed insights about your spending.")

uploaded = st.file_uploader("Upload CSV file", type="csv")

if uploaded:
    df = pd.read_csv(uploaded)
    df.columns = [c.strip().lower() for c in df.columns]
    if not set(["date","description","amount"]).issubset(df.columns):
        st.error("CSV must include columns: date, description, amount")
        st.stop()

    df['date'] = pd.to_datetime(df['date'], errors='coerce')
    df = df.dropna(subset=['date'])
    df['month'] = df['date'].dt.to_period('M')
    df['category'] = df['description'].apply(categorize)

    # --------------------------------------------------------
    # Summary metrics
    # --------------------------------------------------------
    total_income = df[df['amount'] > 0]['amount'].sum()
    total_expense = df[df['amount'] < 0]['amount'].sum()
    st.subheader("💰 Financial Summary")
    col1, col2 = st.columns(2)
    col1.metric("Total Income", f"₹{abs(total_income):,.2f}")
    col2.metric("Total Spent", f"₹{abs(total_expense):,.2f}")

    # --------------------------------------------------------
    # Filters
    # --------------------------------------------------------
    months = sorted(df['month'].astype(str).unique())
    categories = sorted(df['category'].unique())
    st.sidebar.header("Filters")
    selected_month = st.sidebar.selectbox("Select Month", ["All"] + months)
    selected_category = st.sidebar.selectbox("Select Category", ["All"] + categories)

    filtered_df = df.copy()
    if selected_month != "All":
        filtered_df = filtered_df[filtered_df['month'].astype(str) == selected_month]
    if selected_category != "All":
        filtered_df = filtered_df[filtered_df['category'] == selected_category]

    st.markdown("### 📊 Spending Overview")

    # --------------------------------------------------------
    # Category Pie Chart
    # --------------------------------------------------------
    cats = filtered_df.groupby('category')['amount'].sum().abs().reset_index()
    fig1, ax1 = plt.subplots()
    ax1.pie(cats['amount'], labels=cats['category'], autopct='%1.1f%%')
    ax1.set_title("Spending by Category")
    st.pyplot(fig1)

    # --------------------------------------------------------
    # Monthly Trend
    # --------------------------------------------------------
    monthly = df.groupby('month')['amount'].sum().reset_index()
    st.line_chart(monthly.set_index('month'))

    # --------------------------------------------------------
    # Top Transactions Table
    # --------------------------------------------------------
    st.markdown("### 🧾 Top 10 Highest Expenses")
    top_expenses = df[df['amount'] < 0].sort_values('amount').head(10)
    st.dataframe(top_expenses[['date','description','category','amount']])

    # --------------------------------------------------------
    # Download analyzed report
    # --------------------------------------------------------
    csv = df.to_csv(index=False).encode('utf-8')
    st.download_button(
        label="⬇️ Download Full Analyzed Report (CSV)",
        data=csv,
        file_name="spending_summary.csv",
        mime="text/csv"
    )

else:
    st.info("Please upload a CSV file to get started.")
