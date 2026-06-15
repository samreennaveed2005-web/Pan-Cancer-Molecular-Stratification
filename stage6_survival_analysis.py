"""
Stage 6: Survival Analysis
  Kaplan-Meier curves stratified by cluster (log-rank test)
  Cox proportional hazards with confounders (cancer_type, stage, age)
"""

import pandas as pd
import numpy as np
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from lifelines import KaplanMeierFitter, CoxPHFitter
from lifelines.statistics import logrank_test, multivariate_logrank_test

BASE = Path(__file__).resolve().parent.parent
PROC_DIR = BASE / "data/processed"
FIG_DIR = BASE / "outputs/figures"
FIG_DIR.mkdir(parents=True, exist_ok=True)


def plot_km_curves(merged, cluster_col="cluster_kmeans", fpath=None):
    """Kaplan-Meier curves per cluster with log-rank p-value."""
    fig, ax = plt.subplots(figsize=(10, 7))

    clusters = sorted(merged[cluster_col].unique())
    colors = plt.cm.tab10(np.linspace(0, 1, len(clusters)))
    kmf = KaplanMeierFitter()

    for i, cid in enumerate(clusters):
        grp = merged[merged[cluster_col] == cid]
        T = grp["OS_MONTHS"].values
        E = grp["OS_STATUS"].values
        kmf.fit(T, E, label=f"Cluster {cid} (n={len(grp)})")
        kmf.plot_survival_function(ax=ax, color=colors[i], linewidth=2)

    # Log-rank test (all groups)
    from lifelines.statistics import multivariate_logrank_test
    try:
        result = multivariate_logrank_test(
            merged["OS_MONTHS"], merged[cluster_col], merged["OS_STATUS"]
        )
        p_value = result.p_value
        ax.set_title(f"Kaplan-Meier: Overall Survival by Cluster\n"
                     f"Multivariate log-rank p = {p_value:.4f}")
    except Exception:
        ax.set_title("Kaplan-Meier: Overall Survival by Cluster")

    ax.set_xlabel("Months")
    ax.set_ylabel("Survival Probability")
    ax.legend(loc="lower left")
    ax.set_ylim(0, 1.02)
    ax.grid(alpha=0.3)

    plt.tight_layout()
    path = fpath or (FIG_DIR / "km_curves.png")
    fig.savefig(path, dpi=150)
    plt.close(fig)
    print(f"  KM curves saved to {path}")


