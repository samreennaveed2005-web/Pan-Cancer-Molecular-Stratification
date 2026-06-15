"""
Stage 4: Unsupervised Clustering
  K-Means: optimal k via silhouette + Calinski-Harabasz (k=2-15)
  HDBSCAN: density-based clustering (identifies outliers)
  Bootstrap stability: 20 iterations, 80% subsampling, ARI check
"""

import warnings
warnings.filterwarnings("ignore", category=RuntimeWarning, message="Mean of empty slice")

import pandas as pd
import numpy as np
from pathlib import Path
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score, calinski_harabasz_score, adjusted_rand_score
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

BASE = Path(__file__).resolve().parent.parent
PROC_DIR = BASE / "data/processed"
FIG_DIR = BASE / "outputs/figures"
FIG_DIR.mkdir(parents=True, exist_ok=True)

SEED = 42


def optimal_k_selection(X, k_range=range(2, 16)):
    """Plot silhouette and CH index to find optimal k."""
    sil_scores = []
    ch_scores = []

    for k in k_range:
        km = KMeans(n_clusters=k, n_init=20, random_state=SEED)
        labels = km.fit_predict(X)
        sil = silhouette_score(X, labels, sample_size=min(5000, len(X)))
        import warnings
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", RuntimeWarning)
            ch = calinski_harabasz_score(X, labels)
        sil_scores.append(sil)
        ch_scores.append(ch)
        print(f"  k={k:2d}: silhouette={sil:.4f}, CH={ch:.1f}")

    # Plot
    fig, ax1 = plt.subplots(figsize=(10, 5))
    k_list = list(k_range)
    ax1.plot(k_list, sil_scores, "b-o", linewidth=2, label="Silhouette Score")
    ax1.set_xlabel("k (number of clusters)")
    ax1.set_ylabel("Silhouette Score", color="blue")
    ax1.tick_params(axis="y", labelcolor="blue")

    ax2 = ax1.twinx()
    ax2.plot(k_list, ch_scores, "r-s", linewidth=2, label="Calinski-Harabasz")
    ax2.set_ylabel("Calinski-Harabasz Index", color="red")
    ax2.tick_params(axis="y", labelcolor="red")

    lines1, labels1 = ax1.get_legend_handles_labels()
    lines2, labels2 = ax2.get_legend_handles_labels()
    ax1.legend(lines1 + lines2, labels1 + labels2, loc="best")

    plt.title("K-Means: Optimal k Selection")
    plt.tight_layout()
    fig.savefig(FIG_DIR / "k_selection.png", dpi=150)
    plt.close(fig)
    print(f"  -> Saved k_selection.png")

    best_k = k_list[np.argmax(sil_scores)]
    print(f"  Optimal k (max silhouette): {best_k}")

    return best_k, sil_scores, ch_scores


def bootstrap_stability(X, k, n_iter=20, subsample=0.8):
    """Bootstrap cluster stability: ARI of subsampled vs full clustering."""
    print(f"\nBootstrap stability (k={k}, {n_iter} iterations, {subsample:.0%} subsample)...")

    n_samples = len(X)
    n_subsample = int(n_samples * subsample)

    # Full clustering
    full_km = KMeans(n_clusters=k, n_init=20, random_state=SEED)
    full_labels = full_km.fit_predict(X)

    aris = []
    for i in range(n_iter):
        idx = np.random.RandomState(SEED + i).choice(n_samples, n_subsample, replace=False)
        X_sub = X[idx]
        sub_km = KMeans(n_clusters=k, n_init=20, random_state=SEED + i)
        sub_labels = sub_km.fit_predict(X_sub)

        # Align labels to full using Hungarian / greedy matching
        ari = adjusted_rand_score(full_labels[idx], sub_labels)
        aris.append(ari)

    ari_mean = np.mean(aris)
    ari_std = np.std(aris)
    print(f"  Bootstrap ARI: {ari_mean:.4f} ± {ari_std:.4f}")
    print(f"  Stability: {'GOOD' if ari_mean > 0.75 else 'MARGINAL' if ari_mean > 0.6 else 'POOR'}")

    return ari_mean, ari_std


def run_hdbscan(X):
    """Density-based clustering to identify noise points."""
    print("\nRunning HDBSCAN...")
    import warnings
    import hdbscan
    # HDBSCAN struggles in high dimensions; use first 20 PCs for density estimation
    X_hdb = X[:, :min(20, X.shape[1])]
    clusterer = hdbscan.HDBSCAN(min_cluster_size=50, min_samples=10, metric="euclidean")
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        labels = clusterer.fit_predict(X_hdb)
    n_clusters = len(set(labels)) - (1 if -1 in labels else 0)
    n_noise = (labels == -1).sum()
    print(f"  HDBSCAN clusters: {n_clusters}, noise points: {n_noise} ({n_noise/len(X):.1%})")

    return labels


def main():
    print("=" * 60)
    print("STAGE 4: Unsupervised Clustering")
    print("=" * 60)

    # Load PCA coordinates (cluster on PCA, not UMAP)
    fpath = PROC_DIR / "pca_coords.parquet"
    if not fpath.exists():
        print("PCA coordinates not found. Run Stage 3 first.")
        return

    pca_df = pd.read_parquet(fpath)
    pc_cols = [c for c in pca_df.columns if c.startswith("PC")]
    X = pca_df[pc_cols].values

    print(f"Clustering on: {X.shape[0]} patients x {X.shape[1]} PCs")

    # 1. K-Means: optimal k
    print("\n--- K-Means ---")
    best_k, sil_scores, ch_scores = optimal_k_selection(X)

    # 2. Bootstrap stability
    ari_mean, ari_std = bootstrap_stability(X, best_k)

    # If stability poor, try k-1 or k+1
    if ari_mean < 0.6:
        print("  Stability poor, trying alternate k values...")
        for alt_k in [best_k - 1, best_k + 1]:
            if alt_k >= 2:
                ari_alt, _ = bootstrap_stability(X, alt_k, n_iter=10)
                if ari_alt > ari_mean:
                    print(f"  Switching to k={alt_k} (ARI={ari_alt:.4f} > {ari_mean:.4f})")
                    best_k = alt_k
                    ari_mean = ari_alt

    # 3. Final K-Means clustering
    print(f"\nFinal K-Means clustering with k={best_k}...")
    final_km = KMeans(n_clusters=best_k, n_init=20, random_state=SEED)
    cluster_labels = final_km.fit_predict(X)

    # 4. HDBSCAN
    hdbscan_labels = run_hdbscan(X)

    # 5. Save cluster assignments
    results = pca_df.copy()
    results["cluster_kmeans"] = cluster_labels
    results["cluster_hdbscan"] = hdbscan_labels

    out_path = PROC_DIR / "cluster_assignments.parquet"
    results.to_parquet(out_path)
    print(f"\nCluster assignments saved to {out_path}")

    # Save metadata
    meta = {
        "optimal_k": best_k,
        "bootstrap_ari_mean": ari_mean,
        "bootstrap_ari_std": ari_std,
        "silhouette_scores": dict(zip(range(2, 16), sil_scores)),
        "ch_scores": dict(zip(range(2, 16), ch_scores)),
    }
    import json
    with open(PROC_DIR / "clustering_meta.json", "w") as fh:
        json.dump(meta, fh, indent=2, default=str)

    print(f"\n{'='*60}")
    print("STAGE 4 COMPLETE")
    print(f"{'='*60}")
    print(f"Optimal k: {best_k}")
    print(f"Bootstrap ARI: {ari_mean:.4f} ± {ari_std:.4f}")


if __name__ == "__main__":
    main()
