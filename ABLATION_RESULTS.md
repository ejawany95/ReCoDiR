# Ablation studies and additional analyses

Supplementary experimental results for **ReCoDiR: Relational Evidence, Compensation, and Refinement for Missing-Modality Brain Tumor Segmentation (ACM SAC 2027)**.

Sections 1–6 report BraTS2023 ablations and mechanism analyses (seed 1000). Sections 7–9 describe the dataset audit, multi-seed benchmarks, and computational efficiency. Dice is expressed as a percentage unless otherwise stated; AVG denotes the mean of WT, TC and ET. Differences are in percentage points (pp). The ablation results are distinct from the multi-seed main benchmark.

## Contents

- [1. Component ablations](#1-component-ablations)
- [2. RG-CSF branch and selection-head analysis](#2-rg-csf-branch-and-selection-head-analysis)
- [3. Paired comparisons at 1,000 epochs](#3-paired-comparisons-at-1000-epochs)
- [4. MLC and modality availability](#4-mlc-and-modality-availability)
- [5. Entropy-guided refinement](#5-entropy-guided-refinement)
- [6. Region-associated spatial selection](#6-region-associated-spatial-selection)
- [7. Dataset and experimental protocols](#7-dataset-and-experimental-protocols)
- [8. Extended quantitative results](#8-extended-quantitative-results)
- [9. Computational efficiency](#9-computational-efficiency)

## 1. Component ablations

| Configuration | WT (100) | TC (100) | ET (100) | AVG (100) | WT (1,000) | TC (1,000) | ET (1,000) | AVG (1,000) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Masked-mean residual model | 86.31 | 77.40 | 64.08 | 75.93 | 89.47 | 84.22 | 71.66 | 81.78 |
| RG-CSF | 86.98 | 78.02 | 65.14 | 76.71 | 89.49 | 84.19 | 71.58 | 81.75 |
| RG-CSF + MLC | 87.06 | 77.69 | 64.81 | 76.52 | 89.36 | 84.25 | 71.64 | 81.75 |
| Full without MLC | 87.19 | 78.46 | 65.33 | 76.99 | 89.48 | 84.53 | 71.82 | 81.95 |
| Full with DS only (no refinement) | 87.18 | 78.16 | 65.35 | 76.90 | 89.53 | 84.31 | 71.61 | 81.82 |
| Full with uniform latent weights | 87.10 | 78.20 | 65.38 | 76.89 | 89.51 | 84.50 | 71.96 | 81.99 |
| Full without latent loss | 87.22 | 78.18 | 65.19 | 76.86 | 89.39 | 84.42 | 71.84 | 81.88 |
| Full without DS | 86.54 | 78.01 | 64.88 | 76.48 | 89.25 | 84.27 | 71.91 | 81.81 |
| Full with entropy-free refinement | 87.09 | 77.42 | 64.60 | 76.37 | 89.54 | 84.34 | 71.50 | 81.80 |
| Full ReCoDiR | 87.20 | 78.29 | 65.17 | 76.89 | 89.65 | 84.54 | 71.97 | 82.05 |

DS denotes deep supervision. Uniform weighting replaces marginal-gain weighting; no latent loss sets the auxiliary latent loss coefficient to zero while retaining MLC. The entropy-free control retains residual refinement without entropy weighting. DS-only retains RG-CSF and MLC.

## 2. RG-CSF branch and selection-head analysis

### Branch analysis without MLC, DG-DR or DS

| Configuration | WT (100) | TC (100) | ET (100) | AVG (100) | WT (1,000) | TC (1,000) | ET (1,000) | AVG (1,000) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Masked-mean residual model | 86.31 | 77.40 | 64.08 | 75.93 | 89.47 | 84.22 | 71.66 | 81.78 |
| Common only | 86.67 | 77.52 | 64.01 | 76.07 | 89.63 | 84.12 | 72.14 | 81.96 |
| Specific only (three heads) | 86.95 | 77.75 | 63.85 | 76.18 | 89.71 | 84.23 | 72.14 | 82.03 |
| Common + Specific (three heads) | 86.98 | 78.02 | 65.14 | 76.71 | 89.49 | 84.19 | 71.58 | 81.75 |

### Selection-head analysis with MLC, DG-DR and DS

| Configuration | WT (100) | TC (100) | ET (100) | AVG (100) | WT (1,000) | TC (1,000) | ET (1,000) | AVG (1,000) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| One shared head | 86.88 | 77.99 | 64.74 | 76.54 | 89.57 | 84.36 | 71.87 | 81.93 |
| Three region-associated heads | 87.20 | 78.29 | 65.17 | 76.89 | 89.65 | 84.54 | 71.97 | 82.05 |

Full-model branch-isolation controls (with MLC, DG-DR and DS retained) are not included here because their final results have not been verified. The branch-only results above are different experiments.

## 3. Paired comparisons at 1,000 epochs

For the six matched component controls, each patient's Dice is averaged over all 15 modality masks. Pointwise 95% confidence intervals use 10,000 paired patient-level bootstrap resamples. The results are conditional on the evaluated training seed. Two-sided Wilcoxon signed-rank tests were adjusted using Holm correction across 48 comparisons (six controls, four metrics, two training budgets). Differences are full minus control in percentage points.

| Control | AVG difference | Pointwise 95% CI | Holm-adjusted p |
|---|---:|---|---:|
| Without MLC | +0.105 | [-0.069, 0.289] | 1 |
| DS only | +0.234 | [0.010, 0.437] | 0.0003951 |
| Uniform latent weights | +0.061 | [-0.113, 0.243] | 1 |
| Without latent loss | +0.168 | [0.012, 0.333] | 1 |
| Without DS | +0.242 | [0.080, 0.407] | 0.007934 |
| Entropy-free refinement | +0.255 | [0.084, 0.430] | 0.3614 |

Pointwise intervals do not incorporate the multiple-comparison correction. MLC's effect is modest and depends on training budget and availability. The matched DS-only and no-DS comparisons provide evidence for distinct contributions from refinement and deep supervision. Numerical gains should not be interpreted as uniformly significant.

## 4. MLC and modality availability

| Available modalities | Full minus no-MLC AVG (pp), 1,000 epochs |
|---|---:|
| 1 | +0.179 |
| 2 | +0.087 |
| 3 | +0.017 |
| 4 | +0.265 |

MLC is bypassed when all modalities are available; the complete-modality difference reflects differences between trained models, not active inference-time compensation. AVG decreases in 46.61% of single-modality patient–mask evaluations. With FLAIR alone, TC changes by +0.804 pp and ET by -0.203 pp.

## 5. Entropy-guided refinement

| Statistic | Mean or difference |
|---|---:|
| Entropy of misclassified voxels in tumor vicinities | 0.213 |
| Entropy of correctly classified voxels in tumor vicinities | 0.090 |
| WT boundary entropy minus non-boundary entropy | 0.071 |
| TC boundary entropy minus non-boundary entropy | 0.101 |
| ET boundary entropy minus non-boundary entropy | 0.098 |

The analysis includes 251 test cases under four single-modality and complete-modality configurations. Entropy is a refinement signal rather than a direct measure of prediction error.

### 5.1. Evaluation protocol

The entropy analysis uses 1,255 examination–configuration pairs (251 examinations × five masks). Intermediate decoder stages d3 and d2 are analyzed separately. Inference uses FP32 without TF32, 128³ windows and 50% nominal overlap. Intermediate probabilities and entropy gates are reconstructed separately using trilinear interpolation (`align_corners=False`) and overlap-count averaging. Tumor vicinity is the nonzero MRI/ground-truth support intersected with an eight-iteration, six-connected WT dilation. Boundaries are two-iteration six-connected morphological bands. Case-level statistics are equally weighted within each mask, stage and ROI, and undefined values are omitted. AUROC and average precision (AP) are approximate histogram-based estimates (1,024 bins).

### 5.2. Detailed error and boundary measurements

Each cell below contains the mean ± sample SD across eligible cases. These are case-level SDs, not seed-level SDs. Error refers to misclassification by the intermediate prediction.

<details>
<summary>Entropy versus error: tumor vicinity</summary>

| Available modalities | Stage | Error entropy | Correct entropy | Difference | AUROC | AP |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| T2 | d2 | 0.2022 ± 0.0344 | 0.0738 ± 0.0159 | 0.1283 ± 0.0266 | 0.8126 ± 0.0469 | 0.4408 ± 0.0650 |
| T2 | d3 | 0.2302 ± 0.0365 | 0.1003 ± 0.0190 | 0.1299 ± 0.0255 | 0.7914 ± 0.0345 | 0.4599 ± 0.0824 |
| T1 | d2 | 0.2336 ± 0.0390 | 0.1103 ± 0.0230 | 0.1233 ± 0.0302 | 0.7651 ± 0.0482 | 0.4665 ± 0.0633 |
| T1 | d3 | 0.2899 ± 0.0457 | 0.1461 ± 0.0305 | 0.1438 ± 0.0309 | 0.7686 ± 0.0378 | 0.4846 ± 0.0791 |
| T1ce | d2 | 0.2024 ± 0.0420 | 0.0850 ± 0.0193 | 0.1174 ± 0.0311 | 0.7781 ± 0.0577 | 0.3964 ± 0.0594 |
| T1ce | d3 | 0.1976 ± 0.0371 | 0.1033 ± 0.0218 | 0.0944 ± 0.0240 | 0.7387 ± 0.0423 | 0.4132 ± 0.0697 |
| FLAIR | d2 | 0.1882 ± 0.0318 | 0.0585 ± 0.0143 | 0.1297 ± 0.0242 | 0.8428 ± 0.0389 | 0.4381 ± 0.0924 |
| FLAIR | d3 | 0.2128 ± 0.0407 | 0.0868 ± 0.0178 | 0.1260 ± 0.0298 | 0.8018 ± 0.0307 | 0.4612 ± 0.0960 |
| FLAIR+T1ce+T1+T2 | d2 | 0.2042 ± 0.0418 | 0.0585 ± 0.0176 | 0.1457 ± 0.0283 | 0.8701 ± 0.0409 | 0.3629 ± 0.0572 |
| FLAIR+T1ce+T1+T2 | d3 | 0.1714 ± 0.0368 | 0.0734 ± 0.0183 | 0.0980 ± 0.0223 | 0.7961 ± 0.0296 | 0.3777 ± 0.0578 |

</details>


<details>
<summary>Entropy versus error: brain support</summary>

| Available modalities | Stage | Error entropy | Correct entropy | Difference | AUROC | AP |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| T2 | d2 | 0.2023 ± 0.0331 | 0.0062 ± 0.0023 | 0.1961 ± 0.0318 | 0.9796 ± 0.0213 | 0.4223 ± 0.0634 |
| T2 | d3 | 0.2311 ± 0.0358 | 0.0080 ± 0.0027 | 0.2231 ± 0.0344 | 0.9826 ± 0.0169 | 0.4397 ± 0.0841 |
| T1 | d2 | 0.2349 ± 0.0355 | 0.0080 ± 0.0033 | 0.2269 ± 0.0338 | 0.9821 ± 0.0116 | 0.4451 ± 0.0650 |
| T1 | d3 | 0.2910 ± 0.0430 | 0.0112 ± 0.0040 | 0.2798 ± 0.0407 | 0.9830 ± 0.0129 | 0.4583 ± 0.0848 |
| T1ce | d2 | 0.2031 ± 0.0403 | 0.0073 ± 0.0026 | 0.1958 ± 0.0389 | 0.9767 ± 0.0232 | 0.3709 ± 0.0573 |
| T1ce | d3 | 0.2004 ± 0.0355 | 0.0090 ± 0.0028 | 0.1914 ± 0.0338 | 0.9739 ± 0.0264 | 0.3752 ± 0.0677 |
| FLAIR | d2 | 0.1877 ± 0.0308 | 0.0052 ± 0.0021 | 0.1826 ± 0.0298 | 0.9815 ± 0.0176 | 0.4244 ± 0.0878 |
| FLAIR | d3 | 0.2130 ± 0.0407 | 0.0067 ± 0.0027 | 0.2063 ± 0.0392 | 0.9862 ± 0.0078 | 0.4428 ± 0.0976 |
| FLAIR+T1ce+T1+T2 | d2 | 0.2042 ± 0.0414 | 0.0050 ± 0.0020 | 0.1992 ± 0.0401 | 0.9874 ± 0.0182 | 0.3575 ± 0.0577 |
| FLAIR+T1ce+T1+T2 | d3 | 0.1717 ± 0.0365 | 0.0059 ± 0.0022 | 0.1658 ± 0.0350 | 0.9852 ± 0.0113 | 0.3652 ± 0.0606 |

</details>

<details>
<summary>Entropy at tumor boundaries: all evaluated masks and stages</summary>

| Available modalities | Stage | Region | N | Boundary | Non-boundary | Difference |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| T2 | d2 | ET | 239 | 0.1853 ± 0.0334 | 0.0802 ± 0.0213 | 0.1050 ± 0.0333 |
| T2 | d2 | TC | 251 | 0.1941 ± 0.0393 | 0.0853 ± 0.0208 | 0.1088 ± 0.0392 |
| T2 | d2 | WT | 251 | 0.1575 ± 0.0252 | 0.0760 ± 0.0236 | 0.0815 ± 0.0252 |
| T2 | d3 | ET | 239 | 0.2334 ± 0.0391 | 0.1095 ± 0.0253 | 0.1238 ± 0.0407 |
| T2 | d3 | TC | 251 | 0.2348 ± 0.0419 | 0.1169 ± 0.0243 | 0.1178 ± 0.0428 |
| T2 | d3 | WT | 251 | 0.1700 ± 0.0302 | 0.1147 ± 0.0265 | 0.0553 ± 0.0277 |
| T1 | d2 | ET | 239 | 0.2180 ± 0.0405 | 0.1252 ± 0.0263 | 0.0928 ± 0.0408 |
| T1 | d2 | TC | 251 | 0.2315 ± 0.0449 | 0.1286 ± 0.0264 | 0.1029 ± 0.0440 |
| T1 | d2 | WT | 251 | 0.2015 ± 0.0373 | 0.1183 ± 0.0291 | 0.0832 ± 0.0324 |
| T1 | d3 | ET | 239 | 0.3129 ± 0.0542 | 0.1601 ± 0.0339 | 0.1529 ± 0.0505 |
| T1 | d3 | TC | 251 | 0.3077 ± 0.0546 | 0.1691 ± 0.0347 | 0.1386 ± 0.0500 |
| T1 | d3 | WT | 251 | 0.2236 ± 0.0402 | 0.1691 ± 0.0392 | 0.0545 ± 0.0325 |
| T1ce | d2 | ET | 239 | 0.1394 ± 0.0502 | 0.0978 ± 0.0218 | 0.0416 ± 0.0452 |
| T1ce | d2 | TC | 251 | 0.1624 ± 0.0552 | 0.0976 ± 0.0217 | 0.0648 ± 0.0486 |
| T1ce | d2 | WT | 251 | 0.1737 ± 0.0384 | 0.0820 ± 0.0253 | 0.0917 ± 0.0342 |
| T1ce | d3 | ET | 239 | 0.1503 ± 0.0579 | 0.1193 ± 0.0242 | 0.0310 ± 0.0521 |
| T1ce | d3 | TC | 251 | 0.1762 ± 0.0568 | 0.1174 ± 0.0238 | 0.0589 ± 0.0484 |
| T1ce | d3 | WT | 251 | 0.1769 ± 0.0357 | 0.1065 ± 0.0277 | 0.0703 ± 0.0291 |
| FLAIR | d2 | ET | 239 | 0.1815 ± 0.0385 | 0.0606 ± 0.0178 | 0.1209 ± 0.0358 |
| FLAIR | d2 | TC | 251 | 0.1744 ± 0.0424 | 0.0691 ± 0.0195 | 0.1053 ± 0.0437 |
| FLAIR | d2 | WT | 251 | 0.1180 ± 0.0228 | 0.0659 ± 0.0240 | 0.0521 ± 0.0268 |
| FLAIR | d3 | ET | 239 | 0.2227 ± 0.0494 | 0.0940 ± 0.0220 | 0.1287 ± 0.0438 |
| FLAIR | d3 | TC | 251 | 0.2142 ± 0.0492 | 0.1033 ± 0.0244 | 0.1109 ± 0.0476 |
| FLAIR | d3 | WT | 251 | 0.1459 ± 0.0272 | 0.1029 ± 0.0295 | 0.0431 ± 0.0325 |
| FLAIR+T1ce+T1+T2 | d2 | ET | 239 | 0.1601 ± 0.0473 | 0.0541 ± 0.0191 | 0.1060 ± 0.0380 |
| FLAIR+T1ce+T1+T2 | d2 | TC | 251 | 0.1743 ± 0.0498 | 0.0599 ± 0.0189 | 0.1143 ± 0.0407 |
| FLAIR+T1ce+T1+T2 | d2 | WT | 251 | 0.1465 ± 0.0290 | 0.0470 ± 0.0243 | 0.0995 ± 0.0243 |
| FLAIR+T1ce+T1+T2 | d3 | ET | 239 | 0.1495 ± 0.0428 | 0.0767 ± 0.0199 | 0.0728 ± 0.0351 |
| FLAIR+T1ce+T1+T2 | d3 | TC | 251 | 0.1696 ± 0.0449 | 0.0788 ± 0.0194 | 0.0908 ± 0.0356 |
| FLAIR+T1ce+T1+T2 | d3 | WT | 251 | 0.1475 ± 0.0304 | 0.0688 ± 0.0225 | 0.0787 ± 0.0202 |

</details>


## 6. Region-associated spatial selection

### 6.1. Evaluation protocol

We analyze the selection weights of the full ReCoDiR model on BraTS2023 (seed 1000, final checkpoint after 1,000 epochs). The analysis includes 251 test examinations across all 11 modality configurations with at least two available MRI sequences (2,761 examination–configuration pairs). Single-modality configurations are excluded because RG-CSF is bypassed. Selection weights are extracted at encoder stages 4 and 5 using FP32 sliding-window inference with a 128 × 128 × 128 patch and 50% nominal overlap. Native-scale region occupancy and inverse sliding-window coverage are used to aggregate weights, with equal examination weighting and empty regions omitted.

H1, H2 and H3 denote the WT-, TC- and ET-associated heads, respectively. These names reflect the design motivation rather than explicit anatomical supervision. ED denotes the surrounding FLAIR-hyperintense region (label 2), and NETC denotes non-enhancing tumor core (label 1).

### 6.2. Modality-selection weights under complete observations

The following table reports the mean selection weights at encoder stage 4 for all four MRI modalities. The weights sum to one across the available modalities, subject to rounding. N denotes the number of examinations with a non-empty region.

| Region | Head | N | FLAIR | T1ce | T1 | T2 |
|---|---|---:|---:|---:|---:|---:|
| WT | H1 | 251 | 0.2497 | 0.2561 | 0.2462 | 0.2479 |
| WT | H2 | 251 | 0.1983 | 0.4089 | 0.1978 | 0.1950 |
| WT | H3 | 251 | 0.1846 | 0.4449 | 0.1902 | 0.1803 |
| TC | H1 | 251 | 0.2582 | 0.2317 | 0.2505 | 0.2596 |
| TC | H2 | 251 | 0.1609 | 0.5234 | 0.1593 | 0.1564 |
| TC | H3 | 251 | 0.1442 | 0.5702 | 0.1468 | 0.1388 |
| ET | H1 | 239 | 0.2565 | 0.2363 | 0.2500 | 0.2572 |
| ET | H2 | 239 | 0.1709 | 0.4932 | 0.1692 | 0.1667 |
| ET | H3 | 239 | 0.1547 | 0.5381 | 0.1576 | 0.1496 |
| ED | H1 | 251 | 0.2452 | 0.2694 | 0.2435 | 0.2418 |
| ED | H2 | 251 | 0.2186 | 0.3469 | 0.2185 | 0.2160 |
| ED | H3 | 251 | 0.2068 | 0.3760 | 0.2139 | 0.2033 |
| NETC | H1 | 246 | 0.2639 | 0.2166 | 0.2512 | 0.2683 |
| NETC | H2 | 246 | 0.1295 | 0.6181 | 0.1280 | 0.1243 |
| NETC | H3 | 246 | 0.1120 | 0.6690 | 0.1132 | 0.1059 |

H1 exhibits relatively balanced selection across the four modalities. H2 and H3 assign more weight to T1ce, particularly within tumor core regions. At stage 5, weights are uniform over the available modalities in this evaluated checkpoint (0.25 per modality when all four are present). Selection weights describe the learned fusion behavior and should not be interpreted as causal modality importance or evidence of fixed anatomical specialization.

### 6.3. Inter-region variation across all multi-modality configurations

For each head, total variation (TV) distance between the mean modality-weight vectors of two regions is defined as half the sum of absolute differences over modalities. We average TV across the three disjoint-region pairs (ET–ED, ET–NETC, NETC–ED) within each examination and modality configuration. This analysis includes the 234 examinations containing all three regions. The table reports examination-averaged TV at stage 4. All corresponding stage-5 TV distances are zero in the saved results.

| Available modalities | Mask (FLAIR, T1ce, T1, T2) | H1 | H2 | H3 |
|---|---|---:|---:|---:|
| T1 + T2 | `0011` | 0.0092 | 0.0035 | 0.0035 |
| T1ce + T2 | `0101` | 0.0597 | 0.1390 | 0.1399 |
| T1ce + T1 | `0110` | 0.0569 | 0.1354 | 0.1408 |
| FLAIR + T2 | `1001` | 0.0049 | 0.0091 | 0.0136 |
| FLAIR + T1 | `1010` | 0.0068 | 0.0072 | 0.0119 |
| FLAIR + T1ce | `1100` | 0.0714 | 0.1363 | 0.1352 |
| T1ce + T1 + T2 | `0111` | 0.0443 | 0.1795 | 0.1902 |
| FLAIR + T1 + T2 | `1011` | 0.0087 | 0.0076 | 0.0121 |
| FLAIR + T1ce + T2 | `1101` | 0.0510 | 0.1784 | 0.1859 |
| FLAIR + T1ce + T1 | `1110` | 0.0502 | 0.1748 | 0.1833 |
| FLAIR + T1ce + T1 + T2 | `1111` | 0.0382 | 0.1910 | 0.2061 |

### 6.4. Selection behavior by modality availability

The following summaries group the same stage-4 inter-region TV measurements by the availability of each MRI sequence. Each examination–configuration pair receives equal weight within its group. For each modality there are seven multi-modality configurations containing it and four without it.

| Modality | Availability | H1 | H2 | H3 |
|---|---|---:|---:|---:|
| FLAIR | Available | 0.0330 | 0.1006 | 0.1069 |
| FLAIR | Unavailable | 0.0425 | 0.1143 | 0.1186 |
| T1ce | Available | 0.0531 | 0.1621 | 0.1688 |
| T1ce | Unavailable | 0.0074 | 0.0068 | 0.0103 |
| T1 | Available | 0.0306 | 0.0999 | 0.1069 |
| T1 | Unavailable | 0.0468 | 0.1157 | 0.1187 |
| T2 | Available | 0.0309 | 0.1011 | 0.1073 |
| T2 | Unavailable | 0.0463 | 0.1134 | 0.1178 |

The strongest difference in inter-region variation is observed between configurations with and without T1ce, consistent with the analysis reported in the manuscript. The availability groups overlap and contain different modality combinations. These descriptive comparisons therefore do not isolate the causal effect of removing one modality. Overall, the results suggest anatomy- and availability-dependent selection at stage 4, rather than fixed anatomical specialization of the heads.

### 6.5. Complete stage-4 selection statistics

Mean ± sample SD across eligible examinations. Missing modalities have zero selection weight and are denoted by a dash.

<details>
<summary>All 11 multi-modality configurations and five regions</summary>

| Available modalities | Region | Head | N | FLAIR | T1ce | T1 | T2 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| T1+T2 | ED | H1 | 251 | — | — | 0.5014 ± 0.0009 | 0.4986 ± 0.0009 |
| T1+T2 | ED | H2 | 251 | — | — | 0.5035 ± 0.0008 | 0.4965 ± 0.0008 |
| T1+T2 | ED | H3 | 251 | — | — | 0.5134 ± 0.0010 | 0.4866 ± 0.0010 |
| T1+T2 | ET | H1 | 239 | — | — | 0.4961 ± 0.0038 | 0.5039 ± 0.0038 |
| T1+T2 | ET | H2 | 239 | — | — | 0.5058 ± 0.0023 | 0.4942 ± 0.0023 |
| T1+T2 | ET | H3 | 239 | — | — | 0.5156 ± 0.0025 | 0.4844 ± 0.0025 |
| T1+T2 | NETC | H1 | 246 | — | — | 0.4884 ± 0.0094 | 0.5116 ± 0.0094 |
| T1+T2 | NETC | H2 | 246 | — | — | 0.5076 ± 0.0039 | 0.4924 ± 0.0039 |
| T1+T2 | NETC | H3 | 246 | — | — | 0.5169 ± 0.0045 | 0.4831 ± 0.0045 |
| T1+T2 | TC | H1 | 251 | — | — | 0.4943 ± 0.0041 | 0.5057 ± 0.0041 |
| T1+T2 | TC | H2 | 251 | — | — | 0.5062 ± 0.0022 | 0.4938 ± 0.0022 |
| T1+T2 | TC | H3 | 251 | — | — | 0.5159 ± 0.0026 | 0.4841 ± 0.0026 |
| T1+T2 | WT | H1 | 251 | — | — | 0.4989 ± 0.0017 | 0.5011 ± 0.0017 |
| T1+T2 | WT | H2 | 251 | — | — | 0.5046 ± 0.0008 | 0.4954 ± 0.0008 |
| T1+T2 | WT | H3 | 251 | — | — | 0.5144 ± 0.0009 | 0.4856 ± 0.0009 |
| T1ce+T2 | ED | H1 | 251 | — | 0.5215 ± 0.0117 | — | 0.4785 ± 0.0117 |
| T1ce+T2 | ED | H2 | 251 | — | 0.6134 ± 0.0169 | — | 0.3866 ± 0.0169 |
| T1ce+T2 | ED | H3 | 251 | — | 0.6438 ± 0.0197 | — | 0.3562 ± 0.0197 |
| T1ce+T2 | ET | H1 | 239 | — | 0.4694 ± 0.0302 | — | 0.5306 ± 0.0302 |
| T1ce+T2 | ET | H2 | 239 | — | 0.7295 ± 0.0467 | — | 0.2705 ± 0.0467 |
| T1ce+T2 | ET | H3 | 239 | — | 0.7632 ± 0.0467 | — | 0.2368 ± 0.0467 |
| T1ce+T2 | NETC | H1 | 246 | — | 0.4384 ± 0.0466 | — | 0.5616 ± 0.0466 |
| T1ce+T2 | NETC | H2 | 246 | — | 0.8108 ± 0.0746 | — | 0.1892 ± 0.0746 |
| T1ce+T2 | NETC | H3 | 246 | — | 0.8426 ± 0.0717 | — | 0.1574 ± 0.0717 |
| T1ce+T2 | TC | H1 | 251 | — | 0.4627 ± 0.0287 | — | 0.5373 ± 0.0287 |
| T1ce+T2 | TC | H2 | 251 | — | 0.7493 ± 0.0441 | — | 0.2507 ± 0.0441 |
| T1ce+T2 | TC | H3 | 251 | — | 0.7827 ± 0.0439 | — | 0.2173 ± 0.0439 |
| T1ce+T2 | WT | H1 | 251 | — | 0.5018 ± 0.0135 | — | 0.4982 ± 0.0135 |
| T1ce+T2 | WT | H2 | 251 | — | 0.6625 ± 0.0259 | — | 0.3375 ± 0.0259 |
| T1ce+T2 | WT | H3 | 251 | — | 0.6944 ± 0.0278 | — | 0.3056 ± 0.0278 |
| T1ce+T1 | ED | H1 | 251 | — | 0.5178 ± 0.0091 | 0.4822 ± 0.0091 | — |
| T1ce+T1 | ED | H2 | 251 | — | 0.6037 ± 0.0152 | 0.3963 ± 0.0152 | — |
| T1ce+T1 | ED | H3 | 251 | — | 0.6218 ± 0.0179 | 0.3782 ± 0.0179 | — |
| T1ce+T1 | ET | H1 | 239 | — | 0.4750 ± 0.0244 | 0.5250 ± 0.0244 | — |
| T1ce+T1 | ET | H2 | 239 | — | 0.7156 ± 0.0487 | 0.2844 ± 0.0487 | — |
| T1ce+T1 | ET | H3 | 239 | — | 0.7419 ± 0.0504 | 0.2581 ± 0.0504 | — |
| T1ce+T1 | NETC | H1 | 246 | — | 0.4377 ± 0.0435 | 0.5623 ± 0.0435 | — |
| T1ce+T1 | NETC | H2 | 246 | — | 0.7976 ± 0.0759 | 0.2024 ± 0.0759 | — |
| T1ce+T1 | NETC | H3 | 246 | — | 0.8236 ± 0.0754 | 0.1764 ± 0.0754 | — |
| T1ce+T1 | TC | H1 | 251 | — | 0.4662 ± 0.0234 | 0.5338 ± 0.0234 | — |
| T1ce+T1 | TC | H2 | 251 | — | 0.7361 ± 0.0460 | 0.2639 ± 0.0460 | — |
| T1ce+T1 | TC | H3 | 251 | — | 0.7624 ± 0.0474 | 0.2376 ± 0.0474 | — |
| T1ce+T1 | WT | H1 | 251 | — | 0.5001 ± 0.0108 | 0.4999 ± 0.0108 | — |
| T1ce+T1 | WT | H2 | 251 | — | 0.6520 ± 0.0266 | 0.3480 ± 0.0266 | — |
| T1ce+T1 | WT | H3 | 251 | — | 0.6735 ± 0.0293 | 0.3265 ± 0.0293 | — |
| T1ce+T1+T2 | ED | H1 | 251 | — | 0.3534 ± 0.0106 | 0.3240 ± 0.0052 | 0.3225 ± 0.0054 |
| T1ce+T1+T2 | ED | H2 | 251 | — | 0.4419 ± 0.0192 | 0.2802 ± 0.0096 | 0.2779 ± 0.0096 |
| T1ce+T1+T2 | ED | H3 | 251 | — | 0.4698 ± 0.0235 | 0.2714 ± 0.0121 | 0.2589 ± 0.0114 |
| T1ce+T1+T2 | ET | H1 | 239 | — | 0.3160 ± 0.0189 | 0.3369 ± 0.0077 | 0.3471 ± 0.0131 |
| T1ce+T1+T2 | ET | H2 | 239 | — | 0.5827 ± 0.0654 | 0.2104 ± 0.0330 | 0.2069 ± 0.0324 |
| T1ce+T1+T2 | ET | H3 | 239 | — | 0.6233 ± 0.0685 | 0.1935 ± 0.0353 | 0.1832 ± 0.0332 |
| T1ce+T1+T2 | NETC | H1 | 246 | — | 0.2917 ± 0.0300 | 0.3424 ± 0.0097 | 0.3659 ± 0.0242 |
| T1ce+T1+T2 | NETC | H2 | 246 | — | 0.6975 ± 0.1056 | 0.1536 ± 0.0531 | 0.1489 ± 0.0524 |
| T1ce+T1+T2 | NETC | H3 | 246 | — | 0.7410 ± 0.1057 | 0.1340 ± 0.0544 | 0.1251 ± 0.0514 |
| T1ce+T1+T2 | TC | H1 | 251 | — | 0.3101 ± 0.0173 | 0.3385 ± 0.0071 | 0.3514 ± 0.0126 |
| T1ce+T1+T2 | TC | H2 | 251 | — | 0.6111 ± 0.0614 | 0.1964 ± 0.0311 | 0.1925 ± 0.0303 |
| T1ce+T1+T2 | TC | H3 | 251 | — | 0.6527 ± 0.0637 | 0.1787 ± 0.0329 | 0.1686 ± 0.0307 |
| T1ce+T1+T2 | WT | H1 | 251 | — | 0.3385 ± 0.0114 | 0.3293 ± 0.0055 | 0.3322 ± 0.0062 |
| T1ce+T1+T2 | WT | H2 | 251 | — | 0.5024 ± 0.0320 | 0.2503 ± 0.0161 | 0.2472 ± 0.0159 |
| T1ce+T1+T2 | WT | H3 | 251 | — | 0.5360 ± 0.0359 | 0.2379 ± 0.0185 | 0.2261 ± 0.0174 |
| FLAIR+T2 | ED | H1 | 251 | 0.5035 ± 0.0009 | — | — | 0.4965 ± 0.0009 |
| FLAIR+T2 | ED | H2 | 251 | 0.5033 ± 0.0007 | — | — | 0.4967 ± 0.0007 |
| FLAIR+T2 | ED | H3 | 251 | 0.5048 ± 0.0011 | — | — | 0.4952 ± 0.0011 |
| FLAIR+T2 | ET | H1 | 239 | 0.4996 ± 0.0031 | — | — | 0.5004 ± 0.0031 |
| FLAIR+T2 | ET | H2 | 239 | 0.5075 ± 0.0037 | — | — | 0.4925 ± 0.0037 |
| FLAIR+T2 | ET | H3 | 239 | 0.5111 ± 0.0052 | — | — | 0.4889 ± 0.0052 |
| FLAIR+T2 | NETC | H1 | 246 | 0.4968 ± 0.0059 | — | — | 0.5032 ± 0.0059 |
| FLAIR+T2 | NETC | H2 | 246 | 0.5162 ± 0.0094 | — | — | 0.4838 ± 0.0094 |
| FLAIR+T2 | NETC | H3 | 246 | 0.5242 ± 0.0139 | — | — | 0.4758 ± 0.0139 |
| FLAIR+T2 | TC | H1 | 251 | 0.4991 ± 0.0034 | — | — | 0.5009 ± 0.0034 |
| FLAIR+T2 | TC | H2 | 251 | 0.5096 ± 0.0039 | — | — | 0.4904 ± 0.0039 |
| FLAIR+T2 | TC | H3 | 251 | 0.5143 ± 0.0057 | — | — | 0.4857 ± 0.0057 |
| FLAIR+T2 | WT | H1 | 251 | 0.5020 ± 0.0013 | — | — | 0.4980 ± 0.0013 |
| FLAIR+T2 | WT | H2 | 251 | 0.5055 ± 0.0015 | — | — | 0.4945 ± 0.0015 |
| FLAIR+T2 | WT | H3 | 251 | 0.5081 ± 0.0022 | — | — | 0.4919 ± 0.0022 |
| FLAIR+T1 | ED | H1 | 251 | 0.5017 ± 0.0009 | — | 0.4983 ± 0.0009 | — |
| FLAIR+T1 | ED | H2 | 251 | 0.4995 ± 0.0012 | — | 0.5005 ± 0.0012 | — |
| FLAIR+T1 | ED | H3 | 251 | 0.4914 ± 0.0016 | — | 0.5086 ± 0.0016 | — |
| FLAIR+T1 | ET | H1 | 239 | 0.5062 ± 0.0035 | — | 0.4938 ± 0.0035 | — |
| FLAIR+T1 | ET | H2 | 239 | 0.5051 ± 0.0040 | — | 0.4949 ± 0.0040 | — |
| FLAIR+T1 | ET | H3 | 239 | 0.5000 ± 0.0062 | — | 0.5000 ± 0.0062 | — |
| FLAIR+T1 | NETC | H1 | 246 | 0.5113 ± 0.0088 | — | 0.4887 ± 0.0088 | — |
| FLAIR+T1 | NETC | H2 | 246 | 0.5096 ± 0.0093 | — | 0.4904 ± 0.0093 | — |
| FLAIR+T1 | NETC | H3 | 246 | 0.5082 ± 0.0144 | — | 0.4918 ± 0.0144 | — |
| FLAIR+T1 | TC | H1 | 251 | 0.5073 ± 0.0039 | — | 0.4927 ± 0.0039 | — |
| FLAIR+T1 | TC | H2 | 251 | 0.5060 ± 0.0045 | — | 0.4940 ± 0.0045 | — |
| FLAIR+T1 | TC | H3 | 251 | 0.5018 ± 0.0069 | — | 0.4982 ± 0.0069 | — |
| FLAIR+T1 | WT | H1 | 251 | 0.5036 ± 0.0014 | — | 0.4964 ± 0.0014 | — |
| FLAIR+T1 | WT | H2 | 251 | 0.5017 ± 0.0019 | — | 0.4983 ± 0.0019 | — |
| FLAIR+T1 | WT | H3 | 251 | 0.4949 ± 0.0027 | — | 0.5051 ± 0.0027 | — |
| FLAIR+T1+T2 | ED | H1 | 251 | 0.3354 ± 0.0006 | — | 0.3337 ± 0.0008 | 0.3308 ± 0.0008 |
| FLAIR+T1+T2 | ED | H2 | 251 | 0.3345 ± 0.0007 | — | 0.3354 ± 0.0009 | 0.3301 ± 0.0006 |
| FLAIR+T1+T2 | ED | H3 | 251 | 0.3313 ± 0.0010 | — | 0.3438 ± 0.0011 | 0.3250 ± 0.0008 |
| FLAIR+T1+T2 | ET | H1 | 239 | 0.3353 ± 0.0011 | — | 0.3289 ± 0.0035 | 0.3358 ± 0.0035 |
| FLAIR+T1+T2 | ET | H2 | 239 | 0.3384 ± 0.0031 | — | 0.3336 ± 0.0024 | 0.3279 ± 0.0024 |
| FLAIR+T1+T2 | ET | H3 | 239 | 0.3377 ± 0.0050 | — | 0.3403 ± 0.0034 | 0.3220 ± 0.0031 |
| FLAIR+T1+T2 | NETC | H1 | 246 | 0.3367 ± 0.0032 | — | 0.3221 ± 0.0088 | 0.3412 ± 0.0074 |
| FLAIR+T1+T2 | NETC | H2 | 246 | 0.3446 ± 0.0084 | — | 0.3327 ± 0.0052 | 0.3227 ± 0.0053 |
| FLAIR+T1+T2 | NETC | H3 | 246 | 0.3482 ± 0.0135 | — | 0.3369 ± 0.0080 | 0.3149 ± 0.0072 |
| FLAIR+T1+T2 | TC | H1 | 251 | 0.3357 ± 0.0012 | — | 0.3273 ± 0.0039 | 0.3369 ± 0.0038 |
| FLAIR+T1+T2 | TC | H2 | 251 | 0.3399 ± 0.0035 | — | 0.3335 ± 0.0026 | 0.3266 ± 0.0024 |
| FLAIR+T1+T2 | TC | H3 | 251 | 0.3401 ± 0.0056 | — | 0.3396 ± 0.0038 | 0.3202 ± 0.0031 |
| FLAIR+T1+T2 | WT | H1 | 251 | 0.3355 ± 0.0006 | — | 0.3316 ± 0.0016 | 0.3329 ± 0.0015 |
| FLAIR+T1+T2 | WT | H2 | 251 | 0.3363 ± 0.0014 | — | 0.3349 ± 0.0010 | 0.3289 ± 0.0009 |
| FLAIR+T1+T2 | WT | H3 | 251 | 0.3342 ± 0.0022 | — | 0.3425 ± 0.0015 | 0.3233 ± 0.0011 |
| FLAIR+T1ce | ED | H1 | 251 | 0.4789 ± 0.0112 | 0.5211 ± 0.0112 | — | — |
| FLAIR+T1ce | ED | H2 | 251 | 0.3953 ± 0.0165 | 0.6047 ± 0.0165 | — | — |
| FLAIR+T1ce | ED | H3 | 251 | 0.3662 ± 0.0198 | 0.6338 ± 0.0198 | — | — |
| FLAIR+T1ce | ET | H1 | 239 | 0.5397 ± 0.0283 | 0.4603 ± 0.0283 | — | — |
| FLAIR+T1ce | ET | H2 | 239 | 0.2799 ± 0.0469 | 0.7201 ± 0.0469 | — | — |
| FLAIR+T1ce | ET | H3 | 239 | 0.2495 ± 0.0478 | 0.7505 ± 0.0478 | — | — |
| FLAIR+T1ce | NETC | H1 | 246 | 0.5790 ± 0.0528 | 0.4210 ± 0.0528 | — | — |
| FLAIR+T1ce | NETC | H2 | 246 | 0.2027 ± 0.0765 | 0.7973 ± 0.0765 | — | — |
| FLAIR+T1ce | NETC | H3 | 246 | 0.1750 ± 0.0742 | 0.8250 ± 0.0742 | — | — |
| FLAIR+T1ce | TC | H1 | 251 | 0.5480 ± 0.0281 | 0.4520 ± 0.0281 | — | — |
| FLAIR+T1ce | TC | H2 | 251 | 0.2618 ± 0.0458 | 0.7382 ± 0.0458 | — | — |
| FLAIR+T1ce | TC | H3 | 251 | 0.2320 ± 0.0465 | 0.7680 ± 0.0465 | — | — |
| FLAIR+T1ce | WT | H1 | 251 | 0.5029 ± 0.0144 | 0.4971 ± 0.0144 | — | — |
| FLAIR+T1ce | WT | H2 | 251 | 0.3477 ± 0.0271 | 0.6523 ± 0.0271 | — | — |
| FLAIR+T1ce | WT | H3 | 251 | 0.3183 ± 0.0290 | 0.6817 ± 0.0290 | — | — |
| FLAIR+T1ce+T2 | ED | H1 | 251 | 0.3246 ± 0.0056 | 0.3552 ± 0.0110 | — | 0.3202 ± 0.0054 |
| FLAIR+T1ce+T2 | ED | H2 | 251 | 0.2809 ± 0.0101 | 0.4414 ± 0.0202 | — | 0.2777 ± 0.0101 |
| FLAIR+T1ce+T2 | ED | H3 | 251 | 0.2648 ± 0.0125 | 0.4748 ± 0.0248 | — | 0.2604 ± 0.0123 |
| FLAIR+T1ce+T2 | ET | H1 | 239 | 0.3449 ± 0.0093 | 0.3096 ± 0.0209 | — | 0.3455 ± 0.0120 |
| FLAIR+T1ce+T2 | ET | H2 | 239 | 0.2104 ± 0.0323 | 0.5840 ± 0.0642 | — | 0.2056 ± 0.0319 |
| FLAIR+T1ce+T2 | ET | H3 | 239 | 0.1896 ± 0.0337 | 0.6268 ± 0.0666 | — | 0.1836 ± 0.0329 |
| FLAIR+T1ce+T2 | NETC | H1 | 246 | 0.3554 ± 0.0157 | 0.2839 ± 0.0354 | — | 0.3607 ± 0.0204 |
| FLAIR+T1ce+T2 | NETC | H2 | 246 | 0.1560 ± 0.0532 | 0.6940 ± 0.1060 | — | 0.1500 ± 0.0529 |
| FLAIR+T1ce+T2 | NETC | H3 | 246 | 0.1344 ± 0.0529 | 0.7381 ± 0.1050 | — | 0.1274 ± 0.0520 |
| FLAIR+T1ce+T2 | TC | H1 | 251 | 0.3472 ± 0.0087 | 0.3040 ± 0.0199 | — | 0.3488 ± 0.0115 |
| FLAIR+T1ce+T2 | TC | H2 | 251 | 0.1975 ± 0.0310 | 0.6102 ± 0.0616 | — | 0.1923 ± 0.0305 |
| FLAIR+T1ce+T2 | TC | H3 | 251 | 0.1764 ± 0.0321 | 0.6536 ± 0.0633 | — | 0.1700 ± 0.0311 |
| FLAIR+T1ce+T2 | WT | H1 | 251 | 0.3325 ± 0.0063 | 0.3374 ± 0.0127 | — | 0.3301 ± 0.0065 |
| FLAIR+T1ce+T2 | WT | H2 | 251 | 0.2515 ± 0.0161 | 0.5011 ± 0.0325 | — | 0.2474 ± 0.0164 |
| FLAIR+T1ce+T2 | WT | H3 | 251 | 0.2334 ± 0.0179 | 0.5385 ± 0.0361 | — | 0.2282 ± 0.0182 |
| FLAIR+T1ce+T1 | ED | H1 | 251 | 0.3241 ± 0.0052 | 0.3547 ± 0.0102 | 0.3212 ± 0.0050 | — |
| FLAIR+T1ce+T1 | ED | H2 | 251 | 0.2818 ± 0.0091 | 0.4372 ± 0.0184 | 0.2810 ± 0.0093 | — |
| FLAIR+T1ce+T1 | ED | H3 | 251 | 0.2636 ± 0.0110 | 0.4648 ± 0.0228 | 0.2717 ± 0.0118 | — |
| FLAIR+T1ce+T1 | ET | H1 | 239 | 0.3491 ± 0.0112 | 0.3121 ± 0.0182 | 0.3388 ± 0.0081 | — |
| FLAIR+T1ce+T1 | ET | H2 | 239 | 0.2129 ± 0.0324 | 0.5767 ± 0.0651 | 0.2103 ± 0.0327 | — |
| FLAIR+T1ce+T1 | ET | H3 | 239 | 0.1912 ± 0.0338 | 0.6147 ± 0.0689 | 0.1941 ± 0.0351 | — |
| FLAIR+T1ce+T1 | NETC | H1 | 246 | 0.3672 ± 0.0232 | 0.2844 ± 0.0332 | 0.3484 ± 0.0124 | — |
| FLAIR+T1ce+T1 | NETC | H2 | 246 | 0.1582 ± 0.0525 | 0.6857 ± 0.1054 | 0.1561 ± 0.0530 | — |
| FLAIR+T1ce+T1 | NETC | H3 | 246 | 0.1366 ± 0.0520 | 0.7256 ± 0.1060 | 0.1378 ± 0.0540 | — |
| FLAIR+T1ce+T1 | TC | H1 | 251 | 0.3532 ± 0.0111 | 0.3056 ± 0.0171 | 0.3412 ± 0.0074 | — |
| FLAIR+T1ce+T1 | TC | H2 | 251 | 0.1995 ± 0.0307 | 0.6033 ± 0.0618 | 0.1972 ± 0.0312 | — |
| FLAIR+T1ce+T1 | TC | H3 | 251 | 0.1778 ± 0.0318 | 0.6419 ± 0.0649 | 0.1803 ± 0.0331 | — |
| FLAIR+T1ce+T1 | WT | H1 | 251 | 0.3341 ± 0.0065 | 0.3373 ± 0.0120 | 0.3286 ± 0.0057 | — |
| FLAIR+T1ce+T1 | WT | H2 | 251 | 0.2526 ± 0.0159 | 0.4962 ± 0.0325 | 0.2512 ± 0.0166 | — |
| FLAIR+T1ce+T1 | WT | H3 | 251 | 0.2329 ± 0.0173 | 0.5281 ± 0.0361 | 0.2390 ± 0.0189 | — |
| FLAIR+T1ce+T1+T2 | ED | H1 | 251 | 0.2452 ± 0.0033 | 0.2694 ± 0.0096 | 0.2435 ± 0.0032 | 0.2418 ± 0.0032 |
| FLAIR+T1ce+T1+T2 | ED | H2 | 251 | 0.2186 ± 0.0066 | 0.3469 ± 0.0198 | 0.2185 ± 0.0066 | 0.2160 ± 0.0066 |
| FLAIR+T1ce+T1+T2 | ED | H3 | 251 | 0.2068 ± 0.0083 | 0.3760 ± 0.0250 | 0.2139 ± 0.0086 | 0.2033 ± 0.0082 |
| FLAIR+T1ce+T1+T2 | ET | H1 | 239 | 0.2565 ± 0.0050 | 0.2363 ± 0.0145 | 0.2500 ± 0.0047 | 0.2572 ± 0.0071 |
| FLAIR+T1ce+T1+T2 | ET | H2 | 239 | 0.1709 ± 0.0246 | 0.4932 ± 0.0736 | 0.1692 ± 0.0247 | 0.1667 ± 0.0244 |
| FLAIR+T1ce+T1+T2 | ET | H3 | 239 | 0.1547 ± 0.0262 | 0.5381 ± 0.0789 | 0.1576 ± 0.0271 | 0.1496 ± 0.0256 |
| FLAIR+T1ce+T1+T2 | NETC | H1 | 246 | 0.2639 ± 0.0099 | 0.2166 ± 0.0245 | 0.2512 ± 0.0064 | 0.2683 ± 0.0137 |
| FLAIR+T1ce+T1+T2 | NETC | H2 | 246 | 0.1295 ± 0.0405 | 0.6181 ± 0.1218 | 0.1280 ± 0.0409 | 0.1243 ± 0.0404 |
| FLAIR+T1ce+T1+T2 | NETC | H3 | 246 | 0.1120 ± 0.0410 | 0.6690 ± 0.1241 | 0.1132 ± 0.0427 | 0.1059 ± 0.0403 |
| FLAIR+T1ce+T1+T2 | TC | H1 | 251 | 0.2582 ± 0.0047 | 0.2317 ± 0.0133 | 0.2505 ± 0.0045 | 0.2596 ± 0.0069 |
| FLAIR+T1ce+T1+T2 | TC | H2 | 251 | 0.1609 ± 0.0235 | 0.5234 ± 0.0702 | 0.1593 ± 0.0237 | 0.1564 ± 0.0231 |
| FLAIR+T1ce+T1+T2 | TC | H3 | 251 | 0.1442 ± 0.0248 | 0.5702 ± 0.0744 | 0.1468 ± 0.0256 | 0.1388 ± 0.0240 |
| FLAIR+T1ce+T1+T2 | WT | H1 | 251 | 0.2497 ± 0.0038 | 0.2561 ± 0.0107 | 0.2462 ± 0.0034 | 0.2479 ± 0.0039 |
| FLAIR+T1ce+T1+T2 | WT | H2 | 251 | 0.1983 ± 0.0110 | 0.4089 ± 0.0338 | 0.1978 ± 0.0116 | 0.1950 ± 0.0113 |
| FLAIR+T1ce+T1+T2 | WT | H3 | 251 | 0.1846 ± 0.0124 | 0.4449 ± 0.0386 | 0.1902 ± 0.0136 | 0.1803 ± 0.0127 |

</details>

## 7. Dataset and experimental protocols

### 7.1. Dataset partitions

BraTS2024 refers to Adult Glioma Post-Treatment, training release V2. The examination counts and unique patient counts are shown separately.

| Dataset | Partition | Examinations | Unique patients |
|---|---|---:|---:|
| BraTS2023 | Training | 875 | 757 |
| BraTS2023 | Validation | 125 | 125 |
| BraTS2023 | Test | 251 | 251 |
| BraTS2024 | Training | 1,080 | 573 |
| BraTS2024 | Validation | 135 | 125 |
| BraTS2024 | Test | 135 | 120 |

BraTS2023 is patient-disjoint. BraTS2024 is split by examination rather than patient. No examination is shared across partitions in either dataset. The 15-mask validation/test lists repeat examinations for different availability configurations; these repetitions do not increase the cohort size.

| Dataset | Partition pair | Shared examinations | Shared patients |
|---|---|---:|---:|
| BraTS2023 | Train / validation | 0 | 0 |
| BraTS2023 | Train / test | 0 | 0 |
| BraTS2023 | Validation / test | 0 | 0 |
| BraTS2024 | Train / validation | 0 | 101 |
| BraTS2024 | Train / test | 0 | 95 |
| BraTS2024 | Validation / test | 0 | 28 |

The BraTS2024 evaluation therefore estimates performance on held-out examinations, not necessarily previously unseen patients. This distinction should be considered when interpreting the results.

### 7.2. BraTS2024 label mapping

| Original label | Training label | Evaluation region membership |
|---|---|---|
| 0 (background) | 0 | None |
| 1 (non-enhancing tumor core) | 1 | WT, TC |
| 2 (surrounding FLAIR hyperintensity) | 2 | WT |
| 3 (enhancing tissue) | 3 | WT, TC, ET |
| 4 (resection cavity) | 3 | WT, TC, ET |

This remapping maintains a four-class prediction formulation across datasets. ET on BraTS2024 is the remapped enhancing-tissue/cavity region, not the original enhancing tissue alone. WT = {1, 2, 3}, TC = {1, 3}, ET = {3} after remapping.

### 7.3. Main ReCoDiR configuration

| Setting | Value |
|---|---|
| Input modality order | FLAIR, T1ce, T1, T2 |
| Training epochs | 1,000 |
| Iterations per epoch | 150 |
| Batch size | 1 |
| Training patch size | 128 × 128 × 128 |
| Base channels | 8 |
| Optimizer | Adam with AMSGrad |
| Initial learning rate | 2 × 10⁻⁴ |
| Weight decay | 10⁻⁴ |
| Learning rate schedule | Polynomial decay, power 0.9 |
| Modality subset sampling | Uniform over 15 non-empty masks |
| Additional modality for richer subset | Uniform over missing modalities |
| Latent-loss coefficient | 0.05 |
| Deep-supervision coefficient | 0.1 |
| Main benchmark checkpoint (BraTS2023) | Best validation |
| Main benchmark checkpoint (BraTS2024) | Final |
| Main benchmark seeds (BraTS2023) | 999, 1000, 1001 |
| Main benchmark seeds (BraTS2024) | 1000, 1001 |
| Test window | 128 × 128 × 128 |
| Nominal overlap | 50% |
| Window aggregation | Average overlapping class probabilities before argmax |
| Empty-region Dice | 1 if both prediction and ground truth are empty |

Uniform sampling gives each mask probability 1/15; the expected counts of available sequences are distributed over 4, 6, 4 and 1 masks for one, two, three and four observed modalities, respectively. Equal probabilities do not guarantee identical realized counts. Richer-subset supervision is training-only and is skipped when all modalities are available. The release loader expects preprocessed NumPy volumes and remapped labels. The standalone release augmentation is not necessarily identical to the archived benchmark training pipeline.

### 7.4. Evaluation fairness

The benchmark uses common data partitions and modality-availability evaluation protocols. The competing methods follow their original training configurations; identical optimization budgets are not claimed. The table below reports the verified evaluation coverage, rather than assuming identical training schedules or checkpoint selection for all methods.

| Dataset | Methods | Seeds | Test examinations | Evaluations per method |
|---|---|---|---:|---:|
| BraTS2023 | ReCoDiR and all five baselines | 999, 1000, 1001 | 251 | 11,295 |
| BraTS2024 | Five baselines | 999, 1000, 1001 | 135 | 6,075 |
| BraTS2024 | ReCoDiR | 1000, 1001 | 135 | 4,050 |

## 8. Extended quantitative results

### 8.1. Aggregation and uncertainty

Within each seed and mask, Dice is averaged across test examinations. For each table cell, the mean and sample SD are calculated across the available seed means. The Average row is computed by first averaging the 15 masks within each seed, then computing the mean and sample SD across those seed-level averages. In the tables below both means and SDs are expressed in percentage units (unlike fractional SDs in the manuscript tables).

### 8.2. Complete benchmark results

The following tables use the audited underlying benchmark statistics. Each entry is mean ± sample SD in percentage units. All methods use three seeds except ReCoDiR on BraTS2024 (two seeds). The BraTS2023 IMFuse values correspond to the evaluation used for the manuscript benchmark.

<details>
<summary>BraTS2023 — WT Dice (%)</summary>

| Available modalities | UHVED | RobustSeg | mmFormer | IMFuse | M2FTrans | ReCoDiR |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| T2 | 74.43 ± 3.49 | 79.84 ± 0.84 | 87.97 ± 0.23 | 85.26 ± 2.08 | 87.43 ± 0.14 | 87.98 ± 0.27 |
| T1 | 45.14 ± 26.57 | 65.44 ± 1.96 | 81.48 ± 0.35 | 79.99 ± 1.29 | 80.98 ± 0.25 | 80.97 ± 0.11 |
| T1ce | 59.18 ± 4.62 | 69.57 ± 0.70 | 82.07 ± 0.21 | 79.95 ± 1.50 | 80.14 ± 0.16 | 81.28 ± 0.36 |
| FLAIR | 83.93 ± 0.97 | 84.91 ± 1.28 | 91.25 ± 0.14 | 87.78 ± 2.51 | 91.07 ± 0.11 | 90.79 ± 0.28 |
| T1+T2 | 81.73 ± 0.44 | 82.39 ± 0.05 | 89.37 ± 0.08 | 86.10 ± 2.27 | 88.59 ± 0.11 | 89.50 ± 0.13 |
| T1ce+T2 | 82.04 ± 2.92 | 84.26 ± 1.09 | 89.39 ± 0.21 | 86.17 ± 2.26 | 88.98 ± 0.15 | 89.96 ± 0.17 |
| T1ce+T1 | 64.36 ± 5.87 | 74.07 ± 2.23 | 84.00 ± 0.15 | 81.84 ± 1.51 | 83.06 ± 0.09 | 84.16 ± 0.05 |
| FLAIR+T2 | 87.48 ± 0.65 | 87.79 ± 0.78 | 92.26 ± 0.10 | 88.36 ± 2.55 | 92.04 ± 0.08 | 92.46 ± 0.10 |
| FLAIR+T1 | 86.30 ± 0.41 | 87.41 ± 0.49 | 92.08 ± 0.11 | 88.29 ± 2.57 | 91.81 ± 0.14 | 92.28 ± 0.14 |
| FLAIR+T1ce | 87.63 ± 1.04 | 87.98 ± 0.67 | 92.44 ± 0.09 | 88.30 ± 2.72 | 92.14 ± 0.13 | 92.88 ± 0.03 |
| T1ce+T1+T2 | 83.75 ± 1.00 | 84.89 ± 0.68 | 89.81 ± 0.20 | 86.34 ± 2.35 | 89.27 ± 0.11 | 90.14 ± 0.17 |
| FLAIR+T1+T2 | 88.45 ± 0.27 | 88.37 ± 0.42 | 92.42 ± 0.08 | 88.56 ± 2.59 | 92.16 ± 0.09 | 92.80 ± 0.04 |
| FLAIR+T1ce+T2 | 89.24 ± 1.13 | 88.95 ± 0.76 | 92.68 ± 0.10 | 88.64 ± 2.71 | 92.52 ± 0.07 | 93.28 ± 0.11 |
| FLAIR+T1ce+T1 | 88.62 ± 0.41 | 88.93 ± 0.50 | 92.52 ± 0.07 | 88.41 ± 2.68 | 92.32 ± 0.11 | 93.03 ± 0.04 |
| FLAIR+T1ce+T1+T2 | 89.65 ± 0.54 | 89.27 ± 0.46 | 92.73 ± 0.08 | 88.61 ± 2.71 | 92.54 ± 0.09 | 93.34 ± 0.09 |
| Average | 79.46 ± 1.30 | 82.94 ± 0.24 | 89.50 ± 0.07 | 86.17 ± 2.28 | 89.00 ± 0.07 | 89.66 ± 0.09 |

</details>

<details>
<summary>BraTS2023 — TC Dice (%)</summary>

| Available modalities | UHVED | RobustSeg | mmFormer | IMFuse | M2FTrans | ReCoDiR |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| T2 | 50.78 ± 4.39 | 58.61 ± 0.97 | 75.31 ± 0.60 | 74.67 ± 0.71 | 75.30 ± 0.48 | 73.44 ± 0.72 |
| T1 | 20.31 ± 15.91 | 47.47 ± 2.85 | 72.69 ± 0.21 | 73.59 ± 1.20 | 74.28 ± 0.51 | 73.97 ± 0.57 |
| T1ce | 73.70 ± 3.39 | 78.86 ± 1.32 | 88.66 ± 0.21 | 86.18 ± 1.96 | 89.32 ± 0.38 | 88.73 ± 0.23 |
| FLAIR | 38.94 ± 12.25 | 60.09 ± 0.65 | 76.43 ± 0.94 | 76.06 ± 0.59 | 76.88 ± 0.34 | 73.96 ± 2.28 |
| T1+T2 | 50.71 ± 4.85 | 63.71 ± 0.68 | 77.45 ± 0.39 | 76.75 ± 1.00 | 77.73 ± 0.02 | 78.11 ± 0.69 |
| T1ce+T2 | 80.22 ± 1.25 | 85.18 ± 0.65 | 90.12 ± 0.18 | 86.75 ± 2.31 | 90.32 ± 0.31 | 90.90 ± 0.14 |
| T1ce+T1 | 77.24 ± 1.76 | 83.02 ± 0.48 | 89.60 ± 0.25 | 86.64 ± 2.24 | 90.16 ± 0.35 | 90.12 ± 0.56 |
| FLAIR+T2 | 54.29 ± 7.47 | 66.04 ± 0.36 | 79.32 ± 0.41 | 77.97 ± 0.97 | 79.05 ± 0.11 | 78.90 ± 0.14 |
| FLAIR+T1 | 43.13 ± 7.27 | 66.17 ± 0.12 | 79.09 ± 0.75 | 78.40 ± 1.25 | 79.35 ± 0.19 | 79.73 ± 0.37 |
| FLAIR+T1ce | 78.79 ± 1.57 | 84.89 ± 0.68 | 89.94 ± 0.39 | 86.80 ± 2.27 | 90.38 ± 0.30 | 90.42 ± 0.83 |
| T1ce+T1+T2 | 81.00 ± 0.42 | 86.20 ± 0.44 | 90.27 ± 0.23 | 86.79 ± 2.43 | 90.63 ± 0.31 | 91.20 ± 0.33 |
| FLAIR+T1+T2 | 53.59 ± 11.03 | 68.62 ± 0.28 | 80.08 ± 0.42 | 78.82 ± 1.19 | 79.97 ± 0.09 | 80.86 ± 0.21 |
| FLAIR+T1ce+T2 | 81.53 ± 1.34 | 86.07 ± 0.25 | 90.32 ± 0.33 | 86.83 ± 2.38 | 90.62 ± 0.26 | 91.16 ± 0.27 |
| FLAIR+T1ce+T1 | 80.35 ± 0.67 | 86.34 ± 0.43 | 90.21 ± 0.46 | 86.88 ± 2.40 | 90.72 ± 0.25 | 90.95 ± 0.41 |
| FLAIR+T1ce+T1+T2 | 81.99 ± 0.68 | 86.71 ± 0.29 | 90.36 ± 0.37 | 86.88 ± 2.50 | 90.82 ± 0.24 | 91.35 ± 0.35 |
| Average | 63.10 ± 2.27 | 73.87 ± 0.26 | 83.99 ± 0.34 | 82.00 ± 1.69 | 84.37 ± 0.18 | 84.25 ± 0.26 |

</details>

<details>
<summary>BraTS2023 — ET Dice (%)</summary>

| Available modalities | UHVED | RobustSeg | mmFormer | IMFuse | M2FTrans | ReCoDiR |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| T2 | 28.38 ± 7.15 | 40.25 ± 0.71 | 57.09 ± 0.47 | 53.62 ± 1.91 | 55.07 ± 0.11 | 54.47 ± 0.72 |
| T1 | 9.34 ± 11.62 | 26.89 ± 0.88 | 53.15 ± 0.38 | 51.28 ± 1.82 | 53.08 ± 0.26 | 52.24 ± 0.44 |
| T1ce | 70.74 ± 3.69 | 73.94 ± 1.06 | 82.16 ± 0.63 | 74.41 ± 3.48 | 82.49 ± 0.23 | 83.20 ± 0.19 |
| FLAIR | 25.22 ± 11.93 | 40.61 ± 0.73 | 56.41 ± 0.25 | 54.30 ± 1.72 | 55.53 ± 0.59 | 53.57 ± 1.25 |
| T1+T2 | 26.55 ± 7.84 | 42.96 ± 0.50 | 60.62 ± 0.70 | 55.71 ± 1.97 | 58.23 ± 0.11 | 58.88 ± 0.17 |
| T1ce+T2 | 75.70 ± 1.19 | 78.84 ± 0.75 | 83.73 ± 1.15 | 74.75 ± 4.27 | 83.07 ± 0.40 | 84.48 ± 0.14 |
| T1ce+T1 | 75.16 ± 0.93 | 77.24 ± 0.68 | 83.37 ± 0.51 | 75.21 ± 3.77 | 83.31 ± 0.14 | 84.24 ± 0.18 |
| FLAIR+T2 | 30.05 ± 13.28 | 47.38 ± 0.91 | 62.90 ± 0.63 | 57.57 ± 2.61 | 60.39 ± 0.09 | 60.56 ± 0.27 |
| FLAIR+T1 | 20.23 ± 15.36 | 45.20 ± 0.95 | 60.41 ± 0.44 | 56.78 ± 2.69 | 59.58 ± 0.38 | 59.96 ± 0.37 |
| FLAIR+T1ce | 76.17 ± 1.03 | 79.02 ± 0.67 | 83.38 ± 0.20 | 74.36 ± 4.91 | 83.35 ± 0.17 | 84.51 ± 0.37 |
| T1ce+T1+T2 | 76.47 ± 0.77 | 79.71 ± 0.76 | 84.23 ± 0.95 | 74.88 ± 4.25 | 83.44 ± 0.17 | 84.73 ± 0.22 |
| FLAIR+T1+T2 | 29.78 ± 13.69 | 49.02 ± 0.89 | 64.32 ± 0.63 | 58.19 ± 2.49 | 61.73 ± 0.10 | 62.60 ± 0.13 |
| FLAIR+T1ce+T2 | 76.70 ± 1.32 | 79.34 ± 0.31 | 84.05 ± 0.98 | 74.57 ± 4.40 | 83.62 ± 0.32 | 84.41 ± 0.29 |
| FLAIR+T1ce+T1 | 77.06 ± 0.57 | 80.14 ± 0.67 | 83.97 ± 0.29 | 74.70 ± 4.66 | 83.74 ± 0.20 | 84.90 ± 0.25 |
| FLAIR+T1ce+T1+T2 | 77.03 ± 0.63 | 79.81 ± 0.53 | 84.38 ± 0.80 | 74.75 ± 4.26 | 83.58 ± 0.28 | 84.96 ± 0.16 |
| Average | 51.64 ± 2.94 | 61.36 ± 0.54 | 72.28 ± 0.33 | 65.67 ± 3.24 | 71.35 ± 0.07 | 71.85 ± 0.13 |

</details>

<details>
<summary>BraTS2024 — WT Dice (%)</summary>

| Available modalities | UHVED | RobustSeg | mmFormer | IMFuse | M2FTrans | ReCoDiR |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| T2 | 57.96 ± 8.80 | 70.81 ± 2.30 | 82.27 ± 0.15 | 81.81 ± 0.19 | 82.81 ± 0.04 | 82.88 ± 0.14 |
| T1 | 47.60 ± 0.21 | 59.98 ± 1.45 | 78.18 ± 0.52 | 78.29 ± 0.03 | 78.79 ± 0.29 | 79.19 ± 0.79 |
| T1ce | 31.50 ± 10.43 | 62.09 ± 2.29 | 77.27 ± 0.66 | 76.53 ± 0.45 | 76.91 ± 0.64 | 77.26 ± 0.21 |
| FLAIR | 75.32 ± 1.49 | 78.75 ± 0.40 | 87.27 ± 0.02 | 85.79 ± 0.33 | 87.94 ± 0.07 | 87.50 ± 0.02 |
| T1+T2 | 68.78 ± 1.66 | 74.85 ± 0.79 | 84.31 ± 0.16 | 83.55 ± 0.06 | 84.70 ± 0.06 | 84.96 ± 0.25 |
| T1ce+T2 | 65.39 ± 3.41 | 76.33 ± 1.90 | 84.33 ± 0.09 | 83.52 ± 0.18 | 84.59 ± 0.21 | 85.25 ± 0.03 |
| T1ce+T1 | 48.10 ± 4.13 | 67.40 ± 1.87 | 80.00 ± 0.28 | 79.50 ± 0.36 | 80.11 ± 0.45 | 81.18 ± 0.50 |
| FLAIR+T2 | 77.69 ± 2.86 | 83.71 ± 0.78 | 89.55 ± 0.45 | 87.60 ± 0.35 | 90.01 ± 0.18 | 89.91 ± 0.06 |
| FLAIR+T1 | 78.55 ± 1.88 | 82.51 ± 0.18 | 88.82 ± 0.25 | 87.28 ± 0.25 | 89.66 ± 0.22 | 89.58 ± 0.09 |
| FLAIR+T1ce | 77.91 ± 1.04 | 83.27 ± 0.79 | 89.21 ± 0.31 | 87.13 ± 0.61 | 89.48 ± 0.36 | 90.06 ± 0.03 |
| T1ce+T1+T2 | 68.92 ± 1.90 | 77.70 ± 1.30 | 84.87 ± 0.17 | 83.92 ± 0.08 | 85.26 ± 0.20 | 85.87 ± 0.01 |
| FLAIR+T1+T2 | 79.75 ± 1.81 | 84.20 ± 0.52 | 89.74 ± 0.49 | 87.74 ± 0.31 | 90.30 ± 0.09 | 90.33 ± 0.11 |
| FLAIR+T1ce+T2 | 79.47 ± 1.11 | 85.02 ± 1.07 | 90.10 ± 0.36 | 87.89 ± 0.38 | 90.30 ± 0.26 | 90.96 ± 0.00 |
| FLAIR+T1ce+T1 | 79.39 ± 0.97 | 83.84 ± 0.73 | 89.51 ± 0.23 | 87.45 ± 0.50 | 89.88 ± 0.40 | 90.45 ± 0.07 |
| FLAIR+T1ce+T1+T2 | 80.54 ± 0.87 | 85.04 ± 0.97 | 90.10 ± 0.48 | 87.96 ± 0.46 | 90.43 ± 0.11 | 91.01 ± 0.02 |
| Average | 67.79 ± 1.96 | 77.03 ± 0.91 | 85.70 ± 0.22 | 84.40 ± 0.28 | 86.08 ± 0.07 | 86.42 ± 0.14 |

</details>

<details>
<summary>BraTS2024 — TC Dice (%)</summary>

| Available modalities | UHVED | RobustSeg | mmFormer | IMFuse | M2FTrans | ReCoDiR |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| T2 | 29.26 ± 13.81 | 50.67 ± 1.32 | 67.57 ± 0.81 | 66.95 ± 0.56 | 67.91 ± 0.60 | 67.79 ± 0.19 |
| T1 | 30.23 ± 11.24 | 45.71 ± 1.69 | 67.31 ± 0.50 | 66.95 ± 0.70 | 67.86 ± 0.19 | 67.71 ± 0.92 |
| T1ce | 34.36 ± 5.81 | 60.53 ± 2.16 | 76.33 ± 0.30 | 74.83 ± 0.86 | 76.51 ± 0.13 | 77.40 ± 0.65 |
| FLAIR | 29.44 ± 9.54 | 48.41 ± 0.70 | 65.83 ± 0.34 | 65.93 ± 0.67 | 65.96 ± 0.63 | 64.67 ± 0.87 |
| T1+T2 | 44.17 ± 3.98 | 55.29 ± 0.21 | 70.60 ± 0.62 | 70.35 ± 0.26 | 71.43 ± 0.20 | 72.73 ± 0.11 |
| T1ce+T2 | 54.08 ± 4.27 | 67.70 ± 1.07 | 78.76 ± 0.72 | 77.08 ± 0.19 | 78.54 ± 0.24 | 81.13 ± 0.41 |
| T1ce+T1 | 43.68 ± 10.68 | 64.22 ± 1.51 | 78.17 ± 0.32 | 76.88 ± 0.63 | 78.36 ± 0.12 | 80.87 ± 0.73 |
| FLAIR+T2 | 37.97 ± 11.44 | 58.64 ± 0.62 | 72.27 ± 0.94 | 71.16 ± 0.37 | 73.06 ± 1.08 | 74.53 ± 0.37 |
| FLAIR+T1 | 42.32 ± 5.00 | 58.60 ± 0.35 | 71.11 ± 0.37 | 70.63 ± 0.69 | 71.33 ± 0.81 | 72.57 ± 0.67 |
| FLAIR+T1ce | 54.41 ± 3.55 | 69.21 ± 0.71 | 79.64 ± 0.68 | 78.60 ± 0.73 | 80.03 ± 0.53 | 82.68 ± 0.01 |
| T1ce+T1+T2 | 57.50 ± 2.13 | 69.12 ± 1.02 | 79.36 ± 0.63 | 77.52 ± 0.63 | 79.57 ± 0.18 | 82.58 ± 0.95 |
| FLAIR+T1+T2 | 44.93 ± 7.67 | 60.81 ± 0.65 | 72.76 ± 0.49 | 72.23 ± 0.42 | 74.39 ± 0.35 | 75.44 ± 0.75 |
| FLAIR+T1ce+T2 | 58.68 ± 5.37 | 71.45 ± 0.81 | 81.26 ± 0.30 | 79.07 ± 0.47 | 81.16 ± 0.41 | 84.61 ± 0.03 |
| FLAIR+T1ce+T1 | 59.72 ± 2.88 | 70.63 ± 0.78 | 80.65 ± 0.64 | 78.79 ± 0.42 | 80.69 ± 0.30 | 82.78 ± 1.09 |
| FLAIR+T1ce+T1+T2 | 62.01 ± 3.82 | 72.02 ± 0.87 | 81.14 ± 0.64 | 79.34 ± 0.41 | 81.25 ± 0.16 | 84.76 ± 0.47 |
| Average | 45.52 ± 3.59 | 61.53 ± 0.64 | 74.85 ± 0.41 | 73.75 ± 0.27 | 75.20 ± 0.26 | 76.82 ± 0.12 |

</details>

<details>
<summary>BraTS2024 — ET Dice (%)</summary>

| Available modalities | UHVED | RobustSeg | mmFormer | IMFuse | M2FTrans | ReCoDiR |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| T2 | 26.82 ± 14.71 | 48.07 ± 1.14 | 63.18 ± 0.65 | 62.71 ± 0.49 | 63.50 ± 0.64 | 64.11 ± 0.45 |
| T1 | 27.60 ± 11.11 | 43.29 ± 1.81 | 63.20 ± 0.51 | 63.21 ± 0.94 | 63.50 ± 0.08 | 63.45 ± 0.88 |
| T1ce | 32.83 ± 5.48 | 58.59 ± 2.29 | 73.94 ± 0.17 | 71.73 ± 0.94 | 74.01 ± 0.21 | 75.03 ± 0.54 |
| FLAIR | 28.48 ± 9.24 | 46.14 ± 0.98 | 62.37 ± 0.60 | 62.02 ± 0.59 | 62.35 ± 0.60 | 61.28 ± 0.78 |
| T1+T2 | 41.00 ± 4.11 | 52.26 ± 0.32 | 66.51 ± 0.57 | 66.12 ± 0.25 | 67.08 ± 0.34 | 69.03 ± 0.39 |
| T1ce+T2 | 52.24 ± 4.09 | 65.31 ± 1.11 | 76.39 ± 0.54 | 74.09 ± 0.31 | 76.09 ± 0.25 | 78.96 ± 0.72 |
| T1ce+T1 | 42.11 ± 10.55 | 62.34 ± 1.49 | 75.91 ± 0.18 | 73.85 ± 0.72 | 75.92 ± 0.20 | 78.67 ± 0.61 |
| FLAIR+T2 | 36.23 ± 10.12 | 55.67 ± 0.52 | 67.72 ± 0.85 | 67.06 ± 0.60 | 68.45 ± 1.21 | 70.25 ± 0.32 |
| FLAIR+T1 | 39.81 ± 4.67 | 55.42 ± 0.68 | 66.66 ± 0.40 | 66.42 ± 0.63 | 66.99 ± 0.80 | 68.46 ± 0.91 |
| FLAIR+T1ce | 52.54 ± 4.19 | 67.32 ± 0.70 | 77.12 ± 0.63 | 75.47 ± 0.71 | 77.89 ± 0.44 | 80.59 ± 0.22 |
| T1ce+T1+T2 | 55.66 ± 2.35 | 66.85 ± 0.99 | 77.14 ± 0.47 | 74.53 ± 0.62 | 77.24 ± 0.16 | 80.45 ± 1.02 |
| FLAIR+T1+T2 | 42.29 ± 6.48 | 57.52 ± 0.45 | 68.59 ± 0.28 | 67.99 ± 0.35 | 69.90 ± 0.44 | 71.64 ± 0.21 |
| FLAIR+T1ce+T2 | 56.74 ± 5.90 | 69.39 ± 0.76 | 78.79 ± 0.22 | 75.90 ± 0.41 | 78.75 ± 0.46 | 82.48 ± 0.13 |
| FLAIR+T1ce+T1 | 57.83 ± 3.67 | 68.75 ± 0.76 | 78.27 ± 0.51 | 75.68 ± 0.46 | 78.54 ± 0.54 | 80.73 ± 1.21 |
| FLAIR+T1ce+T1+T2 | 59.87 ± 4.50 | 69.93 ± 0.83 | 79.02 ± 0.68 | 76.23 ± 0.42 | 78.93 ± 0.13 | 82.72 ± 0.57 |
| Average | 43.47 ± 3.61 | 59.12 ± 0.62 | 71.65 ± 0.34 | 70.20 ± 0.28 | 71.94 ± 0.29 | 73.86 ± 0.11 |

</details>

### 8.3. ReCoDiR seed-level results

| Dataset | Seed | WT | TC | ET | AVG |
| --- | ---: | ---: | ---: | ---: | ---: |
| BraTS2023 | 999 | 89.749 | 84.192 | 71.867 | 81.936 |
| BraTS2023 | 1000 | 89.649 | 84.536 | 71.969 | 82.051 |
| BraTS2023 | 1001 | 89.574 | 84.034 | 71.706 | 81.771 |
| BraTS2024 | 1000 | 86.326 | 76.905 | 73.936 | 79.056 |
| BraTS2024 | 1001 | 86.523 | 76.730 | 73.777 | 79.010 |

### 8.4. Performance grouped by modality availability

Mean ± sample SD across seeds, with equal mask weighting within each availability group.

| Dataset | Available modalities | Masks | WT | TC | ET | AVG |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| BraTS2023 | 1 | 4 | 85.26 ± 0.19 | 77.52 ± 0.34 | 60.87 ± 0.36 | 74.55 ± 0.28 |
| BraTS2023 | 2 | 6 | 90.21 ± 0.05 | 84.70 ± 0.25 | 72.10 ± 0.08 | 82.34 ± 0.11 |
| BraTS2023 | 3 | 4 | 92.31 ± 0.08 | 88.54 ± 0.23 | 79.16 ± 0.17 | 86.67 ± 0.05 |
| BraTS2023 | 4 | 1 | 93.34 ± 0.09 | 91.35 ± 0.35 | 84.96 ± 0.16 | 89.88 ± 0.16 |
| BraTS2024 | 1 | 4 | 81.71 ± 0.28 | 69.39 ± 0.56 | 65.97 ± 0.66 | 72.36 ± 0.50 |
| BraTS2024 | 2 | 6 | 86.82 ± 0.16 | 77.42 ± 0.14 | 74.33 ± 0.20 | 79.52 ± 0.06 |
| BraTS2024 | 3 | 4 | 89.40 ± 0.01 | 81.35 ± 0.71 | 78.82 ± 0.64 | 83.19 ± 0.45 |
| BraTS2024 | 4 | 1 | 91.01 ± 0.02 | 84.76 ± 0.47 | 82.72 ± 0.57 | 86.16 ± 0.35 |

### 8.5. Paired benchmark comparisons

Differences are ReCoDiR minus the competing method (pp), with 10,000 pointwise paired patient-cluster bootstrap resamples, conditional on the evaluated models. BraTS2023 contains 251 test examinations from 251 patients; BraTS2024 contains 135 from 120 patients. The intervals are not adjusted for multiple comparisons.

<details>
<summary>BraTS2023 — paired differences and 95% CIs</summary>

| Comparison baseline | WT | TC | ET | AVG |
| --- | ---: | ---: | ---: | ---: |
| UHVED | +10.196 [9.596, 10.835] | +21.151 [20.059, 22.306] | +20.208 [19.238, 21.158] | +17.185 [16.556, 17.829] |
| RobustSeg | +6.719 [6.097, 7.414] | +10.389 [9.544, 11.287] | +10.491 [9.801, 11.211] | +9.199 [8.639, 9.806] |
| mmFormer | +0.160 [-0.022, 0.348] | +0.263 [-0.238, 0.772] | -0.431 [-1.273, 0.321] | -0.003 [-0.347, 0.340] |
| IMFuse | +3.485 [3.226, 3.742] | +2.254 [1.784, 2.718] | +6.175 [5.313, 6.969] | +3.971 [3.583, 4.343] |
| M2FTrans | +0.655 [0.485, 0.830] | -0.114 [-0.574, 0.316] | +0.500 [0.201, 0.795] | +0.347 [0.129, 0.555] |

</details>

<details>
<summary>BraTS2024 — paired differences and 95% CIs</summary>

| Comparison baseline | WT | TC | ET | AVG |
| --- | ---: | ---: | ---: | ---: |
| UHVED | +18.634 [16.993, 20.325] | +31.301 [28.938, 33.601] | +30.386 [28.020, 32.682] | +26.774 [25.017, 28.576] |
| RobustSeg | +9.393 [8.094, 10.819] | +15.285 [13.307, 17.531] | +14.735 [12.818, 16.922] | +13.137 [11.737, 14.701] |
| mmFormer | +0.723 [0.483, 0.910] | +1.967 [1.037, 3.119] | +2.203 [1.286, 3.311] | +1.631 [1.028, 2.371] |
| IMFuse | +2.028 [1.687, 2.301] | +3.063 [2.279, 3.985] | +3.656 [2.878, 4.567] | +2.916 [2.404, 3.513] |
| M2FTrans | +0.347 [-0.161, 0.694] | +1.614 [0.724, 2.735] | +1.913 [0.993, 3.068] | +1.292 [0.699, 2.046] |

</details>

## 9. Computational efficiency

ReCoDiR has 5,484,948 learnable parameters (5.48M). The following table records the reported complexity figures and audited BraTS2023 WT Dice values for the three methods in the saved efficiency audit. FLOPs are historical reported values; their profiling conditions have not yet been reconciled and should not be interpreted as a verified like-for-like comparison.

| Method | Parameters (M) | Reported FLOPs (G) | WT Dice (%) |
| --- | ---: | ---: | ---: |
| ReCoDiR | 5.48 | 138.20 | 89.66 |
| mmFormer | 36.39 | 247.67 | 89.50 |
| IMFuse | 47.34 | 216.64 | 86.17 |

Richer-subset supervision is used only during training and entails additional feature and decoder computations. No measured training-time or peak-memory overhead is reported here until the matched profiling measurements have been verified.

---

**Scope of the supplementary results.** The reported ablations are single-seed analyses and do not estimate variability across training seeds. The document does not yet include per-mask results for every ablation, complete paired tests for all metrics and both budgets, final full-model branch-isolation controls, empirical small-ET teacher-reliability results, baseline-specific training schedules, full preprocessing provenance, or matched training-overhead measurements. Unverified quantities are not estimated.
