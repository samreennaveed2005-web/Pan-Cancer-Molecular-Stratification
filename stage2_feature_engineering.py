"""
Stage 2: Feature Engineering & Confounder Correction

Critical step: Two-pass Z-score normalisation to remove cancer-type confound.
  Pass 1: Z-score each feature within each cancer type
  Pass 2: Z-score across the whole cohort

Pre-processing:
  1. Inner-join clinical + mRNA on patient_id
  2. Filter: keep only Primary tumour samples
  3. Convert clinical values to numeric
  4. log2(TPM+1) on mRNA (already RSEM, approximate TPM)
  5. log1p on TMB and CNA burden (right-skewed)
  6. Two-pass Z-score
  7. Select top 2,000 most variable genes by MAD
"""

import warnings
warnings.filterwarnings("ignore", category=RuntimeWarning, message="Mean of empty slice")

import pandas as pd
import numpy as np
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
DATA_DIR = BASE / "data/raw"
PROC_DIR = BASE / "data/processed"
PROC_DIR.mkdir(parents=True, exist_ok=True)


def load_all_data():
    """Load the cached .parquet files from Stage 1."""
    print("Loading Stage 1 outputs...")

    pat = pd.read_parquet(DATA_DIR / "clinical_patient_all.parquet")
    print(f"  Patient clinical: {len(pat)} rows x {len(pat.columns)} cols")

    sam = pd.read_parquet(DATA_DIR / "clinical_sample_all.parquet")
    print(f"  Sample clinical:  {len(sam)} rows x {len(sam.columns)} cols")

    mrna = pd.read_parquet(DATA_DIR / "mrna_all.parquet")
    print(f"  mRNA expression:  {len(mrna)} patients x {len(mrna.columns)-1} genes")

    return pat, sam, mrna


def clean_clinical(df):
    """Convert clinical columns to appropriate numeric types."""
    numeric_cols = [
        "OS_MONTHS", "AGE", "DFS_MONTHS", "DSS_MONTHS", "PFS_MONTHS",
    ]
    for c in numeric_cols:
        if c in df.columns:
            df[c] = pd.to_numeric(df[c], errors="coerce")

    # OS_STATUS: "0:LIVING" -> 0, "1:DECEASED" -> 1
    for status_col in ["OS_STATUS", "DFS_STATUS", "DSS_STATUS", "PFS_STATUS"]:
        if status_col in df.columns:
            df[status_col] = df[status_col].astype(str).str.extract(r"(\d)").astype(float)

    return df


def two_pass_zscore(df, group_col, feature_cols):
    """
    Two-pass Z-score normalisation to remove cancer-type confound.
    Pass 1: within-cancer-type Z-score (removes organ-of-origin mean shift)
    Pass 2: global Z-score (ensures cross-cancer comparability)
    """
    print(f"  Two-pass Z-score on {len(feature_cols)} features grouped by {group_col}...")

    import warnings

    # Pass 1: Z-score within each cancer type
    def within_group_zscore(grp):
        grp = grp.copy()
        vals = grp[feature_cols].values.astype(float)
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", RuntimeWarning)
            mean = np.nanmean(vals, axis=0)
            std = np.nanstd(vals, axis=0)
        std[std < 1e-8] = 1e-8
        z = (vals - mean) / std
        grp[feature_cols] = z
        return grp

    with warnings.catch_warnings():
        warnings.simplefilter("ignore", FutureWarning)
        df = df.groupby(group_col, group_keys=False).apply(within_group_zscore)

    # Pass 2: global Z-score
    vals = df[feature_cols].values.astype(float)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        mean = np.nanmean(vals, axis=0)
        std = np.nanstd(vals, axis=0)
    std[std < 1e-8] = 1e-8
    df[feature_cols] = (vals - mean) / std

    print(f"  After two-pass Z-score: mean={np.nanmean(df[feature_cols].values):.4f}, "
          f"std={np.nanstd(df[feature_cols].values):.4f}")
    return df


def select_top_variable_genes(mrna_wide, n=2000):
    """Select top N genes by Median Absolute Deviation (MAD)."""
    gene_cols = [c for c in mrna_wide.columns if c != "patient_id"]
    gene_values = mrna_wide[gene_cols].values

    mads = np.nanmedian(np.abs(gene_values - np.nanmedian(gene_values, axis=0)), axis=0)
    mad_series = pd.Series(mads, index=gene_cols)

    top_genes = mad_series.nlargest(n).index.tolist()
    print(f"  Top {n} variable genes selected (MAD range: "
          f"{mad_series[top_genes[-1]]:.4f} - {mad_series[top_genes[0]]:.4f})")

    return top_genes


