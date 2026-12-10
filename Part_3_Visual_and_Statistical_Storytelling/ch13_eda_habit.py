# Example 13.1: Building a Reusable Pass-One EDA Diagnostic Profiler
import numpy as np
import pandas as pd

def run_structural_audit(df, dataset_name="Dataset"):
    """Generate a comprehensive column-by-column health and cardinality report."""
    print(f"=== STRUCTURAL AUDIT: {dataset_name} ===")
    print(f"Total Rows: {df.shape[0]:,} | Total Columns: {df.shape[1]}")
    print(f"Exact Duplicate Rows: {df.duplicated().sum():,}\n")
    
    audit_rows = []
    for col in df.columns:
        missing_count = df[col].isna().sum()
        missing_pct = (missing_count / len(df)) * 100
        unique_count = df[col].nunique(dropna=True)
        sample_val = df[col].dropna().iloc[0] if unique_count > 0 else "ALL_NULL"
        
        audit_rows.append({
            "column": col,
            "dtype": str(df[col].dtype),
            "missing_cnt": missing_count,
            "missing_pct": round(missing_pct, 1),
            "unique_vals": unique_count,
            "sample_value": sample_val
        })
        
    audit_df = pd.DataFrame(audit_rows)
    print(audit_df.to_string(index=False))
    return audit_df

# Simulated B2B SaaS subscription dataset with realistic quality flaws
np.random.seed(42)
saas_df = pd.DataFrame({
    "account_id": ["ACC-101", "ACC-102", "ACC-103", "ACC-104", "ACC-105", "ACC-102"],
    "plan_tier": ["Starter", "Growth", "Enterprise", "Growth", None, "Growth"],
    "monthly_mrr": [49.0, 299.0, 1499.0, 299.0, 49.0, 299.0],
    "active_seats": [2, 12, 65, 10, np.nan, 12],
    "support_tickets": [0, 3, 1, 14, 2, 3],
    "region": ["APAC", "EMEA", "NA", "APAC", "EMEA", "EMEA"]
})

audit_report = run_structural_audit(saas_df, "B2B SaaS Accounts")

# Example 13.2: Univariate Categorical Frequency & Numerical Skewness Profiling
import numpy as np
import pandas as pd

np.random.seed(15)
n_orders = 250

ecommerce_df = pd.DataFrame({
    "channel": np.random.choice(["Organic Search", "Paid Social", "Email", "Referral"], size=n_orders, p=[0.45, 0.30, 0.15, 0.10]),
    "order_value": np.random.lognormal(mean=4.6, sigma=0.75, size=n_orders).round(2),
    "delivery_days": np.random.normal(loc=3.2, scale=0.8, size=n_orders).clip(1.0, 8.0).round(1),
    "items_in_cart": np.random.poisson(lam=2.4, size=n_orders) + 1
})

# 1. Categorical share breakdown
channel_counts = ecommerce_df["channel"].value_counts()
channel_pct = (ecommerce_df["channel"].value_counts(normalize=True) * 100).round(1)
channel_profile = pd.DataFrame({"Order_Count": channel_counts, "Share_Pct": channel_pct})

print("--- Categorical Distribution: Acquisition Channel ---")
print(channel_profile)

# 2. Numerical distribution diagnostics (Mean vs. Median, IQR, and Skewness)
num_cols = ["order_value", "delivery_days", "items_in_cart"]
stats_summary = pd.DataFrame({
    "Mean": ecommerce_df[num_cols].mean().round(2),
    "Median": ecommerce_df[num_cols].median().round(2),
    "IQR": (ecommerce_df[num_cols].quantile(0.75) - ecommerce_df[num_cols].quantile(0.25)).round(2),
    "Min": ecommerce_df[num_cols].min().round(2),
    "Max": ecommerce_df[num_cols].max().round(2),
    "Skewness": ecommerce_df[num_cols].skew().round(2)
})

print("\n--- Numerical Univariate Profile ---")
print(stats_summary)

# Example 13.3: Bivariate Subgroup Contrasts and Visual EDA Dashboard
import numpy as np
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt

sns.set_theme(style="whitegrid")
np.random.seed(99)

n = 300
plan = np.random.choice(["Basic", "Pro", "Enterprise"], size=n, p=[0.50, 0.35, 0.15])
monthly_logins = np.where(
    plan == "Basic", np.random.normal(6, 3, n),
    np.where(plan == "Pro", np.random.normal(16, 4, n), np.random.normal(28, 5, n))
).clip(0, 45)

# Churn probability drops sharply as monthly logins rise
churn_prob = 1 / (1 + np.exp(0.25 * (monthly_logins - 10)))
churned = np.where(np.random.uniform(0, 1, n) < churn_prob, "Churned", "Retained")

eda_df = pd.DataFrame({
    "plan": plan,
    "monthly_logins": monthly_logins.round(1),
    "status": churned
})

# Quantitative Bivariate Table: Churn rate & median logins by Plan
bivariate_table = (
    eda_df
    .groupby("plan", as_index=False)
    .agg(
        accounts=("status", "count"),
        median_logins=("monthly_logins", "median"),
        churn_rate_pct=("status", lambda s: round((s == "Churned").mean() * 100, 1))
    )
)
print("--- Bivariate Summary: Engagement & Churn by Plan ---")
print(bivariate_table)

# Visual Bivariate Verification: Comparing Login Distributions by Plan and Retention Status
fig, axes = plt.subplots(1, 2, figsize=(13, 5))

sns.boxplot(data=eda_df, x="plan", y="monthly_logins", hue="status", order=["Basic", "Pro", "Enterprise"], ax=axes[0])
axes[0].set_title("Monthly Logins by Plan & Retention Status", fontsize=12, fontweight="bold")
axes[0].set_xlabel("Subscription Tier", fontsize=10)
axes[0].set_ylabel("Monthly Logins", fontsize=10)

churn_ct = pd.crosstab(eda_df["plan"], eda_df["status"], normalize="index").loc[["Basic", "Pro", "Enterprise"]] * 100
churn_ct["Churned"].plot(kind="bar", color="#c0392b", ax=axes[1], width=0.5)
axes[1].set_title("Account Churn Rate (%) by Subscription Tier", fontsize=12, fontweight="bold")
axes[1].set_xlabel("Subscription Tier", fontsize=10)
axes[1].set_ylabel("Churn Rate (%)", fontsize=10)
axes[1].tick_params(axis="x", rotation=0)

sns.despine()
plt.tight_layout()
plt.show()

