# Example 2.1: Inspecting the Four Foundational Data Types
units_sold = 145
unit_price = 299.50
product_category = "Wireless Audio"
is_in_stock = True

print("units_sold:", units_sold, "| Type:", type(units_sold))
print("unit_price:", unit_price, "| Type:", type(unit_price))
print("product_category:", product_category, "| Type:", type(product_category))
print("is_in_stock:", is_in_stock, "| Type:", type(is_in_stock))

# Observing automatic type promotion during arithmetic
gross_revenue = units_sold * unit_price
print("gross_revenue:", gross_revenue, "| Type:", type(gross_revenue))

# Example 2.2: Warehouse Packaging and Compound Growth Calculations
total_units = 250
carton_capacity = 12

full_cartons = total_units // carton_capacity
loose_units = total_units % carton_capacity

print("Full Cartons Ready to Ship:", full_cartons)
print("Loose Units Remaining:", loose_units)

# Modeling 3-year compound revenue growth at 18% annually
initial_revenue = 1200000.0
annual_growth_rate = 0.18
years = 3

projected_revenue = initial_revenue * ((1 + annual_growth_rate) ** years)
print("Projected Year-3 Revenue:", round(projected_revenue, 2))

# Example 2.3: Cleaning Corrupted Billing Strings and Casting Types
raw_city = "   nEw dElHi  "
raw_invoice_amount = "  ₹14,850.75 "
raw_tax_rate = "0.18"

# Step 1: Standardize text formatting
clean_city = raw_city.strip().title()

# Step 2: Remove currency symbol, commas, and whitespace before casting
numeric_text = raw_invoice_amount.strip().replace("₹", "").replace(",", "")
invoice_amount = float(numeric_text)
tax_rate = float(raw_tax_rate)

# Step 3: Perform accurate financial arithmetic
tax_collected = invoice_amount * tax_rate
total_payable = invoice_amount + tax_collected

print("Standardized City:", clean_city)
print("Base Invoice Amount:", invoice_amount)
print("GST Collected:", round(tax_collected, 2))
print("Total Payable:", round(total_payable, 2))

# Example 2.4: Automated Customer Tier and Risk Screening
customer_name = "  arjun sharma "
annual_spend_raw = "$4,250.00"
orders_count = 14
has_overdue_balance = False

# Clean inputs
clean_name = customer_name.strip().title()
annual_spend = float(annual_spend_raw.strip().replace("$", "").replace(",", ""))
average_order_value = annual_spend / orders_count

# Evaluate business rules using boolean logic
qualifies_for_vip = (annual_spend >= 4000.0) and (orders_count >= 10) and (not has_overdue_balance)
requires_account_review = (average_order_value > 500.0) or has_overdue_balance

print("Customer:", clean_name)
print("Annual Spend ($):", annual_spend)
print("Average Order Value ($):", round(average_order_value, 2))
print("VIP Tier Qualified:", qualifies_for_vip)
print("Flagged for Account Review:", requires_account_review)

