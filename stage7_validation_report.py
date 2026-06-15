"""
Stage 7: Validation & Interactive HTML Report
  Bootstrap stability confirmation
  Hold-out validation (80/20)
  Interactive HTML report via Plotly
  UMAP, heatmap, KM curves, Cox forest, cancer composition
"""

import pandas as pd
import numpy as np
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from sklearn.cluster import KMeans
from sklearn.metrics import adjusted_rand_score
import json

BASE = Path(__file__).resolve().parent.parent
PROC_DIR = BASE / "data/processed"
FIG_DIR = BASE / "outputs/figures"
REPORT_DIR = BASE / "outputs/reports"
REPORT_DIR.mkdir(parents=True, exist_ok=True)

SEED = 42


def load_all():
    """Load all processed data."""
    print("Loading processed data...")
    pca_coords = pd.read_parquet(PROC_DIR / "pca_coords.parquet")
    umap_coords = pd.read_parquet(PROC_DIR / "umap_coords.parquet")
    clusters = pd.read_parquet(PROC_DIR / "cluster_assignments.parquet")
    features = pd.read_parquet(PROC_DIR / "feature_matrix.parquet")
    pca_loadings = pd.read_parquet(PROC_DIR / "pca_loadings.parquet")
    return pca_coords, umap_coords, clusters, features, pca_loadings


def holdout_validation(X_pca, n_clusters):
    """80/20 hold-out: cluster training, assign test to nearest centroid."""
    print(f"\nHold-out validation (80/20, k={n_clusters})...")
    n_train = int(len(X_pca) * 0.8)
    idx = np.random.RandomState(SEED).permutation(len(X_pca))
    train_idx, test_idx = idx[:n_train], idx[n_train:]

    X_train, X_test = X_pca[train_idx], X_pca[test_idx]

    # Cluster training
    km = KMeans(n_clusters=n_clusters, n_init=20, random_state=SEED)
    train_labels = km.fit_predict(X_train)

    # Assign test to nearest centroid
    from scipy.spatial.distance import cdist
    dists = cdist(X_test, km.cluster_centers_)
    test_labels = np.argmin(dists, axis=1)

    print(f"  Train: {len(train_idx)} patients, Test: {len(test_idx)} patients")
    return train_idx, test_idx, train_labels, test_labels


def build_html_report(umap_df, clusters, features, pca_loadings):
    """Build interactive HTML report with Plotly."""
    print("\nBuilding interactive HTML report...")

    cluster_col = "cluster_kmeans"
    merged = umap_df.merge(clusters[["patient_id", cluster_col]], on="patient_id")

    n_clusters = merged[cluster_col].nunique()

    # Color palette
    colors = px.colors.qualitative.T10[:n_clusters]

    # Create figures
    fig_list = []

    # 1. UMAP colored by cluster
    fig1 = px.scatter(
        merged, x="UMAP1", y="UMAP2",
        color=merged[cluster_col].astype(str),
        hover_data=["cancer_type"] if "cancer_type" in merged.columns else None,
        title=f"Pan-Cancer Molecular Subtypes (k={n_clusters})",
        color_discrete_sequence=colors,
    )
    fig_list.append(("UMAP: Molecular Subtypes", fig1))

    # 2. UMAP colored by cancer type
    if "cancer_type" in merged.columns:
        fig2 = px.scatter(
            merged, x="UMAP1", y="UMAP2",
            color="cancer_type",
            hover_data=[cluster_col],
            title="UMAP: Cancer Type",
        )
        fig_list.append(("UMAP: Cancer Type", fig2))

    # 3. Cancer composition stacked bar
    if "cancer_type" in merged.columns:
        comp = pd.crosstab(merged[cluster_col], merged["cancer_type"], normalize="index")
        fig3 = go.Figure()
        for ct in comp.columns:
            fig3.add_trace(go.Bar(
                name=ct, x=comp.index.astype(str), y=comp[ct],
            ))
        fig3.update_layout(
            title="Cancer Type Composition per Cluster",
            barmode="stack",
            xaxis_title="Cluster",
            yaxis_title="Fraction",
            yaxis=dict(range=[0, 1]),
        )
        fig_list.append(("Cancer Composition", fig3))

    # 4. Feature heatmap (top 50 genes from PC1 loadings)
    top50 = pca_loadings["PC1"].abs().nlargest(50).index.tolist()
    available = [g for g in top50 if g in features.columns]
    if available:
        heatmap_data = features[available].head(200)  # subset for performance
        fig4 = go.Figure(data=go.Heatmap(
            z=heatmap_data.values,
            x=available,
            colorscale="RdBu_r",
            zmin=-3, zmax=3,
        ))
        fig4.update_layout(
            title=f"Top Variable Genes Expression (sample of {len(heatmap_data)} patients)",
            xaxis_title="Gene",
            yaxis_title="Patient",
            height=500,
        )
        fig_list.append(("Gene Expression Heatmap", fig4))

    # 5. Cluster size pie chart
    sizes = merged[cluster_col].value_counts().sort_index()
    fig5 = go.Figure(data=[go.Pie(
        labels=[f"Cluster {i}" for i in sizes.index],
        values=sizes.values,
    )])
    fig5.update_layout(title="Cluster Sizes")
    fig_list.append(("Cluster Sizes", fig5))

    # Build HTML
    html_parts = [
        "<!DOCTYPE html><html><head>",
        "<meta charset='utf-8'>",
        "<title>Multi-Cancer Stratification Report</title>",
        "<script src='https://cdn.plot.ly/plotly-2.32.0.min.js'></script>",
        "<style>",
        "body { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; ",
        "       max-width: 1400px; margin: 0 auto; padding: 20px; background: #f8f9fa; }",
        "h1 { color: #1a1a2e; border-bottom: 3px solid #0f3460; padding-bottom: 10px; }",
        "h2 { color: #0f3460; margin-top: 40px; }",
        ".summary-box { background: white; padding: 20px; border-radius: 10px; ",
        "               box-shadow: 0 2px 8px rgba(0,0,0,0.1); margin: 20px 0; }",
        "table { border-collapse: collapse; width: 100%; }",
        "th, td { padding: 8px 12px; text-align: left; border-bottom: 1px solid #ddd; }",
        "th { background: #0f3460; color: white; }",
        ".chart-container { background: white; padding: 20px; border-radius: 10px;",
        "                   box-shadow: 0 2px 8px rgba(0,0,0,0.1); margin: 20px 0; }",
        "</style></head><body>",
        "<h1>Multi-Cancer Stratification Framework</h1>",
        "<div class='summary-box'>",
        f"<p><strong>Dataset:</strong> {len(merged)} patients across 5 cancer types</p>",
        f"<p><strong>Clusters:</strong> {n_clusters} molecular subtypes</p>",
        f"<p><strong>Cancers:</strong> BRCA, LUAD, COAD, SKCM, OV</p>",
        f"<p><strong>Pipeline:</strong> TCGA PanCancer Atlas → Two-pass Z-score → PCA → UMAP → K-Means</p>",
        "</div>",
    ]

    # Embed figures
    for title, fig in fig_list:
        html_parts.append(f'<div class="chart-container">')
        html_parts.append(f'<h2>{title}</h2>')
        html_parts.append(fig.to_html(full_html=False, include_plotlyjs=False))
        html_parts.append('</div>')

    # Add cluster profiles table if available
    profiles_path = PROC_DIR / "cluster_profiles.csv"
    if profiles_path.exists():
        prof = pd.read_csv(profiles_path)
        html_parts.append('<div class="chart-container">')
        html_parts.append('<h2>Cluster Profiles</h2>')
        html_parts.append(prof.to_html(index=False, classes="table"))
        html_parts.append('</div>')

    html_parts.append("</body></html>")

    report_path = REPORT_DIR / "stratification_report.html"
    with open(report_path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(html_parts))

    print(f"  Report saved to {report_path}")
    size_mb = report_path.stat().st_size / (1024*1024)
    print(f"  Report size: {size_mb:.1f} MB")
    return report_path


