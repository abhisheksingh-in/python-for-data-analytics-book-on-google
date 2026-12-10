# Example 18.1: Project 3 — Stage 1 Simulating & Auditing Startup Financial and Billing Ledgers
import numpy as np
import pandas as pd

months = pd.date_range(start="2026-01-31", periods=12, freq="ME")

# Table 1: Monthly Accounting & Bank Cash Ledger (with realistic duplicate & missing-label noise)
accounting_df = pd.DataFrame({
    "month_end": months,
    "subscription_cash_in": [28000, 31500, 35200, 39800, 44100, 49000, 53500, 58200, 62800, 67500, 72900, 78500],
    "payroll_and_ops": [42000, 42000, 45000, 45000, 48500, 48500, 52000, 52000, 55000, 55000, 58000, 58000],
    "cloud_hosting_cogs": [4200, 4700, 5300, 6000, 6600, 7400, 8100, 8800, 9500, 10200, 11000, 11800],
    "marketing_ad_spend": [9000, 10500, 12000, 14500, 17000, 19500, 22000, 25000, 27500, 30000, 33000, 36000]
})

# Inject 1 accidental duplicate month row and 1 missing marketing spend entry to test audit rigor
accounting_df = pd.concat([accounting_df, accounting_df.iloc[[3]]], ignore_index=True)
accounting_df.loc[6, "marketing_ad_spend"] = np.nan

# Table 2: Monthly Customer Acquisition & Retention Telemetry
billing_df = pd.DataFrame({
    "month_end": months,
    "active_customers_start": [280, 312, 348, 390, 434, 482, 526, 571, 615, 660, 712, 765],
    "new_paid_customers": [46, 52, 60, 65, 72, 74, 78, 82, 85, 92, 96, 102],
    "churned_customers": [14, 16, 18, 21, 24, 30, 33, 38, 40, 40, 43, 47]
})

print("=== STAGE 1: STARTUP LEDGER STRUCTURAL & RECONCILIATION AUDIT ===")
print(f"Accounting Rows: {len(accounting_df)} | Duplicate Month Rows: {accounting_df.duplicated(subset=['month_end']).sum()}")
print(f"Billing Rows: {len(billing_df)} | Missing Values in Accounting:\n{accounting_df.isna().sum()}")


# Example 18.2: Project 3 — Stage 2 Cash Flow Reconciliation & Historical Runway Calculation
# Deduplicate accounting ledger, sort chronologically, and interpolate missing ad spend
clean_acct = (
    accounting_df
    .drop_duplicates(subset=["month_end"], keep="first")
    .sort_values("month_end")
    .reset_index(drop=True)
)
clean_acct["marketing_ad_spend"] = clean_acct["marketing_ad_spend"].interpolate(method="linear")

# Merge accounting and billing tables with strict 1:1 validation
startup_df = pd.merge(clean_acct, billing_df, on="month_end", how="inner", validate="one_to_one")

# Compute core P&L and cash burn metrics
startup_df["gross_profit"] = startup_df["subscription_cash_in"] - startup_df["cloud_hosting_cogs"]
startup_df["gross_margin_pct"] = ((startup_df["gross_profit"] / startup_df["subscription_cash_in"]) * 100).round(1)
startup_df["total_cash_out"] = (
    startup_df["payroll_and_ops"] + startup_df["cloud_hosting_cogs"] + startup_df["marketing_ad_spend"]
)
startup_df["net_burn"] = startup_df["total_cash_out"] - startup_df["subscription_cash_in"]

# Track remaining cash balance starting from a $520,000 seed balance on Jan 1
starting_seed_cash = 520000.0
startup_df["ending_cash_balance"] = starting_seed_cash - startup_df["net_burn"].cumsum()

trailing_3m_net_burn = startup_df["net_burn"].tail(3).mean()
current_cash = startup_df["ending_cash_balance"].iloc[-1]
implied_runway_months = current_cash / trailing_3m_net_burn

print("=== STAGE 2: 12-MONTH CASH FLOW & BURN RECONCILIATION ===")
cols_to_show = ["month_end", "subscription_cash_in", "total_cash_out", "net_burn", "gross_margin_pct", "ending_cash_balance"]
print(startup_df[cols_to_show].to_string(index=False))
print(f"\nYear-End Cash Balance: ${current_cash:,.2f}")
print(f"Trailing 3-Month Avg Net Burn: ${trailing_3m_net_burn:,.2f}/month")
print(f"Implied Runway at Current Burn Pace: {implied_runway_months:.1f} months")


# Example 18.3: Project 3 — Stage 3 Monthly Unit Economics & Cohort Efficiency Diagnostic
startup_df["arpu"] = (startup_df["subscription_cash_in"] / startup_df["active_customers_start"]).round(2)
startup_df["monthly_churn_rate"] = startup_df["churned_customers"] / startup_df["active_customers_start"]
startup_df["cac"] = (startup_df["marketing_ad_spend"] / startup_df["new_paid_customers"]).round(2)

# Monthly gross profit contributed per active customer
monthly_gp_per_user = startup_df["arpu"] * (startup_df["gross_margin_pct"] / 100.0)

