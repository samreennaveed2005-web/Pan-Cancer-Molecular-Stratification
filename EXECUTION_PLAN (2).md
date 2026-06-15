
# Multi-Cancer Stratification Framework
## Cross-Organ Molecular Subtyping via cBioPortal TCGA Pan-Cancer Atlas
### Execution Plan — May 2026

---

## 1. Project Objective

Identify **cross-organ molecular subtypes** by integrating clinical outcomes with genomic features from TCGA Pan-Cancer Atlas. The central shift: from **organ of origin → biological driver** — grouping patients by shared therapeutic vulnerabilities regardless of primary tumour site.

---

## 2. Cancer Types (5 Cancers)

| # | Cancer Type | Abbrev | TCGA Study |
|---|------------|--------|-------------|
| 1 | Breast Invasive Carcinoma | BRCA | TCGA PanCancer Atlas |
| 2 | Lung Adenocarcinoma | LUAD | TCGA PanCancer Atlas |
| 3 | Colon Adenocarcinoma | COAD | TCGA PanCancer Atlas |
| 4 | Skin Cutaneous Melanoma | SKCM | TCGA PanCancer Atlas |
| 5 | Ovarian Serous Cystadenocarcinoma | OV | TCGA PanCancer Atlas |

---

## 3. Pipeline Architecture (7 Stages)

### Stage 1 — Data Acquisition
- **Source:** cBioPortal REST API (`study_id: pan_tcga_2018`)
- **Data Streams:**
  - Clinical metadata (OS status, OS months, AJCC stage, tumour purity)
  - Genomic features (TMB, CNA burden, mRNA expression top 2000 variable genes)
- **Output:** Cached `.parquet` files in `data/raw/`

### Stage 2 — Feature Engineering
- **Critical Step:** Two-pass Z-score normalisation to remove cancer-type confound
  - Pass 1: Z-score within each cancer type
  - Pass 2: Z-score across whole cohort
- Inner-join all data on patient_id
- Filter: tumour purity ≥ 0.4
- Transform: log2(TPM+1) for mRNA, log1p for TMB/CNA
- Final matrix: ~patients × 2003 features

### Stage 3 — Dimensionality Reduction
- PCA retaining components for 80% variance (~30-60 PCs)
- UMAP on PCA output (2D, visualisation only — never cluster on UMAP)
- Scree plot for component selection

### Stage 4 — Unsupervised Clustering
- K-Means (k=2-15, select via silhouette + Calinski-Harabasz)
- HDBSCAN (density-based, identifies outliers)
- Bootstrap stability: 20 iterations, 80% subsampling, ARI > 0.75

### Stage 5 — Cluster Characterisation
- Per-cluster: median TMB/CNA, top PCA loadings, immune score
- Immune scoring: CD8A, GZMA, PRF1, IFNG, PDCD1 (hot) / CTNNB1, MYC, CDK4 (cold)
- Cross-cancer composition check: stacked bar per cluster
- Pathway enrichment: MSigDB Hallmarks via gseapy

### Stage 6 — Survival Analysis
- Kaplan-Meier curves stratified by cluster (log-rank test)
- Cox PH model with confounders: cluster + cancer_type + stage + age
- Target: HR > 1.5 or < 0.67 with p < 0.05 after adjustment

### Stage 7 — Validation & Reporting
- Bootstrap ARI stability check
- Hold-out validation (80/20 split)
- Cross-reference against published pan-cancer signatures
- Interactive HTML report via Plotly with all figures

---

## 4. Key Risks & Mitigations

| Risk | Mitigation |
|------|-----------|
| Cancer-type confounding | Two-pass Z-score; cancer_type in Cox covariate |
| Clustering instability | Bootstrap ARI > 0.75; fixed random seeds; n_init=20 |
| Survival confounders | Cox PH with stage, age, cancer_type covariates |
| High-k overfitting | Cap k ≤ 10; require biological label per cluster |
| cBioPortal rate limits | sleep(0.5) between calls; cache all raw data |

---

## 5. Toolstack

| Library | Purpose |
|---------|---------|
| requests, pandas, numpy | Data pull, wrangling, numerics |
| scikit-learn | PCA, K-Means, silhouette metrics |
| umap-learn | 2D visualisation embedding |
| hdbscan | Density-based clustering |
| lifelines | Kaplan-Meier + Cox PH |
| gseapy | Gene-set enrichment (MSigDB) |
| plotly, matplotlib | Interactive + static plots |

---

## 6. Expected Timeline

| Week | Focus | Deliverable |
|------|-------|-------------|
| 1 | Data acquisition | Cached .parquet files |
| 2 | Feature engineering | Normalised, confounder-corrected matrix |
| 3 | PCA + clustering | Stable cluster labels + silhouette plot |
| 4 | Characterisation + survival | KM curves + Cox forest plot |
| 5 | Validation + reporting | HTML report with all visualisations |

---

## 7. Deliverables

1. UMAP plot coloured by cluster and cancer type
2. Feature heatmap (top 50 genes per cluster)
3. Kaplan-Meier curves with log-rank p-values
4. Cox forest plot with confidence intervals
5. Cluster composition stacked bar
6. Pathway enrichment table per cluster
7. Interactive HTML report (all figures bundled)

---

## 8. Execution Log

| Date | Stage | Status | Notes |
|------|-------|--------|-------|
| 2026-05-06 | Plan | Completed | Plan document created |
| 2026-05-06 | Stage 1 | Completed | 3,209 patients, 3,271 samples, 2,925 mRNA (18,484 genes), 372MB cached |
| 2026-05-06 | Stage 2 | Completed | 2,561 patients x 2,003 features, two-pass Z-score (mean=0.000, std=0.999) |
| 2026-05-06 | Stage 3 | Completed | 100 PCs retained, UMAP 2D embedding saved |
| 2026-05-06 | Stage 4 | Completed | Optimal k=2, bootstrap ARI=0.9285 (STABLE), HDBSCAN: continuum confirmed |
| 2026-05-06 | Stage 5 | Completed | Cluster 0=CNA-driven/immune-cold, Cluster 1=immune-hot, PC1=Allograft Rejection |
| 2026-05-06 | Stage 6 | Completed | KM curves saved, Cox: cluster HR=0.88 (p=0.11), concordance=0.76 |
| 2026-05-06 | Stage 7 | Completed | Bootstrap ARI=0.9285, HTML report generated (0.3MB) |
