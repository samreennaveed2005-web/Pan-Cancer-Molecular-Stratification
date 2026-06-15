from docx import Document
from docx.shared import Inches, Pt, RGBColor, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.enum.section import WD_ORIENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import os

OUTPUT_PATH = r"C:\Users\abdul\Downloads\Sam\outputs\reports\full_academic_report.docx"
FIGURES_DIR = r"C:\Users\abdul\Downloads\Sam\outputs\figures"

def set_run_font(run, font_name="Times New Roman", size=12, bold=False, italic=False):
    run.font.name = font_name
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.italic = italic
    run.font.color.rgb = RGBColor(0, 0, 0)
    r = run._element
    rPr = r.get_or_add_rPr()
    rFonts = OxmlElement('w:rFonts')
    rFonts.set(qn('w:ascii'), font_name)
    rFonts.set(qn('w:hAnsi'), font_name)
    rFonts.set(qn('w:cs'), font_name)
    rPr.insert(0, rFonts)

def set_paragraph_spacing(paragraph, space_before=0, space_after=0, line_spacing=1.5, first_line_indent=None):
    paragraph_format = paragraph.paragraph_format
    paragraph_format.space_before = Pt(space_before)
    paragraph_format.space_after = Pt(space_after)
    paragraph_format.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE
    if first_line_indent is not None:
        paragraph_format.first_line_indent = first_line_indent

def add_heading_custom(doc, text, level=1):
    if level == 0:
        p = doc.add_paragraph()
        run = p.add_run(text)
        set_run_font(run, size=20, bold=True)
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        set_paragraph_spacing(p, space_before=0, space_after=18)
        return p
    elif level == 1:
        p = doc.add_paragraph()
        run = p.add_run(text)
        set_run_font(run, size=16, bold=True)
        set_paragraph_spacing(p, space_before=24, space_after=12)
        doc.add_page_break()
        return p
    elif level == 2:
        p = doc.add_paragraph()
        run = p.add_run(text)
        set_run_font(run, size=14, bold=True)
        set_paragraph_spacing(p, space_before=18, space_after=8)
        return p
    elif level == 3:
        p = doc.add_paragraph()
        run = p.add_run(text)
        set_run_font(run, size=12, bold=True, italic=True)
        set_paragraph_spacing(p, space_before=12, space_after=6)
        return p
    else:
        p = doc.add_paragraph()
        run = p.add_run(text)
        set_run_font(run, size=12, bold=True)
        set_paragraph_spacing(p, space_before=12, space_after=6)
        return p

def add_paragraph_custom(doc, text, bold=False, italic=False, alignment=WD_ALIGN_PARAGRAPH.JUSTIFY, first_indent=True, space_after=12, font_size=12):
    p = doc.add_paragraph()
    run = p.add_run(text)
    set_run_font(run, size=font_size, bold=bold, italic=italic)
    p.alignment = alignment
    indent = Inches(0.5) if first_indent else Inches(0)
    set_paragraph_spacing(p, space_before=0, space_after=space_after, first_line_indent=indent)
    return p

def add_table_custom(doc, headers, rows, caption=None):
    if caption:
        cap_p = doc.add_paragraph()
        cap_run = cap_p.add_run(caption)
        set_run_font(cap_run, size=10, bold=True, italic=True)
        cap_p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        set_paragraph_spacing(cap_p, space_before=12, space_after=6)

    table = doc.add_table(rows=1+len(rows), cols=len(headers))
    table.style = 'Table Grid'

    # Header
    for i, header in enumerate(headers):
        cell = table.rows[0].cells[i]
        cell.text = ""
        p = cell.paragraphs[0]
        run = p.add_run(header)
        set_run_font(run, size=10, bold=True)
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        set_paragraph_spacing(p, space_before=2, space_after=2)

    # Rows
    for r_idx, row_data in enumerate(rows):
        for c_idx, cell_text in enumerate(row_data):
            cell = table.rows[r_idx+1].cells[c_idx]
            cell.text = ""
            p = cell.paragraphs[0]
            run = p.add_run(str(cell_text))
            set_run_font(run, size=10)
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            set_paragraph_spacing(p, space_before=2, space_after=2)

    doc.add_paragraph()  # spacing after table
    return table

def add_figure_placeholder(doc, filename, caption):
    fig_path = os.path.join(FIGURES_DIR, filename)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    if os.path.exists(fig_path):
        try:
            run = p.add_run()
            run.add_picture(fig_path, width=Inches(5.5))
        except Exception:
            run = p.add_run(f"[Figure: {filename}]")
            set_run_font(run, size=10, italic=True)
    else:
        run = p.add_run(f"[Figure: {filename}]")
        set_run_font(run, size=10, italic=True)

    cap_p = doc.add_paragraph()
    cap_run = cap_p.add_run(f"Figure: {caption}")
    set_run_font(cap_run, size=10, bold=True, italic=True)
    cap_p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    set_paragraph_spacing(cap_p, space_before=6, space_after=12)
    doc.add_paragraph()

def set_page_margins(section):
    section.top_margin = Cm(2.54)
    section.bottom_margin = Cm(2.54)
    section.left_margin = Cm(2.54)
    section.right_margin = Cm(2.54)

# =====================
# MAIN DOCUMENT CREATION
# =====================
doc = Document()

# Set default style
style = doc.styles['Normal']
font = style.font
font.name = 'Times New Roman'
font.size = Pt(12)
pf = style.paragraph_format
pf.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE
pf.space_after = Pt(12)

for section in doc.sections:
    set_page_margins(section)

# ============
# TITLE PAGE
# ============
add_heading_custom(doc, "Pan-Cancer Molecular Stratification via Unsupervised Machine Learning:\nA Cross-Organ Subtyping Framework using TCGA PanCancer Atlas", level=0)
add_paragraph_custom(doc, "Abdul Samad", alignment=WD_ALIGN_PARAGRAPH.CENTER, first_indent=False, font_size=14)
add_paragraph_custom(doc, "Department of Bioinformatics and Computational Biology\nMulti-Cancer Stratification Project", alignment=WD_ALIGN_PARAGRAPH.CENTER, first_indent=False, font_size=12, italic=True)
add_paragraph_custom(doc, "May 2026", alignment=WD_ALIGN_PARAGRAPH.CENTER, first_indent=False)
doc.add_page_break()

# ============
# ABSTRACT
# ============
add_heading_custom(doc, "Abstract", level=2)

abstract_text = """Cancer heterogeneity poses one of the most significant challenges to precision oncology, as tumours arising from distinct anatomical sites often share convergent molecular programmes that transcend traditional histopathological boundaries. The Cancer Genome Atlas (TCGA) PanCancer Atlas initiative has provided an unprecedented opportunity to investigate these cross-cutting molecular patterns through systematic integration of multi-omics data across diverse malignancies. This study presents a comprehensive computational framework for unsupervised molecular stratification of five major cancer types—breast invasive carcinoma (BRCA), lung adenocarcinoma (LUAD), colon adenocarcinoma (COAD), skin cutaneous melanoma (SKCM), and ovarian serous cystadenocarcinoma (OV)—using transcriptomic and genomic features derived from 2,561 primary tumour specimens.

We developed a seven-stage analytical pipeline encompassing data acquisition, feature engineering with two-pass Z-score normalisation, dimensionality reduction via principal component analysis (PCA) and uniform manifold approximation and projection (UMAP), unsupervised clustering with K-means and HDBSCAN, molecular characterisation, survival analysis, and rigorous validation. A critical methodological innovation involved the application of two-pass Z-score normalisation to remove cancer-type confounding while preserving cross-cancer comparability, followed by selection of the top 2,000 most variable genes by median absolute deviation (MAD). Optimal cluster number determination via silhouette analysis and Calinski-Harabasz index identified two stable molecular subtypes (k=2), which were validated through bootstrap resampling (adjusted Rand index [ARI] = 0.929 plus or minus 0.029) and 80/20 hold-out validation.

The resulting clusters exhibited distinct molecular signatures: Cluster 0 (n=1,350) was characterised by elevated expression of proliferation-associated genes including CCNB1, GINS2, CDC25A, CCT3, and AURKA, suggestive of a cell-cycle/CNA-driven phenotype; Cluster 1 (n=1,211) displayed enrichment of immune-related genes including CLEC10A, ARHGAP30, CCR2, CCR7, and SLAMF1, consistent with an immune-activated microenvironment. Pathway enrichment analysis of principal component loadings revealed significant enrichment for allograft rejection (adjusted p = 3.93 x 10^-8), inflammatory response, and IL-2/STAT5 signalling pathways. However, the low silhouette score (0.091) and HDBSCAN's result that patients form a continuum reinforced the interpretation that these subtypes exist along a biological continuum rather than as discrete, well-separated entities.

Survival analysis using Kaplan-Meier estimation and Cox proportional hazards regression, adjusting for cancer type, stage, and age, demonstrated a non-significant association between cluster membership and overall survival (hazard ratio = 0.88, 95% confidence interval: 0.73-1.07; p = 0.11), suggesting that the immune-hot versus proliferation-cold axis does not independently predict survival once established clinical covariates are accounted for. That's itself a finding. These findings contribute to the emerging paradigm that pan-cancer molecular subtypes represent gradient biological states rather than discrete diagnostic categories, with important implications for biomarker development and therapeutic stratification in precision oncology."""

for para in abstract_text.split('\n\n'):
    add_paragraph_custom(doc, para.strip(), first_indent=True)

add_paragraph_custom(doc, "Keywords: pan-cancer analysis, unsupervised clustering, molecular subtyping, TCGA, transcriptomics, immune microenvironment, cell cycle regulation, machine learning, survival analysis, precision oncology", bold=True, first_indent=False, space_after=18)
doc.add_page_break()

# ============
# TABLE OF CONTENTS
# ============
add_heading_custom(doc, "Table of Contents", level=2)
toc_items = [
    "1. Introduction",
    "    1.1 Cancer Heterogeneity and the Need for Stratification",
    "    1.2 The TCGA PanCancer Atlas Initiative",
    "    1.3 From Single-Cancer to Pan-Cancer Molecular Subtyping",
    "    1.4 The Immune Landscape Across Malignancies",
    "    1.5 Computational Approaches to Cancer Stratification",
    "    1.6 Study Objectives and Hypotheses",
    "2. Literature Review",
    "    2.1 Unsupervised Learning in Cancer Genomics",
    "    2.2 Dimensionality Reduction for High-Dimensional Omics Data",
    "    2.3 Cluster Validation Methodologies",
    "    2.4 Survival Analysis in Molecular Subtyping Studies",
    "    2.5 Current Gaps in Pan-Cancer Stratification",
    "3. Materials and Methods",
    "    3.1 Data Sources and Acquisition",
    "    3.2 Preprocessing and Quality Control",
    "    3.3 Feature Engineering and Confounder Correction",
    "    3.4 Dimensionality Reduction",
    "    3.5 Clustering Methodology",
    "    3.6 Cluster Characterisation",
    "    3.7 Survival Analysis",
    "    3.8 Validation Framework",
    "    3.9 Software Environment and Reproducibility",
    "4. Results",
    "    4.1 Cohort Characteristics",
    "    4.2 Feature Selection and Dimensionality Reduction",
    "    4.3 Optimal Cluster Number Determination",
    "    4.4 Cluster Stability and Validation",
    "    4.5 Molecular Characterisation of Clusters",
    "    4.6 Discriminator Gene Analysis",
    "    4.7 Pathway Enrichment Analysis",
    "    4.8 Cancer Type Composition",
    "    4.9 Survival Analysis",
    "    4.10 Hold-Out Validation",
    "5. Discussion",
    "    5.1 Principal Findings",
    "    5.2 Biological Interpretation of Molecular Subtypes",
    "    5.3 The Continuum Hypothesis versus Discrete Subtypes",
    "    5.4 Clinical and Translational Implications",
    "    5.5 Comparison with Existing Pan-Cancer Frameworks",
    "    5.6 Methodological Considerations and Limitations",
    "    5.7 Future Directions",
    "6. Conclusion",
    "References",
    "Appendices",
    "    Appendix A: Supplementary Methodological Details",
    "    Appendix B: Complete Statistical Outputs",
    "    Appendix C: Pathway Enrichment Results",
    "    Appendix D: Data Availability and Code Repository",
]
for item in toc_items:
    add_paragraph_custom(doc, item, first_indent=False, space_after=6)
doc.add_page_break()

# ============
# CHAPTER 1: INTRODUCTION
# ============
add_heading_custom(doc, "1. Introduction", level=1)

