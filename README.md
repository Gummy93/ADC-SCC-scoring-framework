# ADC–SCC scoring framework for lung cancer

Adenocarcinoma-to-squamous transdifferentiation (AST) and lineage plasticity in lung cancer motivate the investigation of intermediate and cross-lineage features in lung adenocarcinoma (ADC) and squamous cell carcinoma (SCC).

This study develops a transcriptome-derived ADC–SCC score that reflects relative transcriptional similarity to ADC and SCC. Using TCGA-LUAD and TCGA-LUSC datasets, we examine the associations between the score, histopathological features and genomic alterations. An independent Taiwanese adenosquamous carcinoma (ASC) cohort provides an additional setting to investigate mixed histology.

## Workflow

[![RNA and H&E modeling, genomic comparisons and external validation](docs/figures/workflow.png)](docs/figures/workflow.png)

*Figure 1. Click the workflow to view it at full resolution.*

The RNA analysis compares six classifiers using ten repetitions of 10-fold cross-validation. Averaged out-of-fold probabilities from the random forest provide a continuous score for comparing molecular predictions with the original histology. External analyses use GEO datasets and DepMap cell lines.

The H&E analysis uses Prov-GigaPath embeddings at two scales. Tile classifications estimate the fraction of retained tiles classified as ADC or SCC. Slide models assign a probability to each whole slide.

## RNA and genomic analyses

| Notebook | What to look for |
| --- | --- |
| [TCGA lung analysis](RNA/TCGA_lung_clustering_redo.ipynb) | Expression preprocessing, classifier comparison, repeated cross-validation, and PCA |
| [TCGA-trained RNA model](RNA/TCGA_as_train.ipynb) | Random forest prediction, external datasets, and pathway enrichment |
| [Genomic characterization](Genomics/TCGA_omics_data_analysis.ipynb) | Mutations, copy-number variation and chromosome 3 alterations in relation to expression and RNA scores |

## H&E analyses

| Stage | Entry points |
| --- | --- |
| Extract H&E embeddings | Use the [TCGA-LUAD](Histology/Embeddings/tcga_luad_HnE2embed.ipynb), [TCGA-LUSC](Histology/Embeddings/tcga_lusc_HnE2embed.ipynb) or [TVGH-ASC](Histology/Embeddings/tvgh_asc_HnE2embed.ipynb) notebook to tile whole-slide images and extract tile and slide embeddings with Prov-GigaPath. |
| Prepare tiles | [Build tile matrices](Histology/Tiles/make_tile_matrix.ipynb) for LUAD, LUSC and ASC. |
| Identify tumor tissue | [Train the tumor/normal classifier](Histology/Tiles/tcga_TN_tile_model.ipynb) and map predictions onto tissue sections. |
| Predict histology | [Classify ADC and SCC tiles](Histology/Tiles/tcga_adscc_tile_model_rmN.ipynb) and examine spatial predictions in ASC. |
| Recompute slide embeddings | After tumor/normal filtering, run the [TCGA](Histology/Slides/redo_tile2slide_embed_rmN.py) or [ASC](Histology/Slides/redo_asc_tile2slide_embed_rmN.py) script using the retained tiles. |
| Compare modalities | [Analyze slide embeddings](Histology/Slides/NSCLC_HnE_rmN.ipynb) and compare image predictions with RNA-based groups. |

## Prediction results

[Download the prediction workbook (Excel)](results/pred_result_all.xlsx)

The workbook brings together RNA and H&E predictions for TCGA and reports H&E predictions for the independent ASC cohort. Counts refer to data rows. The four TCGA subgroup sheets partition the first sheet by original histology and RNA prediction.

| Worksheet | Rows | Contents |
| --- | ---: | --- |
| `Predict result TCGA` | 1,352 | Sample and slide identifiers, original histology, RNA and slide predictions, tile counts, percentages and scores |
| `LUAD` | 711 | LUAD predicted as LUAD by the RNA model |
| `LUSC` | 582 | LUSC predicted as LUSC by the RNA model |
| `LUAD_pLUSC` | 17 | LUAD predicted as LUSC by the RNA model |
| `LUSC_pLUAD` | 42 | LUSC predicted as LUAD by the RNA model |
| `Predict result ASC` | 30 | ASC slide predictions, tumor and normal tile summaries, LUAD and LUSC tile percentages, and mean AC–SCC scores |

## Computational environment

The revised analyses used three Python environments. The linked files list the main packages and versions used in each analysis.

| Environment | Python | Analysis steps |
| --- | --- | --- |
| [`py310`](environments/requirements_py310.txt) | 3.10.18 | RNA-seq preprocessing, classification and external validation, enrichment analysis, mutation and copy-number analyses, and patient-level sensitivity analysis |
| `gigapath` | 3.9.25 | Whole-slide image tiling, tile embedding extraction and slide embedding inference after tile filtering |
| [`jupyter_env`](environments/requirements_jupyter_env.txt) | 3.11.18 | Tile matrix assembly, tumor/normal filtering, tile and slide classification with patient-grouped 10-fold cross-validation, probability aggregation, tile maps and RNA–H&E comparisons |

We used the unmodified [Prov-GigaPath implementation](https://github.com/prov-gigapath/prov-gigapath#install) with the pretrained [`prov-gigapath/prov-gigapath` model](https://huggingface.co/prov-gigapath/prov-gigapath). The slide embedding rerun used `gigapath==0.1.0`. See the [official installation instructions](https://github.com/prov-gigapath/prov-gigapath#install) for dependencies.

## Running an analysis

1. Choose an entry point above and inspect its imports. Set up Python, Jupyter and the packages used in that analysis. Slide inference also requires PyTorch and access to [Prov-GigaPath](https://github.com/prov-gigapath/prov-gigapath) through your own Hugging Face account.
2. Supply the input datasets, intermediate files and model weights separately. Check the working directory and output paths before running cells. For example, the TCGA lung notebook reads `TCGA-LUAD_tpm_unstranded.csv` and `TCGA-LUSC_tpm_unstranded.csv` locally. The RNA model reads `../TCGA data/Redo_RNA_model/TCGA-LUAD-LUSC_data_pcgs.csv` as a tab-separated file.
3. For image analyses, prepare the tile features, coordinates and retained-tile lists expected by the selected script. When comparing modalities, verify sample identifiers and the class represented by each probability.