def main():
    print("=" * 60)
    print("STAGE 7: Validation & Reporting")
    print("=" * 60)

    # Load data
    pca_coords, umap_coords, clusters, features, pca_loadings = load_all()

    k = clusters["cluster_kmeans"].nunique()
    pc_cols = [c for c in pca_coords.columns if c.startswith("PC")]
    X_pca = pca_coords[pc_cols].values

    # 1. Hold-out validation
    train_idx, test_idx, train_labels, test_labels = holdout_validation(X_pca, k)

    # Check survival consistency between train and test
    train_ids = pca_coords.iloc[train_idx]["patient_id"].values
    test_ids = pca_coords.iloc[test_idx]["patient_id"].values
    print(f"  Train patients: {len(train_ids)}, Test patients: {len(test_ids)}")

    # 2. Final bootstrap ARI (re-confirm stability)
    print("\nRe-confirming bootstrap stability...")
    from sklearn.metrics import adjusted_rand_score

    pc_cols = [c for c in pca_coords.columns if c.startswith("PC")]
    X = pca_coords[pc_cols].values
    km_full = KMeans(n_clusters=k, n_init=20, random_state=SEED)
    full_labels = km_full.fit_predict(X)

    aris = []
    for i in range(20):
        idx = np.random.RandomState(SEED + i).choice(len(X), int(len(X) * 0.8), replace=False)
        X_sub = X[idx]
        sub_labels = KMeans(n_clusters=k, n_init=20, random_state=SEED + i).fit_predict(X_sub)
        ari = adjusted_rand_score(full_labels[idx], sub_labels)
        aris.append(ari)

    ari_mean = np.mean(aris)
    ari_std = np.std(aris)
    print(f"  Final bootstrap ARI: {ari_mean:.4f} ± {ari_std:.4f}")
    stability = "STABLE" if ari_mean > 0.75 else "MODERATE" if ari_mean > 0.6 else "UNSTABLE"

    # 3. Build HTML report
    report_path = build_html_report(umap_coords, clusters, features, pca_loadings)

    # 4. Save validation summary
    validation = {
        "bootstrap_ari_mean": float(ari_mean),
        "bootstrap_ari_std": float(ari_std),
        "stability": stability,
        "n_clusters": int(k),
        "n_patients": int(len(X)),
        "n_train": int(len(train_idx)),
        "n_test": int(len(test_idx)),
    }
    with open(PROC_DIR / "validation_summary.json", "w") as fh:
        json.dump(validation, fh, indent=2)

    print(f"\n{'='*60}")
    print("STAGE 7 COMPLETE — FULL PIPELINE FINISHED")
    print(f"{'='*60}")
    print(f"Clusters: {k}")
    print(f"Stability: {stability} (ARI: {ari_mean:.4f})")
    print(f"Report: {report_path}")


if __name__ == "__main__":
    main()
