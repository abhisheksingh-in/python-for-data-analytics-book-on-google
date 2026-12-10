# Example 7.1: Building a Pandas DataFrame and Computing Derived Columns
import pandas as pd

sales_records = {
    "order_id": ["ORD-101", "ORD-102", "ORD-103", "ORD-104", "ORD-105", "ORD-106"],
    "region": ["North", "South", "West", "North", "East", "South"],
    "product": ["Analytics Pro", "Cloud Sensor", "Analytics Pro", "Data Hub", "Cloud Sensor", "Data Hub"],
    "units_sold": [12, 25, 8, 15, 30, 10],
    "unit_price": [450.0, 180.0, 450.0, 320.0, 180.0, 320.0],
    "unit_cost": [190.0, 95.0, 190.0, 165.0, 95.0, 165.0]
}

df = pd.DataFrame(sales_records)

# Creating new columns via vectorized Series arithmetic
df["gross_revenue"] = df["units_sold"] * df["unit_price"]
df["total_cost"] = df["units_sold"] * df["unit_cost"]
df["net_profit"] = df["gross_revenue"] - df["total_cost"]
df["margin_pct"] = ((df["net_profit"] / df["gross_revenue"]) * 100).round(2)

print(df)

# Example 7.2: Simulating File Ingestion and Performing the Five-Step Structural Health Check
import io
import pandas as pd

# Simulating a realistic CSV file stream exported from an operations system
raw_csv_content = """transaction_id,store_city,category,quantity,revenue,customer_rating
T001,New Delhi,Electronics,2,48000.0,4.8
T002,Mumbai,Home Office,5,22500.0,4.5
T003,Bengaluru,Electronics,1,24000.0,
T004,New Delhi,Accessories,12,9600.0,4.2
T005,Chennai,Home Office,3,13500.0,4.9
T006,Mumbai,Electronics,4,96000.0,4.7
T007,Pune,Accessories,8,,4.1
T008,Bengaluru,Home Office,2,9000.0,4.6
"""

# pd.read_csv reads file paths or text buffers identically
orders_df = pd.read_csv(io.StringIO(raw_csv_content))

print("--- 1. First 3 Rows ---")
print(orders_df.head(3))

print("\n--- 2. Dataset Dimensions (Rows, Columns) ---")
print(orders_df.shape)

print("\n--- 3. Structural Info & Data Types ---")
orders_df.info()

print("\n--- 4. Missing Values per Column ---")
print(orders_df.isna().sum())

print("\n--- 5. Statistical Summary ---")
print(orders_df.describe().round(2))

# Example 7.3: Label-Based Selection (.loc) vs. Positional Selection (.iloc)
import pandas as pd

quarterly_df = pd.DataFrame({
    "q1_sales": [120, 95, 140, 88],
    "q2_sales": [135, 102, 155, 92],
    "q3_sales": [142, 110, 168, 97],
    "q4_sales": [160, 128, 190, 115]
}, index=["North_Hub", "South_Hub", "West_Hub", "East_Hub"])

# Label-based selection with .loc (both endpoints inclusive)
north_to_west_h1 = quarterly_df.loc["North_Hub":"West_Hub", ["q1_sales", "q2_sales"]]

# Conditional row selection combined with specific column labels using .loc
strong_q4_hubs = quarterly_df.loc[quarterly_df["q4_sales"] >= 125, ["q3_sales", "q4_sales"]]

# Integer-position selection with .iloc (stop endpoint exclusive)
first_two_rows_last_two_cols = quarterly_df.iloc[0:2, -2:]

print("--- .loc Label Slice (North to West, Q1 & Q2) ---")
print(north_to_west_h1)

print("\n--- .loc Conditional Filter (Q4 >= 125) ---")
print(strong_q4_hubs)

print("\n--- .iloc Positional Slice (First 2 Rows, Last 2 Columns) ---")
print(first_two_rows_last_two_cols)

# Example 7.4: Multi-Column Sorting, Ranking, and Preparing Executive Output
import pandas as pd

campaign_df = pd.DataFrame({
    "channel": ["Search", "Social", "Email", "Search", "Social", "Affiliate"],
    "campaign_name": ["Brand_Core", "Video_Launch", "Weekly_Digest", "Competitor_Bid", "Retargeting", "Partner_Blog"],
    "spend": [5000, 8200, 1200, 6400, 3500, 2800],
    "revenue": [21000, 19680, 9600, 16000, 14700, 11200]
})

# Calculate Return on Ad Spend (ROAS) and rank campaigns from highest to lowest efficiency
campaign_df["roas"] = (campaign_df["revenue"] / campaign_df["spend"]).round(2)
campaign_df["efficiency_rank"] = campaign_df["roas"].rank(ascending=False, method="min").astype(int)

# Sort first by channel alphabetically, then by ROAS descending within each channel
sorted_report = campaign_df.sort_values(
    by=["channel", "roas"],
    ascending=[True, False]
).reset_index(drop=True)

print("--- Sorted Multi-Channel Campaign Performance Report ---")
print(sorted_report)

