# Example 15.1: Computing 95% Confidence Intervals for Operational Delivery Times
import numpy as np
from scipy import stats

np.random.seed(42)
# Simulated delivery turnaround times (in hours) for a sample of 50 regional shipments
delivery_hours = np.random.normal(loc=36.5, scale=6.2, size=50)

sample_size = len(delivery_hours)
sample_mean = np.mean(delivery_hours)
standard_error = stats.sem(delivery_hours)

# Compute exact 95% confidence interval using Student's t-distribution
ci_low, ci_high = stats.t.interval(
    confidence=0.95,
    df=sample_size - 1,
    loc=sample_mean,
    scale=standard_error
)

print(f"Sample Size: {sample_size} shipments")
print(f"Sample Mean Delivery Time: {sample_mean:.2f} hours")
print(f"Standard Error of the Mean: {standard_error:.2f} hours")
print(f"95% Confidence Interval: [{ci_low:.2f} hours, {ci_high:.2f} hours]")

# Example 15.2: Comparing Two Pricing/Training Cohorts with Welch's Two-Sample T-Test
import numpy as np
from scipy import stats

np.random.seed(101)

# Group A: Control cohort (standard onboarding); Group B: Guided onboarding cohort
control_spend = np.random.normal(loc=210.0, scale=48.0, size=65)
treatment_spend = np.random.normal(loc=232.0, scale=52.0, size=70)

mean_a = np.mean(control_spend)
mean_b = np.mean(treatment_spend)
lift_dollars = mean_b - mean_a
lift_pct = (lift_dollars / mean_a) * 100

# equal_var=False runs Welch's t-test, which stays reliable even if group variances differ
t_stat, p_value = stats.ttest_ind(treatment_spend, control_spend, equal_var=False)

print(f"Control Mean Spend (n={len(control_spend)}): ${mean_a:.2f}")
print(f"Treatment Mean Spend (n={len(treatment_spend)}): ${mean_b:.2f}")
print(f"Observed Lift: +${lift_dollars:.2f} (+{lift_pct:.1f}%)")
print(f"t-statistic: {t_stat:.3f} | p-value: {p_value:.4f}")

if p_value < 0.05:
    print("Decision: Statistically significant lift (p < 0.05). Recommend rollout.")
else:
    print("Decision: Insufficient evidence to rule out random noise (p >= 0.05). Collect more data.")

# Example 15.3: Evaluating an A/B Checkout Conversion Experiment Using Chi-Square Testing
import numpy as np
import pandas as pd
from scipy import stats

# Experiment Results: Variant A (Original Checkout) vs. Variant B (One-Click Checkout)
visitors_a, conversions_a = 1800, 234   # 13.0% conversion rate
visitors_b, conversions_b = 1850, 296   # 16.0% conversion rate

non_conv_a = visitors_a - conversions_a
non_conv_b = visitors_b - conversions_b

# Construct 2x2 Contingency Table: rows = variants, columns = [Converted, Not Converted]
contingency_table = pd.DataFrame(
    [[conversions_a, non_conv_a], [conversions_b, non_conv_b]],
    index=["Variant_A_Control", "Variant_B_OneClick"],
    columns=["Converted", "Did_Not_Convert"]
)

chi2_stat, p_val, dof, expected = stats.chi2_contingency(contingency_table)

rate_a = (conversions_a / visitors_a) * 100
rate_b = (conversions_b / visitors_b) * 100
relative_lift = ((rate_b - rate_a) / rate_a) * 100

print("--- A/B Experiment Contingency Table ---")
print(contingency_table)
print(f"\nVariant A Conversion Rate: {rate_a:.2f}%")
print(f"Variant B Conversion Rate: {rate_b:.2f}% (Relative Lift: +{relative_lift:.1f}%)")
print(f"Chi-Square Statistic: {chi2_stat:.3f} | p-value: {p_val:.4f}")

if p_val < 0.05:
    print("Verdict: Statistically significant conversion improvement confirmed.")
else:
    print("Verdict: Difference falls within random variation; continue testing.")

