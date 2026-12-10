# Example 17.1: Project 2 — Stage 1 Simulating & Auditing Raw E-Commerce Order Logs
import numpy as np
import pandas as pd

np.random.seed(2027)
n_customers = 550
customer_pool = [f"CUST-{2000 + i}" for i in range(n_customers)]

# Simulate realistic skewed purchasing frequency (a minority buys frequently, most buy 1-3 times)
order_counts = np.random.zipf(a=1.85, size=n_customers).clip(1, 18)
customer_ids_expanded = np.repeat(customer_pool, order_counts)
n_orders = len(customer_ids_expanded)

# Generate order timestamps across calendar year 2026
start_ts = pd.Timestamp("2026-01-01")
random_days = np.random.randint(0, 365, size=n_orders)
# Introduce Q4 holiday surge (Oct-Dec orders weighted higher)
q4_boost_days = np.random.randint(273, 365, size=int(n_orders * 0.25))
all_days = np.concatenate([random_days, q4_boost_days])
np.random.shuffle(all_days)
all_days = all_days[:n_orders]

categories = np.random.choice(
    ["Espresso Gear", "Specialty Beans", "Brewing Accessories", "Subscription Box"],
    size=n_orders,
    p=[0.22, 0.43, 0.20, 0.15]
)

base_prices = {
    "Espresso Gear": 240.0,
    "Specialty Beans": 38.0,
    "Brewing Accessories": 55.0,
    "Subscription Box": 65.0
}

unit_prices = np.array([base_prices[c] * np.random.uniform(0.85, 1.25) for c in categories]).round(2)
quantities = np.random.choice([1, 2, 3, 4], size=n_orders, p=[0.65, 0.22, 0.09, 0.04])
statuses = np.random.choice(["Completed", "Cancelled", "Returned"], size=n_orders, p=[0.91, 0.05, 0.04])

raw_txns = pd.DataFrame({
    "order_id": [f"ORD-{50000 + i}" for i in range(n_orders)],
    "customer_id": customer_ids_expanded,
    "order_date": (start_ts + pd.to_timedelta(all_days, unit="D")).strftime("%Y-%m-%d"),
    "category": categories,
    "quantity": quantities,
    "unit_price_raw": [f"${p:,.2f}" for p in unit_prices],
    "status": statuses
})

# Inject realistic operational flaws: whitespace casing, 25 duplicate webhook rows, 15 missing prices
raw_txns.loc[0:40, "category"] = "  specialty beans "
raw_txns.loc[50:64, "unit_price_raw"] = np.nan
raw_txns = pd.concat([raw_txns, raw_txns.iloc[100:125]], ignore_index=True)

print("=== STAGE 1: RAW E-COMMERCE LEDGER AUDIT ===")
print(f"Total Raw Rows: {len(raw_txns):,} | Columns: {raw_txns.shape[1]}")
print(f"Duplicate Order IDs: {raw_txns.duplicated(subset=['order_id']).sum()}")
print("\nOrder Status Breakdown:")
print(raw_txns["status"].value_counts())
print("\nMissing Values per Column:")
print(raw_txns.isna().sum())


# Example 17.2: Project 2 — Stage 2 Cleaning Pipeline & Category Revenue Rollup
# 1. Deduplicate order_id and standardize category labels
clean_txns = raw_txns.drop_duplicates(subset=["order_id"], keep="first").copy()
clean_txns["category"] = clean_txns["category"].str.strip().str.title()
clean_txns["order_date"] = pd.to_datetime(clean_txns["order_date"])

# 2. Strip currency formatting and impute missing prices using category-level medians
price_numeric = (
    clean_txns["unit_price_raw"]
    .astype(str)
    .str.replace("$", "", regex=False)
    .str.replace(",", "", regex=False)
)
clean_txns["unit_price"] = pd.to_numeric(price_numeric, errors="coerce")
clean_txns["unit_price"] = clean_txns["unit_price"].fillna(
    clean_txns.groupby("category")["unit_price"].transform("median")
)

clean_txns["gross_line_total"] = (clean_txns["quantity"] * clean_txns["unit_price"]).round(2)

# 3. Isolate Completed Orders for Net Revenue & Category Performance Analysis
completed_orders = clean_txns[clean_txns["status"] == "Completed"].copy()
lost_revenue = clean_txns.loc[clean_txns["status"] != "Completed", "gross_line_total"].sum()

category_perf = (
    completed_orders
    .groupby("category", as_index=False)
    .agg(
        completed_orders=("order_id", "count"),
        unique_buyers=("customer_id", "nunique"),
        units_sold=("quantity", "sum"),
        net_revenue=("gross_line_total", "sum"),
        avg_order_value=("gross_line_total", "mean")
    )
    .sort_values(by="net_revenue", ascending=False)
    .reset_index(drop=True)
)
category_perf["revenue_share_pct"] = (
    (category_perf["net_revenue"] / category_perf["net_revenue"].sum()) * 100
).round(1)
category_perf["avg_order_value"] = category_perf["avg_order_value"].round(2)

print("=== STAGE 2: COMPLETED SALES & CATEGORY PERFORMANCE ===")
print(f"Total Validated Completed Orders: {len(completed_orders):,}")
print(f"Total Net Recognized Revenue: ${completed_orders['gross_line_total'].sum():,.2f}")
print(f"Revenue Lost to Cancellations/Returns: ${lost_revenue:,.2f}\n")
print(category_perf.to_string(index=False))


# Example 17.3: Project 2 — Stage 3 Customer-Level RFM Feature Engineering & Segmentation
snapshot_date = completed_orders["order_date"].max() + pd.Timedelta(days=1)