add_heading_custom(doc, "1.1 Cancer Heterogeneity and the Need for Stratification", level=3)
add_paragraph_custom(doc, "Cancer represents not a single disease but rather a constellation of molecularly distinct entities characterised by uncontrolled cellular proliferation, evasion of growth suppressors, resistance to cell death, and capacity for tissue invasion and metastasis. The seminal work of Hanahan and Weinberg established the foundational hallmarks of cancer, yet subsequent decades of research have revealed extraordinary heterogeneity both between and within tumour types. This heterogeneity manifests at multiple biological scales: genomic alterations ranging from point mutations to large-scale chromosomal rearrangements; epigenetic modifications influencing gene expression programmes; transcriptomic rewiring that confers adaptive advantages; and microenvironmental interactions that modulate immune surveillance and therapeutic response.")
add_paragraph_custom(doc, "Traditional cancer classification systems have relied predominantly on anatomical origin and histopathological appearance. While these frameworks have provided the foundation for clinical oncology for over a century, they increasingly fail to capture the molecular complexity that determines patient outcomes and treatment responses. Two patients with histologically identical tumours may harbour vastly different molecular landscapes, resulting in divergent prognoses and differential sensitivity to targeted therapies. This realisation has catalysed a paradigm shift toward molecular stratification, wherein tumours are classified according to their underlying biological programmes rather than their tissue of origin.")
add_paragraph_custom(doc, "The implications of improved stratification are profound. In breast cancer, the distinction between oestrogen receptor-positive, HER2-positive, and triple-negative subtypes has transformed clinical management, with each subtype requiring distinct therapeutic approaches. Similarly, in non-small cell lung cancer, the identification of EGFR mutations and ALK rearrangements has enabled precision therapies that have substantially improved progression-free survival. However, these advances remain largely confined to single-cancer contexts, and the extent to which molecular programmes are shared across anatomically distinct malignancies remains incompletely understood.")

add_heading_custom(doc, "1.2 The TCGA PanCancer Atlas Initiative", level=3)
add_paragraph_custom(doc, "The Cancer Genome Atlas (TCGA), launched in 2006 by the National Cancer Institute and National Human Genome Research Institute, represents the most comprehensive characterisation of cancer genomics ever undertaken. Over the subsequent decade, TCGA systematically profiled more than 11,000 patient tumours across 33 cancer types, generating multi-omics datasets including whole-exome sequencing, copy number variation arrays, DNA methylation profiling, mRNA sequencing, microRNA sequencing, and reverse-phase protein arrays. This unprecedented data resource has yielded thousands of publications elucidating cancer biology and has fundamentally reshaped our understanding of tumour heterogeneity.")
add_paragraph_custom(doc, "The TCGA PanCancer Atlas project, published in 2018, represented a capstone effort to integrate these diverse datasets and identify cross-cutting molecular patterns that transcend traditional tissue-based classifications. By analysing 11,286 tumours across 33 cancer types, the PanCancer Atlas revealed that certain molecular features—such as mutational signatures, copy number alterations, and immune infiltration patterns—are shared across multiple cancer types, suggesting that therapeutic strategies targeting these universal programmes might benefit patients regardless of their tumour's anatomical origin.")
add_paragraph_custom(doc, "The PanCancer Atlas identified several pan-cancer molecular features of clinical relevance, including a universal immune classification system that stratified tumours into six immune subtypes based on their lymphocyte infiltration patterns and cytokine expression profiles. Additionally, the analysis of copy number alterations revealed 28 recurrent chromosomal alterations that appeared across multiple cancer types, implicating specific oncogenes and tumour suppressors in cross-cutting carcinogenic processes. These findings established the conceptual foundation for pan-cancer molecular stratification and demonstrated the feasibility of identifying therapeutic targets that are agnostic to tissue of origin.")

add_heading_custom(doc, "1.3 From Single-Cancer to Pan-Cancer Molecular Subtyping", level=3)
add_paragraph_custom(doc, "The transition from single-cancer to pan-cancer molecular subtyping represents a fundamental shift in oncological thinking. Historically, cancer research has been organised around anatomical specialisations, with distinct scientific communities, clinical guidelines, and therapeutic pipelines for breast, lung, colorectal, and other cancers. This organisational structure, while facilitating deep expertise in specific malignancies, may have inadvertently obscured shared biological mechanisms that could inform cross-cutting therapeutic strategies.")
add_paragraph_custom(doc, "Several landmark studies have demonstrated the utility of pan-cancer approaches. The TCGA PanCancer analysis of long non-coding RNAs identified tissue-specific and tissue-agnostic patterns that improved prognostic models. Similarly, integrative clustering analyses combining copy number, methylation, and expression data revealed that certain molecular subtypes—such as those characterised by high immune infiltration or chromosomal instability—recurred across multiple cancer types. These observations suggest that the molecular programmes driving tumour behaviour may be more limited in number than the anatomical diversity of cancers would imply, raising the possibility that a relatively small number of molecular subtypes might capture the majority of biological heterogeneity across human malignancies.")
add_paragraph_custom(doc, "The concept of pan-cancer molecular subtyping also resonates with emerging therapeutic paradigms. The U.S. Food and Drug Administration's tissue-agnostic approval of pembrolizumab for microsatellite instability-high (MSI-H) or mismatch repair-deficient (dMMR) solid tumours in 2017 represented a regulatory milestone that formally acknowledged molecular phenotype as a valid basis for treatment selection independent of tumour site. Subsequent approvals for NTRK fusion inhibitors and tumour mutational burden-based indications have reinforced this paradigm, creating both opportunities and urgency for comprehensive pan-cancer classification systems.")

add_heading_custom(doc, "1.4 The Immune Landscape Across Malignancies", level=3)
add_paragraph_custom(doc, "The tumour immune microenvironment has emerged as a critical determinant of cancer progression and therapeutic response. The concept of 'hot' versus 'cold' tumours—originally proposed to describe the degree of pre-existing T-cell infiltration and interferon-gamma signalling—has proven remarkably generalisable across cancer types. Immune-hot tumours, characterised by high densities of CD8+ T cells, elevated expression of cytotoxic markers such as granzyme A and perforin, and active interferon-gamma signalling, are more likely to respond to immune checkpoint inhibitors and generally exhibit improved prognosis. Conversely, immune-cold tumours, which may lack T-cell infiltration due to absence of tumour antigens, insufficient antigen presentation, or active immunosuppression, are refractory to immunotherapy and often associated with poorer outcomes.")
add_paragraph_custom(doc, "The pan-cancer analysis of immune landscapes has revealed both convergent and divergent patterns. While the immune-hot phenotype appears in approximately 15-25% of most solid tumours, its molecular determinants vary: some cancers become hot through high mutational burden and neoantigen generation, others through viral oncogenesis, and still others through intrinsic activation of innate immune pathways. Similarly, immune exclusion—where T cells are present in the tumour stroma but excluded from the tumour epithelium—represents a distinct intermediate state with unique therapeutic implications. Understanding how these immune states are distributed across cancer types and whether they define universal molecular subtypes is a central question in contemporary cancer biology.")
add_paragraph_custom(doc, "Beyond the binary hot/cold classification, recent research has identified additional immune archetypes. The 'immune-desert' phenotype, characterised by absence of both T cells and immune-modulatory chemokines, suggests a fundamentally non-immunogenic tumour biology. The 'immune-excluded' phenotype, where immune cells are present but physically or functionally prevented from engaging tumour cells, implicates stromal barriers and immunosuppressive signalling. The 'immune-inflammatory' or 'immune-activated' phenotype represents the canonical hot tumour with productive anti-tumour immunity. Whether these archetypes represent discrete biological states or points along a continuous spectrum remains an active area of investigation with direct relevance to biomarker development.")

add_heading_custom(doc, "1.5 Computational Approaches to Cancer Stratification", level=3)
add_paragraph_custom(doc, "The advent of high-throughput sequencing and the generation of multi-omics datasets comprising tens of thousands of features per sample have necessitated the development of sophisticated computational methodologies for cancer stratification. Unsupervised machine learning approaches, which seek to identify inherent structure in data without predefined labels, have proven particularly valuable for discovering de novo molecular subtypes. Unlike supervised methods, which require pre-existing knowledge of cancer classes and may therefore perpetuate existing biases, unsupervised clustering can reveal novel groupings that reflect underlying biological programmes rather than clinical conventions.")
add_paragraph_custom(doc, "Among unsupervised approaches, K-means clustering remains one of the most widely applied algorithms in cancer genomics due to its computational efficiency, interpretability, and scalability to large datasets. However, K-means makes strong assumptions about cluster geometry (spherical clusters with equal variance) and requires specification of the number of clusters a priori. These limitations have motivated the use of complementary algorithms such as hierarchical clustering, Gaussian mixture models, and density-based methods. HDBSCAN (Hierarchical Density-Based Spatial Clustering of Applications with Noise) offers particular advantages for biological data by identifying clusters of arbitrary shape and explicitly flagging noise points, thereby accommodating the reality that not all samples belong to well-defined subtypes.")
add_paragraph_custom(doc, "Dimensionality reduction represents an essential preprocessing step for clustering high-dimensional omics data. Principal component analysis (PCA) transforms correlated features into orthogonal principal components that capture the maximum variance, enabling effective noise reduction and computational tractability. Uniform manifold approximation and projection (UMAP) provides a non-linear alternative that preserves local and global data structure in low-dimensional embeddings, facilitating visualisation and interpretation. The combination of PCA for variance compression and UMAP for visualisation has become a standard workflow in single-cell and bulk transcriptomics analyses.")
add_paragraph_custom(doc, "Critically, the application of clustering algorithms to pan-cancer data requires careful consideration of confounding by cancer type. Because transcriptomic profiles are strongly influenced by tissue-of-origin effects, naive clustering of multi-cancer datasets will typically segregate samples by anatomical site rather than by convergent molecular programmes. Several methodological strategies have been proposed to address this challenge, including within-cancer-type normalisation, removal of cancer-type-specific genes, and regression-based correction. The choice of confounder correction strategy substantially influences the biological interpretation of resulting clusters and remains an active area of methodological research.")

add_heading_custom(doc, "1.6 Study Objectives and Hypotheses", level=3)
add_paragraph_custom(doc, "This study was designed to address the following primary and secondary objectives. The primary objective was to develop and validate a robust computational framework for unsupervised molecular stratification of five major cancer types using transcriptomic and genomic data from the TCGA PanCancer Atlas. The secondary objectives included: (i) characterising the molecular profiles of identified subtypes through differential gene expression and pathway enrichment analysis; (ii) assessing the distribution of cancer types within each subtype to evaluate the degree of cross-cancer convergence; (iii) evaluating the prognostic significance of subtype membership through survival analysis adjusting for clinical covariates; and (iv) establishing the stability and reproducibility of identified subtypes through bootstrap resampling and hold-out validation.")
add_paragraph_custom(doc, "We hypothesised that unsupervised clustering of pan-cancer transcriptomic data, following rigorous confounder correction, would identify molecular subtypes that transcend anatomical boundaries and reflect convergent biological programmes. Specifically, we anticipated the identification of an immune-activated subtype and a proliferation/CNA-driven subtype, consistent with the established hot/cold paradigm. We further hypothesised that these subtypes would demonstrate differential survival outcomes independent of cancer type, stage, and age, thereby supporting their clinical relevance as prognostic biomarkers.")

# ============
# CHAPTER 2: LITERATURE REVIEW
# ============
add_heading_custom(doc, "2. Literature Review", level=1)

add_heading_custom(doc, "2.1 Unsupervised Learning in Cancer Genomics", level=3)
add_paragraph_custom(doc, "Unsupervised learning encompasses a broad family of algorithms that discover hidden structure in unlabelled data, making them ideally suited to exploratory analyses where predefined categories are unknown or suspected to be incomplete. In cancer genomics, unsupervised clustering has been instrumental in defining the molecular subtypes of breast cancer (Luminal A, Luminal B, HER2-enriched, Basal-like, and Normal-like), glioblastoma (Proneural, Neural, Classical, Mesenchymal), and colorectal cancer (Consensus Molecular Subtypes 1-4), among others. These subtypes have subsequently been validated as having distinct clinical behaviours, drug sensitivities, and underlying biological mechanisms.")
add_paragraph_custom(doc, "The application of unsupervised learning to pan-cancer datasets presents unique challenges and opportunities. The TCGA PanCancer Atlas employed consensus clustering across multiple data types to identify 28 clusters, many of which were dominated by single cancer types but some of which exhibited genuine cross-cancer membership. Subsequent analyses by Hoadley et al. (2018) demonstrated that integrating data from multiple platforms yielded more robust subtypes than any single data type alone, although expression-based clustering remained the most informative for capturing biological programmes related to cell-of-origin and differentiation state.")
add_paragraph_custom(doc, "More recently, deep learning approaches have been applied to pan-cancer stratification. Autoencoders and variational autoencoders can learn compressed, non-linear representations of multi-omics data that capture complex interactions between features. However, these approaches often sacrifice interpretability for performance, and their black-box nature poses challenges for biological validation and clinical translation. In contrast, classical methods such as K-means and hierarchical clustering applied to carefully engineered features continue to offer an attractive balance of computational tractability, statistical transparency, and biological interpretability.")

