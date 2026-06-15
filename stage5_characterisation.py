"""
Stage 5: Cluster Characterisation
  Per-cluster: median TMB, CNA burden, top PCA loadings, immune score
  Cross-cancer composition: stacked bar per cluster
  Pathway enrichment: MSigDB Hallmarks via gseapy
  Phenotype labelling
"""

import warnings
warnings.filterwarnings("ignore", category=RuntimeWarning, message="Mean of empty slice")

import pandas as pd
import numpy as np
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns

BASE = Path(__file__).resolve().parent.parent
PROC_DIR = BASE / "data/processed"
FIG_DIR = BASE / "outputs/figures"
FIG_DIR.mkdir(parents=True, exist_ok=True)

# Immune gene panels
IMMUNE_HOT = ["CD8A", "GZMA", "PRF1", "IFNG", "PDCD1"]
IMMUNE_COLD = ["CTNNB1", "MYC", "CDK4"]


def immune_score(mrna_df, gene_panel):
    """Average z-score of a gene panel."""
    import warnings
    available = [g for g in gene_panel if g in mrna_df.columns]
    if not available:
        return pd.Series(np.nan, index=mrna_df.index)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        return mrna_df[available].mean(axis=1)


def cluster_profiles(merged, cluster_col="cluster_kmeans"):
    """Compute per-cluster summary statistics."""
    clusters = sorted(merged[cluster_col].unique())

    profiles = []
    for cid in clusters:
        grp = merged[merged[cluster_col] == cid]
        profile = {"cluster": cid, "n_patients": len(grp)}

        # Clinical
        for col in ["AGE", "OS_MONTHS"]:
            if col in grp.columns:
                profile[f"median_{col}"] = grp[col].median()

        # Genomic features
        for col in ["MUTATION_COUNT_log", "TMB_NONSYNONYMOUS_log", "FRACTION_GENOME_ALTERED_log"]:
            if col in grp.columns:
                profile[f"median_{col}"] = grp[col].median()

        # Cancer type composition
        if "cancer_type" in grp.columns:
            comp = grp["cancer_type"].value_counts(normalize=True)
            for ct, frac in comp.items():
                profile[f"frac_{ct}"] = frac
            profile["dominant_cancer"] = comp.index[0]
            profile["n_cancer_types"] = len(comp)

        # Immune scores
        for label, score_col in [("immune_hot", "immune_hot_score"),
                                  ("immune_cold", "immune_cold_score")]:
            if score_col in grp.columns:
                profile[f"median_{label}"] = grp[score_col].median()

        profiles.append(profile)

    return pd.DataFrame(profiles)


def plot_cancer_composition(merged, cluster_col="cluster_kmeans", fpath=None):
    """Stacked bar chart of cancer type per cluster."""
    ct = pd.crosstab(merged[cluster_col], merged["cancer_type"], normalize="index")
    colors = plt.cm.Set2(np.linspace(0, 1, len(ct.columns)))

    fig, ax = plt.subplots(figsize=(12, 6))
    ct.plot(kind="bar", stacked=True, ax=ax, color=colors)
    ax.set_xlabel("Cluster")
    ax.set_ylabel("Fraction of patients")
    ax.set_title("Cancer Type Composition per Cluster")
    ax.legend(title="Cancer Type", bbox_to_anchor=(1.02, 1), loc="upper left")
    ax.axhline(0.9, color="red", linestyle="--", alpha=0.5, label="90% single-cancer threshold")
    ax.set_ylim(0, 1)

    plt.tight_layout()
    path = fpath or (FIG_DIR / "cancer_composition.png")
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    print(f"  Cancer composition plot saved to {path}")


