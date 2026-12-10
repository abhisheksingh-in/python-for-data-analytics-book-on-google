# Example 16.1: Project 1 — Stage 1 Multi-Source Data Generation & Structural Audit
import numpy as np
import pandas as pd

np.random.seed(2026)
n_students = 320

# Table 1: Registrar Enrollment Roster (with intentional whitespace & duplicate quirks)
student_ids = [f"STU-{1000 + i}" for i in range(n_students)]
departments = np.random.choice(
    ["Computer Science", "Data Analytics", "Mechanical Eng", "Business Admin"],
    size=n_students,
    p=[0.35, 0.30, 0.20, 0.15]
)
study_modes = np.random.choice(["On-Campus", "Hybrid", "Online"], size=n_students, p=[0.50, 0.30, 0.20])
prior_gpa = np.random.normal(loc=7.4, scale=1.1, size=n_students).clip(4.5, 9.8).round(2)

roster_df = pd.DataFrame({
    "student_id": student_ids,
    "department": departments,
    "study_mode": study_modes,
    "prior_gpa": prior_gpa
})

# Inject realistic formatting noise and 4 accidental duplicate rows in roster
roster_df.loc[0:5, "department"] = "  computer science "
roster_df = pd.concat([roster_df, roster_df.iloc[10:14]], ignore_index=True)

# Table 2: Learning Management System (LMS) Engagement & Exam Telemetry
attendance_pct = np.random.beta(a=7.5, b=2.0, size=n_students) * 100
weekly_study_hrs = (attendance_pct * 0.14 + np.random.normal(0, 2.5, n_students)).clip(1.0, 25.0)
quizzes_completed = np.random.binomial(n=10, p=(attendance_pct / 100).clip(0.2, 0.98))

# Final exam score driven realistically by attendance, study hours, quizzes, and prior GPA
raw_exam_score = (
    18.0
    + 0.32 * attendance_pct
    + 1.15 * weekly_study_hrs
    + 1.60 * quizzes_completed
    + 1.40 * prior_gpa
    + np.random.normal(0, 6.0, n_students)
).clip(15.0, 100.0).round(1)

# Simulate 12 students who dropped out before the final exam (missing exam_score)
dropout_indices = np.random.choice(n_students, size=12, replace=False)
raw_exam_score[dropout_indices] = np.nan

lms_df = pd.DataFrame({
    "stu_id": student_ids,
    "attendance_pct": attendance_pct.round(1),
    "weekly_study_hrs": weekly_study_hrs.round(1),
    "quizzes_completed": quizzes_completed,
    "final_exam_score": raw_exam_score
})

print("=== STAGE 1: INITIAL STRUCTURAL HEALTH AUDIT ===")
print(f"Roster Shape: {roster_df.shape} | Duplicate IDs: {roster_df.duplicated(subset=['student_id']).sum()}")
print(f"LMS Shape: {lms_df.shape} | Duplicate IDs: {lms_df.duplicated(subset=['stu_id']).sum()}")
print("\nMissing Values in LMS Table:")
print(lms_df.isna().sum())


# Example 16.2: Project 1 — Stage 2 Deduplication, Validated Merge, and Cohort Flagging
# Clean registrar roster strings and enforce unique student_id primary key
clean_roster = roster_df.copy()
clean_roster["department"] = clean_roster["department"].str.strip().str.title()
clean_roster["study_mode"] = clean_roster["study_mode"].str.strip().str.title()
clean_roster = clean_roster.drop_duplicates(subset=["student_id"], keep="first")

# Merge LMS telemetry with clean registrar roster using strict 1:1 key validation
student_df = pd.merge(
    lms_df,
    clean_roster,
    left_on="stu_id",
    right_on="student_id",
    how="left",
    validate="one_to_one"
).drop(columns=["student_id"])

# Flag mid-semester dropouts explicitly before filtering exam completers
student_df["is_dropout"] = student_df["final_exam_score"].isna()
student_df["passed_exam"] = np.where(
    student_df["is_dropout"],
    False,
    student_df["final_exam_score"] >= 60.0
)

print("=== STAGE 2: MERGED & VALIDATED STUDENT MASTER TABLE ===")
print(f"Validated Master Rows: {len(student_df)} (Matches expected 320 students)")
print("Dropout Count:", student_df["is_dropout"].sum())
print("Exam Pass Rate Across All Enrolled (%):", round(student_df["passed_exam"].mean() * 100, 1))
print("\nDepartment Distribution After Normalization:")
print(student_df["department"].value_counts())


# Example 16.3: Project 1 — Stage 3 Risk Tier Feature Engineering & Multi-Dimensional Rollup
# Engineer a normalized 0-100 Engagement Index combining attendance (60%) and quiz habit (40%)
student_df["engagement_index"] = (
    0.60 * student_df["attendance_pct"] + 0.40 * (student_df["quizzes_completed"] * 10)
).round(1)