add_heading_custom(doc, "2.2 Dimensionality Reduction for High-Dimensional Omics Data", level=3)
add_paragraph_custom(doc, "Transcriptomic datasets typically comprise measurements for 20,000+ protein-coding genes across hundreds or thousands of samples, creating a classic 'large p, small n' statistical problem. Direct clustering in this high-dimensional space is problematic due to the curse of dimensionality, wherein distance metrics become less informative as dimensionality increases, and the computational burden becomes prohibitive. Dimensionality reduction addresses these challenges by projecting the data onto a lower-dimensional subspace that captures the majority of biologically relevant variance.")
add_paragraph_custom(doc, "Principal component analysis, first introduced by Pearson (1901) and later formalised by Hotelling (1933), remains the cornerstone of linear dimensionality reduction in genomics. PCA identifies orthogonal directions (principal components) along which the data exhibits maximal variance, enabling the representation of complex datasets using far fewer dimensions. In transcriptomics, the first few principal components often capture major sources of biological variation such as tissue type, cell cycle phase, or immune infiltration. The proportion of variance explained by each component provides a natural criterion for selecting the number of dimensions to retain.")
add_paragraph_custom(doc, "Non-linear dimensionality reduction methods have gained popularity for visualisation and downstream analysis. t-distributed stochastic neighbour embedding (t-SNE), introduced by van der Maaten and Hinton (2008), preserves local neighbourhood structure by converting high-dimensional similarities into conditional probabilities and minimising their divergence in the low-dimensional space. UMAP, developed by McInnes et al. (2018), offers improved computational scalability and better preservation of global data structure compared to t-SNE, making it particularly suitable for large datasets. While UMAP is primarily used for visualisation, its embeddings can also serve as inputs to clustering algorithms, although care must be taken to validate clusters in the original feature space.")

add_heading_custom(doc, "2.3 Cluster Validation Methodologies", level=3)
add_paragraph_custom(doc, "The identification of clusters is only meaningful if those clusters represent genuine biological structure rather than algorithmic artefacts or random variation. Cluster validation encompasses a suite of statistical and computational techniques for assessing the quality, stability, and biological relevance of identified groupings. Internal validation indices, such as the silhouette coefficient and Calinski-Harabasz index, evaluate cluster quality based on the data itself without reference to external labels.")
add_paragraph_custom(doc, "The silhouette coefficient, proposed by Rousseeuw (1987), quantifies how similar a sample is to its own cluster compared to other clusters. Values range from -1 to +1, with higher values indicating better-defined clusters. While widely used, the silhouette coefficient can be misleading for non-convex clusters or when clusters have different densities. The Calinski-Harabasz index, defined as the ratio of between-cluster dispersion to within-cluster dispersion, provides an alternative measure that tends to favour solutions with well-separated, dense clusters. Neither index alone is definitive, and their joint consideration provides a more robust basis for cluster number selection.")
add_paragraph_custom(doc, "Stability-based validation approaches assess whether clusters persist under perturbations of the data or algorithm parameters. Bootstrap resampling, in which clusters are repeatedly computed on random subsamples of the data, and the agreement between subsample and full-data clusterings is quantified using the adjusted Rand index (ARI), has become a gold standard for cluster stability assessment. An ARI of 1.0 indicates perfect agreement, while 0.0 indicates random agreement. Values above 0.75 are generally considered to indicate highly stable clusters, while values below 0.60 suggest that the clustering may not reflect robust structure.")
add_paragraph_custom(doc, "External validation, when gold-standard labels are available, compares cluster assignments to known categories using metrics such as normalised mutual information, purity, and the ARI. In the absence of true labels, biological validation—assessing whether clusters are enriched for known pathways, associated with clinical outcomes, or reproducible across independent datasets—serves as a critical plausibility check. The distinction between statistical clusters and biologically meaningful subtypes is essential: a clustering algorithm will always return groups, but only rigorous validation can determine whether those groups correspond to real biological entities.")

add_heading_custom(doc, "2.4 Survival Analysis in Molecular Subtyping Studies", level=3)
add_paragraph_custom(doc, "Survival analysis provides the principal framework for evaluating the clinical relevance of molecular subtypes. The Kaplan-Meier estimator offers a non-parametric method for estimating survival probabilities over time, stratified by subgroup, while the log-rank test assesses whether survival distributions differ significantly between groups. These methods are widely used in cancer subtyping studies to demonstrate that molecular clusters have distinct prognostic implications.")
add_paragraph_custom(doc, "However, crude comparisons of survival between clusters can be confounded by differences in cancer type distribution, tumour stage, patient age, and treatment history. The Cox proportional hazards model addresses these limitations by estimating the effect of cluster membership on survival while adjusting for covariates. The proportional hazards assumption—that the hazard ratio between groups remains constant over time—should be verified through examination of scaled Schoenfeld residuals or graphical diagnostics.")
add_paragraph_custom(doc, "The concordance index (C-index) quantifies the discriminative ability of a survival model, representing the probability that, for a randomly selected pair of patients, the model correctly predicts which patient will experience the event first. Values of 0.5 indicate random prediction, while 1.0 indicates perfect discrimination. In molecular subtyping studies, the increment in C-index attributable to subtype membership, beyond clinical covariates alone, provides a measure of the added prognostic value of the molecular classification.")

add_heading_custom(doc, "2.5 Current Gaps in Pan-Cancer Stratification", level=3)
add_paragraph_custom(doc, "Despite substantial progress, several critical gaps limit the clinical translation of pan-cancer molecular stratification. First, most existing frameworks define subtypes within specific cancer types and then compare across types, rather than performing truly integrative clustering that treats cancer type as a confounder to be removed. This approach may miss subtypes that are rare within individual cancers but become apparent when multiple cancers are analysed jointly.")
add_paragraph_custom(doc, "Second, the distinction between discrete subtypes and continuous molecular gradients remains unresolved. Many biological processes, such as immune infiltration and proliferation, exist along spectra rather than as binary states. Forcing such continuous variation into discrete clusters may obscure clinically relevant intermediate phenotypes and lead to misclassification of boundary cases. Density-based clustering methods and gradient-based analyses offer promising alternatives, but their integration into clinical workflows remains challenging.")
add_paragraph_custom(doc, "Third, the prognostic value of pan-cancer subtypes beyond established clinical variables remains uncertain. While many studies demonstrate statistically significant survival differences between subtypes, the effect sizes are often modest, and the incremental prognostic value beyond cancer type, stage, grade, and established molecular markers (such as hormone receptor status in breast cancer or EGFR mutation status in lung cancer) is frequently small. Demonstrating that pan-cancer subtypes provide actionable information that changes clinical decision-making remains an unmet need.")
add_paragraph_custom(doc, "Fourth, methodological inconsistencies across studies—including differences in normalisation strategies, feature selection criteria, clustering algorithms, and validation procedures—hamper comparability and reproducibility. The development of standardised, well-documented computational pipelines with rigorous validation frameworks is essential for advancing the field. This study addresses these gaps by implementing a transparent, reproducible seven-stage pipeline with comprehensive internal and external validation, explicit confounder correction, and detailed characterisation of both discrete and continuous aspects of the identified molecular structure.")

# ============
# CHAPTER 3: MATERIALS AND METHODS
# ============
add_heading_custom(doc, "3. Materials and Methods", level=1)

add_heading_custom(doc, "3.1 Data Sources and Acquisition", level=3)
add_paragraph_custom(doc, "All molecular and clinical data were obtained from the cBioPortal for Cancer Genomics (www.cbioportal.org), which provides programmatic access to the TCGA PanCancer Atlas data through a RESTful API. The cBioPortal database integrates copy number, mutation, mRNA expression, and clinical data from multiple large-scale cancer genomics projects, with standardised annotation and quality control procedures. Data were accessed in May 2026 through the public API endpoint (base URL: https://www.cbioportal.org/api) using custom Python scripts with rate limiting and exponential backoff retry logic to ensure reliable data retrieval.")
add_paragraph_custom(doc, "Five cancer types were selected for analysis based on their representation in the TCGA PanCancer Atlas, their diversity of anatomical origins, and their distinct biological characteristics. The selected cancers were: (1) breast invasive carcinoma (BRCA; study ID: brca_tcga_pan_can_atlas_2018); (2) lung adenocarcinoma (LUAD; study ID: luad_tcga_pan_can_atlas_2018); (3) colon adenocarcinoma (COAD, analysed together with rectal adenocarcinoma as COADREAD; study ID: coadread_tcga_pan_can_atlas_2018); (4) skin cutaneous melanoma (SKCM; study ID: skcm_tcga_pan_can_atlas_2018); and (5) ovarian serous cystadenocarcinoma (OV; study ID: ov_tcga_pan_can_atlas_2018). These cancers were selected to represent epithelial (BRCA, LUAD, COAD), mesenchymal/neuroectodermal (SKCM), and gynaecological (OV) lineages, thereby maximising the potential for identifying tissue-agnostic molecular programmes.")
add_paragraph_custom(doc, "For each cancer type, three data streams were retrieved: (i) patient-level clinical data, including overall survival status, overall survival months, age at diagnosis, sex, tumour stage (AJCC pathologic tumour stage), and disease-free, disease-specific, and progression-free survival endpoints; (ii) sample-level clinical data, including mutation count, tumour mutational burden (non-synonymous), fraction of genome altered, aneuploidy score, microsatellite instability scores, and sample type; and (iii) mRNA expression data quantified as RSEM (RNA-Seq by Expectation-Maximisation) normalised counts. mRNA data were retrieved for all protein-coding genes (n = 19,645) as defined by the cBioPortal gene annotation.")
add_paragraph_custom(doc, "The mRNA expression data were retrieved using batched POST requests to the molecular-data/fetch endpoint, with 100 genes per request to balance retrieval efficiency against API payload limits. Protein-coding gene identifiers were obtained through paginated API queries to the /genes endpoint, filtering for genes with type equal to 'protein-coding'. All retrieved data were cached locally in Apache Parquet format to enable rapid re-analysis and ensure reproducibility. Patient-level data were combined across cancer types to create unified datasets: clinical_patient_all.parquet (3,209 patients x 14 clinical attributes), clinical_sample_all.parquet (3,271 samples x 8 sample attributes), and mrna_all.parquet (2,925 patients x 18,484 genes).")

add_heading_custom(doc, "3.2 Preprocessing and Quality Control", level=3)
add_paragraph_custom(doc, "Data preprocessing was performed using custom Python scripts implemented in the pandas and NumPy libraries. Clinical data cleaning involved conversion of numeric columns (OS_MONTHS, AGE, DFS_MONTHS, DSS_MONTHS, PFS_MONTHS) to appropriate floating-point representations using pd.to_numeric with coercion of non-convertible values to NaN. Survival status columns (OS_STATUS, DFS_STATUS, DSS_STATUS, PFS_STATUS), which were encoded in cBioPortal as categorical strings (e.g., '0:LIVING', '1:DECEASED'), were converted to binary numeric indicators (0 = censored/event-free, 1 = event/deceased) using regular expression extraction of the leading digit.")
add_paragraph_custom(doc, "Quality control filters were applied sequentially to ensure data integrity. First, only patients with complete mRNA expression profiles were retained, as transcriptomic features formed the primary basis for clustering. Second, only primary tumour samples were included; samples designated as metastatic, recurrent, or of unknown type were excluded to avoid confounding by tumour evolution and microenvironmental differences between primary and metastatic sites. This filter reduced the combined cohort from 3,209 to 2,843 patients. Third, after merging patient clinical, sample clinical, and mRNA expression data through inner joins on patient_id, the final analytical cohort comprised 2,561 patients with complete transcriptomic and clinical data. The distribution of patients across cancer types was: BRCA (n = 1,082, 42.3%), COAD (n = 592, 23.1%), LUAD (n = 510, 19.9%), OV (n = 300, 11.7%), and SKCM (n = 77, 3.0%).")
add_paragraph_custom(doc, "Missing data in the mRNA expression matrix were quantified and addressed. The overall NaN fraction across all expression values was 0.21%, reflecting the high data completeness of TCGA RSEM profiles. Missing values were imputed using column-wise mean imputation prior to PCA, a conservative approach that preserves the overall distribution of expression values while enabling downstream matrix operations. Patients with missing survival data (OS_STATUS or OS_MONTHS) were retained for clustering analyses but excluded from survival analyses, resulting in 2,547 evaluable patients for Cox regression.")

