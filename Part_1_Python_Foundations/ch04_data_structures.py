# Example 4.1: Indexing, Slicing, and Sorting Regional Sales Lists
monthly_revenues = [84200, 91500, 88700, 96400, 102300, 110800, 107500, 115200, 119000, 124600, 131000, 148500]

# Zero-based and negative indexing
january_sales = monthly_revenues[0]
december_sales = monthly_revenues[-1]

# Slicing quarters (start inclusive, stop exclusive)
q1_sales = monthly_revenues[0:3]
q4_sales = monthly_revenues[-3:]

# Sorting a copy without destroying the original chronological order
ranked_revenues = sorted(monthly_revenues, reverse=True)
top_three_months = ranked_revenues[0:3]

print("January Revenue:", january_sales)
print("December Revenue:", december_sales)
print("Q1 Total Revenue:", sum(q1_sales))
print("Q4 Total Revenue:", sum(q4_sales))
print("Top 3 Monthly Revenues:", top_three_months)

# Example 4.2: Immutable Audit Records and Tuple Unpacking
# Each tuple holds (transaction_id, region_code, gross_amount, tax_rate)
settled_transactions = [
    ("TXN-1001", "NORTH", 15000.0, 0.18),
    ("TXN-1002", "SOUTH", 24500.0, 0.18),
    ("TXN-1003", "WEST", 9800.0, 0.12),
    ("TXN-1004", "NORTH", 31200.0, 0.18)
]

total_tax_liability = 0.0

print("--- Settled Transaction Tax Ledger ---")
for txn_id, region, amount, rate in settled_transactions:
    tax_due = amount * rate
    total_tax_liability += tax_due
    print(txn_id, "| Region:", region, "| Gross:", amount, "| Tax Due:", round(tax_due, 2))

print("\nTotal Confirmed Tax Liability:", round(total_tax_liability, 2))

# Example 4.3: Aggregating Category Revenue and Safe SKU Lookups with Dictionaries
unit_price_catalog = {
    "LAPTOP-PRO": 85000.0,
    "MONITOR-27": 24000.0,
    "DOCK-USB": 6500.0,
    "KEYBOARD-MECH": 4800.0
}

daily_orders = [
    ("LAPTOP-PRO", 2),
    ("DOCK-USB", 5),
    ("MONITOR-27", 3),
    ("LAPTOP-PRO", 1),
    ("WEBCAM-HD", 4),
    ("KEYBOARD-MECH", 6),
    ("MONITOR-27", 2)
]

revenue_by_sku = {}
unrecognized_skus = []

for sku, quantity in daily_orders:
    price = unit_price_catalog.get(sku)
    if price is None:
        unrecognized_skus.append(sku)
        continue
        
    order_value = price * quantity
    revenue_by_sku[sku] = revenue_by_sku.get(sku, 0.0) + order_value

print("--- Revenue Breakdown by Product SKU ---")
for sku, total_rev in revenue_by_sku.items():
    print(sku, "-> Total Revenue:", total_rev)

print("\nUnrecognized SKUs Flagged for Catalog Audit:", unrecognized_skus)

# Example 4.4: Customer Cohort Deduplication and Retention Overlap Using Sets
october_buyers_raw = ["C101", "C104", "C102", "C101", "C108", "C115", "C104", "C120"]
november_buyers_raw = ["C104", "C115", "C122", "C125", "C104", "C130", "C101"]

# Deduplicate raw transaction logs into unique customer sets
october_unique = set(october_buyers_raw)
november_unique = set(november_buyers_raw)

# Set algebra for cohort retention diagnostics
retained_buyers = october_unique & november_unique
churned_from_october = october_unique - november_unique
new_in_november = november_unique - october_unique
total_reach = october_unique | november_unique

retention_rate = (len(retained_buyers) / len(october_unique)) * 100

print("Unique October Customers:", len(october_unique), "->", sorted(october_unique))
print("Unique November Customers:", len(november_unique), "->", sorted(november_unique))
print("Retained Both Months:", sorted(retained_buyers))
print("Churned After October:", sorted(churned_from_october))
print("Newly Acquired in November:", sorted(new_in_november))
print("Total Distinct Customers Reached:", len(total_reach))
print("Month-over-Month Retention Rate (%):", round(retention_rate, 2))