# Conservative Gross-Margin-Adjusted LTV and Payback Period
startup_df["ltv"] = (monthly_gp_per_user / startup_df["monthly_churn_rate"]).round(2)
startup_df["ltv_to_cac"] = (startup_df["ltv"] / startup_df["cac"]).round(2)
startup_df["cac_payback_months"] = (startup_df["cac"] / monthly_gp_per_user).round(1)

unit_cols = ["month_end", "arpu", "cac", "ltv", "ltv_to_cac", "cac_payback_months"]
print("=== STAGE 3: MONTHLY UNIT ECONOMICS DIAGNOSTIC ===")
print(startup_df[unit_cols].to_string(index=False))

print("\n--- Trailing Quarter (Q4) Unit Economics Averages ---")
print(f"Average CAC: ${startup_df['cac'].tail(3).mean():.2f}")
print(f"Average Gross-Margin LTV: ${startup_df['ltv'].tail(3).mean():.2f}")
print(f"Average LTV:CAC Ratio: {startup_df['ltv_to_cac'].tail(3).mean():.2f}x")
print(f"Average CAC Payback Period: {startup_df['cac_payback_months'].tail(3).mean():.1f} months")


# Example 18.4: Project 3 — Stage 4 18-Month Forward Runway Scenario Simulator & Visual Comparison
import matplotlib.pyplot as plt

def simulate_runway_scenario(
    starting_cash,
    starting_customers,
    arpu,
    gross_margin,
    fixed_payroll,
    monthly_ad_spend,
    cac,
    monthly_churn,
    months=18
):
    """Simulate month-by-month customer growth, net burn, and cash balance."""
    cash = starting_cash
    customers = starting_customers
    records = []
    
    for m in range(1, months + 1):
        new_custs = monthly_ad_spend / cac
        lost_custs = customers * monthly_churn
        customers = customers + new_custs - lost_custs
        
        mrr = customers * arpu
        gross_profit = mrr * gross_margin
        net_cash_flow = gross_profit - fixed_payroll - monthly_ad_spend
        cash = cash + net_cash_flow
        
        records.append({
            "forecast_month": m,
            "active_customers": round(customers, 1),
            "mrr": round(mrr, 2),
            "net_cash_flow": round(net_cash_flow, 2),
            "cash_balance": round(cash, 2)
        })
    return pd.DataFrame(records)

# Base parameters anchored to Q4 actuals
base_cash = startup_df["ending_cash_balance"].iloc[-1]
base_custs = 765
base_arpu = 102.60
base_gm = 0.85
base_payroll = 58000.0

baseline_df = simulate_runway_scenario(base_cash, base_custs, base_arpu, base_gm, base_payroll, 36000, 355, 0.060)
efficiency_df = simulate_runway_scenario(base_cash, base_custs, base_arpu, base_gm, base_payroll, 26000, 310, 0.040)
aggressive_df = simulate_runway_scenario(base_cash, base_custs, base_arpu, base_gm, base_payroll, 62000, 420, 0.062)

fig, ax = plt.subplots(figsize=(10.5, 5.2))
ax.plot(baseline_df["forecast_month"], baseline_df["cash_balance"] / 1000, color="#2c3e50", linewidth=2.2, label="Baseline Trajectory")
ax.plot(efficiency_df["forecast_month"], efficiency_df["cash_balance"] / 1000, color="#27ae60", linewidth=2.5, label="Retention & Efficiency Plan (4% Churn)")
ax.plot(aggressive_df["forecast_month"], aggressive_df["cash_balance"] / 1000, color="#c0392b", linewidth=2.2, linestyle="--", label="Aggressive Ad Scale (High CAC)")

ax.axhline(0, color="black", linewidth=1.2)
ax.axhspan(-150, 0, color="#c0392b", alpha=0.08, label="Cash Exhaustion Zone")

ax.set_title("18-Month Startup Cash Runway Scenarios ($ Thousands)", fontsize=13, fontweight="bold", pad=12)
ax.set_xlabel("Forecast Month Ahead", fontsize=10)
ax.set_ylabel("Projected Cash Balance ($k)", fontsize=10)
ax.set_xticks(range(1, 19))
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)
ax.legend(frameon=False, loc="lower left")

plt.tight_layout()
plt.show()


# Example 18.5: Project 3 — Stage 5 Executive Scenario Comparison Scorecard
scenarios = {
    "Baseline Trajectory": baseline_df,
    "Retention & Efficiency": efficiency_df,
    "Aggressive Ad Scale": aggressive_df
}

board_rows = []
for name, sdf in scenarios.items():
    zero_months = sdf.loc[sdf["cash_balance"] <= 0, "forecast_month"]
    cash_out_str = f"Month {zero_months.iloc[0]}" if len(zero_months) > 0 else "Self-Sustaining (No Cash-Out)"
    board_rows.append({
        "scenario": name,
        "lowest_cash_trough": f"${sdf['cash_balance'].min():,.0f}",
        "month_18_cash": f"${sdf['cash_balance'].iloc[-1]:,.0f}",
        "month_18_mrr": f"${sdf['mrr'].iloc[-1]:,.0f}",
        "runway_verdict": cash_out_str
    })

board_scorecard = pd.DataFrame(board_rows)
print("=== STAGE 5: EXECUTIVE BOARD SCENARIO SCORECARD ===")
print(board_scorecard.to_string(index=False))