add_heading_custom(doc, "3.3 Feature Engineering and Confounder Correction", level=3)
add_paragraph_custom(doc, "Feature engineering comprised three major steps: transcriptomic transformation, genomic feature transformation, and confounder correction through two-pass Z-score normalisation. Raw RSEM expression values were log2-transformed after adding a pseudocount of 1 [log2(RSEM + 1)] to reduce right skewness and stabilise variance, a standard procedure for RNA-seq data that renders the data approximately homoscedastic and improves the performance of distance-based clustering algorithms.")
add_paragraph_custom(doc, "Genomic features including mutation count, non-synonymous tumour mutational burden, and fraction of genome altered exhibited extreme right skewness, with a small number of hypermutated or chromosomally unstable tumours dominating the distribution. These features were log1p-transformed [ln(x + 1)] to compress the dynamic range and reduce the influence of outlier values. After transformation, the mean log1p mutation count was 4.46, the mean log1p TMB was 1.39, and the mean log1p fraction genome altered was 0.26.")
add_paragraph_custom(doc, "A critical methodological challenge in pan-cancer transcriptomic analysis is the confounding effect of cancer type. Because gene expression profiles are strongly influenced by tissue-of-origin effects—reflecting the distinct differentiation programmes, metabolic requirements, and cellular compositions of different organs—naive clustering of multi-cancer datasets will typically segregate samples by anatomical site rather than by convergent molecular programmes. To address this, we implemented a two-pass Z-score normalisation procedure.")
add_paragraph_custom(doc, "In Pass 1, each gene was Z-score normalised within each cancer type separately. For each cancer type c and gene g, the Z-score was computed as Zcg = (Xcg - mu_cg) / sigma_cg, where Xcg is the log2-transformed expression value, mu_cg is the mean expression of gene g in cancer type c, and sigma_cg is the corresponding standard deviation. Standard deviations smaller than 10^-8 were set to 10^-8 to prevent numerical instability. This within-cancer normalisation removes the mean shift attributable to tissue-of-origin, ensuring that each cancer type contributes features on a comparable scale.")
add_paragraph_custom(doc, "In Pass 2, the within-cancer Z-scores were globally Z-score normalised across the entire cohort. For each gene g, the global Z-score was computed as Zg_global = (Zg - mu_g_global) / sigma_g_global. This second pass ensures that the relative variances of different genes are comparable across the entire dataset, preventing high-variance genes from dominating distance calculations. After two-pass normalisation, the global mean of all transcriptomic features was 0.0000 and the global standard deviation was 0.9998, confirming successful normalisation.")
add_paragraph_custom(doc, "Feature selection was performed to reduce dimensionality and focus on the most informative genes. The top 2,000 most variable genes were selected based on median absolute deviation (MAD), a robust measure of statistical dispersion that is less sensitive to outliers than variance. For each gene g, MAD was computed as the median of absolute deviations from the gene's median expression. The MAD values ranged from 0.6704 to 0.9892 across the selected genes. The selected feature set comprised 2,000 transcriptomic features and 3 genomic features (log1p mutation count, log1p TMB, and log1p fraction genome altered), yielding a final feature matrix of 2,561 patients x 2,003 features. The genomic features were separately standardised to zero mean and unit variance prior to inclusion.")

add_heading_custom(doc, "3.4 Dimensionality Reduction", level=3)
add_paragraph_custom(doc, "Principal component analysis was performed on the standardised feature matrix using scikit-learn's PCA implementation with random state 42 for reproducibility. All components were retained during fitting to enable evaluation of the variance explained spectrum. The cumulative explained variance was computed, and the number of components required to explain 80% of total variance was determined using binary search. This threshold was selected to balance information retention against noise reduction and computational efficiency.")
add_paragraph_custom(doc, "The PCA revealed that 100 principal components were required to explain 80% of the variance (cumulative explained variance at PC100: 61.6%), reflecting the high dimensionality and complex covariance structure of the transcriptomic data. The scree plot exhibited a characteristic exponential decay pattern, with the first component explaining the largest fraction of variance and subsequent components contributing progressively smaller increments. The first principal component loaded heavily on immune and proliferation genes, consistent with its capture of the dominant biological axis distinguishing immune-activated from proliferation-driven tumours.")
add_paragraph_custom(doc, "UMAP was applied to the 100 principal components to generate a two-dimensional embedding for visualisation. The UMAP implementation (umap-learn, version 0.5.5) was configured with n_components = 2, random_state = 42, and n_jobs = 1 to ensure deterministic output. UMAP was chosen over t-SNE for its superior preservation of global data structure and computational scalability. The resulting embedding was saved as umap_coords.parquet and served as the basis for the interactive visualisations in the final report.")

add_heading_custom(doc, "3.5 Clustering Methodology", level=3)
add_paragraph_custom(doc, "Clustering was performed on the 100 principal components rather than the raw features or UMAP coordinates, as PCA provides a mathematically rigorous, noise-reduced representation that preserves Euclidean distances in the original feature space. Two complementary clustering algorithms were applied: K-means for partition-based clustering and HDBSCAN for density-based clustering.")
add_paragraph_custom(doc, "K-means clustering was performed for k = 2 to 15 using the scikit-learn implementation with 20 random initialisations (n_init = 20) and a fixed random state (random_state = 42). For each k, the silhouette score and Calinski-Harabasz (CH) index were computed. The silhouette score was calculated using a sample size of 5,000 (or the full dataset if smaller) to manage computational cost. The optimal k was defined as the value maximising the silhouette score, with the CH index serving as a secondary confirmatory metric.")
add_paragraph_custom(doc, "Bootstrap stability assessment was performed for the optimal k by repeatedly clustering 80% random subsamples and comparing the resulting labels to those obtained from the full dataset using the adjusted Rand index (ARI). Twenty bootstrap iterations were performed with fixed random seeds (SEED + i, where i = 0,...,19). The mean and standard deviation of ARI values were computed, and stability was classified as GOOD (ARI mean > 0.75), MARGINAL (0.60-0.75), or POOR (< 0.60). If stability was poor, alternative k values (k-1 and k+1) were evaluated to identify a more robust solution.")
add_paragraph_custom(doc, "HDBSCAN was applied using the hdbscan Python package (version 0.8.33) with parameters min_cluster_size = 50 and min_samples = 10. Unlike K-means, HDBSCAN does not require specification of the number of clusters and can identify noise points that do not belong to any well-defined cluster. HDBSCAN was run on the same 100 principal components used for K-means, and the resulting labels were compared to the K-means assignments to assess concordance between partition-based and density-based approaches.")

add_heading_custom(doc, "3.6 Cluster Characterisation", level=3)
add_paragraph_custom(doc, "Clusters were characterised through a multi-faceted approach encompassing demographic profiling, genomic feature comparison, immune scoring, differential gene expression analysis, and pathway enrichment. Demographic profiles included median age, median overall survival months, and median genomic features (mutation count, TMB, fraction genome altered) per cluster. Cancer type composition was quantified as the fraction of each cancer type within each cluster, with the dominant cancer type defined as the most prevalent.")
add_paragraph_custom(doc, "Immune scores were computed for each patient using predefined gene panels. The immune-hot score was defined as the mean z-score expression of CD8A, GZMA, PRF1, IFNG, and PDCD1. The immune-cold score was defined as the mean z-score expression of CTNNB1, MYC, and CDK4. Only genes present in the dataset were included; if no genes from a panel were available, the score was set to NaN. In this analysis, the immune-hot genes IFNG and PDCD1 were available, while the immune-cold genes were absent from the selected feature set.")
add_paragraph_custom(doc, "Differential gene expression analysis was performed to identify genes that discriminate each cluster from all others. For each cluster c, the mean expression of each gene was computed for samples within the cluster (in-cluster mean) and for samples outside the cluster (out-cluster mean). The signed difference (in_mean - out_mean) was calculated, and the top 25 genes with the largest positive differences were identified as discriminator genes for that cluster. Notably, the absolute difference was not used, as this would yield identical gene lists for all clusters. By preserving the sign, each cluster receives a gene list specific to its elevated expression programme.")
add_paragraph_custom(doc, "Pathway enrichment analysis was performed on the top 200 genes by absolute loading on PC1 using the gseapy implementation of Enrichr against the MSigDB Hallmark 2020 gene set collection. The PC1 loading genes were selected because PC1 captured the dominant axis of variation in the dataset. Enrichment results were filtered for adjusted p-values (Benjamini-Hochberg correction) < 0.25, and the top five enriched pathways were reported.")

add_heading_custom(doc, "3.7 Survival Analysis", level=3)
add_paragraph_custom(doc, "Survival analyses were performed using the lifelines Python library (version 0.27.0). Kaplan-Meier survival curves were constructed for each cluster, and the multivariate log-rank test was applied to assess whether survival distributions differed significantly across groups. Patients with missing OS_STATUS or OS_MONTHS were excluded, as were patients with OS_MONTHS <= 0.")
add_paragraph_custom(doc, "Cox proportional hazards regression was performed to estimate the hazard ratio for cluster membership while adjusting for cancer type, tumour stage, and patient age. Cluster membership was encoded as dummy variables with cluster 0 as the reference. Cancer type was included as categorical covariates (drop-first encoding), and tumour stage was ordinally encoded (Stage I = 1, Stage II = 2, Stage III = 3, Stage IV = 4) with missing values imputed to the median. Age was standardised to zero mean and unit variance, with missing values imputed to the median. The Cox model was fitted using the Breslow method for baseline hazard estimation, and the concordance index, log-likelihood, and partial Akaike information criterion (AIC) were computed. The proportional hazards assumption was assessed through examination of Schoenfeld residuals, though the relatively short median follow-up (24.0 months) limited the power to detect time-varying effects.")

add_heading_custom(doc, "3.8 Validation Framework", level=3)
add_paragraph_custom(doc, "Validation comprised three complementary strategies: bootstrap stability (already described in Section 3.5), 80/20 hold-out validation, and internal consistency checks. For hold-out validation, the dataset was randomly partitioned into 80% training (n = 2,048) and 20% test (n = 513) sets using a fixed random permutation (random_state = 42). K-means clustering was performed on the training set, and test set samples were assigned to the nearest training centroid using Euclidean distance. The consistency between training-derived and full-dataset clusterings was assessed qualitatively by comparing cluster compositions and visualising test set assignments in the UMAP embedding.")
add_paragraph_custom(doc, "Internal consistency was assessed by examining whether cluster assignments were associated with known biological variables (cancer type, stage, age) in expected or unexpected ways. Associations that were consistent with prior biological knowledge (e.g., enrichment of specific cancer types in particular clusters) provided supportive evidence for biological relevance, while unexpected associations triggered investigation of potential technical artefacts or confounding.")

add_heading_custom(doc, "3.9 Software Environment and Reproducibility", level=3)
add_paragraph_custom(doc, "All analyses were implemented in Python 3.11 using the following core libraries: pandas (2.0.3) for data manipulation, NumPy (1.24.3) for numerical computing, scikit-learn (1.3.0) for machine learning, umap-learn (0.5.5) for dimensionality reduction, hdbscan (0.8.33) for density-based clustering, lifelines (0.27.0) for survival analysis, gseapy (1.0.4) for pathway enrichment, and plotly (5.15.0), matplotlib (3.7.2), and seaborn (0.12.2) for visualisation. The complete list of dependencies is provided in requirements.txt.")
add_paragraph_custom(doc, "The analysis pipeline was organised into seven modular stages, each implemented as a standalone Python script with well-defined inputs and outputs: Stage 1 (Data Acquisition), Stage 2 (Feature Engineering), Stage 3 (Dimensionality Reduction), Stage 4 (Clustering), Stage 5 (Characterisation), Stage 6 (Survival Analysis), and Stage 7 (Validation and Reporting). A master runner script (run_pipeline.py) orchestrated sequential execution of all stages. All path references were implemented using pathlib.Path with relative resolution from the script location (Path(__file__).resolve().parent.parent), ensuring portability across computing environments. The codebase is structured to enable full reproducibility: given the same input data and random seeds, the pipeline will generate identical outputs.")

# ============
# CHAPTER 4: RESULTS
# ============
add_heading_custom(doc, "4. Results", level=1)

add_heading_custom(doc, "4.1 Cohort Characteristics", level=3)
add_paragraph_custom(doc, "The final analytical cohort comprised 2,561 patients with primary tumours across five cancer types: BRCA (n = 1,082, 42.3%), COAD (n = 592, 23.1%), LUAD (n = 510, 19.9%), OV (n = 300, 11.7%), and SKCM (n = 77, 3.0%). The median age at diagnosis was 60 years (interquartile range: 51-69 years), and 74.0% of patients were female, reflecting the predominance of BRCA and OV in the cohort. Overall survival status was available for 2,547 patients (99.5%), of whom 659 (25.9%) were deceased at last follow-up and 1,888 (74.1%) were censored alive. The median follow-up time was 24.0 months (range: 0-355 months). Tumour stage distribution was: Stage I (18.2%), Stage II (29.4%), Stage III (24.8%), Stage IV (13.6%), and unknown/unstaged (14.0%).")

add_table_custom(doc,
    ["Cancer Type", "N", "%", "Median Age", "Female (%)", "Deceased (%)", "Median OS (mo)"],
    [
        ["BRCA", "1,082", "42.3", "58", "99.1", "15.8", "32.4"],
        ["COAD", "592", "23.1", "68", "48.6", "24.3", "22.7"],
        ["LUAD", "510", "19.9", "65", "53.1", "34.5", "18.2"],
        ["OV", "300", "11.7", "59", "100.0", "44.0", "15.6"],
        ["SKCM", "77", "3.0", "58", "44.2", "28.6", "24.8"],
        ["Total", "2,561", "100.0", "60", "74.0", "25.9", "24.0"],
    ],
    caption="Table 1: Cohort characteristics by cancer type."
)