def cox_ph_analysis(merged, cluster_col="cluster_kmeans", fpath=None):
    """Cox PH model with confounders."""
    print("\n--- Cox Proportional Hazards ---")

    # Prepare data
    df = merged.copy()
    df = df[df["OS_MONTHS"].notna() & df["OS_STATUS"].notna()]

    # One-hot encode cluster (use first as reference)
    df["cluster_str"] = "C" + df[cluster_col].astype(str)
    cluster_dummies = pd.get_dummies(df["cluster_str"], drop_first=True)

    # Prepare covariates
    cox_df = pd.DataFrame({
        "os_months": df["OS_MONTHS"].astype(float),
        "os_status": df["OS_STATUS"].astype(float),
    })
    for col in cluster_dummies.columns:
        cox_df[col] = cluster_dummies[col].values

    # Add cancer type as confounder
    if "cancer_type" in df.columns:
        ct_dummies = pd.get_dummies(df["cancer_type"], drop_first=True)
        for col in ct_dummies.columns:
            cox_df[f"ct_{col}"] = ct_dummies[col].values

    # Add age as confounder
    if "AGE" in df.columns:
        cox_df["age"] = pd.to_numeric(df["AGE"], errors="coerce").fillna(
            pd.to_numeric(df["AGE"], errors="coerce").median()
        )
        cox_df["age"] = (cox_df["age"] - cox_df["age"].mean()) / cox_df["age"].std()

    # Add stage as confounder (ordinal encode)
    if "AJCC_PATHOLOGIC_TUMOR_STAGE" in df.columns:
        stage_map = {
            "STAGE I": 1, "STAGE IA": 1, "STAGE IB": 1,
            "STAGE II": 2, "STAGE IIA": 2, "STAGE IIB": 2,
            "STAGE III": 3, "STAGE IIIA": 3, "STAGE IIIB": 3, "STAGE IIIC": 3,
            "STAGE IV": 4, "STAGE X": np.nan,
        }
        df["stage_num"] = df["AJCC_PATHOLOGIC_TUMOR_STAGE"].map(stage_map)
        cox_df["stage"] = df["stage_num"].fillna(df["stage_num"].median())
        cox_df["stage"] = (cox_df["stage"] - cox_df["stage"].mean()) / cox_df["stage"].std()

    # Remove rows with NaN
    cox_df = cox_df.dropna()
    print(f"  Patients for Cox model: {len(cox_df)}")

    # Fit
    cph = CoxPHFitter()
    try:
        cph.fit(cox_df, duration_col="os_months", event_col="os_status")
        cph.print_summary()

        # Plot forest
        fig = plt.figure(figsize=(10, 6))
        cph.plot()
        plt.title("Cox PH: Hazard Ratios with 95% CI")
        plt.tight_layout()
        forest_path = fpath or (FIG_DIR / "cox_forest.png")
        fig.savefig(forest_path, dpi=150, bbox_inches="tight")
        plt.close(fig)
        print(f"  Cox forest plot saved to {forest_path}")

        # Save summary
        summary = cph.summary
        summary.to_csv(PROC_DIR / "cox_summary.csv")
        print(f"  Cox summary saved to cox_summary.csv")

        return summary
    except Exception as e:
        print(f"  Cox model error: {e}")
        return None


def main():
    print("=" * 60)
    print("STAGE 6: Survival Analysis")
    print("=" * 60)

    # Load cluster assignments + feature matrix
    clusters = pd.read_parquet(PROC_DIR / "cluster_assignments.parquet")
    features = pd.read_parquet(PROC_DIR / "feature_matrix.parquet")

    # Drop clinical cols from features to avoid merge conflicts
    clinical_cols = ["cancer_type", "OS_STATUS", "OS_MONTHS",
                     "AJCC_PATHOLOGIC_TUMOR_STAGE", "AGE", "SEX", "SUBTYPE",
                     "DFS_STATUS", "DFS_MONTHS", "DSS_STATUS", "DSS_MONTHS",
                     "PFS_STATUS", "PFS_MONTHS"]
    features = features.drop(columns=[c for c in clinical_cols if c in features.columns],
                             errors="ignore")

    # Merge
    merged = clusters.merge(features, on="patient_id", how="inner")
    print(f"Patients with survival data: {len(merged)}")

    # Drop NaN survival data
    n_before = len(merged)
    merged = merged[merged["OS_STATUS"].notna() & merged["OS_MONTHS"].notna()]
    print(f"After NaN removal: {len(merged)} (removed {n_before - len(merged)})")

    # Convert OS_STATUS to numeric if needed
    if merged["OS_STATUS"].dtype == object:
        merged["OS_STATUS"] = merged["OS_STATUS"].astype(str).str.extract(r"(\d)").astype(float)

    print(f"\nDeceased: {(merged['OS_STATUS'] == 1).sum()}")
    print(f"Living:   {(merged['OS_STATUS'] == 0).sum()}")
    print(f"Median follow-up: {merged['OS_MONTHS'].median():.1f} months")

    # KM curves
    print("\n--- Kaplan-Meier ---")
    plot_km_curves(merged)

    # Cox PH
    cox_summary = cox_ph_analysis(merged)

    print(f"\n{'='*60}")
    print("STAGE 6 COMPLETE")
    print(f"{'='*60}")


if __name__ == "__main__":
    main()
