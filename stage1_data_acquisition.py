"""
Stage 1: Data Acquisition from cBioPortal TCGA PanCancer Atlas
Cancers: BRCA, LUAD, COAD, SKCM, OV (5 cancers, ~3,277 samples)

Data streams:
  - PATIENT clinical: OS_STATUS, OS_MONTHS, AJCC_PATHOLOGIC_TUMOR_STAGE, AGE
  - SAMPLE clinical: MUTATION_COUNT, TMB_NONSYNONYMOUS, FRACTION_GENOME_ALTERED
  - mRNA expression: RSEM via POST molecular-data/fetch

API: cBioPortal REST API v2 (base: https://www.cbioportal.org/api)
Cache: data/raw/*.parquet
"""

import requests
import pandas as pd
import numpy as np
import time
from pathlib import Path

BASE_URL = "https://www.cbioportal.org/api"
BASE = Path(__file__).resolve().parent.parent
DATA_DIR = BASE / "data/raw"
DATA_DIR.mkdir(parents=True, exist_ok=True)

CANCERS = {
    "BRCA": "brca_tcga_pan_can_atlas_2018",
    "LUAD": "luad_tcga_pan_can_atlas_2018",
    "COAD": "coadread_tcga_pan_can_atlas_2018",
    "SKCM": "skcm_tcga_pan_can_atlas_2018",
    "OV":   "ov_tcga_pan_can_atlas_2018",
}

PATIENT_COLS = [
    "OS_STATUS", "OS_MONTHS", "AJCC_PATHOLOGIC_TUMOR_STAGE",
    "AGE", "DFS_STATUS", "DFS_MONTHS", "DSS_STATUS", "DSS_MONTHS",
    "PFS_STATUS", "PFS_MONTHS", "SEX", "SUBTYPE",
]
SAMPLE_COLS = [
    "MUTATION_COUNT", "TMB_NONSYNONYMOUS", "FRACTION_GENOME_ALTERED",
    "ANEUPLOIDY_SCORE", "MSI_SCORE_MANTIS", "MSI_SENSOR_SCORE",
    "SAMPLE_TYPE",
]

session = requests.Session()
session.headers.update({"User-Agent": "MultiCancerStratification/1.0"})


def api_get(endpoint, params=None, max_retries=5):
    """GET with rate limiting and retry."""
    p = params or {}
    p.setdefault("pageSize", 100000)
    for attempt in range(max_retries):
        try:
            time.sleep(0.25)
            resp = session.get(f"{BASE_URL}{endpoint}", params=p, timeout=180)
            resp.raise_for_status()
            return resp.json()
        except requests.ConnectionError as e:
            wait = 2 ** attempt
            print(f"      Retry {attempt+1}/{max_retries} in {wait}s: {str(e)[:80]}")
            time.sleep(wait)
    raise RuntimeError(f"Failed: {endpoint}")


def api_post(endpoint, body, max_retries=5):
    """POST with rate limiting and retry."""
    for attempt in range(max_retries):
        try:
            time.sleep(0.25)
            resp = session.post(f"{BASE_URL}{endpoint}", json=body, timeout=300)
            resp.raise_for_status()
            return resp.json()
        except requests.ConnectionError as e:
            wait = 2 ** attempt
            print(f"      Retry {attempt+1}/{max_retries} in {wait}s: {str(e)[:80]}")
            time.sleep(wait)
    raise RuntimeError(f"Failed: {endpoint}")


def fetch_clinical_wide(study_id, clinical_type, keep_cols):
    """Fetch clinical data and pivot to wide format."""
    print(f"    Fetching {clinical_type} clinical data...")
    data = api_get(f"/studies/{study_id}/clinical-data",
                   {"clinicalDataType": clinical_type})
    records = []
    for item in data:
        aid = item["clinicalAttributeId"]
        if aid in keep_cols:
            records.append({
                "patient_id": item["patientId"],
                "attribute": aid,
                "value": item["value"],
            })
    if not records:
        return pd.DataFrame()
    df = pd.DataFrame(records)
    wide = df.pivot_table(
        index="patient_id", columns="attribute",
        values="value", aggfunc="first"
    ).reset_index()
    wide.columns.name = None
    return wide


def fetch_protein_coding_genes():
    """Fetch all protein-coding gene IDs from cBioPortal."""
    print("    Fetching protein-coding gene list...")
    genes = []
    page = 0
    while True:
        data = api_get("/genes", {"pageSize": 2000, "pageNumber": page})
        if not data:
            break
        for g in data:
            if g.get("type") == "protein-coding":
                genes.append({
                    "entrez_gene_id": g["entrezGeneId"],
                    "gene_symbol": g["hugoGeneSymbol"],
                })
        if len(data) < 2000:
            break
        page += 1
        print(f"      Page {page}: {len(genes)} protein-coding genes...")

    gene_df = pd.DataFrame(genes)
    gene_df = gene_df.drop_duplicates(subset="entrez_gene_id").reset_index(drop=True)
    print(f"    Total protein-coding genes: {len(gene_df)}")
    return gene_df


