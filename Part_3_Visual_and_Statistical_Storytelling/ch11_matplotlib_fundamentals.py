# Example 11.1: Executive Monthly Revenue vs. Operating Cost Line Chart
import matplotlib.pyplot as plt

months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
monthly_revenue = [142, 148, 155, 161, 174, 182, 179, 195, 208, 224, 248, 265]
operating_costs = [118, 121, 124, 127, 132, 136, 138, 142, 149, 156, 168, 175]

# Create the Figure (frame) and Axes (canvas) with an explicit wide aspect ratio
fig, ax = plt.subplots(figsize=(10, 5))

# Paint two distinct series onto the canvas
ax.plot(months, monthly_revenue, color="#1f4e78", linewidth=2.5, marker="o", label="Gross Revenue ($k)")
ax.plot(months, operating_costs, color="#c55a11", linewidth=2.0, linestyle="--", marker="s", label="Operating Costs ($k)")

# Highlight the widening profit gap visually with subtle shading
ax.fill_between(months, operating_costs, monthly_revenue, color="#1f4e78", alpha=0.08, label="Operating Margin")

# Add clear titles, axis labels, subtle gridlines, and remove cluttering top/right borders
ax.set_title("2026 Monthly Revenue vs. Operating Cost Trajectory", fontsize=14, fontweight="bold", pad=14)
ax.set_xlabel("Calendar Month", fontsize=11)
ax.set_ylabel("Amount ($ Thousands)", fontsize=11)
ax.set_ylim(90, 290)
ax.grid(axis="y", linestyle=":", alpha=0.6)
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)
ax.legend(frameon=False, loc="upper left")

plt.tight_layout()
plt.show()

# Example 11.2: Sorted Horizontal Bar Chart with Target Threshold and Direct Value Labels
import matplotlib.pyplot as plt
import pandas as pd

channel_df = pd.DataFrame({
    "channel": ["Paid Search", "Organic SEO", "Email Automation", "Social Video", "Partner Referral"],
    "roas": [3.4, 5.1, 6.8, 2.1, 4.3]
}).sort_values(by="roas", ascending=True)

target_roas = 3.5
bar_colors = ["#2e75b6" if val >= target_roas else "#a6a6a6" for val in channel_df["roas"]]

fig, ax = plt.subplots(figsize=(9, 4.8))
bars = ax.barh(channel_df["channel"], channel_df["roas"], color=bar_colors, height=0.58)

# Add vertical benchmark threshold line
ax.axvline(target_roas, color="#c00000", linestyle="--", linewidth=1.8, label=f"Target ROAS ({target_roas}x)")

# Attach direct numeric labels at the tip of every bar
for bar in bars:
    width = bar.get_width()
    ax.text(width + 0.12, bar.get_y() + bar.get_height() / 2, f"{width:.1f}x", va="center", fontsize=10, fontweight="bold")

ax.set_title("Marketing Channel Return on Ad Spend (ROAS) vs. Target Hurdle", fontsize=13, fontweight="bold", pad=12)
ax.set_xlabel("Return on Ad Spend (Multiple)", fontsize=11)
ax.set_xlim(0, 7.8)
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)
ax.legend(frameon=False, loc="lower right")

plt.tight_layout()
plt.show()

# Example 11.3: Two-Panel Diagnostic Figure (Order Size Distribution + Ad Spend vs. Revenue)
import numpy as np
import matplotlib.pyplot as plt

np.random.seed(42)
order_values = np.concatenate([np.random.normal(180, 35, 160), np.random.normal(340, 45, 40)])
ad_spend = np.linspace(500, 5000, 45)
daily_revenue = 2.8 * ad_spend + np.random.normal(0, 1100, 45) + 1200

fig, axes = plt.subplots(nrows=1, ncols=2, figsize=(13, 5))

# Left Panel: Histogram of Customer Order Values with Median Benchmark
axes[0].hist(order_values, bins=18, color="#3b6998", edgecolor="white", alpha=0.9)
median_val = np.median(order_values)
axes[0].axvline(median_val, color="#d9534f", linestyle="--", linewidth=2, label=f"Median Order: ${median_val:.0f}")
axes[0].set_title("Distribution of Customer Order Values", fontsize=12, fontweight="bold")
axes[0].set_xlabel("Order Amount ($)", fontsize=10)
axes[0].set_ylabel("Order Frequency", fontsize=10)
axes[0].spines["top"].set_visible(False)
axes[0].spines["right"].set_visible(False)
axes[0].legend(frameon=False)

# Right Panel: Scatter Plot with Fitted Linear Trendline
axes[1].scatter(ad_spend, daily_revenue, color="#2b8cbe", alpha=0.75, edgecolors="white", s=55, label="Daily Observations")
slope, intercept = np.polyfit(ad_spend, daily_revenue, 1)
axes[1].plot(ad_spend, slope * ad_spend + intercept, color="#c00000", linewidth=2, label=f"Trend Slope: {slope:.2f}x")
axes[1].set_title("Daily Ad Spend vs. Attributed Revenue", fontsize=12, fontweight="bold")
axes[1].set_xlabel("Daily Ad Spend ($)", fontsize=10)
axes[1].set_ylabel("Attributed Revenue ($)", fontsize=10)
axes[1].spines["top"].set_visible(False)
axes[1].spines["right"].set_visible(False)
axes[1].legend(frameon=False)

fig.suptitle("E-Commerce Performance & Acquisition Diagnostics", fontsize=14, fontweight="bold", y=1.02)
plt.tight_layout()
plt.show()

