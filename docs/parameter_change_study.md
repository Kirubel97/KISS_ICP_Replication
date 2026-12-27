# KISS-ICP Voxel Size Parameter Study

## 1. Objective

This experiment investigates how changing the voxel size
affects KISS-ICP odometry accuracy on KITTI Sequence 00.

The study was conducted as an additional experiment following
the replication of KISS-ICP.

The objective was to evaluate the trade-off between local
relative-motion accuracy and global trajectory accuracy.

## 2. Experimental Setup

The experiments used:

- Dataset: KITTI Odometry Sequence 00
- Number of LiDAR frames: 4,541
- ROS distribution: ROS 2 Jazzy
- Operating system: Ubuntu 24.04 under WSL2
- Algorithm: KISS-ICP
- Preprocessing: KITTI-specific 0.205-degree correction
- Evaluation tools: EVO and KITTI Odometry Development Kit

The same corrected KISS-ICP implementation was used
for all three configurations.

The only algorithm configuration parameter intentionally
varied was the mapping voxel size.

## 3. Parameter Configurations

Three voxel sizes were evaluated:

| Experiment | Voxel Size |
|------------|------------|
| A: Control | 1.0 m |
| B: Fine Resolution | 0.5 m |
| C: Coarse Resolution | 2.0 m |

The default KISS-ICP configuration derives voxel size from:

voxel_size = max_range / 100

With max_range = 100 m, the default voxel size is 1.0 m.

The additional configurations are stored in:

- `config/voxel_0.5.yaml`
- `config/voxel_2.0.yaml`

All other configuration parameters were kept unchanged.

## 4. Experimental Procedure

### 4.1 Control Experiment

The 1.0 m configuration was previously evaluated during
the corrected KISS-ICP replication experiment.

Its results were reused as the control measurements.

### 4.2 Fine-Resolution Experiment

The voxel size was reduced to 0.5 m.

Initial attempts using normal-speed ROS 2 bag playback
produced incomplete odometry recordings:

- First attempt: 4,466 poses
- Second attempt: 1,704 poses

The exact cause of the missing messages was not isolated.

A subsequent experiment using 0.5x playback speed
successfully recorded all 4,541 poses.

### 4.3 Coarse-Resolution Experiment

The voxel size was increased to 2.0 m.

The dataset was replayed at 0.5x speed.

The experiment successfully recorded all 4,541 poses.

### 4.4 Trajectory Processing

The recorded odometry messages were sorted using their
original sensor header timestamps.

All successful experiments produced:

- 4,541 estimated poses
- No backward timestamps after sorting
- Maximum timestamp interval of approximately 0.1056 s

Estimated trajectories were converted into the KITTI
camera coordinate convention for KITTI drift evaluation.

For EVO evaluation, ground truth was represented in
the LiDAR coordinate convention.

## 5. Evaluation Metrics

Four metrics were used.

### KITTI Translation Drift

Average relative translational error, expressed as
a percentage, evaluated over trajectory segments
of 100 to 800 meters.

### KITTI Rotation Drift

Average relative rotational error, expressed in
degrees per meter.

### Absolute Trajectory Error

ATE RMSE was calculated using EVO with SE(3)
rigid alignment without scale correction.

### Relative Pose Error

RPE RMSE was calculated using EVO for consecutive
frames using the translation component.

## 6. Experimental Results

| Metric | 0.5 m | 1.0 m | 2.0 m |
|--------|-------|-------|-------|
| Translation drift (%) | 0.5329 | 0.5283 | 0.6327 |
| Rotation drift (deg/m) | 0.001948 | 0.001891 | 0.002521 |
| ATE RMSE (m) | 3.832775 | 3.500571 | 3.178733 |
| RPE RMSE (m) | 0.030078 | 0.034204 | 0.046352 |

All metrics were calculated on KITTI Sequence 00.

Lower values indicate better accuracy.

## 7. Analysis

### 7.1 Translation Drift

The default 1.0 m configuration achieved the lowest
KITTI translation drift at 0.5283%.

Reducing voxel size to 0.5 m slightly increased
translation drift to 0.5329%.

Increasing voxel size to 2.0 m increased translation
drift to 0.6327%.

The 2.0 m configuration therefore produced approximately
19.8% higher translation drift than the control.

### 7.2 Rotation Drift

The default configuration also achieved the lowest
KITTI rotation drift.

The 2.0 m configuration produced the highest rotation
drift at 0.002521 degrees per meter.

### 7.3 Absolute Trajectory Error

The 2.0 m configuration achieved the lowest aligned
ATE RMSE at 3.178733 m.

This represents approximately a 9.2% reduction
relative to the control configuration.

The 0.5 m configuration produced the highest ATE RMSE.

### 7.4 Relative Pose Error

The 0.5 m configuration achieved the lowest one-frame
RPE RMSE at 0.030078 m.

This represents approximately a 12.1% reduction
relative to the control configuration.

The 2.0 m configuration produced the highest RPE RMSE.

### 7.5 Interpretation

The experiments demonstrate that voxel size affects
different accuracy metrics differently.

Smaller voxels produced better one-frame translation
accuracy in this experiment.

The default voxel size achieved the lowest KITTI
translation and rotation drift.

Larger voxels produced the lowest aligned ATE RMSE.

Therefore, no single voxel size was optimal across
all four evaluation metrics.

These observations illustrate that improvements in
local relative-motion accuracy do not necessarily
translate into improvements in global trajectory accuracy.

## 8. Limitations

Several limitations should be considered.

1. Only KITTI Sequence 00 was evaluated.

2. The experiments were not repeated multiple times
   under identical conditions.

3. The control experiment used normal-speed playback,
   while the successful 0.5 m and 2.0 m experiments
   used 0.5x playback speed.

4. Initial 0.5 m recordings contained missing poses.
   The cause was not independently established.

5. Processing time and memory usage were not formally
   benchmarked.

6. The observed differences may not generalize to
   other datasets, sensors, or motion profiles.

## 9. Conclusion

This parameter study evaluated KISS-ICP using voxel
sizes of 0.5 m, 1.0 m, and 2.0 m.

The default 1.0 m configuration achieved the lowest
KITTI translation and rotation drift.

The 0.5 m configuration achieved the lowest one-frame
RPE RMSE.

The 2.0 m configuration achieved the lowest aligned
ATE RMSE.

These findings demonstrate that voxel resolution
introduces trade-offs between different measures
of LiDAR odometry accuracy.

The experiment supports the importance of evaluating
multiple accuracy metrics rather than relying on
a single measurement.

## 10. Supporting Files

Configuration files:

- `config/voxel_0.5.yaml`
- `config/voxel_2.0.yaml`

KITTI evaluation statistics:

- `results/corrected_stats.txt`
- `results/voxel_0.5_stats.txt`
- `results/voxel_2.0_stats.txt`

The original ROS 2 recordings and generated trajectories
are preserved locally and are not included in this repository.