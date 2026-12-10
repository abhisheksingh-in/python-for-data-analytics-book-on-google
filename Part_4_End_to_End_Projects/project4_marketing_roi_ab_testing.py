# Example 19.1: Project 4 — Stage 1 Simulating & Auditing Multi-Channel Campaign Telemetry
import numpy as np
import pandas as pd

np.random.seed(404)
n_days = 90
dates = pd.date_range(start="2026-07-01", periods=n_days, freq="D")

channels = ["Paid Search", "Paid Social", "Email Automation", "Influencer Video", "Affiliate Partner"]
records = []

# Realistic channel economics: daily spend, click-through rate, trial rate, paid conversion rate, avg order value
channel_profiles = {
    "Paid Search":       (420, 0.045, 0.18, 0.34, 165.0),
    "Paid Social":       (550, 0.022, 0.06, 0.14, 115.0),
    "Email Automation":  (95,  0.085, 0.24, 0.42, 150.0),
    "Influencer Video":  (380, 0.018, 0.09, 0.22, 135.0),
    "Affiliate Partner": (210, 0.032, 0.14, 0.29, 145.0)
}

for dt in dates:
    for ch in channels:
        base_spend, ctr, trial_rate, paid_rate, aov = channel_profiles[ch]
        spend = round(base_spend * np.random.uniform(0.80, 1.25), 2)
        impressions = int((spend / np.random.uniform(0.012, 0.028)))
        clicks = max(1, int(impressions * ctr * np.random.uniform(0.85, 1.15)))
        trials = np.random.binomial(n=clicks, p=min(0.95, trial_rate))
        paid_orders = np.random.binomial(n=max(1, trials), p=min(0.95, paid_rate)) if trials > 0 else 0
        gross_rev = round(paid_orders * aov * np.random.uniform(0.92, 1.08), 2)
        refunds = round(gross_rev * (0.14 if ch == "Paid Social" else 0.04) * np.random.uniform(0.5, 1.5), 2)
        
        records.append({
            "date": dt.strftime("%Y-%m-%d"),
            "channel": ch,
            "ad_spend": spend,
            "impressions": impressions,
            "clicks": clicks,
            "trial_signups": trials,
            "paid_orders": paid_orders,
            "gross_revenue": gross_rev,
            "refund_amount": refunds
        })

raw_mkt_df = pd.DataFrame(records)

# Inject realistic export flaws: whitespace/casing noise, 8 duplicate rows, 6 missing refund entries
raw_mkt_df.loc[0:15, "channel"] = "  paid search "
raw_mkt_df.loc[25:30, "refund_amount"] = np.nan
raw_mkt_df = pd.concat([raw_mkt_df, raw_mkt_df.iloc[50:58]], ignore_index=True)

print("=== STAGE 1: MULTI-CHANNEL MARKETING EXPORT AUDIT ===")
print(f"Total Raw Rows: {len(raw_mkt_df)} | Expected Clean Rows: {n_days * len(channels)}")
print(f"Duplicate (date, channel) Pairs: {raw_mkt_df.duplicated(subset=['date', 'channel']).sum()}")
print("\nMissing Values per Column:")
print(raw_mkt_df.isna().sum())


# Example 19.2: Project 4 — Stage 2 Cleaning & Full-Funnel Channel ROI Scorecard
clean_mkt = raw_mkt_df.copy()
clean_mkt["channel"] = clean_mkt["channel"].str.strip().str.title()
clean_mkt["date"] = pd.to_datetime(clean_mkt["date"])
clean_mkt = clean_mkt.drop_duplicates(subset=["date", "channel"], keep="first").reset_index(drop=True)

clean_mkt["refund_amount"] = clean_mkt["refund_amount"].fillna(0.0)
clean_mkt["net_revenue"] = (clean_mkt["gross_revenue"] - clean_mkt["refund_amount"]).round(2)

