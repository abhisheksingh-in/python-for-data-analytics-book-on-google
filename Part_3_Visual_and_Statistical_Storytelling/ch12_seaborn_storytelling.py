# Example 12.1: Comparing Subgroup Distributions with KDE Histograms and Box Plots
import numpy as np
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt

sns.set_theme(style="whitegrid")
np.random.seed(108)

# Simulated customer support resolution times (minutes) across three support tiers
support_df = pd.DataFrame({
    "tier": np.repeat(["Standard", "Priority", "Enterprise"], 120),
    "resolution_mins": np.concatenate([
        np.random.gamma(shape=4.5, scale=14.0, size=120),   # Right-skewed tail
        np.random.normal(loc=38.0, scale=9.0, size=120),    # Tightly clustered
        np.random.normal(loc=22.0, scale=6.0, size=120)     # Fast and consistent
    ])
})
support_df["resolution_mins"] = support_df["resolution_mins"].clip(lower=5.0)

fig, axes = plt.subplots(1, 2, figsize=(13, 5))

# Left Panel: Overlapping Histogram + KDE Curve by Support Tier
sns.histplot(
    data=support_df,
    x="resolution_mins",
    hue="tier",
    kde=True,
    element="step",
    alpha=0.25,
    ax=axes[0]
)
axes[0].set_title("Ticket Resolution Time Distribution by Tier", fontsize=12, fontweight="bold")
axes[0].set_xlabel("Resolution Time (Minutes)", fontsize=10)
axes[0].set_ylabel("Ticket Count", fontsize=10)

# Right Panel: Box Plot exposing Medians, Interquartile Ranges, and Tail Outliers
sns.boxplot(
    data=support_df,
    x="tier",
    y="resolution_mins",
    hue="tier",
    legend=False,
    width=0.45,
    ax=axes[1]
)
axes[1].set_title("Median Spread & Outlier Comparison Across Tiers", fontsize=12, fontweight="bold")
axes[1].set_xlabel("Support Plan Tier", fontsize=10)
axes[1].set_ylabel("Resolution Time (Minutes)", fontsize=10)

sns.despine()
plt.tight_layout()
plt.show()

# Example 12.2: Multi-Dimensional Scatter & Regression Analysis Across Channels
import numpy as np
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt

sns.set_theme(style="ticks")
np.random.seed(24)

n_campaigns = 80
ad_spend = np.random.uniform(1000, 10000, n_campaigns)
channel = np.random.choice(["Search", "Social"], size=n_campaigns)

# Search scales linearly (~3.2x), whereas Social experiences higher variance and lower slope (~1.7x)
conversions_rev = np.where(
    channel == "Search",
    3.2 * ad_spend + np.random.normal(0, 2200, n_campaigns) + 1500,
    1.7 * ad_spend + np.random.normal(0, 3100, n_campaigns) + 2500
)

marketing_df = pd.DataFrame({
    "ad_spend": ad_spend,
    "attributed_revenue": conversions_rev,
    "channel": channel
})

# lmplot creates a figure-level grid with separate regression lines & confidence bands per hue
grid = sns.lmplot(
    data=marketing_df,
    x="ad_spend",
    y="attributed_revenue",
    hue="channel",
    height=5,
    aspect=1.5,
    scatter_kws={"alpha": 0.7, "s": 55},
    line_kws={"linewidth": 2.2}
)

grid.set_axis_labels("Campaign Ad Spend ($)", "Attributed Revenue ($)")
grid.fig.suptitle("Channel Scalability: Ad Spend vs. Revenue with 95% Confidence Bands", fontsize=13, fontweight="bold", y=1.03)
plt.show()

# Example 12.3: Masked Correlation Heatmap for Feature Discovery and Collinearity Audit
import numpy as np
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt

sns.set_theme(style="white")
np.random.seed(7)

n = 150
study_hours = np.random.normal(12, 3.5, n).clip(2, 24)
attendance_pct = (65 + 1.4 * study_hours + np.random.normal(0, 6, n)).clip(40, 100)
practice_quizzes = np.random.poisson(6, n)
social_media_hrs = (22 - 0.6 * study_hours + np.random.normal(0, 4, n)).clip(1, 35)
final_exam_score = (35 + 2.1 * study_hours + 0.25 * attendance_pct + 1.8 * practice_quizzes - 0.4 * social_media_hrs + np.random.normal(0, 5, n)).clip(0, 100)

academic_df = pd.DataFrame({
    "Study Hours": study_hours,
    "Attendance (%)": attendance_pct,
    "Practice Quizzes": practice_quizzes,
    "Social Media (Hrs)": social_media_hrs,
    "Final Exam Score": final_exam_score
})

corr_matrix = academic_df.corr()

# Mask the upper triangle to avoid repeating duplicate mirror values
upper_mask = np.triu(np.ones_like(corr_matrix, dtype=bool))

fig, ax = plt.subplots(figsize=(8.5, 6.5))
sns.heatmap(
    corr_matrix,
    mask=upper_mask,
    cmap="RdBu_r",
    vmin=-1.0,
    vmax=1.0,
    center=0.0,
    annot=True,
    fmt=".2f",
    linewidths=1.5,
    cbar_kws={"shrink": 0.8, "label": "Pearson Correlation (r)"},
    ax=ax
)

ax.set_title("Academic Performance Drivers: Pairwise Correlation Matrix", fontsize=13, fontweight="bold", pad=14)
plt.tight_layout()
plt.show()