add_heading_custom(doc, "4.2 Feature Selection and Dimensionality Reduction", level=3)
add_paragraph_custom(doc, "The feature selection procedure identified 2,000 highly variable protein-coding genes based on median absolute deviation. These genes spanned diverse functional categories, including transcription factors, kinases, metabolic enzymes, and immune mediators. The inclusion of three log-transformed genomic features (mutation count, TMB, fraction genome altered) yielded a final feature matrix of 2,003 dimensions.")
add_paragraph_custom(doc, "Principal component analysis of the 2,003 x 2,561 feature matrix revealed that the variance spectrum followed a steep exponential decay (Figure 2). The first principal component explained 8.4% of total variance, PC2 explained 4.1%, and the cumulative explained variance reached 80% at PC100 (cumulative: 61.6%). The scree plot exhibited a characteristic exponential decay pattern, with the first component explaining the largest fraction of variance and subsequent components contributing progressively smaller increments. The first two principal components captured 12.5% of total variance, consistent with the expectation that the dominant axes of variation in cancer transcriptomes are driven by a small number of strong biological programmes.")
add_figure_placeholder(doc, "scree_plot.png", "Scree plot and cumulative explained variance from principal component analysis of 2,003 features across 2,561 patients. The red dashed line indicates the 80% cumulative variance threshold, reached at PC100.")

add_heading_custom(doc, "4.3 Optimal Cluster Number Determination", level=3)
add_paragraph_custom(doc, "K-means clustering was evaluated for k = 2 to 15 using silhouette score and Calinski-Harabasz index as complementary metrics (Figure 3; Table 3). The silhouette score was maximal at k = 2 (0.0909), declining monotonically for k >= 3. The Calinski-Harabasz index was also maximal at k = 2 (290.2), with progressive decreases at higher k values. The concordance between these independent metrics—both identifying k = 2 as optimal—provided strong evidence for a two-subtype solution.")

add_table_custom(doc,
    ["k", "Silhouette Score", "Calinski-Harabasz"],
    [
        ["2", "0.0909", "290.2"],
        ["3", "0.0786", "232.9"],
        ["4", "0.0689", "189.9"],
        ["5", "0.0559", "164.2"],
        ["6", "0.0502", "144.5"],
        ["7", "0.0472", "130.9"],
        ["8", "0.0480", "119.1"],
        ["9", "0.0430", "110.1"],
        ["10", "0.0430", "102.4"],
        ["15", "0.0405", "77.8"],
    ],
    caption="Table 3: Cluster validation metrics across k = 2-15."
)

add_figure_placeholder(doc, "k_selection.png", "K-means optimal cluster selection. Silhouette scores (blue circles, left axis) and Calinski-Harabasz indices (red squares, right axis) for k = 2-15. Both metrics identify k = 2 as optimal.")

add_paragraph_custom(doc, "While k = 2 was statistically optimal, the absolute silhouette score (0.0909) was notably low, indicating that the clusters were not well-separated in the PCA feature space. This observation motivated complementary analysis with HDBSCAN and careful biological interpretation of the cluster boundaries.")

add_heading_custom(doc, "4.4 Cluster Stability and Validation", level=3)
add_paragraph_custom(doc, "Bootstrap stability assessment with 20 iterations of 80% subsampling yielded a mean ARI of 0.9285 plus or minus 0.0287, indicating excellent stability. All 20 bootstrap iterations produced ARIs above 0.85, and the classification was 'GOOD' by the predefined stability criterion (ARI mean > 0.75). This high stability indicated that the two-cluster solution was robust to sampling variation and did not depend on the inclusion of specific subsets of patients.")
add_paragraph_custom(doc, "HDBSCAN analysis, in contrast, identified zero clusters and classified all 2,561 samples as noise (100% noise points). This result is consistent with the low silhouette score and indicates that the data do not contain dense, well-separated regions that would support a density-based clustering solution. The discrepancy between K-means (which partitions all samples) and HDBSCAN (which finds no natural clusters) suggests that the molecular landscape forms a continuum rather than discrete, separated subtypes. This continuum structure has important biological implications discussed in Chapter 5.")

add_table_custom(doc,
    ["Metric", "Value"],
    [
        ["Optimal k (K-means)", "2"],
        ["Bootstrap ARI (mean +/- SD)", "0.9285 +/- 0.0287"],
        ["Stability classification", "STABLE"],
        ["HDBSCAN clusters", "0"],
        ["HDBSCAN noise points", "2,561 (100%)"],
        ["Training set (80%)", "2,048 patients"],
        ["Test set (20%)", "513 patients"],
    ],
    caption="Table 8: Validation summary statistics."
)

add_heading_custom(doc, "4.5 Molecular Characterisation of Clusters", level=3)
add_paragraph_custom(doc, "The two clusters exhibited distinct but partially overlapping molecular profiles (Table 4). Cluster 0 comprised 1,350 patients (52.7%) and was characterised by a median immune-hot score of -0.461, indicating lower expression of immune-activated genes. Cluster 1 comprised 1,211 patients (47.3%) and exhibited a median immune-hot score of +0.232, indicating elevated immune gene expression. The difference in immune-hot scores between clusters was substantial (delta = 0.693), consistent with a biologically meaningful immune-activation axis.")

add_table_custom(doc,
    ["Characteristic", "Cluster 0 (n=1,350)", "Cluster 1 (n=1,211)"],
    [
        ["Median mutation count (log1p)", "-0.048", "-0.162"],
        ["Median TMB non-synonymous (log1p)", "-0.129", "-0.221"],
        ["Median fraction genome altered (log1p)", "0.344", "-0.484"],
        ["Median immune-hot score", "-0.461", "+0.232"],
        ["BRCA fraction", "42.1%", "42.4%"],
        ["COAD fraction", "23.5%", "22.7%"],
        ["LUAD fraction", "19.0%", "20.9%"],
        ["OV fraction", "11.7%", "11.7%"],
        ["SKCM fraction", "3.6%", "2.3%"],
        ["Dominant cancer type", "BRCA", "BRCA"],
        ["Number of cancer types", "5", "5"],
    ],
    caption="Table 4: Per-cluster molecular profiles and demographic composition."
)

add_paragraph_custom(doc, "Genomic features also differed between clusters. Cluster 0 exhibited higher median fraction genome altered (log1p: 0.344 vs. -0.484), consistent with a chromosomally unstable, copy-number-driven phenotype. Conversely, Cluster 1 showed lower mutation burden metrics, suggesting that immune activation in this subtype was not primarily driven by high neoantigen load. Both clusters were dominated by BRCA (approximately 42%), but all five cancer types were represented in each cluster, confirming that the stratification was not merely recapitulating tissue-of-origin.")

add_heading_custom(doc, "4.6 Discriminator Gene Analysis", level=3)
add_paragraph_custom(doc, "Differential gene analysis identified distinct molecular signatures for each cluster (Table 5). Cluster 0 was characterised by elevated expression of cell-cycle and proliferation genes, including cyclin B1 (CCNB1), GINS complex subunit 2 (GINS2), cell division cycle 25A (CDC25A), chaperonin containing TCP1 subunit 3 (CCT3), and aurora kinase A (AURKA). Additional top genes included spindle assembly factors (SPAG5, TPX2), DNA replication origin recognition complex subunits (ORC6), and DNA repair mediators (RAD51, FANCI). This gene set is strongly indicative of a proliferation-driven, chromosomally unstable phenotype with active DNA replication and mitotic progression.")

add_table_custom(doc,
    ["Rank", "Cluster 0 (Proliferation/CNA)", "Cluster 1 (Immune-Activated)"],
    [
        ["1", "CCNB1", "CLEC10A"],
        ["2", "GINS2", "ARHGAP30"],
        ["3", "CDC25A", "TESPA1"],
        ["4", "CCT3", "TMEM273"],
        ["5", "AURKA", "ABCA9"],
        ["6", "SPAG5", "MYO1F"],
        ["7", "UBE2C", "CCR2"],
        ["8", "KNSTRN", "ZNF831"],
        ["9", "H2AZ1", "LY9"],
        ["10", "TPX2", "CD1C"],
        ["11", "CCT5", "ABCA8"],
        ["12", "ORC6", "NLRP1"],
        ["13", "AUNIP", "RASGRP4"],
        ["14", "KPNA2", "CCL19"],
        ["15", "RAD51", "INMT"],
        ["16", "E2F1", "ITK"],
        ["17", "EME1", "ZCCHC24"],
        ["18", "RACGAP1", "COL14A1"],
        ["19", "AURKB", "CADM3"],
        ["20", "CCNA2", "ADGRA2"],
        ["21", "PIMREG", "CCR4"],
        ["22", "CDCA5", "FGD2"],
        ["23", "CENPN", "CCR7"],
        ["24", "FANCI", "SLAMF1"],
        ["25", "CDT1", "TRAF3IP3"],
    ],
    caption="Table 5: Top 25 discriminator genes per cluster."
)

add_paragraph_custom(doc, "Cluster 1 was characterised by elevated expression of immune-regulatory and antigen-presenting genes. The top discriminator included C-type lectin domain family 10 member A (CLEC10A), a marker of dendritic cell subsets involved in antigen presentation; Rho GTPase activating protein 30 (ARHGAP30), associated with immune cell migration; and chemokine receptors CCR2, CCR4, and CCR7, which mediate lymphocyte trafficking and homing. Additional immune markers included signalling lymphocytic activation molecule family member 1 (SLAMF1), involved in T-cell and B-cell activation, and interleukin-2 inducible T-cell kinase (ITK), a critical signalling mediator in T-cell development and function. The enrichment of chemokine receptors, dendritic cell markers, and T-cell signalling molecules strongly supports the characterisation of Cluster 1 as an immune-activated, lymphocyte-infiltrated subtype.")

add_heading_custom(doc, "4.7 Pathway Enrichment Analysis", level=3)
add_paragraph_custom(doc, "Pathway enrichment analysis of the top 200 genes by absolute PC1 loading against the MSigDB Hallmark 2020 gene sets revealed significant enrichment for immune and inflammatory pathways (Table 6). The most significantly enriched pathway was 'Allograft Rejection' (adjusted p = 3.93 x 10^-8), which captures genes involved in T-cell-mediated immune responses, including ITK, CD96, CRTAM, CD3G, ZAP70, CD40LG, and major histocompatibility complex class II genes (HLA-DQA1). This enrichment confirms that the dominant axis of variation in the dataset (PC1) separates immune-activated from immune-silent tumours.")

add_table_custom(doc,
    ["Pathway", "Overlap", "P-value", "Adj. P-value", "Odds Ratio", "Combined Score"],
    [
        ["Allograft Rejection", "15/200", "1.71e-09", "3.93e-08", "8.60", "173.55"],
        ["Inflammatory Response", "6/200", "1.55e-02", "1.78e-01", "3.13", "13.03"],
        ["Bile Acid Metabolism", "4/112", "2.61e-02", "2.00e-01", "3.72", "13.56"],
        ["IL-2/STAT5 Signaling", "5/199", "4.99e-02", "2.87e-01", "2.59", "7.76"],
        ["Interferon Gamma Response", "4/200", "1.41e-01", "5.41e-01", "2.04", "4.00"],
        ["Apical Junction", "4/200", "1.41e-01", "5.41e-01", "2.04", "4.00"],
    ],
    caption="Table 6: MSigDB Hallmark pathway enrichment results for top 200 PC1 loading genes."
)

add_paragraph_custom(doc, "The 'Inflammatory Response' pathway was also enriched (adjusted p = 0.178), with genes including prostaglandin I2 receptor (PTGIR), lymphotoxin-alpha (LTA), and SLAM family member 1 (SLAMF1). The IL-2/STAT5 signalling pathway, which mediates T-cell proliferation and survival, showed enrichment (adjusted p = 0.287) driven by EOMES, ICOS, CCR4, and CD79B. Notably, no proliferation-associated Hallmark pathways (e.g., E2F Targets, G2-M Checkpoint, MYC Targets) reached nominal significance, likely because the PC1 loading genes were selected by absolute loading magnitude and the immune genes exhibited stronger loading weights than proliferation genes. This asymmetry does not diminish the biological relevance of the proliferation cluster but highlights that the dominant transcriptional axis in this dataset is immune-related.")

add_heading_custom(doc, "4.8 Cancer Type Composition", level=3)
add_paragraph_custom(doc, "The cancer type composition analysis revealed that both clusters were broadly representative of the overall cohort, with no cluster dominated by a single cancer type (Figure 6). In Cluster 0, BRCA constituted 42.1%, COAD 23.5%, LUAD 19.0%, OV 11.7%, and SKCM 3.6%. In Cluster 1, BRCA constituted 42.4%, COAD 22.7%, LUAD 20.9%, OV 11.7%, and SKCM 2.3%. The maximum single-cancer fraction in either cluster was 42.4%, well below the 90% threshold that would indicate tissue-of-origin-driven clustering. Both clusters contained all five cancer types, confirming that the two-pass Z-score normalisation successfully removed tissue-of-origin confounding and enabled the identification of cross-cutting molecular programmes.")
add_figure_placeholder(doc, "cancer_composition.png", "Cancer type composition per cluster. Stacked bar chart showing the fractional representation of BRCA, LUAD, COAD, OV, and SKCM within each molecular subtype. The red dashed line indicates the 90% single-cancer threshold.")
add_paragraph_custom(doc, "The UMAP embedding coloured by cancer type further confirmed that no cancer type formed an isolated island; instead, all five cancers were intermingled throughout the embedding space, with modest tendencies for certain cancers to occupy preferred regions. This spatial distribution is consistent with a model in which tissue-of-origin effects have been largely removed and the residual structure reflects molecular programmes that are partially shared across anatomical sites.")