def fetch_mrna_expression(study_id, cancer, gene_df):
    """
    Fetch mRNA RSEM expression using POST molecular-data/fetch.
    gene_df: DataFrame with entrez_gene_id and gene_symbol columns.
    """
    profile_id = f"{study_id}_rna_seq_v2_mrna"
    fpath = DATA_DIR / f"mrna_{cancer}.parquet"

    if fpath.exists():
        print(f"    mRNA cache exists: {fpath.name} ({fpath.stat().st_size//1024//1024}MB)")
        return pd.read_parquet(fpath)

    # Sample mapping
    samples = api_get(f"/studies/{study_id}/samples")
    sample_ids = [s["sampleId"] for s in samples]
    patient_by_sample = {s["sampleId"]: s["patientId"] for s in samples}
    print(f"    Samples: {len(sample_ids)}")

    # Batch fetch genes (100 genes per request)
    gene_ids = gene_df["entrez_gene_id"].tolist()
    batch_size = 100
    n_batches = (len(gene_ids) + batch_size - 1) // batch_size
    print(f"    Fetching {len(gene_ids)} genes in {n_batches} batches...")

    records = []
    empty_batches = 0
    max_empty = 20

    for batch_idx in range(n_batches):
        start = batch_idx * batch_size
        end = min(start + batch_size, len(gene_ids))
        batch_entrez = gene_ids[start:end]

        try:
            data = api_post(
                f"/molecular-profiles/{profile_id}/molecular-data/fetch",
                {
                    "sampleIds": sample_ids,
                    "entrezGeneIds": batch_entrez,
                },
            )
            if not data:
                empty_batches += 1
                if empty_batches > max_empty:
                    print(f"      {empty_batches} empty batches, likely done.")
                    break
            else:
                empty_batches = 0
                for d in data:
                    records.append({
                        "patient_id": patient_by_sample.get(d["sampleId"], d["patientId"]),
                        "entrez_gene_id": d["entrezGeneId"],
                        "value": float(d["value"]) if d["value"] not in ("NA", None, "NaN") else np.nan,
                    })
        except Exception as e:
            print(f"      Error batch {batch_idx+1}: {str(e)[:100]}")

        pct = (batch_idx + 1) / n_batches * 100
        if (batch_idx + 1) % 50 == 0:
            print(f"      {batch_idx+1}/{n_batches} ({pct:.0f}%): {len(records):,} records")

    if not records:
        print("    WARNING: No mRNA data retrieved!")
        return pd.DataFrame()

    expr_df = pd.DataFrame(records)
    symbol_map = dict(zip(gene_df["entrez_gene_id"], gene_df["gene_symbol"]))
    expr_df["gene_symbol"] = expr_df["entrez_gene_id"].map(symbol_map)

    # Pivot: patients x genes
    expr_wide = expr_df.pivot_table(
        index="patient_id", columns="gene_symbol",
        values="value", aggfunc="mean"
    )
    expr_wide.columns.name = None
    expr_wide = expr_wide.reset_index()

    expr_wide.to_parquet(fpath)
    n_genes = len(expr_wide.columns) - 1
    size_mb = fpath.stat().st_size / (1024 * 1024)
    print(f"    -> Saved {len(expr_wide)} patients x {n_genes} genes ({size_mb:.1f}MB)")
    return expr_wide


def main():
    print("=" * 60)
    print("STAGE 1: Data Acquisition — cBioPortal TCGA PanCancer Atlas")
    print(f"Cancers: {list(CANCERS.keys())}")
    print("=" * 60)

    # Get gene list once (shared across cancers)
    print("\nFetching gene reference...")
    gene_df = fetch_protein_coding_genes()

    all_pat = []
    all_mrna = []

    for cancer, study_id in CANCERS.items():
        print(f"\n{'='*40}")
        print(f"  {cancer} ({study_id})")
        print(f"{'='*40}")

        # 1. Patient clinical
        pat = fetch_clinical_wide(study_id, "PATIENT", set(PATIENT_COLS))
        pat["cancer_type"] = cancer
        f = DATA_DIR / f"clinical_patient_{cancer}.parquet"
        pat.to_parquet(f)
        all_pat.append(pat)
        print(f"    -> {len(pat)} patients -> {f.name}")

        # 2. SAMPLE clinical (has TMB, CNA)
        sam = fetch_clinical_wide(study_id, "SAMPLE", set(SAMPLE_COLS))
        f = DATA_DIR / f"clinical_sample_{cancer}.parquet"
        sam.to_parquet(f)
        print(f"    -> {len(sam)} samples -> {f.name}")

        # 3. mRNA expression
        try:
            mrna = fetch_mrna_expression(study_id, cancer, gene_df)
            if not mrna.empty:
                all_mrna.append(mrna)
        except Exception as e:
            print(f"    mRNA ERROR: {e}")

    # --- Combine ---
    print(f"\n{'='*60}")
    print("COMBINING ALL CANCERS...")
    print(f"{'='*60}")

    combined = pd.concat(all_pat, ignore_index=True)
    combined.to_parquet(DATA_DIR / "clinical_patient_all.parquet")
    print(f"Patient clinical: {len(combined)} rows")

    if all_mrna:
        combined = pd.concat(all_mrna, ignore_index=False)
        combined = combined.groupby("patient_id").mean().reset_index()
        combined.to_parquet(DATA_DIR / "mrna_all.parquet")
        n = len(combined.columns) - 1
        print(f"mRNA: {len(combined)} patients x {n} genes")

    # Also read sample clinical files and combine
    all_sam = []
    for cancer in CANCERS:
        f = DATA_DIR / f"clinical_sample_{cancer}.parquet"
        if f.exists():
            all_sam.append(pd.read_parquet(f))
    if all_sam:
        combined_sam = pd.concat(all_sam, ignore_index=True)
        combined_sam.to_parquet(DATA_DIR / "clinical_sample_all.parquet")
        print(f"Sample clinical: {len(combined_sam)} rows")

    print(f"\n{'='*60}")
    print("STAGE 1 COMPLETE")
    print(f"{'='*60}")
    for f in sorted(DATA_DIR.glob("*.parquet")):
        mb = f.stat().st_size / (1024*1024)
        print(f"  {f.name:45s} {mb:.1f} MB")


if __name__ == "__main__":
    main()
