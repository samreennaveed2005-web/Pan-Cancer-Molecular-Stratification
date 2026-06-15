"""
Master pipeline runner — executes all 7 stages sequentially.
Usage: python run_pipeline.py
"""

import subprocess
import sys
from pathlib import Path

STAGES = [
    ("Stage 1: Data Acquisition", "src/stage1_data_acquisition.py"),
    ("Stage 2: Feature Engineering", "src/stage2_feature_engineering.py"),
    ("Stage 3: Dimensionality Reduction", "src/stage3_dimensionality_reduction.py"),
    ("Stage 4: Unsupervised Clustering", "src/stage4_clustering.py"),
    ("Stage 5: Cluster Characterisation", "src/stage5_characterisation.py"),
    ("Stage 6: Survival Analysis", "src/stage6_survival_analysis.py"),
    ("Stage 7: Validation & Reporting", "src/stage7_validation_report.py"),
]

BASE = Path(__file__).resolve().parent


def main():
    print("=" * 70)
    print("MULTI-CANCER STRATIFICATION PIPELINE")
    print("TCGA PanCancer Atlas — Cross-Organ Molecular Subtyping")
    print("=" * 70)

    for stage_name, script_path in STAGES:
        full_path = BASE / script_path
        print(f"\n{'#' * 70}")
        print(f"# {stage_name}")
        print(f"{'#' * 70}")

        result = subprocess.run(
            [sys.executable, str(full_path)],
            cwd=str(BASE),
            capture_output=False,
        )

        if result.returncode != 0:
            print(f"\n[ERROR] {stage_name} failed with exit code {result.returncode}")
            sys.exit(result.returncode)

    print(f"\n{'=' * 70}")
    print("PIPELINE COMPLETE — All 7 stages finished successfully.")
    print(f"Outputs: {BASE / 'outputs' / 'reports' / 'stratification_report.html'}")
    print(f"{'=' * 70}")


if __name__ == "__main__":
    main()