def main():
    print("=" * 60)
    print("STAGE 2: Feature Engineering & Confounder Correction")
    print("=" * 60)

    # 1. Load
    pat, sam, mrna = load_all_data()

    # 2. Merge patient + sample clinical
    print("\nMerging clinical data...")
    clinical = pat.merge(sam, on="patient_id", how="inner", suffixes=("", "_sam"))
    print(f"  After merge: {len(clinical)} patients")

    # 3. Filter: keep only Primary tumours
    if "SAMPLE_TYPE" in clinical.columns:
        n_before = len(clinical)
        clinical = clinical[clinical["SAMPLE_TYPE"].str.lower().str.contains("primary", na=False)]
        print(f"  After filtering Primary tumours: {len(clinical)} (removed {n_before - len(clinical)})")

    # 3b. Filter: tumour purity >= 0.40 (if available)
    if "TUMOR_PURITY" in clinical.columns:
        n_before = len(clinical)
        clinical["TUMOR_PURITY"] = pd.to_numeric(clinical["TUMOR_PURITY"], errors="coerce")
        clinical = clinical[clinical["TUMOR_PURITY"] >= 0.40]
        print(f"  After filtering tumour purity >= 0.40: {len(clinical)} (removed {n_before - len(clinical)})")

    # 4. Clean numeric values
    clinical = clean_clinical(clinical)
    print(f"  Cleaned clinical: {len(clinical)} patients x {len(clinical.columns)} cols")

    # 5. Merge mRNA
    print("\nMerging mRNA expression...")
    merged = clinical.merge(mrna, on="patient_id", how="inner")
    gene_cols = [c for c in mrna.columns if c != "patient_id"]
    print(f"  After mRNA merge: {len(merged)} patients, {len(gene_cols)} genes")

    # 6. Transform mRNA: log2(RSEM + 1)
    print("\nApplying log2(RSEM + 1) to mRNA...")
    merged[gene_cols] = np.log2(merged[gene_cols].values.astype(float) + 1)

    # 7. Transform TMB / CNA: log1p (right-skewed)
    log_transforms = {}
    for col in ["MUTATION_COUNT", "TMB_NONSYNONYMOUS", "FRACTION_GENOME_ALTERED"]:
        if col in merged.columns:
            merged[col] = pd.to_numeric(merged[col], errors="coerce")
            log_transforms[f"{col}_log"] = np.log1p(merged[col].clip(lower=0))
    if log_transforms:
        merged = pd.concat([merged, pd.DataFrame(log_transforms, index=merged.index)], axis=1)
        for col in log_transforms:
            print(f"  {col}: mean={merged[col].mean():.2f}")

    # 8. Two-pass Z-score on mRNA genes
    print("\nApplying two-pass Z-score normalisation...")
    merged = two_pass_zscore(merged, "cancer_type", gene_cols)

    # 9. Select top 2,000 variable genes
    print("\nSelecting top variable genes...")
    top_genes = select_top_variable_genes(merged[["patient_id"] + gene_cols], n=2000)

    # 10. Build final feature matrix
    feature_cols = top_genes
    # Add clinical/genomic features
    extra_features = []
    for c in ["MUTATION_COUNT_log", "TMB_NONSYNONYMOUS_log", "FRACTION_GENOME_ALTERED_log"]:
        if c in merged.columns:
            extra_features.append(c)

    # Normalize extra features too
    if extra_features:
        for c in extra_features:
            vals = merged[c].values.astype(float)
            merged[c] = (vals - np.nanmean(vals)) / (np.nanstd(vals) + 1e-8)
        feature_cols = feature_cols + extra_features
        print(f"  Added {len(extra_features)} genomic features: {extra_features}")

    # 11. Save
    print(f"\nFinal feature matrix: {len(merged)} patients x {len(feature_cols)} features")

    outcome_cols = [
        "patient_id", "cancer_type", "OS_STATUS", "OS_MONTHS",
        "AJCC_PATHOLOGIC_TUMOR_STAGE", "AGE", "SEX", "SUBTYPE",
        "DFS_STATUS", "DFS_MONTHS", "DSS_STATUS", "DSS_MONTHS",
        "PFS_STATUS", "PFS_MONTHS",
    ]
    id_cols = [c for c in outcome_cols if c in merged.columns]
    matrix = merged[id_cols + feature_cols].copy()

    fpath = PROC_DIR / "feature_matrix.parquet"
    matrix.to_parquet(fpath)
    print(f"\nSaved feature matrix to {fpath}")

    # Also save gene list for later reference
    pd.Series(top_genes).to_csv(PROC_DIR / "top_genes.txt", index=False, header=False)
    pd.Series(extra_features).to_csv(PROC_DIR / "genomic_features.txt", index=False, header=False)

    # Summary stats
    print(f"\n{'='*60}")
    print("STAGE 2 COMPLETE")
    print(f"{'='*60}")
    print(f"Patients: {len(matrix)}")
    print(f"mRNA genes: {len(top_genes)}")
    print(f"Genomic features: {len(extra_features)}")
    print(f"Total features: {len(feature_cols)}")
    print(f"\nCancer type distribution:")
    print(matrix["cancer_type"].value_counts().to_string())
    print(f"\nOS_STATUS distribution:")
    print(matrix["OS_STATUS"].value_counts().to_string())


if __name__ == "__main__":
    main()