def run_pathway_enrichment(pca_loadings, n_top=200, fpath=None):
    """Top PCA loading genes enriched against MSigDB Hallmarks."""
    try:
        import gseapy as gp
    except ImportError:
        print("  gseapy not installed; skipping pathway enrichment.")
        return None

    # Get top loading genes from PC1 (most dominant axis)
    pc1 = pca_loadings["PC1"].abs().nlargest(n_top)
    top_genes = pc1.index.tolist()

    print(f"  Running enrichment on {len(top_genes)} top PC1 genes...")
    try:
        enr = gp.enrichr(
            gene_list=top_genes,
            gene_sets="MSigDB_Hallmark_2020",
            outdir=None,
            verbose=False,
        )
        results = enr.results
        print(f"  Top 5 enriched pathways:")
        for _, row in results.head(5).iterrows():
            print(f"    {row['Term']:45s} p={row['Adjusted P-value']:.2e}")

        path = fpath or (FIG_DIR / "pathway_enrichment.csv")
        results.to_csv(path, index=False)
        print(f"  Pathway results saved to {path}")
        return results
    except Exception as e:
        print(f"  Enrichment error: {e}")
        return None


def main():
    print("=" * 60)
    print("STAGE 5: Cluster Characterisation")
    print("=" * 60)

    # Load
    clusters = pd.read_parquet(PROC_DIR / "cluster_assignments.parquet")
    feature_matrix = pd.read_parquet(PROC_DIR / "feature_matrix.parquet")
    pca_loadings = pd.read_parquet(PROC_DIR / "pca_loadings.parquet")

    # Merge clusters with features (avoid duplicate cancer_type)
    id_cols = ["patient_id", "cancer_type", "cluster_kmeans", "cluster_hdbscan"]
    id_cols = [c for c in id_cols if c in clusters.columns]

    # drop clinical cols from feature_matrix to avoid merge conflicts
    drop_cols = [c for c in ["cancer_type", "OS_STATUS", "OS_MONTHS",
                   "AJCC_PATHOLOGIC_TUMOR_STAGE", "AGE", "SEX", "SUBTYPE",
                   "DFS_STATUS", "DFS_MONTHS", "DSS_STATUS", "DSS_MONTHS",
                   "PFS_STATUS", "PFS_MONTHS"] if c in feature_matrix.columns]
    feature_matrix = feature_matrix.drop(columns=drop_cols, errors="ignore")

    merged = clusters[id_cols].merge(feature_matrix, on="patient_id", how="inner")
    print(f"Merged: {len(merged)} patients")

    # Compute immune scores from mRNA features
    print("\nComputing immune scores...")
    merged["immune_hot_score"] = immune_score(merged, IMMUNE_HOT)
    merged["immune_cold_score"] = immune_score(merged, IMMUNE_COLD)
    print(f"  Immune-hot genes: {[g for g in IMMUNE_HOT if g in merged.columns]}")
    print(f"  Immune-cold genes: {[g for g in IMMUNE_COLD if g in merged.columns]}")

    # Per-cluster profiles
    print("\n--- Cluster Profiles ---")
    profiles = cluster_profiles(merged)
    print(profiles.to_string(index=False))
    profiles.to_csv(PROC_DIR / "cluster_profiles.csv", index=False)

    # Cancer composition plot
    print("\n--- Cancer Composition ---")
    plot_cancer_composition(merged)

    # Pathway enrichment
    print("\n--- Pathway Enrichment ---")
    run_pathway_enrichment(pca_loadings)

    # Also enrich for each cluster's top discriminating genes (vs rest)
    print("\n--- Per-Cluster Differential Genes ---")
    cluster_discriminators = {}
    gene_cols = [c for c in merged.columns
                 if c in pca_loadings.index]

    for cid in sorted(merged["cluster_kmeans"].unique()):
        in_cluster = merged[merged["cluster_kmeans"] == cid]
        out_cluster = merged[merged["cluster_kmeans"] != cid]

        import warnings
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", RuntimeWarning)
            in_mean = in_cluster[gene_cols].mean()
            out_mean = out_cluster[gene_cols].mean()
        diff = (in_mean - out_mean).nlargest(25)
        cluster_discriminators[cid] = diff.index.tolist()
        print(f"  Cluster {cid}: top genes = {', '.join(diff.index[:5])}")

    import json
    with open(PROC_DIR / "cluster_discriminator_genes.json", "w") as fh:
        json.dump({str(k): v for k, v in cluster_discriminators.items()}, fh, indent=2)

    print(f"\n{'='*60}")
    print("STAGE 5 COMPLETE")
    print(f"{'='*60}")


if __name__ == "__main__":
    main()
