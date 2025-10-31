import pandas as pd
import re
from dateutil import parser
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.cluster import KMeans
import matplotlib.pyplot as plt

# -------------------------------------------------------
# Step 1: Load transactions
# -------------------------------------------------------
def load_transactions(path):
    df = pd.read_csv(path)
    df.columns = [c.strip().lower() for c in df.columns]
    assert set(["date","description","amount"]).issubset(set(df.columns)), "CSV needs date, description, amount"
    df['date'] = pd.to_datetime(df['date'], errors='coerce')
    df = df.dropna(subset=['date'])
    df['amount'] = pd.to_numeric(df['amount'], errors='coerce')
    df = df.dropna(subset=['amount'])
    return df


# -------------------------------------------------------
# Step 2: Clean text in description
# -------------------------------------------------------
def clean_description(text):
    text = str(text).lower()
    text = re.sub(r'[^a-z0-9\s]', ' ', text)
    text = re.sub(r'\s+', ' ', text).strip()
    return text


# -------------------------------------------------------
# Step 3: Rule-based categorization
# -------------------------------------------------------
CATEGORY_KEYWORDS = {
    'food': ['starbucks','coffee','restaurant','cafe','diner','burger','pizza','kfc','mcdonald'],
    'grocery': ['grocery','supermarket','walmart','aldi','costco','tesco','grocer'],
    'transport': ['uber','lyft','taxi','bus','train','metro','flight'],
    'entertainment': ['movie','cinema','netflix','spotify','concert','theatre'],
    'shopping': ['amazon','flipkart','marketplace','purchase','store','mall'],
    'bills': ['electricity','water','internet','bill','phone','utility'],
    'income': ['salary','payroll','deposit','income'],
    'others': []
}

def categorize_rule(desc):
    for cat, keywords in CATEGORY_KEYWORDS.items():
        for kw in keywords:
            if kw in desc:
                return cat
    return None


# -------------------------------------------------------
# Step 4: Clustering for uncategorized transactions
# -------------------------------------------------------
def cluster_uncategorized(df, n_clusters=4):
    mask = df['category'].isnull()
    if not mask.any():
        print("\n✅ All transactions categorized by rules.")
        return df, None, None

    texts = df.loc[mask, 'desc_clean'].tolist()
    vec = TfidfVectorizer(min_df=1, stop_words='english')
    X = vec.fit_transform(texts)

    k = min(n_clusters, X.shape[0])
    kmeans = KMeans(n_clusters=k, random_state=42)
    labels = kmeans.fit_predict(X)

    df.loc[mask, 'cluster'] = labels

    print("\n🔍 Unlabeled Transactions Grouped by Clusters:")
    for cl in sorted(df.loc[mask, 'cluster'].unique()):
        print(f"\nCluster {cl}:")
        examples = df.loc[mask & (df['cluster']==cl), 'description'].head(3).tolist()
        for ex in examples:
            print(" -", ex)
    return df, vec, kmeans


# -------------------------------------------------------
# Step 5: Summaries and plots
# -------------------------------------------------------
def summarize(df):
    df['category'] = df['category'].fillna('others')
    df['month'] = df['date'].dt.to_period('M')

    category_totals = df.groupby('category')['amount'].sum().reset_index()
    monthly = df.groupby('month')['amount'].sum().reset_index()

    print("\n=== Category Summary ===")
    print(category_totals)

    print("\n=== Monthly Summary ===")
    print(monthly)

    plt.figure(figsize=(6,6))
    plt.pie(category_totals['amount'].abs(), labels=category_totals['category'], autopct='%1.1f%%')
    plt.title("Spending by Category")
    plt.show()

    plt.figure(figsize=(8,4))
    plt.plot(monthly['month'].astype(str), monthly['amount'], marker='o')
    plt.title("Monthly Spending Trend")
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.show()


# -------------------------------------------------------
# Step 6: Main execution block (RUN SECTION)
# -------------------------------------------------------
if __name__ == "__main__":
    # Load and clean data
    df = load_transactions("transactions.csv")
    df['desc_clean'] = df['description'].apply(clean_description)

    # Categorize using rules
    df['category'] = df['desc_clean'].apply(categorize_rule)

    # 👇👇👇 PASTE THIS LINE HERE 👇👇👇
    df, vec, kmeans = cluster_uncategorized(df)

    # Generate summary + plots
    summarize(df)
