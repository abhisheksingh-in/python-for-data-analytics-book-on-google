# Example 10.1: Stacking Monthly Ledger Exports Safely with pd.concat()
import pandas as pd

jan_df = pd.DataFrame({
    "order_id": ["ORD-101", "ORD-102"],
    "region": ["North", "South"],
    "revenue": [18500.0, 24000.0]
})

feb_df = pd.DataFrame({
    "order_id": ["ORD-103", "ORD-104"],
    "region": ["West", "North"],
    "revenue": [31200.0, 19800.0]
})

mar_df = pd.DataFrame({
    "order_id": ["ORD-105", "ORD-106"],
    "region": ["East", "South"],
    "revenue": [14600.0, 27900.0]
})

# Combine all three monthly exports vertically while tagging source month
q1_combined = (
    pd.concat(
        [jan_df, feb_df, mar_df],
        keys=["Jan", "Feb", "Mar"],
        names=["source_month", "orig_row"]
    )
    .reset_index(level="source_month")
    .reset_index(drop=True)
)

print("--- Consolidated Q1 Transactions ---")
print(q1_combined)
print("\nTotal Q1 Revenue:", q1_combined["revenue"].sum())

# Example 10.2: Enriching Orders with Customer Profiles Using Left Merge and Indicator Auditing
import pandas as pd

orders = pd.DataFrame({
    "order_id": ["T101", "T102", "T103", "T104", "T105"],
    "cust_id": ["C01", "C02", "C01", "C99", "C03"],
    "order_amount": [4500.0, 12000.0, 6200.0, 8900.0, 3400.0]
})

customers = pd.DataFrame({
    "customer_id": ["C01", "C02", "C03", "C04"],
    "city": ["New Delhi", "Mumbai", "Bengaluru", "Pune"],
    "tier": ["Gold", "Platinum", "Standard", "Gold"]
})

# Left merge preserves all 5 orders while attaching customer attributes
enriched_orders = pd.merge(
    orders,
    customers,
    left_on="cust_id",
    right_on="customer_id",
    how="left",
    indicator=True
)

# Clean up redundant join key column and flag unmatched records
enriched_orders = enriched_orders.drop(columns=["customer_id"])
unmatched_orders = enriched_orders[enriched_orders["_merge"] == "left_only"]

print("--- Enriched Order Ledger (All 5 Orders Preserved) ---")
print(enriched_orders)

print("\n--- Orders Missing CRM Customer Profile ---")
print(unmatched_orders[["order_id", "cust_id", "order_amount"]])

# Example 10.3: Validating Lookup Uniqueness and Avoiding Many-to-Many Row Multiplication
import pandas as pd

sales_log = pd.DataFrame({
    "sale_id": ["S01", "S02", "S03"],
    "sku": ["SKU-A", "SKU-B", "SKU-A"],
    "units": [10, 5, 8]
})

# Raw product master containing an accidental duplicate entry for SKU-A
raw_product_master = pd.DataFrame({
    "sku": ["SKU-A", "SKU-A", "SKU-B"],
    "product_name": ["Sensor Kit", "Sensor Kit (Old Price)", "Gateway Hub"],
    "unit_cost": [120.0, 110.0, 250.0]
})

# Deduplicate lookup master first so every SKU maps to exactly one current cost
clean_product_master = raw_product_master.drop_duplicates(subset=["sku"], keep="first")

# Merge with validate="m:1" to guarantee zero row multiplication
validated_sales = pd.merge(
    sales_log,
    clean_product_master,
    on="sku",
    how="left",
    validate="many_to_one"
)

validated_sales["total_cost"] = validated_sales["units"] * validated_sales["unit_cost"]
print("Input Sales Rows:", len(sales_log), "| Output Merged Rows:", len(validated_sales))
print(validated_sales)

# Example 10.4: Unpivoting Wide Quarterly Reports into Tidy Long Format with pd.melt()
import pandas as pd

wide_regional_report = pd.DataFrame({
    "region": ["North", "South", "West"],
    "manager": ["Rohan", "Priya", "Kabir"],
    "Q1": [120000, 95000, 140000],
    "Q2": [135000, 108000, 152000],
    "Q3": [148000, 115000, 165000],
    "Q4": [172000, 134000, 189000]
})

# Melt wide quarter columns into a tidy long table ready for groupby and plotting
tidy_long_df = pd.melt(
    wide_regional_report,
    id_vars=["region", "manager"],
    value_vars=["Q1", "Q2", "Q3", "Q4"],
    var_name="quarter",
    value_name="revenue"
)

# Now computing average quarterly revenue by quarter or region is trivial
quarterly_totals = tidy_long_df.groupby("quarter", as_index=False)["revenue"].sum()

print("--- Tidy Long Format (First 6 Rows) ---")
print(tidy_long_df.head(6))

print("\n--- Aggregated Quarterly Totals from Tidy Table ---")
print(quarterly_totals)

