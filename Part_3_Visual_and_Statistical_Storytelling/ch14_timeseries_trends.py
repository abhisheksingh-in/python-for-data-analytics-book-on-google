# Example 14.1: Building a DatetimeIndex, Partial-String Slicing, and Day-of-Week Seasonality
import numpy as np
import pandas as pd

np.random.seed(42)
dates = pd.date_range(start="2026-01-01", end="2026-06-30", freq="D")

# Simulate daily e-commerce revenue with upward trend + strong weekend lift
day_index = np.arange(len(dates))
is_weekend = dates.dayofweek.isin([5, 6])  # Saturday=5, Sunday=6
base_revenue = 12000 + (day_index * 28) + np.where(is_weekend, 4800, 0)
daily_revenue = (base_revenue + np.random.normal(0, 950, len(dates))).round(2)

ts_df = pd.DataFrame({"date": dates, "revenue": daily_revenue})
ts_df = ts_df.set_index("date").sort_index()

# 1. Partial-string date slicing
march_sales = ts_df.loc["2026-03", "revenue"].sum()
q2_promo_window = ts_df.loc["2026-05-01":"2026-05-15", "revenue"].mean()

# 2. Uncovering day-of-week seasonality patterns
ts_df["day_name"] = ts_df.index.day_name()
day_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
weekday_profile = ts_df.groupby("day_name")["revenue"].mean().reindex(day_order).round(2)

print(f"Total March 2026 Revenue: ${march_sales:,.2f}")
print(f"May 1-15 Average Daily Revenue: ${q2_promo_window:,.2f}\n")
print("--- Average Daily Revenue by Day of Week ---")
print(weekday_profile)

# Example 14.2: Resampling Daily Sales into Weekly and Monthly Executive Summaries
import numpy as np
import pandas as pd

np.random.seed(10)
dates = pd.date_range(start="2026-01-01", end="2026-06-30", freq="D")
daily_orders = pd.Series(
    np.random.poisson(lam=85, size=len(dates)) + np.linspace(0, 30, len(dates)).astype(int),
    index=dates,
    name="orders"
)

# Downsample daily orders into Weekly ('W') and Month-End ('ME') summaries
weekly_orders = daily_orders.resample("W").sum()
monthly_summary = daily_orders.resample("ME").agg(
    total_orders="sum",
    daily_avg="mean",
    peak_day="max",
    slowest_day="min"
).round(1)

print("--- First 5 Weekly Order Totals ---")
print(weekly_orders.head(5))

print("\n--- Monthly Operational Summary ---")
print(monthly_summary)

# Example 14.3: Smoothing Volatile Daily Telemetry with 7-Day and 28-Day Rolling Windows
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

np.random.seed(42)
dates = pd.date_range(start="2026-01-01", end="2026-06-30", freq="D")
day_num = np.arange(len(dates))
weekend_boost = np.where(dates.dayofweek.isin([5, 6]), 5000, 0)
revenue = 12000 + (day_num * 32) + weekend_boost + np.random.normal(0, 1100, len(dates))

trend_df = pd.DataFrame({"daily_revenue": revenue}, index=dates)

# Compute 7-day (eliminates weekly seasonality) and 28-day (macro trend) moving averages
trend_df["ma_7d"] = trend_df["daily_revenue"].rolling(window=7).mean()
trend_df["ma_28d"] = trend_df["daily_revenue"].rolling(window=28).mean()

fig, ax = plt.subplots(figsize=(11, 5))
ax.plot(trend_df.index, trend_df["daily_revenue"], color="#b0bec5", alpha=0.65, linewidth=1.1, label="Raw Daily Revenue (Noisy)")
ax.plot(trend_df.index, trend_df["ma_7d"], color="#1f618d", linewidth=2.2, label="7-Day Moving Average (Seasonality Removed)")
ax.plot(trend_df.index, trend_df["ma_28d"], color="#c0392b", linewidth=2.5, linestyle="--", label="28-Day Moving Average (Core Trend)")

ax.set_title("Separating Daily Noise, Weekly Seasonality, and Secular Growth Trend", fontsize=13, fontweight="bold", pad=12)
ax.set_xlabel("Date", fontsize=10)
ax.set_ylabel("Revenue ($)", fontsize=10)
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)
ax.legend(frameon=False, loc="upper left")

plt.tight_layout()
plt.show()

# Example 14.4: Computing Month-over-Month Growth and Same-Weekday Lag Comparisons
import pandas as pd

monthly_ledger = pd.DataFrame({
    "month": pd.date_range(start="2026-01-31", periods=8, freq="ME"),
    "mrr": [42000, 44100, 45800, 49500, 48900, 53200, 57800, 62400]
}).set_index("month")

# Align prior month's MRR alongside current month using .shift(1)
monthly_ledger["prev_month_mrr"] = monthly_ledger["mrr"].shift(1)
monthly_ledger["net_new_mrr"] = monthly_ledger["mrr"] - monthly_ledger["prev_month_mrr"]
monthly_ledger["mom_growth_pct"] = (monthly_ledger["mrr"].pct_change(1) * 100).round(2)

# Compute cumulative year-to-date revenue using .cumsum()
monthly_ledger["ytd_cumulative_rev"] = monthly_ledger["mrr"].cumsum()

print("--- Monthly Recurring Revenue (MRR) Growth & Momentum Ledger ---")
print(monthly_ledger)

