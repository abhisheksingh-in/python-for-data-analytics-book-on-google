# Example 1.1: Calculating Monthly Revenue and Profit Margin
monthly_sales = 485000
operating_costs = 312000
marketing_spend = 45000

total_expenses = operating_costs + marketing_spend
net_profit = monthly_sales - total_expenses
profit_margin_percent = (net_profit / monthly_sales) * 100

print("Total Monthly Expenses:", total_expenses)
print("Net Profit:", net_profit)
print("Net Profit Margin (%):", round(profit_margin_percent, 2))

# Example 1.2: Analyzing a Week of Daily Store Sales
daily_sales = [14200, 15850, 13900, 17400, 21300, 26800, 24150]
days_in_week = len(daily_sales)
weekly_revenue = sum(daily_sales)
average_daily_sales = weekly_revenue / days_in_week
highest_day = max(daily_sales)
lowest_day = min(daily_sales)

print("Number of Recorded Days:", days_in_week)
print("Total Weekly Revenue:", weekly_revenue)
print("Average Daily Sales:", round(average_daily_sales, 2))
print("Best Single Day:", highest_day)
print("Slowest Single Day:", lowest_day)

# Example 1.3: Auditing Daily Sales Against a Break-Even Target
daily_sales = [14200, 15850, 13900, 17400, 21300, 26800, 24150]
day_names = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
break_even_target = 16000

underperforming_days = 0

for day, sales in zip(day_names, daily_sales):
    variance = sales - break_even_target
    if sales < break_even_target:
        underperforming_days = underperforming_days + 1
        print(day, "- Below Target by:", abs(variance))
    else:
        print(day, "- Exceeded Target by:", variance)

print("Total Days Below Break-Even:", underperforming_days)

# Example 1.4: Quarterly Marketing Channel Audit
campaigns = ["Search Ads", "Social Video", "Email Newsletter", "Influencer Post", "Local Print"]
ad_spend = [12000, 18500, 3000, 15000, 9500]
attributed_revenue = [42000, 39000, 21500, 51000, 14000]

target_roas = 3.0
winning_campaigns = []

print("--- Campaign Performance Breakdown ---")
for name, spend, revenue in zip(campaigns, ad_spend, attributed_revenue):
    roas = revenue / spend
    status = "SCALE" if roas >= target_roas else "REVIEW"
    if roas >= target_roas:
        winning_campaigns.append(name)
    print(name, "| Spend:", spend, "| Revenue:", revenue, "| ROAS:", round(roas, 2), "| Action:", status)

total_spend = sum(ad_spend)
total_revenue = sum(attributed_revenue)
portfolio_roas = total_revenue / total_spend

print("\n--- Executive Portfolio Summary ---")
print("Total Ad Spend:", total_spend)
print("Total Attributed Revenue:", total_revenue)
print("Overall Portfolio ROAS:", round(portfolio_roas, 2))
print("Campaigns Ready to Scale:", winning_campaigns)