rfm_df = (
    completed_orders
    .groupby("customer_id", as_index=False)
    .agg(
        last_purchase_date=("order_date", "max"),
        frequency=("order_id", "nunique"),
        monetary=("gross_line_total", "sum")
    )
)

rfm_df["recency_days"] = (snapshot_date - rfm_df["last_purchase_date"]).dt.days
rfm_df["monetary"] = rfm_df["monetary"].round(2)

# Assign 1-4 quartile scores (4 = best behavior; note inverted labels for Recency)
rfm_df["r_score"] = pd.qcut(rfm_df["recency_days"], q=4, labels=[4, 3, 2, 1]).astype(int)
# Use rank(method='first') on frequency to break ties cleanly across single-order buyers
rfm_df["f_score"] = pd.qcut(rfm_df["frequency"].rank(method="first"), q=4, labels=[1, 2, 3, 4]).astype(int)
rfm_df["m_score"] = pd.qcut(rfm_df["monetary"], q=4, labels=[1, 2, 3, 4]).astype(int)

rfm_df["rfm_total"] = rfm_df["r_score"] + rfm_df["f_score"] + rfm_df["m_score"]

# Map RFM behavioral combinations into actionable marketing segments
def assign_rfm_segment(row):
    if row["r_score"] >= 3 and row["f_score"] >= 3 and row["m_score"] >= 3:
        return "Champions"
    elif row["r_score"] >= 3 and row["f_score"] >= 2:
        return "Loyal Regulars"
    elif row["r_score"] <= 2 and row["m_score"] >= 3:
        return "At-Risk Big Spenders"
    elif row["r_score"] >= 3 and row["f_score"] == 1:
        return "Promising Newcomers"
    else:
        return "Hibernating / Low-Engagement"

rfm_df["segment"] = rfm_df.apply(assign_rfm_segment, axis=1)

segment_summary = (
    rfm_df
    .groupby("segment", as_index=False)
    .agg(
        customer_count=("customer_id", "count"),
        median_recency_days=("recency_days", "median"),
        avg_frequency=("frequency", "mean"),
        total_segment_revenue=("monetary", "sum"),
        avg_ltv=("monetary", "mean")
    )
    .sort_values(by="total_segment_revenue", ascending=False)
    .reset_index(drop=True)
)
segment_summary["customer_share_pct"] = ((segment_summary["customer_count"] / len(rfm_df)) * 100).round(1)
segment_summary["revenue_share_pct"] = ((segment_summary["total_segment_revenue"] / segment_summary["total_segment_revenue"].sum()) * 100).round(1)
segment_summary["avg_frequency"] = segment_summary["avg_frequency"].round(1)
segment_summary["avg_ltv"] = segment_summary["avg_ltv"].round(2)

print("=== STAGE 3: CUSTOMER RFM SEGMENTATION SCORECARD ===")
print(segment_summary.to_string(index=False))


# Example 17.4: Project 2 — Stage 4 Visual Executive Dashboard (Pareto Share & RFM Map)
import seaborn as sns
import matplotlib.pyplot as plt

sns.set_theme(style="whitegrid")
fig, axes = plt.subplots(1, 2, figsize=(14, 5.8))

# Left Panel: Grouped Horizontal Bar Chart comparing Customer Share % vs. Revenue Share %
melted_shares = pd.melt(
    segment_summary,
    id_vars=["segment"],
    value_vars=["customer_share_pct", "revenue_share_pct"],
    var_name="metric",
    value_name="percentage"
)
melted_shares["metric"] = melted_shares["metric"].replace({
    "customer_share_pct": "Share of Customers (%)",
    "revenue_share_pct": "Share of Revenue (%)"
})

sns.barplot(
    data=melted_shares,
    y="segment",
    x="percentage",
    hue="metric",
    palette=["#95a5a6", "#1f618d"],
    ax=axes[0]
)
axes[0].set_title("Customer Headcount vs. Revenue Contribution by Segment", fontsize=12, fontweight="bold")
axes[0].set_xlabel("Percentage of Total (%)", fontsize=10)
axes[0].set_ylabel("")
axes[0].legend(frameon=False, loc="lower right")

# Right Panel: Behavioral Scatter Map (Recency vs. Monetary Value by Segment)
sns.scatterplot(
    data=rfm_df,
    x="recency_days",
    y="monetary",
    hue="segment",
    alpha=0.75,
    s=55,
    ax=axes[1]
)
axes[1].axvline(180, color="#c0392b", linestyle="--", linewidth=1.4, label="6-Month Lapse Threshold")
axes[1].set_title("Customer Recency vs. Lifetime Spend Landscape", fontsize=12, fontweight="bold")
axes[1].set_xlabel("Days Since Last Purchase (Lower = More Recent)", fontsize=10)
axes[1].set_ylabel("Cumulative Net Spend ($)", fontsize=10)
axes[1].legend(frameon=False, loc="upper right", fontsize=8.5)

sns.despine()
plt.tight_layout()
plt.show()


# Example 17.5: Project 2 — Stage 5 High-Priority Win-Back Campaign Export List
winback_targets = (
    rfm_df[rfm_df["segment"] == "At-Risk Big Spenders"]
    .sort_values(by="monetary", ascending=False)
    [["customer_id", "last_purchase_date", "recency_days", "frequency", "monetary", "rfm_total"]]
    .reset_index(drop=True)
)

print(f"=== STAGE 5: AT-RISK BIG SPENDERS WIN-BACK QUEUE ({len(winback_targets)} High-Value Buyers) ===")
print(winback_targets.head(10).to_string(index=False))