# Classify students into actionable early-warning intervention tiers
conditions = [
    (student_df["attendance_pct"] < 72.0) | (student_df["quizzes_completed"] < 5),
    (student_df["attendance_pct"] < 84.0)
]
tier_labels = ["High Risk", "Moderate Watch"]
student_df["risk_tier"] = np.select(conditions, tier_labels, default="On Track")

# Roll up retention and exam outcomes by Risk Tier
risk_summary = (
    student_df
    .groupby("risk_tier", as_index=False)
    .agg(
        student_count=("stu_id", "count"),
        dropout_rate_pct=("is_dropout", lambda s: round(s.mean() * 100, 1)),
        avg_exam_score=("final_exam_score", lambda s: round(s.mean(), 1)),
        pass_rate_pct=("passed_exam", lambda s: round(s.mean() * 100, 1))
    )
    .sort_values(by="pass_rate_pct", ascending=True)
)

# Roll up performance across Study Mode to check Online vs. On-Campus gaps
mode_summary = (
    student_df
    .groupby("study_mode", as_index=False)
    .agg(
        students=("stu_id", "count"),
        median_attendance=("attendance_pct", "median"),
        avg_exam_score=("final_exam_score", lambda s: round(s.mean(), 1)),
        pass_rate_pct=("passed_exam", lambda s: round(s.mean() * 100, 1))
    )
)

print("=== STAGE 3: EARLY-WARNING RISK TIER DIAGNOSTIC ===")
print(risk_summary.to_string(index=False))

print("\n=== PERFORMANCE BY STUDY MODE ===")
print(mode_summary.to_string(index=False))


# Example 16.4: Project 1 — Stage 4 Visual Diagnostic Dashboard & Statistical Validation
import seaborn as sns
import matplotlib.pyplot as plt
from scipy import stats

sns.set_theme(style="whitegrid")
completers_df = student_df[~student_df["is_dropout"]].copy()

fig, axes = plt.subplots(1, 2, figsize=(13.5, 5.5))

# Left Panel: Exam Score Distribution by Early-Warning Risk Tier with Passing Threshold
tier_order = ["High Risk", "Moderate Watch", "On Track"]
sns.boxplot(
    data=completers_df,
    x="risk_tier",
    y="final_exam_score",
    hue="risk_tier",
    order=tier_order,
    palette=["#c0392b", "#f39c12", "#27ae60"],
    legend=False,
    width=0.48,
    ax=axes[0]
)
axes[0].axhline(60.0, color="#2c3e50", linestyle="--", linewidth=1.6, label="Passing Cutoff (60 pts)")
axes[0].set_title("Final Exam Scores by Early-Warning Risk Tier", fontsize=12, fontweight="bold")
axes[0].set_xlabel("Behavioral Risk Classification", fontsize=10)
axes[0].set_ylabel("Final Exam Score (0-100)", fontsize=10)
axes[0].legend(frameon=False, loc="lower right")

# Right Panel: Correlation Heatmap of Academic & Behavioral Drivers
driver_cols = ["prior_gpa", "attendance_pct", "weekly_study_hrs", "quizzes_completed", "final_exam_score"]
corr = completers_df[driver_cols].corr()
mask = np.triu(np.ones_like(corr, dtype=bool))

sns.heatmap(
    corr,
    mask=mask,
    cmap="RdBu_r",
    vmin=-1,
    vmax=1,
    center=0,
    annot=True,
    fmt=".2f",
    linewidths=1.2,
    ax=axes[1]
)
axes[1].set_title("Correlation Matrix of Student Performance Drivers", fontsize=12, fontweight="bold")

sns.despine()
plt.tight_layout()
plt.show()

# Statistical Validation: Welch's T-Test comparing On Track vs. High Risk exam scores
on_track_scores = completers_df.loc[completers_df["risk_tier"] == "On Track", "final_exam_score"]
high_risk_scores = completers_df.loc[completers_df["risk_tier"] == "High Risk", "final_exam_score"]

t_stat, p_val = stats.ttest_ind(on_track_scores, high_risk_scores, equal_var=False)
score_gap = on_track_scores.mean() - high_risk_scores.mean()

print("=== STAGE 4: STATISTICAL HYPOTHESIS VALIDATION ===")
print(f"On Track Mean Score: {on_track_scores.mean():.2f} | High Risk Mean Score: {high_risk_scores.mean():.2f}")
print(f"Mean Performance Gap: +{score_gap:.2f} points")
print(f"Welch's t-statistic: {t_stat:.3f} | p-value: {p_val:.4e}")


# Example 16.5: Project 1 — Stage 5 Prioritized Advisor Intervention Queue
advisor_queue = (
    student_df[(student_df["risk_tier"] == "High Risk") & (~student_df["is_dropout"])]
    .sort_values(by="engagement_index", ascending=True)
    [["stu_id", "department", "study_mode", "attendance_pct", "quizzes_completed", "engagement_index"]]
    .reset_index(drop=True)
)

print(f"=== STAGE 5: PRIORITY ADVISOR OUTREACH QUEUE ({len(advisor_queue)} Active High-Risk Students) ===")
print(advisor_queue.head(10).to_string(index=False))


