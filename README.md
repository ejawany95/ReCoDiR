# ReCoDiR: Relational Evidence, Compensation, and Refinement for Missing-Modality Brain Tumor Segmentation


## Data and evaluation

| Dataset | Training examinations | Validation examinations | Test examinations | Partitioning unit |
|---|---:|---:|---:|---|
| BraTS2023 | 875 | 125 | 251 | Patient |
| BraTS2024 Adult Glioma Post-Treatment (training release V2) | 1,080 | 135 | 135 | Examination |

BraTS2024 resection cavities (label 4) are merged into enhancing tissue (label 3) for a common four-class segmentation formulation. Following this mapping, WT comprises labels 1, 2, and 3; TC comprises 1 and 3; ET comprises 3. The modality order is FLAIR, T1ce, T1, T2.

## Training and inference protocol

| Setting | Value |
|---|---|
| Training epochs | 1,000 |
| Iterations per epoch | 150 |
| Batch size | 1 |
| Patch size | 128 × 128 × 128 |
| Optimizer | Adam with AMSGrad |
| Initial learning rate | 2 × 10⁻⁴ |
| Learning-rate schedule | Polynomial decay (power 0.9) |
| Weight decay | 10⁻⁴ |
| Latent loss weight | 0.05 |
| Deep supervision weight | 0.1 |

## Reported results

Dice scores (%) averaged over all 15 modality combinations.

| Dataset | WT | TC | ET | AVG | Seeds |
|---|---:|---:|---:|---:|---|
| BraTS2023 | 89.66 | 84.25 | 71.85 | 81.92 | 
| BraTS2024 | 86.42 | 76.82 | 73.86 | 79.03 | 


### Performance by number of available modalities

| Dataset | 1 modality | 2 modalities | 3 modalities | 4 modalities |
|---|---:|---:|---:|---:|
| BraTS2023 | 74.55 | 82.34 | 86.67 | 89.88 |
| BraTS2024 | 72.36 | 79.52 | 83.19 | 86.16 |


## Additional results

See [Ablation studies and additional analyses](ABLATION_RESULTS.md) for component, branch, and selection-head comparisons and paired statistical analyses. The intended code release focuses on the complete ReCoDiR model rather than separate baseline or ablation implementations.
