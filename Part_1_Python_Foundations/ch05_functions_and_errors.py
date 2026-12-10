# Example 5.1: Defining and Calling a Reusable Unit Economics Function
def calculate_net_margin(gross_revenue, direct_cost, marketing_spend):
    """Calculate net profit and net profit margin percentage for a campaign or product."""
    if gross_revenue <= 0:
        return 0.0, 0.0
    
    total_cost = direct_cost + marketing_spend
    net_profit = gross_revenue - total_cost
    margin_percent = (net_profit / gross_revenue) * 100
    return round(net_profit, 2), round(margin_percent, 2)

# Reusing the exact same analytical appliance across multiple product lines
laptop_profit, laptop_margin = calculate_net_margin(240000.0, 155000.0, 22000.0)
software_profit, software_margin = calculate_net_margin(95000.0, 12000.0, 18000.0)
zero_sales_profit, zero_sales_margin = calculate_net_margin(0.0, 5000.0, 2000.0)

print("Laptop Line -> Profit:", laptop_profit, "| Margin (%):", laptop_margin)
print("Software Line -> Profit:", software_profit, "| Margin (%):", software_margin)
print("Inactive Line -> Profit:", zero_sales_profit, "| Margin (%):", zero_sales_margin)

# Example 5.2: Flexible Currency Cleaning with Default Parameters
def clean_currency_value(raw_text, currency_symbol="₹", default_on_blank=0.0):
    """Strip formatting clutter from a currency string and convert it to a float."""
    if raw_text is None:
        return default_on_blank
    
    cleaned = str(raw_text).strip().replace(currency_symbol, "").replace(",", "")
    if cleaned == "" or cleaned == "-":
        return default_on_blank
    
    return float(cleaned)

# Testing standard rupee inputs, blank placeholders, and custom dollar overrides
sample_entries = [" ₹18,450.50 ", "₹2,100", " - ", None, "4500.75"]
cleaned_rupees = [clean_currency_value(entry) for entry in sample_entries]

usd_entry = " $3,299.00 "
cleaned_usd = clean_currency_value(usd_entry, currency_symbol="$")

print("Cleaned Rupee Batch:", cleaned_rupees)
print("Total Rupee Batch:", round(sum(cleaned_rupees), 2))
print("Cleaned USD Entry:", cleaned_usd)

# Example 5.3: Fault-Tolerant Batch Numeric Parser with Audit Logging
def parse_sensor_batch(raw_readings):
    """Convert raw string readings into floats while isolating corrupted entries."""
    valid_readings = []
    corrupted_records = []
    
    for index, raw_val in enumerate(raw_readings, start=1):
        try:
            numeric_val = float(str(raw_val).strip())
            valid_readings.append(numeric_val)
        except ValueError:
            corrupted_records.append((index, raw_val))
            
    return valid_readings, corrupted_records

# Simulated furnace temperature export containing corrupted telemetry strings
raw_telemetry = ["1145.2", "1152.8", "ERR_SENSOR", "1160.0", " ", "1158.4", "CALIBRATING", "1162.1"]

clean_temps, error_log = parse_sensor_batch(raw_telemetry)
average_temp = sum(clean_temps) / len(clean_temps) if clean_temps else 0.0

print("Valid Readings Count:", len(clean_temps))
print("Average Furnace Temperature (°C):", round(average_temp, 2))
print("Corrupted Records Isolated for Review:", error_log)

# Example 5.4: End-to-End Modular Order Auditing Pipeline
def safe_parse_float(raw_value, currency_symbol="$"):
    """Safely parse a formatted numeric string into a float, returning None on failure."""
    if raw_value is None:
        return None
    try:
        cleaned = str(raw_value).strip().replace(currency_symbol, "").replace(",", "")
        return float(cleaned)
    except ValueError:
        return None

def evaluate_order_record(order_id, raw_price, raw_qty, commission_rate=0.12):
    """Validate and compute net payout for a single order record."""
    price = safe_parse_float(raw_price)
    qty = safe_parse_float(raw_qty, currency_symbol="")
    
    if price is None or qty is None or price <= 0 or qty <= 0:
        return None
    
    gross_total = price * qty
    platform_fee = gross_total * commission_rate
    net_payout = gross_total - platform_fee
    
    return {
        "order_id": order_id,
        "gross_total": round(gross_total, 2),
        "net_payout": round(net_payout, 2)
    }

def run_daily_settlement(raw_orders):
    """Process a batch of raw order tuples and summarize valid vs. rejected rows."""
    settled_orders = []
    rejected_ids = []
    
    for order_id, raw_price, raw_qty in raw_orders:
        result = evaluate_order_record(order_id, raw_price, raw_qty)
        if result is None:
            rejected_ids.append(order_id)
        else:
            settled_orders.append(result)
            
    total_net_payout = sum(item["net_payout"] for item in settled_orders)
    return settled_orders, rejected_ids, round(total_net_payout, 2)

# Raw messy export from checkout system
incoming_orders = [
    ("ORD-501", "$120.00", "2"),
    ("ORD-502", "INVALID", "1"),
    ("ORD-503", "$85.50", "4"),
    ("ORD-504", "$45.00", "0"),
    ("ORD-505", " $1,250.00 ", "1")
]

settled, rejected, total_payout = run_daily_settlement(incoming_orders)

print("Settled Orders Processed:", len(settled))
for record in settled:
    print(" ", record["order_id"], "| Gross:", record["gross_total"], "| Net Payout:", record["net_payout"])
print("Rejected Order IDs for Audit:", rejected)
print("Total Daily Merchant Payout ($):", total_payout)

