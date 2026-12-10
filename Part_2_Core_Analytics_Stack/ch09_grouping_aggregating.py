# Example 9.1: Expressive Multi-Condition Filtering with .isin(), .between(), and .query()
import pandas as pd

orders_df = pd.DataFrame({
    "order_id": ["ORD-01", "ORD-02", "ORD-03", "ORD-04", "ORD-05", "ORD-06", "ORD-07"],
    "city": ["Mumbai", "Chennai", "New Delhi", "Kolkata", "Bengaluru", "Mumbai", "Pune"],
    "category": ["Software", "Hardware", "Software", "Services", "Hardware", "Services", "Software"],
    "revenue": [45000, 18000, 62000, 12000, 29000, 34000, 9500],
    "discount_pct": [5, 18, 10, 0, 12, 8, 25]
})

# Method 1: Using .isin() and .between() for clean membership and range filtering
metro_cities = ["Mumbai", "New Delhi", "Bengaluru"]
metro_mid_tier = orders_df[
    orders_df["city"].isin(metro_cities) & orders_df["revenue"].between(25000, 65000)
]

# Method 2: Using .query() with an external threshold variable (@max_allowed_discount)
max_allowed_discount = 12
high_margin_software = orders_df.query(
    "category == 'Software' and revenue >= 20000 and discount_pct <= @max_allowed_discount"
)

print("--- Metro Mid-Tier Orders (.isin + .between) ---")
print(metro_mid_tier)

print("\n--- High-Margin Software Orders (.query) ---")
print(high_margin_software)

# Example 9.2: Named Multi-Metric Aggregations Across Region and Category
import pandas as pd

sales_df = pd.DataFrame({
    "region": ["North", "North", "South", "South", "North", "South", "West", "West"],
    "category": ["Cloud", "Analytics", "Cloud", "Analytics", "Cloud", "Cloud", "Analytics", "Cloud"],
    "customer_id": ["C01", "C02", "C03", "C04", "C01", "C05", "C06", "C07"],
    "revenue": [15000, 28000, 12000, 19000, 18000, 14000, 31000, 16500],
    "profit": [6000, 14000, 4200, 8500, 7500, 5100, 16200, 6800]
})

# Multi-dimensional Split-Apply-Combine with clean named output columns
regional_summary = (
    sales_df
    .groupby(["region", "category"], as_index=False)
    .agg(
        total_orders=("revenue", "count"),
        unique_buyers=("customer_id", "nunique"),
        total_revenue=("revenue", "sum"),
        avg_order_value=("revenue", "mean"),
        total_profit=("profit", "sum")
    )
)

# Add a derived profit margin column on top of the aggregated summary
regional_summary["profit_margin_pct"] = (
    (regional_summary["total_profit"] / regional_summary["total_revenue"]) * 100
).round(2)

regional_summary = regional_summary.sort_values(by="total_profit", ascending=False).reset_index(drop=True)

print("--- Regional & Category Performance Summary ---")
print(regional_summary)

# Example 9.3: Benchmarking Individual Performance Against Group Averages Using .transform()
import pandas as pd

rep_performance = pd.DataFrame({
    "rep_name": ["Aarav", "Bhavna", "Chirag", "Divya", "Eshan", "Farah"],
    "territory": ["Metro", "Metro", "Metro", "Emerging", "Emerging", "Emerging"],
    "quarterly_sales": [140000, 115000, 165000, 62000, 48000, 70000]
})

# Broadcast each territory's mean and total sales back onto every individual row
rep_performance["territory_avg"] = rep_performance.groupby("territory")["quarterly_sales"].transform("mean").round(2)
rep_performance["territory_total"] = rep_performance.groupby("territory")["quarterly_sales"].transform("sum")

# Compute relative performance vs. peer benchmark and share of territory revenue
rep_performance["vs_peer_avg"] = (rep_performance["quarterly_sales"] - rep_performance["territory_avg"]).round(2)
rep_performance["territory_share_pct"] = (
    (rep_performance["quarterly_sales"] / rep_performance["territory_total"]) * 100
).round(1)

print("--- Individual Rep Benchmarking Within Territories ---")
print(rep_performance)

# Example 9.4: Building Executive Pivot Tables and Normalized Cross-Tabulations
import pandas as pd

transactions = pd.DataFrame({
    "region": ["North", "North", "South", "South", "West", "West", "North", "South"],
    "quarter": ["Q1", "Q2", "Q1", "Q2", "Q1", "Q2", "Q2", "Q1"],
    "plan_tier": ["Enterprise", "Starter", "Starter", "Enterprise", "Enterprise", "Enterprise", "Enterprise", "Starter"],
    "revenue": [50000, 12000, 15000, 48000, 60000, 65000, 55000, 14000]
})

# 1. Executive Revenue Pivot Matrix with Row & Column Grand Totals
revenue_matrix = pd.pivot_table(
    transactions,
    values="revenue",
    index="region",
    columns="quarter",
    aggfunc="sum",
    fill_value=0,
    margins=True,
    margins_name="Total"
)

# 2. Row-Normalized Cross-Tabulation showing Plan Tier mix (%) within each Region
plan_mix_pct = (
    pd.crosstab(transactions["region"], transactions["plan_tier"], normalize="index") * 100
).round(1)

print("--- Executive Quarterly Revenue Matrix ---")
print(revenue_matrix)

print("\n--- Plan Tier Mix by Region (%) ---")
print(plan_mix_pct)