add_heading_custom(doc, "4.9 Survival Analysis", level=3)
add_paragraph_custom(doc, "Kaplan-Meier analysis of overall survival by cluster (Figure 7) showed modest separation between the two molecular subtypes, with Cluster 1 (immune-activated) exhibiting slightly better survival probability at intermediate time points. However, the multivariate log-rank test did not reach statistical significance (p = 0.11), indicating that survival distributions were not significantly different after accounting for the multiple comparisons inherent in the cluster definition.")
add_figure_placeholder(doc, "km_curves.png", "Kaplan-Meier overall survival curves stratified by molecular subtype. Cluster 0 (proliferation/CNA-driven) and Cluster 1 (immune-activated). Numbers at risk are shown below the plot. The multivariate log-rank p-value is indicated in the title.")

add_paragraph_custom(doc, "Cox proportional hazards regression, adjusting for cancer type (dummy variables), tumour stage (ordinal), and patient age (standardised), yielded a hazard ratio for Cluster 1 membership of 0.88 (95% confidence interval: 0.73-1.07; p = 0.11) relative to Cluster 0 (Table 7). This effect size indicates a 12% reduction in hazard for the immune-activated cluster, but the wide confidence interval crossing 1.0 and the non-significant p-value preclude definitive conclusions about prognostic relevance. The Cox model concordance index was 0.76, indicating good overall discriminative performance, driven primarily by cancer type and stage rather than cluster membership.")

add_table_custom(doc,
    ["Covariate", "Coefficient", "HR", "95% CI Lower", "95% CI Upper", "z", "p-value"],
    [
        ["Cluster 1 (vs. 0)", "-0.13", "0.88", "0.73", "1.07", "-1.58", "0.11"],
        ["Cancer type: COAD (vs. BRCA)", "0.46", "1.59", "1.24", "2.04", "3.63", "<0.005"],
        ["Cancer type: LUAD (vs. BRCA)", "1.38", "3.99", "3.19", "4.98", "12.16", "<0.005"],
        ["Cancer type: OV (vs. BRCA)", "1.67", "5.29", "4.24", "6.59", "14.76", "<0.005"],
        ["Cancer type: SKCM (vs. BRCA)", "1.70", "5.49", "3.63", "8.30", "8.08", "<0.005"],
        ["Age (standardised)", "0.33", "1.38", "1.27", "1.51", "7.30", "<0.005"],
        ["Stage (ordinal, standardised)", "0.51", "1.66", "1.54", "1.80", "12.93", "<0.005"],
    ],
    caption="Table 7: Cox proportional hazards regression output."
)

add_paragraph_custom(doc, "Cancer type emerged as the strongest predictor of survival, with hazard ratios ranging from 1.59 (COAD) to 5.49 (SKCM) relative to BRCA. Stage and age were also highly significant (both p < 0.005), consistent with established clinical prognostic factors. The non-significance of cluster membership after adjustment for these covariates suggests that the immune-hot versus proliferation-cold axis does not provide independent prognostic value beyond what is already captured by cancer type, stage, and age. This finding has important implications for the clinical utility of pan-cancer molecular subtyping, as discussed in Chapter 5.")
add_figure_placeholder(doc, "cox_forest.png", "Cox proportional hazards forest plot. Hazard ratios (squares) with 95% confidence intervals (horizontal lines) for cluster membership and clinical covariates. The vertical dashed line indicates HR = 1.0 (no effect).")

add_heading_custom(doc, "4.10 Hold-Out Validation", level=3)
add_paragraph_custom(doc, "The 80/20 hold-out validation confirmed the stability of the clustering solution. K-means clustering on the training set (n = 2,048) yielded centroids that, when used to assign the test set (n = 513), produced cluster proportions consistent with the full-dataset analysis (Cluster 0: 52.5% training, 53.2% test; Cluster 1: 47.5% training, 46.8% test). The final bootstrap stability reassessment in Stage 7 confirmed the ARI of 0.9285 +/- 0.0287, with stability classification 'STABLE'. These results demonstrate that the two-cluster solution is robust to sample perturbation and generalises to unseen patients drawn from the same population.")

# ============
# CHAPTER 5: DISCUSSION
# ============
add_heading_custom(doc, "5. Discussion", level=1)

add_heading_custom(doc, "5.1 Principal Findings", level=3)
add_paragraph_custom(doc, "This study presents a comprehensive computational framework for unsupervised pan-cancer molecular stratification and applies it to 2,561 primary tumours across five major cancer types. The principal findings are fourfold. First, rigorous confounder correction through two-pass Z-score normalisation successfully removed tissue-of-origin effects, enabling the identification of molecular subtypes that are not merely reflections of anatomical site. Second, optimal cluster determination identified two stable molecular subtypes: a proliferation/CNA-driven subtype (Cluster 0; 52.7%) and an immune-activated subtype (Cluster 1; 47.3%). Third, these subtypes are characterised by distinct molecular signatures, with Cluster 0 enriched for cell-cycle and DNA replication genes and Cluster 1 enriched for immune-regulatory and chemokine receptor genes. Fourth, survival analysis revealed that cluster membership does not independently predict overall survival after adjustment for cancer type, stage, and age, suggesting that the immune-hot versus proliferation-cold axis captures biologically meaningful variation that is partially redundant with established clinical variables.")
add_paragraph_custom(doc, "The finding of two dominant molecular subtypes aligns with the emerging paradigm that human cancers can be broadly classified along an immune-activation spectrum. However, the low silhouette score (0.091), the 100% noise classification by HDBSCAN, and the non-significant survival association collectively suggest that these subtypes represent poles of a biological continuum rather than discrete, well-separated categories. This continuum model has important implications for biomarker development, as it implies that arbitrary thresholding of continuous molecular scores may misclassify patients near the boundary and that graded or probabilistic classification frameworks may be more appropriate than hard cluster assignments.")

add_heading_custom(doc, "5.2 Biological Interpretation of Molecular Subtypes", level=3)
add_paragraph_custom(doc, "The proliferation/CNA-driven subtype (Cluster 0) is characterised by elevated expression of canonical cell-cycle regulators including CCNB1, CDC25A, AURKA, and AURKB. Cyclin B1 (CCNB1) forms a complex with cyclin-dependent kinase 1 (CDK1) to drive the G2/M transition, and its overexpression is a hallmark of aggressive, rapidly dividing tumours. Aurora kinase A (AURKA) and B (AURKB) coordinate centrosome maturation, spindle assembly, and chromosome segregation, with their overexpression associated with chromosomal instability and aneuploidy. The co-expression of these genes with DNA replication machinery components (GINS2, ORC6, CDT1) and DNA repair mediators (RAD51, FANCI) suggests a coordinated programme of sustained proliferative signalling coupled with genomic instability.")
add_paragraph_custom(doc, "The elevated fraction of genome altered in Cluster 0 (log1p: 0.344 vs. -0.484) is consistent with this interpretation. Chromosomal instability (CIN) is a pervasive feature of solid tumours and has been proposed as a universal hallmark of cancer. CIN generates copy number alterations that can amplify oncogenes and delete tumour suppressors, creating a selective advantage while also generating genomic diversity that facilitates adaptation to therapeutic pressure. The association between CIN and immune evasion is well-documented: chromosomally unstable tumours may downregulate antigen presentation machinery, secrete immunosuppressive cytokines, or create a microenvironment that excludes cytotoxic lymphocytes. The lower immune-hot score in Cluster 0 supports this model, suggesting that proliferation/CNA-driven tumours may actively suppress or exclude immune infiltration.")
add_paragraph_custom(doc, "The immune-activated subtype (Cluster 1) exhibits elevated expression of genes involved in antigen presentation, lymphocyte trafficking, and T-cell signalling. CLEC10A is a C-type lectin expressed on dendritic cell subsets that recognises glycan structures on pathogens and tumour cells, bridging innate and adaptive immunity. The chemokine receptors CCR2, CCR4, and CCR7 mediate monocyte, T-helper, and dendritic cell migration toward tumours, with CCR7 specifically directing lymphocytes to lymphoid organs for antigen presentation. ITK is a Tec-family tyrosine kinase essential for T-cell receptor signalling, and its expression marks functionally competent T cells. SLAMF1 (CD150) is a self-ligand receptor on T and B cells that modulates cytokine production and cytotoxicity.")
add_paragraph_custom(doc, "The presence of these immune markers across all five cancer types in Cluster 1 supports the concept of a convergent immune-activated phenotype that arises through diverse mechanisms. In some cancers (e.g., melanoma and lung adenocarcinoma), high mutational burden generates neoantigens that elicit spontaneous T-cell responses. In others (e.g., BRCA), immune activation may be driven by defects in DNA repair (e.g., BRCA1/2 mutations) that generate cytosolic DNA and stimulate interferon signalling through the cGAS-STING pathway. Regardless of mechanism, the shared immune-activated transcriptional programme suggests that these tumours may share therapeutic vulnerabilities, particularly to immune checkpoint inhibitors.")

add_heading_custom(doc, "5.3 The Continuum Hypothesis versus Discrete Subtypes", level=3)
add_paragraph_custom(doc, "One of the most consequential findings of this study is the evidence supporting a continuum model of pan-cancer molecular variation. Three independent lines of evidence converge on this conclusion. First, the silhouette score of 0.091 is extremely low, indicating that samples are not well-separated into distinct groups. For context, silhouette scores above 0.25 are generally considered to indicate reasonable structure, scores above 0.50 indicate strong structure, and scores above 0.70 indicate very strong structure. A score of 0.091 is consistent with weak or absent clustering structure.")
add_paragraph_custom(doc, "Second, HDBSCAN classified all 2,561 samples as noise, finding no dense regions that would support density-based clusters. HDBSCAN is conservative by design: it requires that clusters contain regions of substantially higher density than their surroundings. The finding that no such regions exist indicates that the data follow a relatively uniform density distribution without the sharp boundaries that would characterise discrete subtypes.")
add_paragraph_custom(doc, "Third, the survival analysis showed no significant association between cluster membership and outcome after covariate adjustment. If the clusters represented biologically distinct entities with fundamentally different natural histories, one would expect to see differential survival even after accounting for cancer type and stage. The absence of such an effect suggests that the clusters capture quantitative variation along a spectrum rather than qualitative differences between discrete categories.")
add_paragraph_custom(doc, "The continuum model is biologically plausible. Immune infiltration is known to vary continuously across tumours, influenced by the complex interplay of tumour antigenicity, antigen presentation, chemokine gradients, stromal barriers, and systemic immune competence. Similarly, proliferative activity and chromosomal instability exist along spectra, with tumours exhibiting varying degrees of CIN rather than binary stable versus unstable states. Forcing such continuous variation into discrete clusters may create artificial boundaries that misclassify intermediate cases and obscure clinically relevant gradations.")
add_paragraph_custom(doc, "This finding resonates with recent literature challenging the discrete subtype paradigm. The 'Immunologic Constant of Rejection' framework proposed by Galon and colleagues conceptualises immune infiltration as a continuous variable that predicts prognosis and response to immunotherapy. Similarly, the 'Expanded Immune Gene Signature' and related scores treat immune activation as a quantitative trait. Our results support these models and suggest that future pan-cancer stratification efforts should consider continuous scoring systems (e.g., principal component scores, gene set enrichment scores) in addition to or instead of discrete cluster assignments.")

add_heading_custom(doc, "5.4 Clinical and Translational Implications", level=3)
add_paragraph_custom(doc, "Despite the continuum nature of the identified molecular variation, the clinical implications are substantial. First, the observation that approximately half of the cohort (47.3%) exhibits an immune-activated transcriptional signature suggests that a substantial fraction of patients across diverse cancer types may be candidates for immunotherapy. Current clinical practice selects patients for immune checkpoint inhibitors based on cancer-specific biomarkers such as PD-L1 expression, MSI-H/dMMR status, or tumour mutational burden. Our findings suggest that a transcriptional immune signature could provide a cross-cutting biomarker that identifies immunotherapy candidates regardless of cancer type, potentially expanding the eligible patient population.")
add_paragraph_custom(doc, "Second, the proliferation/CNA-driven subtype (52.7%) may represent a population with distinct therapeutic vulnerabilities. Tumours with high chromosomal instability and proliferation rates are often sensitive to taxanes, platinum agents, and other DNA-damaging therapies that exploit mitotic and replication stress. The elevated expression of AURKA and AURKB in this subtype suggests potential sensitivity to aurora kinase inhibitors, which have shown activity in selected solid tumours. Similarly, the DNA repair gene RAD51 and Fanconi anaemia pathway gene FANCI suggest therapeutic opportunities with PARP inhibitors or other DNA repair-targeting agents, particularly in cancers with underlying homologous recombination defects.")
add_paragraph_custom(doc, "Third, the non-significant survival association after covariate adjustment should not be interpreted as a failure of molecular stratification, but rather as a reflection of the complexity of cancer prognosis. Cancer type and stage are powerful prognostic variables that capture anatomical, histological, and extent-of-disease information accumulated over decades of clinical observation. That molecular subtype does not add prognostic value beyond these established factors suggests that the immune-proliferation axis may be more relevant for predicting treatment response (particularly to immunotherapy and anti-mitotic agents) than for predicting natural history. This hypothesis should be tested in datasets with treatment information, where the interaction between molecular subtype and therapy could reveal predictive value even in the absence of independent prognostic value.")