# Aggregate 90-day performance by acquisition channel
channel_scorecard = (
    clean_mkt
    .groupby("channel", as_index=False)
    .agg(
        total_spend=("ad_spend", "sum"),
        total_clicks=("clicks", "sum"),
        trial_signups=("trial_signups", "sum"),
        paid_orders=("paid_orders", "sum"),
        net_revenue=("net_revenue", "sum")
    )
)

# Compute full-funnel efficiency ratios
channel_scorecard["cpc"] = (channel_scorecard["total_spend"] / channel_scorecard["total_clicks"]).round(2)
channel_scorecard["click_to_paid_pct"] = (
    (channel_scorecard["paid_orders"] / channel_scorecard["total_clicks"]) * 100
).round(2)
channel_scorecard["cpa"] = (channel_scorecard["total_spend"] / channel_scorecard["paid_orders"]).round(2)
channel_scorecard["net_roas"] = (channel_scorecard["net_revenue"] / channel_scorecard["total_spend"]).round(2)

channel_scorecard = channel_scorecard.sort_values(by="net_roas", ascending=False).reset_index(drop=True)

print("=== STAGE 2: 90-DAY FULL-FUNNEL CHANNEL EFFICIENCY SCORECARD ===")
print(channel_scorecard.to_string(index=False))


# Example 19.3: Project 4 — Stage 3 Visualizing Budget Misallocation & Net ROAS Hurdles
import seaborn as sns
import matplotlib.pyplot as plt

sns.set_theme(style="whitegrid")

channel_scorecard["spend_share_pct"] = (
    (channel_scorecard["total_spend"] / channel_scorecard["total_spend"].sum()) * 100
).round(1)
channel_scorecard["rev_share_pct"] = (
    (channel_scorecard["net_revenue"] / channel_scorecard["net_revenue"].sum()) * 100
).round(1)

fig, axes = plt.subplots(1, 2, figsize=(14, 5.5))

# Left Panel: Spend Share vs. Net Revenue Share by Channel
melted_budget = pd.melt(
    channel_scorecard,
    id_vars=["channel"],
    value_vars=["spend_share_pct", "rev_share_pct"],
    var_name="metric",
    value_name="share_pct"
)
melted_budget["metric"] = melted_budget["metric"].replace({
    "spend_share_pct": "Share of Budget Spent (%)",
    "rev_share_pct": "Share of Net Revenue (%)"
})

sns.barplot(
    data=melted_budget,
    y="channel",
    x="share_pct",
    hue="metric",
    palette=["#95a5a6", "#1f618d"],
    ax=axes[0]
)
axes[0].set_title("Budget Allocation vs. Net Revenue Contribution", fontsize=12, fontweight="bold")
axes[0].set_xlabel("Percentage of Portfolio (%)", fontsize=10)
axes[0].set_ylabel("")
axes[0].legend(frameon=False, loc="lower right")

# Right Panel: Net ROAS vs. 2.5x Target Profitability Threshold
roas_sorted = channel_scorecard.sort_values(by="net_roas", ascending=True)
colors = ["#27ae60" if r >= 2.5 else "#c0392b" for r in roas_sorted["net_roas"]]
bars = axes[1].barh(roas_sorted["channel"], roas_sorted["net_roas"], color=colors, height=0.55)
axes[1].axvline(2.5, color="#2c3e50", linestyle="--", linewidth=1.7, label="Target Hurdle (2.5x ROAS)")

for bar in bars:
    w = bar.get_width()
    axes[1].text(w + 0.1, bar.get_y() + bar.get_height() / 2, f"{w:.2f}x", va="center", fontweight="bold", fontsize=9.5)

axes[1].set_title("Net Return on Ad Spend (ROAS) by Channel", fontsize=12, fontweight="bold")
axes[1].set_xlabel("Net ROAS Multiple", fontsize=10)
axes[1].set_xlim(0, roas_sorted["net_roas"].max() * 1.18)
axes[1].legend(frameon=False, loc="lower right")

