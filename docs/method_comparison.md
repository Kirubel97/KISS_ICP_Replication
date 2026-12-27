# KISS-ICP vs GenZ-ICP Method Comparison

## Scope and sources

This document compares **published** results. The separate KISS-ICP Sequence 00 replication is reported in `results/metrics.md`.

1. Vizzo et al., *KISS-ICP: In Defense of Point-to-Point ICP – Simple, Accurate, and Robust Registration If Done the Right Way*, 2023, Sections III–IV, Tables II–VI.
2. Lee, Lim and Han, *GenZ-ICP: Generalizable and Degeneracy-Robust LiDAR Odometry Using an Adaptive Weighting*, 2024, Sections III–IV, Tables I–VI.


## 1. Method comparison

| Aspect | KISS-ICP | GenZ-ICP |
|---|---|---|
| Registration objective | Robust point-to-point ICP | Adaptively weighted point-to-plane and point-to-point ICP |
| Key adaptation | Correspondence distance threshold estimated from motion deviations | Weight based on fraction of planar correspondences |
| Input geometry | Voxel-downsampled point clouds, no normals needed for registration | Neighbor analysis, planarity classification and normals for planar matches |
| Map matching | Scan-to-local-map | Scan-to-local-map |
| Motion model | Constant velocity prediction | Previous odometry as pose initialization in described pipeline |
| Main emphasis | Simplicity, cross-dataset generalization | Robustness to geometrically degenerate corridors |
| Parameter policy in paper | Same parameter set across experiments | Dataset-specific tuning acknowledged |


## 2. Published results: general environments

### KITTI odometry

| Dataset / metric | KISS-ICP | GenZ-ICP |
|---|---:|---:|
| KITTI sequences 00–10, average relative translation error (%) | **0.50** | 0.51 |

Sources: KISS-ICP Table II; GenZ-ICP Table III. The KISS-ICP paper also gives **0.51% for Sequence 00 individually** under its adaptive threshold in Table VI; this must not be confused with the 00–10 average.

### Newer College

| Sequence / relative translation error (%) | KISS-ICP | GenZ-ICP |
|---|---:|---:|
| Short experiment | 0.51 | **0.46** |
| Long experiment | 0.96 | **0.94** |

Sources: KISS-ICP Table IV; GenZ-ICP Table I.

### MulRan

| Sequence / relative translation error (%) | KISS-ICP | GenZ-ICP |
|---|---:|---:|
| KAIST | 2.28 | **2.27** |
| DCC | **2.34** | 2.39 |
| Riverside | **2.89** | 3.01 |
| Sejong | 4.69 | **4.62** |

Sources: KISS-ICP Table III; GenZ-ICP Table II.

**Reading the results:** Both methods are competitive in general settings. The smaller reported number alternates between methods across MulRan sequences; the 0.01 percentage-point KITTI average gap is small and should not be treated as a universal advantage.

## 3. Published results: degenerative environments

These side-by-side results are from **GenZ-ICP's own experiments**.

### SubT-MRS Long Corridor

| Translation error metric (m) | KISS-ICP | GenZ-ICP |
|---|---:|---:|
| APE mean | 6.83 | **1.69** |
| APE RMSE | 8.72 | **1.99** |
| RPE mean | 0.10 | **0.06** |
| RPE RMSE | 0.14 | **0.09** |

Source: GenZ-ICP Table VI. The APE RMSE reduction relative to the KISS-ICP value is approximately **77.2%** in this particular test.

### Ground-Challenge corridors

| Sequence | Metric (m) | KISS-ICP | GenZ-ICP |
|---|---|---:|---:|
| Corridor1 (zigzag) | APE RMSE | 2.17 | **0.24** |
| Corridor1 (zigzag) | RPE RMSE | 0.15 | **0.06** |
| Corridor2 (straight) | APE RMSE | 0.68 | **0.20** |
| Corridor2 (straight) | RPE RMSE | 0.16 | **0.14** |

Source: GenZ-ICP Table V. These are EVO translational errors.

### HILTI-Oxford Exp07 corridor

The HILTI Challenge uses a **score**, not the KITTI translation percentage. GenZ-ICP Table IV reports **0.00** for KISS-ICP and **33.33** for GenZ-ICP. Do not combine these scores numerically with APE/RPE or KITTI error percentages.

## 4. Why performance differs

### General driving environments

KISS-ICP uses a deliberately simple point-to-point residual, motion prediction, voxel subsampling, a robust kernel and an adaptive correspondence threshold. It avoids the cost and potential noise sensitivity of normal estimation. GenZ-ICP can use plane geometry where reliable and point-to-point matching elsewhere. The reported KITTI, Newer College and MulRan results suggest that both are competitive; small differences may reflect datasets and experimental settings as well as the registration method.

### Corridors and degeneracy

Long parallel surfaces may weakly constrain translation along a corridor. Point-to-plane registration can become ill-conditioned when available surface normals do not sufficiently constrain that direction. GenZ-ICP classifies planar and non-planar correspondences and adjusts their relative contribution according to the planar fraction. The GenZ-ICP paper's corridor tests report substantially smaller APE for GenZ-ICP, consistent with its stated objective of reducing degeneration in optimization. This does not establish that GenZ-ICP will always be more accurate in every corridor.

### Complexity and runtime

GenZ-ICP requires neighborhood-based geometry analysis, normal estimation for planar correspondences, and weighting of two residual types. KISS-ICP does not need those steps for its registration objective. This makes GenZ-ICP more involved algorithmically, but **neither paper provides a directly controlled runtime comparison of these two methods under identical hardware, code paths and settings**. Therefore no quantitative speed advantage is claimed.

## 5. Fairness and limitations

- The KISS-ICP paper emphasizes a shared configuration across datasets, while GenZ-ICP explicitly reports dataset-specific parameter tuning (GenZ-ICP Section IV-A).
- Some comparison values are reproduced from earlier publications and others evaluated by GenZ-ICP's authors, as their experimental setup explains.
- The corridor results are from GenZ-ICP's evaluation framework, not from our own tests.
- KITTI 00–10 averages are **not** directly interchangeable with our single-sequence KITTI 00 evaluation.
- KITTI drift percentages, EVO APE/RPE in meters, and HILTI scores are different metrics; compare only like with like.

## 6. Connection to our Phase 2 replication

Our corrected KISS-ICP ROS 2 run on **KITTI Sequence 00** produced **0.5283% translation drift**, **0.001891 degrees/m rotation drift**, **3.500571 m aligned ATE RMSE**, and **0.034204 m one-frame translation RPE RMSE**. These are **our measurements**, not GenZ-ICP results. The KISS-ICP paper's Sequence 00 adaptive-threshold result is **0.51%** (Table VI). The paper-to-paper KITTI 00–10 comparison instead uses **0.50%** (KISS-ICP) and **0.51%** (GenZ-ICP).

## 7. Conclusion

Published results show similar overall performance on general-environment datasets, with no consistent winner across all MulRan sequences. GenZ-ICP reports a pronounced advantage in the evaluated degenerative corridor scenarios, where its geometry-aware mixture of residuals is intended to improve numerical conditioning. KISS-ICP remains compelling for its simpler formulation and cross-dataset configuration philosophy. These conclusions concern the reported experiments, not a new direct benchmark of both implementations.

## References

- Vizzo et al. (2023), KISS-ICP, https://arxiv.org/abs/2209.15397
- Lee, Lim and Han (2024), GenZ-ICP, https://arxiv.org/abs/2411.06766