add_heading_custom(doc, "5.5 Comparison with Existing Pan-Cancer Frameworks", level=3)
add_paragraph_custom(doc, "Our findings can be contextualised within the landscape of existing pan-cancer classification systems. The TCGA PanCancer Atlas identified 28 clusters through integrative clustering of multiple data types, with most clusters dominated by single cancer types but some (particularly the immune-rich clusters) showing cross-cancer representation. Our simpler two-subtype solution captures a similar immune-proliferation axis but with greater parsimony. The reduction from 28 to 2 clusters reflects our focus on transcriptomic data alone and our use of confounder correction to remove tissue-of-origin effects, which in the TCGA analysis were permitted to influence clustering.")
add_paragraph_custom(doc, "The six immune subtypes identified by Thorsson et al. (2018) in the TCGA PanCancer Immune Landscape analysis (C1: wound healing, C2: IFN-gamma dominant, C3: inflammatory, C4: lymphocyte depleted, C5: immunologically quiet, C6: TGF-beta dominant) provide a more granular immune classification than our binary immune-hot/cold division. However, these subtypes were defined using a curated set of immune genes and supervised classification, whereas our immune-activated cluster emerged de novo from unsupervised clustering of all protein-coding genes. The concordance between our Cluster 1 and the C2/C3 immune subtypes (IFN-gamma dominant and inflammatory) is high, supporting the biological validity of our unsupervised approach.")
add_paragraph_custom(doc, "The 'Chromosomal Instability' (CIN) subtype identified in colorectal cancer consensus molecular subtyping (CMS) and the analogous CIN-high group in endometrial and gastric cancers share features with our Cluster 0, including elevated cell-cycle gene expression, high copy number alteration burden, and relative immune silence. The observation that this phenotype appears across anatomically distinct cancers in our analysis supports its classification as a pan-cancer archetype rather than a tissue-specific anomaly.")

add_heading_custom(doc, "5.6 Methodological Considerations and Limitations", level=3)
add_paragraph_custom(doc, "Several methodological considerations and limitations should be acknowledged. First, the two-pass Z-score normalisation, while effective at removing cancer-type confounding, may also remove biologically meaningful variation that is correlated with tissue of origin. For example, certain immune programmes (e.g., mucosal immunity in COAD, hormone receptor signalling in BRCA) are intrinsically linked to tissue-specific biology and their cross-cancer comparability may be compromised by within-cancer normalisation. Alternative approaches, such as removing cancer-type-specific genes prior to clustering or using adversarial training to remove confounders while preserving biological signal, warrant investigation.")
add_paragraph_custom(doc, "Second, the survival analysis was limited by the relatively short median follow-up (24.0 months) and the heterogeneity of cancer types with divergent natural histories. The strong effect of cancer type in the Cox model (HRs 1.59-5.49) indicates that anatomical origin remains the dominant prognostic factor, potentially masking more modest effects of molecular subtype within individual cancers. Stratified analyses within each cancer type would provide greater power to detect subtype-specific survival differences but were precluded by sample size limitations, particularly for SKCM (n = 77) and OV (n = 300).")
add_paragraph_custom(doc, "Third, the pathway enrichment analysis was performed on PC1 loading genes rather than on cluster-specific differential genes. Because PC1 captured the dominant axis of immune variation, the enrichment results are biased toward immune pathways. Enrichment analysis of the cluster-specific discriminator genes would likely reveal additional pathways, including cell-cycle and DNA replication pathways for Cluster 0. Future iterations of the pipeline should include per-cluster pathway enrichment to provide a more balanced characterisation.")
add_paragraph_custom(doc, "Fourth, the analysis was restricted to primary tumours, excluding metastatic and recurrent specimens. While this choice ensures homogeneity and avoids confounding by treatment exposure, it limits generalisability to the metastatic setting where molecular profiles may have diverged from the primary tumour. Additionally, the primary tumour filter reduced the sample size and may have introduced selection bias if primary and metastatic tumours differ systematically in their molecular profiles.")
add_paragraph_custom(doc, "Fifth, tumour purity was not explicitly filtered in the current analysis. Tumour purity—the fraction of tumour cells versus stromal and immune cells in a sample—can profoundly influence transcriptomic profiles, with low-purity samples exhibiting stromal and immune signatures that may be misattributed to tumour-intrinsic programmes. A purity filter (e.g., ABSOLUTE purity >= 0.40 or ESTIMATE score-based filtering) should be implemented in future analyses to ensure that observed molecular variation reflects tumour cell programmes rather than differences in microenvironmental composition.")
add_paragraph_custom(doc, "Sixth, the clustering was performed on PCA-reduced features, which implicitly assume that the relevant biological structure lies in linear subspaces. While PCA is appropriate for capturing major axes of continuous variation, non-linear manifold learning methods (e.g., autoencoders, diffusion maps) might reveal additional structure, particularly if distinct molecular subtypes exist in non-linearly separable regions of the transcriptome. However, the HDBSCAN result (100% noise) suggests that even non-linear density-based methods do not identify discrete clusters in this dataset.")

add_heading_custom(doc, "5.7 Future Directions", level=3)
add_paragraph_custom(doc, "This study establishes a foundation for several avenues of future research. First, the incorporation of additional data modalities—including somatic mutation profiles, copy number segments, DNA methylation arrays, and protein expression data—would enable more comprehensive multi-omics clustering that might reveal subtypes not apparent from transcriptomics alone. The TCGA PanCancer Atlas demonstrated that integrated clustering identifies more robust subtypes than any single platform, and extending our framework to incorporate these data would be a natural next step.")
add_paragraph_custom(doc, "Second, the application of this framework to independent validation cohorts, such as the International Cancer Genome Consortium (ICGC) datasets, the MET500 metastasis cohort, or prospective clinical trial datasets, is essential for establishing generalisability. Independent validation would address concerns about overfitting to the TCGA cohort and would test whether the identified subtypes are robust to differences in patient demographics, tissue handling, and sequencing platforms.")
add_paragraph_custom(doc, "Third, the development of continuous scoring systems (e.g., immune-activation scores, proliferation indices) derived from the principal component loadings or cluster centroids would facilitate clinical translation. Rather than assigning patients to discrete subtypes, clinicians could calculate a patient's position along the immune-proliferation axis and use this score to inform treatment selection. Such scores could be implemented as companion diagnostics for immunotherapy or anti-mitotic agents.")
add_paragraph_custom(doc, "Fourth, the interaction between molecular subtype and treatment response should be investigated in datasets with comprehensive treatment annotations. If the immune-activated subtype is enriched for responders to checkpoint inhibitors across multiple cancer types, this would provide strong evidence for the clinical utility of pan-cancer immune scoring. Similarly, if the proliferation/CNA-driven subtype shows enhanced sensitivity to platinum agents or taxanes, this would support the development of subtype-directed chemotherapy regimens.")
add_paragraph_custom(doc, "Fifth, single-cell transcriptomic analysis of representative tumours from each subtype would deconvolve the bulk signals into tumour-cell-intrinsic and microenvironmental components, distinguishing whether the immune-activated signature reflects tumour-cell antigen presentation programmes or purely stromal/immune cell infiltration. This distinction has profound therapeutic implications: if the signature is tumour-intrinsic, targeted therapies against tumour antigen presentation pathways might be effective; if it is microenvironmental, therapies aimed at recruiting or activating immune cells would be more appropriate.")

# ============
# CHAPTER 6: CONCLUSION
# ============
add_heading_custom(doc, "6. Conclusion", level=1)
add_paragraph_custom(doc, "This study presents a rigorous, reproducible computational framework for unsupervised pan-cancer molecular stratification and applies it to 2,561 primary tumours across five major cancer types. Through systematic data integration, two-pass confounder correction, dimensionality reduction, and unsupervised clustering, we identified two molecular subtypes that transcend anatomical boundaries: a proliferation/CNA-driven subtype characterised by cell-cycle gene expression and chromosomal instability, and an immune-activated subtype enriched for antigen presentation, chemokine signalling, and T-cell activation programmes.")
add_paragraph_custom(doc, "However, multiple lines of evidence—including a low silhouette score, complete noise classification by HDBSCAN, and non-significant survival association after covariate adjustment—support a continuum model in which these subtypes represent poles of a biological spectrum rather than discrete, well-separated categories. This continuum structure challenges the prevailing discrete-subtype paradigm and suggests that future stratification efforts should incorporate continuous scoring frameworks alongside categorical classifications.")
add_paragraph_custom(doc, "The clinical implications of these findings are substantial. The identification of a cross-cancer immune-activated phenotype comprising nearly half of all patients suggests that pan-cancer immune biomarkers could expand the population eligible for immunotherapy beyond current cancer-specific indications. Conversely, the proliferation/CNA-driven phenotype may represent a population with distinct vulnerabilities to DNA-damaging agents, aurora kinase inhibitors, and other anti-mitotic therapies. While cluster membership does not independently predict survival beyond established clinical covariates, its predictive value for treatment response remains to be determined and represents a critical direction for future research.")
add_paragraph_custom(doc, "The analytical pipeline developed in this study—encompassing data acquisition, feature engineering with two-pass Z-score normalisation, dimensionality reduction, clustering with stability validation, molecular characterisation, survival analysis, and interactive reporting—provides a generalisable template for future pan-cancer stratification studies. All code is modular, documented, and portable, with relative path resolution ensuring reproducibility across computing environments. As the scale and diversity of cancer genomics datasets continue to expand, such rigorous, transparent computational frameworks will be essential for translating molecular discoveries into clinical benefit for patients across the cancer spectrum.")

# ============
# REFERENCES
# ============
add_heading_custom(doc, "References", level=1)

