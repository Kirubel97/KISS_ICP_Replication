# Experimental Results

## Dataset

KITTI Odometry Sequence 00

- Number of frames: 4,541
- Ground-truth path length: 3,723.242 m
- Baseline estimated path length: 3,724.862 m
- Corrected estimated path length: 3,724.943 m

## Baseline vs. Corrected

| Metric | Baseline | Corrected |
|--------|----------|-----------|
| Translation drift (%) | 0.9109 | 0.5283 |
| Rotation drift (deg/m) | 0.003896 | 0.001891 |
| ATE RMSE (m) | 4.084200 | 3.500571 |
| RPE RMSE (m) | 0.034139 | 0.034204 |

## Analysis

The KITTI-specific vertical-angle correction improved the
translation and rotation drift measurements.

Translation drift decreased by approximately 42%.

Rotation drift decreased by approximately 51.5%.

ATE RMSE decreased by approximately 14.3%.

One-frame RPE RMSE increased slightly, from 0.034139 m
to 0.034204 m.

The results suggest that KITTI-specific preprocessing
substantially improves longer-distance trajectory consistency,
while one-frame translational accuracy changes very little.

## Comparison with Published Research

Published KITTI Sequence 00 translation error: 0.51%.

Corrected experimental result: 0.5283%.

Difference: 0.0183 percentage points.

The corrected experiment closely reproduces the published
Sequence 00 translation result.

## Evaluation Notes

KITTI drift was evaluated over trajectory segments of
100, 200, 300, 400, 500, 600, 700, and 800 meters.

ATE used SE(3) rigid alignment without scale correction.

RPE measured translational error between consecutive frames.

The KITTI rotation values shown here were derived from
the evaluator's six-decimal-place statistics output.

## Result Files

- baseline_stats.txt
- corrected_stats.txt
- kitti00_trajectory.pdf
- kitti00_final_comparison.pdf