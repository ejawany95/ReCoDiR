# Ablation studies and additional analyses

BraTS2023; seed 1000; Dice in percent. AVG denotes the mean across WT, TC and ET. Results for the 100- and 1,000-epoch schedules are reported separately from the multi-seed main benchmark.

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

## 6. Region-associated spatial selection

At encoder stage 4, inter-region total variation distances differ with T1ce availability:

| Availability | WT-associated head | TC-associated head | ET-associated head |
|---|---:|---:|---:|
| T1ce available | 0.053 | 0.162 | 0.169 |
| T1ce unavailable | 0.007 | 0.007 | 0.010 |

Selection weights are nearly uniform at stage 5. The heads are jointly optimized without individual region-mask supervision, so these results support availability- and anatomy-dependent selection rather than fixed anatomical specialization.

<!-- DRAFT: Add complete 15-mask ablation tables from original per-mask evaluation CSVs, remaining full-model branch controls, and complete paired results after verifying those files. No missing values are estimated here. -->
