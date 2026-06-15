"""
Stage 3: Dimensionality Reduction
  - PCA: retain components explaining 80% variance
  - UMAP: 2D embedding on PCA output (visualisation only)
  - Scree plot
"""

import pandas as pd
import numpy as np
from pathlib import Path
from sklearn.decomposition import PCA
from sklearn.preprocessing import StandardScaler
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

BASE = Path(__file__).resolve().parent.parent
PROC_DIR = BASE / "data/processed"
OUT_DIR = BASE / "outputs"
FIG_DIR = OUT_DIR / "figures"
FIG_DIR.mkdir(parents=True, exist_ok=True)

SEED = 42


def scree_plot(pca, threshold=0.80, fpath=None):
    """Plot cumulative explained variance vs. number of components."""
    cumsum = np.cumsum(pca.explained_variance_ratio_)
    n_80 = np.searchsorted(cumsum, threshold) + 1

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))

    # Scree
    ax1.plot(range(1, len(cumsum) + 1), pca.explained_variance_ratio_, linewidth=0.8)
    ax1.set_xlabel("PC")
    ax1.set_ylabel("Explained variance ratio")
    ax1.set_title("Scree Plot")
    ax1.axvline(n_80, color="red", linestyle="--", alpha=0.7, label=f"80% at PC{n_80}")
    ax1.legend()

    # Cumulative
    ax2.plot(range(1, len(cumsum) + 1), cumsum, linewidth=1.2)
    ax2.axhline(threshold, color="red", linestyle="--", alpha=0.7)
    ax2.axvline(n_80, color="red", linestyle="--", alpha=0.7)
    ax2.set_xlabel("Number of PCs")
    ax2.set_ylabel("Cumulative explained variance")
    ax2.set_title(f"Cumulative Variance (80% at PC{n_80})")

    plt.tight_layout()
    path = fpath or (FIG_DIR / "scree_plot.png")
    fig.savefig(path, dpi=150)
    plt.close(fig)
    print(f"  Scree plot saved to {path}")
    return n_80


def main():
    print("=" * 60)
    print("STAGE 3: Dimensionality Reduction (PCA + UMAP)")
    print("=" * 60)

    # Load feature matrix
    fpath = PROC_DIR / "feature_matrix.parquet"
    if not fpath.exists():
        print("Feature matrix not found. Run Stage 2 first.")
        return

    print(f"Loading {fpath}...")
    df = pd.read_parquet(fpath)
    id_cols = ["patient_id", "cancer_type", "OS_STATUS", "OS_MONTHS",
               "AJCC_PATHOLOGIC_TUMOR_STAGE", "AGE", "SEX", "SUBTYPE",
               "DFS_STATUS", "DFS_MONTHS", "DSS_STATUS", "DSS_MONTHS",
               "PFS_STATUS", "PFS_MONTHS"]
    id_cols = [c for c in id_cols if c in df.columns]
    feature_cols = [c for c in df.columns if c not in id_cols]

    X = df[feature_cols].values.astype(float)
    # Impute NaN with column mean
    col_means = np.nanmean(X, axis=0)
    nan_mask = np.isnan(X)
    X[nan_mask] = np.take(col_means, np.where(nan_mask)[1])

    print(f"Data matrix: {X.shape[0]} patients x {X.shape[1]} features")
    print(f"NaN fraction before imputation: {nan_mask.mean():.4f}")

    # --- PCA ---
    print("\nRunning PCA (all components)...")
    pca = PCA(random_state=SEED)
    X_pca = pca.fit_transform(X)
    print(f"Total PCs: {pca.n_components_}")

    # Find k for 80% variance
    cumsum = np.cumsum(pca.explained_variance_ratio_)
    n_80 = int(np.searchsorted(cumsum, 0.80) + 1)
    n_80 = min(n_80, 100)  # cap at 100
    print(f"PCs for 80% variance: {n_80} (cumulative: {cumsum[n_80-1]:.3f})")

    # Scree plot
    scree_plot(pca, threshold=0.80)

    # Select first n_80 PCs
    X_pca_80 = X_pca[:, :n_80]
    print(f"Reduced matrix: {X_pca_80.shape}")

    # Save PCA coordinates
    pca_coords = pd.DataFrame(
        X_pca_80, columns=[f"PC{i+1}" for i in range(n_80)],
        index=df.index
    )
    for col in id_cols:
        pca_coords[col] = df[col].values
    pca_coords.to_parquet(PROC_DIR / "pca_coords.parquet")
    print(f"PCA coordinates saved to pca_coords.parquet")

    # Save PCA model info for interpretability
    pc_loadings = pd.DataFrame(
        pca.components_[:n_80].T,
        index=feature_cols,
        columns=[f"PC{i+1}" for i in range(n_80)]
    )
    pc_loadings.to_parquet(PROC_DIR / "pca_loadings.parquet")
    print(f"PCA loadings saved: {pc_loadings.shape}")

    # --- UMAP (visualisation only) ---
    print("\nRunning UMAP for 2D visualisation...")
    from umap import UMAP
    umap = UMAP(n_components=2, random_state=SEED, n_jobs=1, verbose=True)
    X_umap = umap.fit_transform(X_pca_80)

    umap_df = pd.DataFrame({
        "UMAP1": X_umap[:, 0],
        "UMAP2": X_umap[:, 1],
    })
    for col in id_cols:
        umap_df[col] = df[col].values
    umap_df.to_parquet(PROC_DIR / "umap_coords.parquet")
    print(f"UMAP coordinates saved to umap_coords.parquet")

    print(f"\n{'='*60}")
    print("STAGE 3 COMPLETE")
    print(f"{'='*60}")
    print(f"PCA: {n_80} components (80% variance)")
    print(f"UMAP: 2D embedding saved")


if __name__ == "__main__":
    main()
