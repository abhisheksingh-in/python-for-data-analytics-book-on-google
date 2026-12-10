# Example 20.1: Project 5 — Stage 1 Simulating & Auditing Supply Chain Logs
import numpy as np
import pandas as pd

np.random.seed(505)
n_days = 180
dates = pd.date_range(start="2026-06-01", periods=n_days, freq="D")

# Table 1: Procurement & Inventory Master Sheet (with intentional duplicate & missing lead-time flaws)
sku_master_raw = pd.DataFrame({
    "sku_id": ["SKU-101", "SKU-102", "SKU-103", "SKU-104", "SKU-105", "SKU-106", "SKU-102"],
    "product_name": [
        "Smart Thermostat Pro", "Industrial Sensor Node", "USB-C Dock Station",
        "Wireless Gateway Hub", "Braided Power Cable", "Thermal Label Printer",
        "Industrial Sensor Node"
    ],
    "supplier_region": ["Domestic", "Overseas", "Domestic", "Overseas", "Domestic", "Regional", "Overseas"],
    "unit_cost": [85.0, 140.0, 42.0, 110.0, 8.5, 95.0, 140.0],
    "lead_time_days": [5, 21, 4, 18, 3, np.nan, 21],
    "current_on_hand": [165, 290, 210, 145, 620, 95, 290]
})

# Table 2: 180-Day Daily Warehouse Dispatch Log across all 6 SKUs
sku_demand_profiles = {
    "SKU-101": (22, 5.5, 0.12),   # Steady upward trend + moderate volatility
    "SKU-102": (14, 6.2, 0.08),   # High volatility + long overseas lead time
    "SKU-103": (35, 7.0, 0.05),   # Fast mover, short domestic lead time
    "SKU-104": (18, 4.8, 0.15),   # Growing demand + long lead time
    "SKU-105": (60, 12.0, 0.00),  # High volume low-cost commodity
    "SKU-106": (11, 3.5, 0.04)    # Moderate steady demand
}

dispatch_rows = []
for day_idx, dt in enumerate(dates):
    # Weekend warehouse dispatches dip slightly (~25% lower on Saturday/Sunday)
    weekend_factor = 0.75 if dt.dayofweek in [5, 6] else 1.0
    for sku, (base_daily, std_dev, growth_pct) in sku_demand_profiles.items():
        trend_multiplier = 1.0 + (growth_pct * (day_idx / n_days))
        expected_demand = base_daily * trend_multiplier * weekend_factor
        shipped = int(round(np.random.normal(loc=expected_demand, scale=std_dev)))
        dispatch_rows.append({
            "dispatch_date": dt.strftime("%Y-%m-%d"),
            "sku": sku.lower() if day_idx < 10 else sku,
            "units_shipped": max(-2, shipped)  # Inject rare negative return entries
        })

dispatch_df_raw = pd.DataFrame(dispatch_rows)

print("=== STAGE 1: SUPPLY CHAIN DATA INTEGRITY AUDIT ===")
print(f"Procurement Master Shape: {sku_master_raw.shape} | Duplicate SKUs: {sku_master_raw.duplicated(subset=['sku_id']).sum()}")
print(f"Missing Values in Procurement Master:\n{sku_master_raw.isna().sum()}\n")
print(f"Dispatch Log Shape: {dispatch_df_raw.shape}")
print(f"Negative Dispatch Rows (Returns/Adjustments): {(dispatch_df_raw['units_shipped'] < 0).sum()}")
print(f"Unique Raw SKU Labels in Dispatch Log: {dispatch_df_raw['sku'].unique()}")


# Example 20.2: Project 5 — Stage 2 Cleaning, Volatility Profiling, and Validated Master Merge
# 1. Clean Procurement Master
sku_master = sku_master_raw.drop_duplicates(subset=["sku_id"], keep="first").copy()
sku_master["lead_time_days"] = sku_master["lead_time_days"].fillna(7.0).astype(int)

# 2. Clean Daily Dispatch Log
dispatch_df = dispatch_df_raw.copy()
dispatch_df["sku"] = dispatch_df["sku"].str.strip().str.upper()
dispatch_df["dispatch_date"] = pd.to_datetime(dispatch_df["dispatch_date"])
dispatch_df = dispatch_df[dispatch_df["units_shipped"] >= 0].sort_values(["sku", "dispatch_date"]).reset_index(drop=True)

# 3. Profile Trailing 60-Day Demand Mean and Volatility per SKU
cutoff_60d = dispatch_df["dispatch_date"].max() - pd.Timedelta(days=60)
recent_dispatch = dispatch_df[dispatch_df["dispatch_date"] > cutoff_60d]

demand_profile = (
    recent_dispatch
    .groupby("sku", as_index=False)
    .agg(
        avg_daily_demand=("units_shipped", "mean"),
        std_daily_demand=("units_shipped", "std"),
        peak_single_day=("units_shipped", "max")
    )
)

# 4. Merge Demand Profile onto Procurement Master with strict 1:1 key validation
inventory_df = pd.merge(
    sku_master,
    demand_profile,
    left_on="sku_id",
    right_on="sku",
    how="inner",
    validate="one_to_one"
).drop(columns=["sku"])

inventory_df["avg_daily_demand"] = inventory_df["avg_daily_demand"].round(2)
inventory_df["std_daily_demand"] = inventory_df["std_daily_demand"].round(2)

print("=== STAGE 2: MERGED SKU DEMAND & LEAD-TIME PROFILE ===")
print(inventory_df.to_string(index=False))


# Example 20.3: Project 5 — Stage 3 Computing Safety Stock, Reorder Points & Days of Supply
service_level_z = 1.65  # 95% target cycle service level

