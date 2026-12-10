# Example 8.1: Auditing and Resolving Exact and Partial Duplicate Records
import pandas as pd

raw_orders = pd.DataFrame({
    "order_id": ["ORD-201", "ORD-202", "ORD-202", "ORD-203", "ORD-204", "ORD-204"],
    "customer_id": ["C-10", "C-14", "C-14", "C-19", "C-22", "C-22"],
    "order_status": ["Shipped", "Pending", "Shipped", "Delivered", "Delivered", "Delivered"],
    "amount": [4500.0, 8200.0, 8200.0, 3100.0, 6400.0, 6400.0]
})

# 1. Inspect exact row duplicates vs. business-key duplicates
exact_dups = raw_orders.duplicated().sum()
id_dups = raw_orders.duplicated(subset=["order_id"]).sum()

print("Exact Full-Row Duplicates:", exact_dups)
print("Duplicate Order IDs:", id_dups)

# 2. Keep the latest status update per order_id and reset index cleanly
deduped_orders = raw_orders.drop_duplicates(subset=["order_id"], keep="last").reset_index(drop=True)

print("\n--- Clean Deduplicated Order Ledger ---")
print(deduped_orders)

# Example 8.2: Context-Aware Missing Value Imputation and Row Filtering
import numpy as np
import pandas as pd

survey_df = pd.DataFrame({
    "respondent_id": ["R01", "R02", "R03", "R04", "R05", "R06"],
    "department": ["Sales", "Engineering", None, "Sales", "Engineering", "Marketing"],
    "monthly_spend": [1200.0, 3400.0, 2100.0, np.nan, 3600.0, np.nan],
    "satisfaction_score": [4.5, 4.8, 3.9, 4.2, 4.9, np.nan]
})

# Drop rows only if critical outcome metric (satisfaction_score) is missing
clean_survey = survey_df.dropna(subset=["satisfaction_score"]).copy()

# Fill missing categorical labels with an explicit audit category
clean_survey["department"] = clean_survey["department"].fillna("Unassigned")

# Impute missing numerical spend using the median of the remaining valid records
median_spend = clean_survey["monthly_spend"].median()
clean_survey["monthly_spend"] = clean_survey["monthly_spend"].fillna(median_spend)

print("Remaining Missing Values:\n", clean_survey.isna().sum())
print("\n--- Cleaned Survey Table ---")
print(clean_survey)

# Example 8.3: Vectorized String Normalization, Numeric Casting, and Datetime Parsing
import pandas as pd

messy_ledger = pd.DataFrame({
    "city_raw": ["  new delhi", "BLR ", "Mumbai", "bangalore", "New Delhi ", " mumbai "],
    "revenue_raw": ["₹12,500.00", "₹8,400", " ₹19,250.50 ", "₹11,000", "₹15,300.00", "INVALID"],
    "order_date_raw": ["2026-10-02", "2026-10-05", "2026-10-08", "2026-10-12", "not_a_date", "2026-10-19"]
})

# 1. Standardize city whitespace, casing, and canonical aliases
city_aliases = {"Blr": "Bengaluru", "Bangalore": "Bengaluru"}
messy_ledger["city_clean"] = (
    messy_ledger["city_raw"]
    .str.strip()
    .str.title()
    .replace(city_aliases)
)

# 2. Strip currency symbols/commas and safely cast to numeric using pd.to_numeric
numeric_strings = messy_ledger["revenue_raw"].str.strip().str.replace("₹", "", regex=False).str.replace(",", "", regex=False)
messy_ledger["revenue_clean"] = pd.to_numeric(numeric_strings, errors="coerce")

# 3. Parse dates safely and extract weekday names
messy_ledger["order_date"] = pd.to_datetime(messy_ledger["order_date_raw"], errors="coerce")
messy_ledger["day_of_week"] = messy_ledger["order_date"].dt.day_name()

print(messy_ledger[["city_clean", "revenue_clean", "order_date", "day_of_week"]])

# Example 8.4: End-to-End Four-Stage Data Cleaning and Validation Pipeline
import pandas as pd

raw_sales = pd.DataFrame({
    "txn_id": ["T01", "T02", "T02", "T03", "T04", "T05", "T06"],
    "region": [" north ", "SOUTH", "SOUTH", "West", None, "North", "East"],
    "units": [10, 15, 15, -4, 12, 18, 250],
    "unit_price": ["$50.00", "$40.00", "$40.00", "$60.00", "$55.00", None, "$45.00"]
})

def clean_sales_pipeline(df):
    """Execute a 4-stage cleaning and validation workflow on raw sales records."""
    # Stage 1: Deduplicate on transaction ID
    cleaned = df.drop_duplicates(subset=["txn_id"], keep="last").copy()
    
    # Stage 2 & 3: Standardize strings, cast prices, and handle missing values
    cleaned["region"] = cleaned["region"].fillna("Unknown").str.strip().str.title()
    price_text = cleaned["unit_price"].astype(str).str.replace("$", "", regex=False).str.strip()
    cleaned["unit_price"] = pd.to_numeric(price_text, errors="coerce")
    cleaned["unit_price"] = cleaned["unit_price"].fillna(cleaned["unit_price"].median())
    
    # Stage 4: Filter out invalid negative quantities and flag statistical volume outliers
    cleaned = cleaned[cleaned["units"] > 0].copy()
    q1 = cleaned["units"].quantile(0.25)
    q3 = cleaned["units"].quantile(0.75)
    upper_fence = q3 + 1.5 * (q3 - q1)
    cleaned["is_bulk_outlier"] = cleaned["units"] > upper_fence
    
    cleaned["total_revenue"] = cleaned["units"] * cleaned["unit_price"]
    return cleaned.reset_index(drop=True)

final_clean_df = clean_sales_pipeline(raw_sales)
print("--- Production-Ready Validated Sales Table ---")
print(final_clean_df)

