# Example 3.1: Customer Loyalty Tier and Retention Action Router
customer_name = "Meera Nair"
annual_spend = 78500.0
months_since_last_order = 2

if annual_spend >= 100000.0 and months_since_last_order <= 3:
    tier = "Platinum Active"
    discount_offer = 0.15
    recommended_action = "Assign dedicated account manager and send early access invite"
elif annual_spend >= 100000.0 and months_since_last_order > 3:
    tier = "Platinum At-Risk"
    discount_offer = 0.20
    recommended_action = "Trigger executive win-back call immediately"
elif annual_spend >= 40000.0:
    tier = "Gold Member"
    discount_offer = 0.10
    recommended_action = "Send curated seasonal catalog with loyalty voucher"
elif annual_spend >= 10000.0:
    tier = "Silver Member"
    discount_offer = 0.05
    recommended_action = "Enroll in automated monthly product digest"
else:
    tier = "Standard Buyer"
    discount_offer = 0.00
    recommended_action = "Include in general promotional newsletter"

print("Customer:", customer_name)
print("Assigned Segment:", tier)
print("Approved Discount Rate:", str(int(discount_offer * 100)) + "%")
print("Next Best Action:", recommended_action)

# Example 3.2: Batch Invoice Audit and Regional Revenue Rollup
invoice_amounts = [12500, 4800, 32000, 8900, 19400, 2750, 41200, 15600]

total_approved_revenue = 0
high_value_count = 0
small_order_count = 0

print("--- Line-by-Line Invoice Audit ---")
for row_number, amount in enumerate(invoice_amounts, start=1):
    if amount >= 25000:
        category = "Enterprise Tier"
        high_value_count += 1
    elif amount >= 10000:
        category = "Mid-Market Tier"
    else:
        category = "Small Business Tier"
        small_order_count += 1
        
    total_approved_revenue += amount
    print("Row", row_number, "| Amount:", amount, "| Classification:", category)

average_invoice = total_approved_revenue / len(invoice_amounts)

print("\n--- Batch Summary ---")
print("Total Invoices Processed:", len(invoice_amounts))
print("Total Approved Revenue:", total_approved_revenue)
print("Average Invoice Size:", round(average_invoice, 2))
print("Enterprise Tier Count:", high_value_count)
print("Small Business Tier Count:", small_order_count)

# Example 3.3: Filtering Invalid Records with Continue and Stopping on Breakeven with Break
monthly_net_cashflows = [-45000, -38000, None, -22000, -9000, 14000, 28000, 35000, -5000, 42000]

cumulative_cashflow = 0
valid_months_analyzed = 0
breakeven_month = None

for month_index, cashflow in enumerate(monthly_net_cashflows, start=1):
    # Skip missing month records cleanly using continue
    if cashflow is None:
        print("Month", month_index, "- Missing data record skipped.")
        continue
        
    valid_months_analyzed += 1
    cumulative_cashflow += cashflow
    print("Month", month_index, "| Monthly Cashflow:", cashflow, "| Cumulative:", cumulative_cashflow)
    
    # Stop simulation immediately once cumulative position becomes positive
    if cumulative_cashflow > 0:
        breakeven_month = month_index
        print("Target Achieved! Cumulative cashflow turned positive in Month", breakeven_month)
        break

print("\nValid Months Evaluated Before Halt:", valid_months_analyzed)
print("Final Cumulative Balance at Halt:", cumulative_cashflow)

# Example 3.4: Startup Runway and Debt Payoff Simulation Using a While Loop
loan_principal = 250000.0
annual_interest_rate = 0.12
monthly_interest_rate = annual_interest_rate / 12
monthly_payment = 15000.0

months_elapsed = 0
total_interest_paid = 0.0
max_safety_months = 120

print("--- Loan Amortization Schedule ---")
while loan_principal > 0 and months_elapsed < max_safety_months:
    months_elapsed += 1
    monthly_interest = loan_principal * monthly_interest_rate
    total_interest_paid += monthly_interest
    
    # Add monthly interest before subtracting payment
    loan_principal = loan_principal + monthly_interest - monthly_payment
    
    # Prevent displaying a negative balance on the final partial payment
    if loan_principal < 0:
        loan_principal = 0.0
        
    print("Month", months_elapsed, "| Interest:", round(monthly_interest, 2), "| Remaining Principal:", round(loan_principal, 2))

print("\n--- Payoff Summary ---")
print("Total Months to Debt-Free:", months_elapsed)
print("Total Interest Paid:", round(total_interest_paid, 2))