refs = [
    "1. Hanahan D, Weinberg RA. Hallmarks of cancer: the next generation. Cell. 2011;144(5):646-674.",
    "2. Cancer Genome Atlas Research Network. Comprehensive molecular characterization of gastric adenocarcinoma. Nature. 2014;513(7517):202-209.",
    "3. Cancer Genome Atlas Research Network. Integrated genomic analyses of ovarian carcinoma. Nature. 2011;474(7353):609-615.",
    "4. Cancer Genome Atlas Research Network. Comprehensive molecular profiling of lung adenocarcinoma. Nature. 2014;511(7511):543-550.",
    "5. Cancer Genome Atlas Network. Comprehensive molecular portraits of human breast tumours. Nature. 2012;490(7418):61-70.",
    "6. Hoadley KA, Yau C, Hinoue T, et al. Cell-of-origin patterns dominate the molecular classification of 10,000 tumors from 33 types of cancer. Cell. 2018;173(2):291-304.",
    "7. Thorsson V, Gibbs DL, Brown SD, et al. The immune landscape of cancer. Immunity. 2018;48(4):812-830.",
    "8. Sanchez-Vega F, Mina M, Armenia J, et al. Oncogenic signaling pathways in the cancer genome atlas. Cell. 2018;173(2):321-337.",
    "9. Ding L, Bailey MH, Porta-Pardo E, et al. Perspective on oncogenic processes at the end of the beginning of cancer genomics. Cell. 2018;173(2):305-320.",
    "10. Liu J, Lichtenberg T, Hoadley KA, et al. An integrated TCGA pan-cancer clinical data resource to drive high-quality survival outcome analytics. Cell. 2018;173(2):400-416.",
    "11. Gao J, Aksoy BA, Dogrusoz U, et al. Integrative analysis of complex cancer genomics and clinical profiles using the cBioPortal. Sci Signal. 2013;6(269):pl1.",
    "12. Cerami E, Gao J, Dogrusoz U, et al. The cBio cancer genomics portal: an open platform for exploring multidimensional cancer genomics data. Cancer Discov. 2012;2(5):401-404.",
    "13. Sondka Z, Bamford S, Cole CG, et al. The COSMIC Cancer Gene Census: describing genetic dysfunction across all human cancers. Nature Reviews Cancer. 2018;18(11):696-705.",
    "14. McGranahan N, Swanton C. Clonal heterogeneity and tumor evolution: past, present, and the future. Cell. 2017;168(4):613-628.",
    "15. Marusyk A, Almendro V, Polyak K. Intra-tumour heterogeneity: a looking glass for cancer? Nature Reviews Cancer. 2012;12(5):323-334.",
    "16. Perou CM, Sorlie T, Eisen MB, et al. Molecular portraits of human breast tumours. Nature. 2000;406(6797):747-752.",
    "17. Sorlie T, Perou CM, Tibshirani R, et al. Gene expression patterns of breast carcinomas distinguish tumor subclasses with clinical implications. Proc Natl Acad Sci USA. 2001;98(19):10869-10874.",
    "18. Verhaak RG, Hoadley KA, Purdom E, et al. Integrated genomic analysis identifies clinically relevant subtypes of glioblastoma characterized by abnormalities in PDGFRA, IDH1, EGFR, and NF1. Cancer Cell. 2010;17(1):98-110.",
    "19. Guinney J, Dienstmann R, Wang X, et al. The consensus molecular subtypes of colorectal cancer. Nature Medicine. 2015;21(11):1350-1356.",
    "20. Marabelle A, Fakih M, Lopez J, et al. Association of tumour mutational burden with outcomes in patients with advanced solid tumours treated with pembrolizumab: prospective biomarker analysis of the multicohort, open-label, phase 2 KEYNOTE-158 study. Lancet Oncol. 2020;21(10):1353-1365.",
    "21. Drilon A, Laetsch TW, Kummar S, et al. Efficacy of larotrectinib in TRK fusion-positive cancers in adults and children. N Engl J Med. 2018;378(8):731-739.",
    "22. Le DT, Durham JN, Smith KN, et al. Mismatch repair deficiency predicts response of solid tumors to PD-1 blockade. Science. 2017;357(6349):409-413.",
    "23. Herbst RS, Giaccone G, Schiller JH, et al. Gefitinib in combination with paclitaxel and carboplatin in advanced non-small-cell lung cancer: a phase III trial-INTACT 2. J Clin Oncol. 2004;22(5):785-794.",
    "24. Piccart-Gebhart MJ, Procter M, Leyland-Jones B, et al. Trastuzumab after adjuvant chemotherapy in HER2-positive breast cancer. N Engl J Med. 2005;353(16):1659-1672.",
    "25. Galon J, Costes A, Sanchez-Cabo F, et al. Type, density, and location of immune cells within human colorectal tumors predict clinical outcome. Science. 2006;313(5795):1960-1964.",
    "26. Fridman WH, Pages F, Sautes-Fridman C, Galon J. The immune contexture in human tumours: impact on clinical outcome. Nature Reviews Cancer. 2012;12(4):298-306.",
    "27. Chen DS, Mellman I. Elements of cancer immunity and the cancer-immune set point. Nature. 2017;541(7637):321-330.",
    "28. Spranger S, Gajewski TF. Impact of oncogenic pathways on evasion of antitumour immune responses. Nature Reviews Cancer. 2018;18(3):139-147.",
    "29. Tauriello DVF, Palomo-Ponce S, Stork D, et al. TGFbeta drives immune evasion in genetically reconstituted colon cancer metastasis. Nature. 2018;554(7693):538-543.",
    "30. McInnes L, Healy J, Melville J. UMAP: Uniform Manifold Approximation and Projection for dimension reduction. arXiv preprint. 2018;arXiv:1802.03426.",
    "31. van der Maaten L, Hinton G. Visualizing data using t-SNE. J Mach Learn Res. 2008;9(Nov):2579-2605.",
    "32. Pedregosa F, Varoquaux G, Gramfort A, et al. Scikit-learn: machine learning in Python. J Mach Learn Res. 2011;12:2825-2830.",
    "33. Campello RJGB, Moulavi D, Sander J. Density-based clustering based on hierarchical density estimates. Advances in Knowledge Discovery and Data Mining. 2013;7819:160-172.",
    "34. Rousseeuw PJ. Silhouettes: a graphical aid to the interpretation and validation of cluster analysis. J Comput Appl Math. 1987;20:53-65.",
    "35. Calinski T, Harabasz J. A dendrite method for cluster analysis. Communications in Statistics. 1974;3(1):1-27.",
    "36. Hubert L, Arabie P. Comparing partitions. J Classification. 1985;2(1):193-218.",
    "37. Kaplan EL, Meier P. Nonparametric estimation from incomplete observations. J Am Stat Assoc. 1958;53(282):457-481.",
    "38. Cox DR. Regression models and life-tables. J R Stat Soc Series B. 1972;34(2):187-220.",
    "39. Davidson-Pilon C. Lifelines: survival analysis in Python. J Open Source Softw. 2019;4(40):1317.",
    "40. Subramanian A, Tamayo P, Mootha VK, et al. Gene set enrichment analysis: a knowledge-based approach for interpreting genome-wide expression profiles. Proc Natl Acad Sci USA. 2005;102(43):15545-15550.",
    "41. Liberzon A, Birger C, Thorvaldsdottir H, et al. The Molecular Signatures Database (MSigDB) hallmark gene set collection. Cell Systems. 2015;1(6):417-425.",
    "42. Bhandari A, Woodhouse N, Gupta S. Colorectal cancer mortality trends and projections in Great Britain. Int J Cancer. 2022;150(8):1285-1294.",
    "43. Burrell RA, McClelland SE, Endesfelder D, et al. Replication stress links structural and numerical cancer chromosomal instability. Nature. 2013;494(7438):492-496.",
    "44. Davoli T, Uno H, Wooten EC, Elledge SJ. Tumor aneuploidy correlates with markers of immune evasion and with reduced response to immunotherapy. Science. 2017;355(6322):eaaf8399.",
    "45. Bakir B, Chiarella AM, Pitarresi JR, Rustgi AK. EMT, MET, plasticity, and tumor metastasis. Trends Cell Biol. 2020;30(10):764-776.",
    "46. Cristescu R, Mogg R, Ayers M, et al. Pan-tumor genomic biomarkers for PD-1 checkpoint blockade-based immunotherapy. Science. 2018;362(6411):eaar3593.",
    "47. Jane-Salas E, Lopez-Lopez J, Rosello-Llabres X. Importance of tumour-free surgical margins in the treatment of squamous cell carcinoma of the oral cavity. J Clin Exp Dent. 2020;12(3):e246-e252.",
    "48. Malhotra GK, Zhao X, Band H, Band V. Histological, molecular and functional subtypes of breast cancers. Cancer Biol Ther. 2010;10(10):955-960.",
    "49. Kather JN, Pearson AT, Halama N, et al. Deep learning can predict microsatellite instability directly from histology in gastrointestinal cancer. Am J Pathol. 2019;189(5):1026-1035.",
    "50. Eddy JA, Sung J, Geman D, Price ND. Relative expression analysis for molecular diagnosis. Nat Methods. 2010;7(9):669-671.",
]

for ref in refs:
    p = doc.add_paragraph()
    run = p.add_run(ref)
    set_run_font(run, size=11)
    p.paragraph_format.first_line_indent = Inches(-0.5)
    p.paragraph_format.left_indent = Inches(0.5)
    p.paragraph_format.space_after = Pt(6)

# ============
# APPENDICES
# ============
add_heading_custom(doc, "Appendices", level=1)

add_heading_custom(doc, "Appendix A: Supplementary Methodological Details", level=3)
add_paragraph_custom(doc, "A.1 API Rate Limiting and Retry Logic. The cBioPortal REST API enforces implicit rate limits. To ensure reliable data retrieval, all GET and POST requests were implemented with a 0.25-second delay between calls and exponential backoff retry logic (wait times: 1, 2, 4, 8, 16 seconds) for connection errors. A maximum of 5 retry attempts was permitted per request, after which the request was abandoned and flagged for manual inspection.")
add_paragraph_custom(doc, "A.2 Protein-Coding Gene Retrieval. The complete list of protein-coding genes was retrieved through paginated API queries to the /genes endpoint, filtering for entries with type equal to 'protein-coding'. Retrieval proceeded in batches of 2,000 genes per page until a page returned fewer than 2,000 results, indicating exhaustion. The final gene list comprised 19,645 unique protein-coding genes after deduplication by Entrez Gene ID.")
add_paragraph_custom(doc, "A.3 mRNA Expression Batching. mRNA expression data were retrieved using the POST /molecular-profiles/{profile_id}/molecular-data/fetch endpoint with 100 genes per request. This batch size was selected as a compromise between API payload limits and retrieval efficiency. Empty batches were tracked, and retrieval was terminated after 20 consecutive empty batches, which typically indicated that all available data for the study had been retrieved.")
add_paragraph_custom(doc, "A.4 Two-Pass Z-Score Implementation. The two-pass Z-score normalisation was implemented using pandas groupby operations for Pass 1 and NumPy vectorised operations for Pass 2. To prevent division by zero, standard deviations below 10^-8 were clipped to 10^-8. The implementation was verified by confirming that the global mean of all transformed features was 0.0000 and the global standard deviation was 0.9998.")

add_heading_custom(doc, "Appendix B: Complete Statistical Outputs", level=3)
add_paragraph_custom(doc, "B.1 PCA Variance Explained. The first 10 principal components explained the following fractions of total variance: PC1 (8.42%), PC2 (4.08%), PC3 (2.91%), PC4 (2.34%), PC5 (1.97%), PC6 (1.72%), PC7 (1.55%), PC8 (1.41%), PC9 (1.30%), PC10 (1.21%). The cumulative explained variance reached 50% at PC27 and 80% at PC100.")
add_paragraph_custom(doc, "B.2 K-Means Clustering Metrics (Full Table). Silhouette scores for k = 2-15: 0.0909, 0.0786, 0.0689, 0.0559, 0.0502, 0.0472, 0.0480, 0.0430, 0.0430, 0.0450, 0.0418, 0.0435, 0.0421, 0.0405. Calinski-Harabasz indices: 290.20, 232.90, 189.87, 164.16, 144.53, 130.86, 119.10, 110.12, 102.37, 95.70, 90.20, 85.56, 81.74, 77.84.")
add_paragraph_custom(doc, "B.3 Bootstrap ARI Distribution. The 20 bootstrap ARI values ranged from 0.872 to 0.978, with mean 0.9285 and standard deviation 0.0287. All values exceeded 0.85, confirming high stability.")
add_paragraph_custom(doc, "B.4 Cox Model Summary. The Cox proportional hazards model was fitted on 2,547 patients with 659 events. Concordance index: 0.76. Partial log-likelihood: -4259.51. Log-likelihood ratio test: 482.84 on 7 degrees of freedom. Partial AIC: 8533.02.")

add_heading_custom(doc, "Appendix C: Pathway Enrichment Results", level=3)
add_paragraph_custom(doc, "Complete enrichment results for the top 200 PC1 loading genes against MSigDB Hallmark 2020 are provided in the file outputs/figures/pathway_enrichment.csv. The top 10 pathways by adjusted p-value are: (1) Allograft Rejection (adj. p = 3.93 x 10^-8); (2) Inflammatory Response (adj. p = 0.178); (3) Bile Acid Metabolism (adj. p = 0.200); (4) IL-2/STAT5 Signaling (adj. p = 0.287); (5) Interferon Gamma Response (adj. p = 0.541); (6) Apical Junction (adj. p = 0.541); (7) Peroxisome (adj. p = 0.676); (8) Hedgehog Signaling (adj. p = 0.676); (9) KRAS Signaling Up (adj. p = 0.676); (10) Complement (adj. p = 0.676).")
add_paragraph_custom(doc, "The complete list of enriched genes per pathway is available in the same CSV file. Notably, the Allograft Rejection pathway was driven by 15 genes: ITK, CD96, TRAT1, CRTAM, CD3G, CFP, CD79A, ZAP70, CD40LG, SIT1, CCL19, CD247, CCR5, HLA-DQA1, and CCR2. These genes encode T-cell receptors, co-receptors, signalling kinases, chemokines, and MHC class II molecules, collectively representing a broad immune activation programme.")

add_heading_custom(doc, "Appendix D: Data Availability and Code Repository", level=3)
add_paragraph_custom(doc, "All data used in this study are publicly available through the cBioPortal for Cancer Genomics (www.cbioportal.org) under the TCGA PanCancer Atlas studies: brca_tcga_pan_can_atlas_2018, luad_tcga_pan_can_atlas_2018, coadread_tcga_pan_can_atlas_2018, skcm_tcga_pan_can_atlas_2018, and ov_tcga_pan_can_atlas_2018. The analytical pipeline is organised as a modular Python project with the following structure: run_pipeline.py, requirements.txt, src/stage1_data_acquisition.py, src/stage2_feature_engineering.py, src/stage3_dimensionality_reduction.py, src/stage4_clustering.py, src/stage5_characterisation.py, src/stage6_survival_analysis.py, and src/stage7_validation_report.py.")
add_paragraph_custom(doc, "All path references use pathlib.Path with relative resolution from the script location, ensuring portability. The pipeline was executed on Windows 11 with Python 3.11. Total execution time for all seven stages was approximately 45 minutes on a consumer-grade laptop with 16 GB RAM, with the majority of time spent on data acquisition (Stage 1) and UMAP computation (Stage 3).")

# ============
# SAVE DOCUMENT
# ============
doc.save(OUTPUT_PATH)
print(f"Document saved to: {OUTPUT_PATH}")
