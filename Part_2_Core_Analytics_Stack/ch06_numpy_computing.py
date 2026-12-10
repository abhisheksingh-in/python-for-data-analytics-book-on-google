# Example 6.1: Creating and Inspecting One-Dimensional and Two-Dimensional NumPy Arrays
import numpy as np

# 1D Array: Daily unit sales across a 7-day week
daily_units = np.array([140, 165, 152, 188, 210, 275, 240])

# 2D Array: Quarterly revenue (in thousands) across 3 regions (rows) and 4 quarters (columns)
regional_quarterly_sales = np.array([
    [420.5, 455.0, 490.2, 530.8],  # North Region
    [310.0, 325.4, 340.0, 385.5],  # South Region
    [280.2, 295.0, 315.8, 360.0]   # West Region
])

print("1D Array Shape:", daily_units.shape, "| Data Type:", daily_units.dtype)
print("2D Matrix Dimensions:", regional_quarterly_sales.ndim)
print("2D Matrix Shape (Rows, Cols):", regional_quarterly_sales.shape)
print("Total Elements in Matrix:", regional_quarterly_sales.size)

# Generating evenly spaced forecast horizons (Months 1 through 12)
forecast_months = np.arange(1, 13)
confidence_thresholds = np.linspace(0.50, 0.95, 4)

print("Forecast Months:", forecast_months)
print("Confidence Thresholds:", confidence_thresholds)

# Example 6.2: Vectorized Margin Calculations and Broadcasting Across Regions
import numpy as np

# 3 Regions x 4 Quarters gross revenue ($ thousands)
gross_revenue = np.array([
    [420.0, 455.0, 490.0, 530.0],
    [310.0, 325.0, 340.0, 385.0],
    [280.0, 295.0, 315.0, 360.0]
])

# 3 Regions x 4 Quarters direct operating cost ($ thousands)
operating_cost = np.array([
    [260.0, 275.0, 290.0, 310.0],
    [205.0, 212.0, 220.0, 240.0],
    [190.0, 198.0, 208.0, 230.0]
])

# Vectorized subtraction and division across the entire 3x4 matrix simultaneously
net_profit = gross_revenue - operating_cost
margin_percent = (net_profit / gross_revenue) * 100

# Broadcasting a 1D quarterly tax adjustment factor across all 3 regional rows
quarterly_tax_retention = np.array([0.82, 0.82, 0.80, 0.78])
after_tax_profit = net_profit * quarterly_tax_retention

print("Net Profit Matrix ($k):\n", np.round(net_profit, 2))
print("\nNet Margin Percentage Matrix (%):\n", np.round(margin_percent, 1))
print("\nAfter-Tax Profit Matrix ($k):\n", np.round(after_tax_profit, 2))

# Example 6.3: Two-Dimensional Slicing, Boolean Filtering, and Vectorized Classification
import numpy as np

# Daily website checkout conversions across 10 days
daily_conversions = np.array([112, 145, 98, 210, 235, 189, 76, 260, 242, 130])
daily_ad_spend = np.array([500, 620, 480, 850, 910, 740, 450, 980, 920, 560])

# Boolean filtering: isolate days with strong conversions (> 200) and controlled spend (< 950)
high_efficiency_mask = (daily_conversions > 200) & (daily_ad_spend < 950)
efficient_conversions = daily_conversions[high_efficiency_mask]
efficient_spend = daily_ad_spend[high_efficiency_mask]

# Vectorized conditional labeling using np.where
day_status = np.where(daily_conversions >= 180, "TARGET MET", "BELOW TARGET")

print("High-Efficiency Day Conversions:", efficient_conversions)
print("Corresponding Ad Spend ($):", efficient_spend)
print("Daily Target Audit:", day_status)

# Example 6.4: Multi-Axis Statistical Profiling of Sensor and Financial Telemetry
import numpy as np

# 4 Production Lines (rows) x 6 Hourly Yield Measurements (%) (columns)
production_yields = np.array([
    [94.2, 95.1, 94.8, 95.5, 94.9, 95.3],  # Line A: Highly stable
    [88.0, 91.5, 86.4, 93.2, 87.1, 90.8],  # Line B: Volatile output
    [96.1, 96.4, 96.0, 96.8, 96.5, 96.2],  # Line C: Top performer
    [91.0, 91.8, 92.1, 74.5, 91.5, 92.0]   # Line D: Single severe dip at hour 4
])

# Row-wise statistics (axis=1): Evaluate each production line across the 6-hour shift
line_means = np.mean(production_yields, axis=1)
line_medians = np.median(production_yields, axis=1)
line_stds = np.std(production_yields, axis=1)

# Column-wise statistics (axis=0): Evaluate plant-wide hourly performance
hourly_plant_average = np.mean(production_yields, axis=0)

# Overall plant-wide percentile benchmark
p25, p75 = np.percentile(production_yields, [25, 75])

print("Line-by-Line Mean Yield (%):", np.round(line_means, 2))
print("Line-by-Line Median Yield (%):", np.round(line_medians, 2))
print("Line-by-Line Std Dev (Volatility):", np.round(line_stds, 2))
print("Hourly Plant Average (%):", np.round(hourly_plant_average, 2))
print("Plant Interquartile Range (25th to 75th):", round(p25, 2), "to", round(p75, 2))