# Calculate statistical Safety Stock buffer and dynamic Reorder Point
inventory_df["safety_stock"] = np.ceil(
    service_level_z * inventory_df["std_daily_demand"] * np.sqrt(inventory_df["lead_time_days"])
).astype(int)

inventory_df["lead_time_demand"] = np.ceil(
    inventory_df["avg_daily_demand"] * inventory_df["lead_time_days"]
).astype(int)

inventory_df["reorder_point"] = inventory_df["lead_time_demand"] + inventory_df["safety_stock"]
inventory_df["days_of_supply"] = (inventory_df["current_on_hand"] / inventory_df["avg_daily_demand"]).round(1)
inventory_df["inventory_value"] = (inventory_df["current_on_hand"] * inventory_df["unit_cost"]).round(2)

# Flag immediate replenishment status
inventory_df["stock_status"] = np.where(
    inventory_df["current_on_hand"] <= inventory_df["reorder_point"],
    "REORDER NOW",
    "HEALTHY"
)

display_cols = [
    "sku_id", "product_name", "lead_time_days", "current_on_hand",
    "safety_stock", "reorder_point", "days_of_supply", "stock_status"
]
print("=== STAGE 3: DYNAMIC REORDER POINT & STOCKOUT RISK SCORECARD ===")
print(inventory_df[display_cols].to_string(index=False))


# Example 20.4: Project 5 — Stage 4 Rolling Demand Forecast & Lead-Time Coverage Visuals
import seaborn as sns
import matplotlib.pyplot as plt

sns.set_theme(style="whitegrid")

# Extract SKU-102 daily history and compute 14-day rolling demand trend
sku102_ts = (
    dispatch_df[dispatch_df["sku"] == "SKU-102"]
    .set_index("dispatch_date")
    .sort_index()
)
sku102_ts["ma_14d"] = sku102_ts["units_shipped"].rolling(window=14).mean()

# Project 30 days forward using trailing 30-day average pace + 1 std dev uncertainty band
recent_pace = sku102_ts["units_shipped"].tail(30).mean()
recent_std = sku102_ts["units_shipped"].tail(30).std()
future_dates = pd.date_range(start=sku102_ts.index.max() + pd.Timedelta(days=1), periods=30, freq="D")

fig, axes = plt.subplots(1, 2, figsize=(14, 5.5))

# Left Panel: SKU-102 Historical Rolling Trend + 30-Day Forward Demand Forecast
axes[0].plot(sku102_ts.index, sku102_ts["units_shipped"], color="#bdc3c7", alpha=0.65, linewidth=1, label="Daily Units Shipped")
axes[0].plot(sku102_ts.index, sku102_ts["ma_14d"], color="#1f618d", linewidth=2.2, label="14-Day Rolling Average")
axes[0].plot(future_dates, np.repeat(recent_pace, 30), color="#d35400", linestyle="--", linewidth=2.2, label=f"30-Day Forecast ({recent_pace:.1f}/day)")
axes[0].fill_between(
    future_dates,
    np.repeat(max(0, recent_pace - recent_std), 30),
    np.repeat(recent_pace + recent_std, 30),
    color="#d35400",
    alpha=0.14,
    label="±1 Std Dev Demand Band"
)
axes[0].set_title("SKU-102 Demand Trajectory & 30-Day Forecast", fontsize=12, fontweight="bold")
axes[0].set_xlabel("Date", fontsize=10)
axes[0].set_ylabel("Units per Day", fontsize=10)
axes[0].legend(frameon=False, loc="upper left", fontsize=8.5)

# Right Panel: Days of Supply Remaining vs. Supplier Lead Time by SKU
plot_inv = inventory_df.sort_values(by="days_of_supply", ascending=True)
y_pos = np.arange(len(plot_inv))

axes[1].barh(y_pos - 0.18, plot_inv["days_of_supply"], height=0.35, color="#2980b9", label="Days of Supply on Hand")
axes[1].barh(y_pos + 0.18, plot_inv["lead_time_days"], height=0.35, color="#e74c3c", label="Supplier Lead Time (Days)")
axes[1].set_yticks(y_pos)
axes[1].set_yticklabels(plot_inv["sku_id"] + " (" + plot_inv["product_name"].str.slice(0, 14) + ")")
axes[1].set_title("Inventory Coverage vs. Supplier Lead Time", fontsize=12, fontweight="bold")
axes[1].set_xlabel("Days", fontsize=10)
axes[1].legend(frameon=False, loc="lower right")

sns.despine()
plt.tight_layout()
plt.show()


# Example 20.5: Project 5 — Stage 5 Monday-Morning Procurement & Working Capital Queue
target_coverage_days = 45

po_queue = inventory_df[inventory_df["stock_status"] == "REORDER NOW"].copy()
po_queue["target_stock_level"] = np.ceil(
    (po_queue["avg_daily_demand"] * target_coverage_days) + po_queue["safety_stock"]
).astype(int)

po_queue["recommended_order_qty"] = (po_queue["target_stock_level"] - po_queue["current_on_hand"]).clip(lower=0)
po_queue["estimated_po_cost"] = (po_queue["recommended_order_qty"] * po_queue["unit_cost"]).round(2)

po_queue = po_queue.sort_values(by="days_of_supply", ascending=True).reset_index(drop=True)

print("=== STAGE 5: PRIORITIZED MONDAY-MORNING PURCHASE ORDER SCHEDULE ===")
po_cols = ["sku_id", "product_name", "supplier_region", "days_of_supply", "lead_time_days", "recommended_order_qty", "estimated_po_cost"]
print(po_queue[po_cols].to_string(index=False))
print(f"\nTotal Working Capital Required for Immediate Purchase Orders: ${po_queue['estimated_po_cost'].sum():,.2f}")