sns.despine()
plt.tight_layout()
plt.show()


# Example 19.4: Project 4 — Stage 4 Landing-Page A/B Funnel Hypothesis Validation
from scipy import stats

np.random.seed(88)
# Simulated visitor-level experiment log across 3,200 Paid Search visitors
n_a, n_b = 1600, 1600
conv_a = np.random.binomial(n=1, p=0.062, size=n_a)
conv_b = np.random.binomial(n=1, p=0.081, size=n_b)

# Build 2x2 contingency table for conversion rate significance
ab_contingency = pd.DataFrame(
    [[conv_a.sum(), n_a - conv_a.sum()], [conv_b.sum(), n_b - conv_b.sum()]],
    index=["Control_A", "Variant_B"],
    columns=["Converted", "Bounced"]
)

chi2_stat, p_conv, _, _ = stats.chi2_contingency(ab_contingency)
rate_a = (conv_a.mean()) * 100
rate_b = (conv_b.mean()) * 100
rel_lift_pct = ((rate_b - rate_a) / rate_a) * 100

# Also compare Average Order Value among buyers in each variant via Welch's t-test
aov_a = np.random.normal(164.0, 28.0, size=conv_a.sum())
aov_b = np.random.normal(166.5, 30.0, size=conv_b.sum())
t_aov, p_aov = stats.ttest_ind(aov_b, aov_a, equal_var=False)

print("=== STAGE 4: LANDING-PAGE A/B EXPERIMENT VALIDATION ===")
print(f"Control A Conversion Rate: {rate_a:.2f}% ({conv_a.sum()}/{n_a})")
print(f"Variant B Conversion Rate: {rate_b:.2f}% ({conv_b.sum()}/{n_b}) -> Relative Lift: +{rel_lift_pct:.1f}%")
print(f"Conversion Chi-Square p-value: {p_conv:.4f}")
print(f"Control AOV: ${aov_a.mean():.2f} vs. Variant B AOV: ${aov_b.mean():.2f} (p-value: {p_aov:.4f})")

if p_conv < 0.05 and p_aov >= 0.05:
    print("Verdict: Ship Variant B globally — statistically significant conversion lift with stable AOV.")


# Example 19.5: Project 4 — Stage 5 Constant-Budget Reallocation Impact Model
reallocation_df = channel_scorecard[["channel", "total_spend", "net_roas", "net_revenue"]].copy()

# Shift 50% of Paid Social budget into Paid Search and Affiliate Partner
social_cut = reallocation_df.loc[reallocation_df["channel"] == "Paid Social", "total_spend"].values[0] * 0.50

reallocation_df["proposed_spend"] = reallocation_df["total_spend"]
reallocation_df.loc[reallocation_df["channel"] == "Paid Social", "proposed_spend"] -= social_cut
reallocation_df.loc[reallocation_df["channel"] == "Paid Search", "proposed_spend"] += social_cut * 0.65
reallocation_df.loc[reallocation_df["channel"] == "Affiliate Partner", "proposed_spend"] += social_cut * 0.35

reallocation_df["projected_net_rev"] = (reallocation_df["proposed_spend"] * reallocation_df["net_roas"]).round(2)

current_total_rev = reallocation_df["net_revenue"].sum()
projected_total_rev = reallocation_df["projected_net_rev"].sum()
net_gain = projected_total_rev - current_total_rev

print("=== STAGE 5: NEXT-QUARTER BUDGET REALLOCATION PROJECTION ===")
print(reallocation_df[["channel", "total_spend", "proposed_spend", "net_roas", "projected_net_rev"]].to_string(index=False))
print(f"\nTotal Spend Held Constant: ${reallocation_df['proposed_spend'].sum():,.2f}")
print(f"Projected Net Revenue Lift from Reallocation: +${net_gain:,.2f} (+{(net_gain/current_total_rev)*100:.1f}%)")


