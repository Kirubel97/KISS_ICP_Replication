# KISS-ICP: LiDAR Odometry Paper Replication

## Overview

This project presents a partial replication of the research paper:

**KISS-ICP: In Defense of Point-to-Point ICP, Simple, Accurate,
and Robust Registration If Done the Right Way**

Authors: Ignacio Vizzo et al. (2023)

Paper: https://arxiv.org/abs/2209.15397

Original implementation:
https://github.com/PRBonn/kiss-icp

The objective is to reproduce the performance of KISS-ICP on KITTI Odometry Sequence 00 and investigate the effect of dataset-specific preprocessing on odometry accuracy. The repository also documents a published-results comparison with GenZ-ICP and a voxel-size parameter study.

## Experimental Environment

| Component | Configuration |
|-----------|---------------|
| Operating system | Ubuntu 24.04 (WSL2) |
| ROS distribution | ROS 2 Jazzy |
| Algorithm | KISS-ICP |
| Dataset | KITTI Odometry Sequence 00 |
| LiDAR frames | 4,541 |
| Evaluation toolkit | KITTI Odometry Development Kit |
| Additional evaluation | EVO |

KISS-ICP upstream commit:

`1ffa7d7512f10bfc8b1185095011fa31184019e3`

## Methodology

Two experiments were performed.

### Experiment A: Baseline

KISS-ICP was executed using its ROS 2 interface on KITTI
Odometry Sequence 00.

The original ROS 2 implementation was used without additional
KITTI-specific point-cloud correction.

### Experiment B: KITTI-Corrected Input

The ROS 2 implementation was modified to apply a vertical-angle
correction of 0.205 degrees to the input point clouds.

The correction was applied before point-cloud registration.

The modification is available in:

`patches/kitti_correction.patch`

The correction was introduced to reproduce preprocessing
performed by KISS-ICP's dedicated KITTI dataset loader.
For the detailed procedure, see [`docs/methodology.md`](docs/methodology.md).

## Trajectory Processing

Both experiments produced 4,541 estimated poses.

The recorded ROS 2 odometry messages were not ordered by their
original sensor timestamps.

Therefore, the trajectories were reconstructed by sorting
the recorded messages using their header timestamps.

The estimated trajectories were then converted into KITTI's
camera coordinate convention using the Sequence 00 calibration.

## Results

| Metric | Baseline | Corrected |
|--------|----------|-----------|
| Translation drift (%) | 0.9109 | 0.5283 |
| Rotation drift (deg/m) | 0.003896 | 0.001891 |
| ATE RMSE (m) | 4.0842 | 3.5006 |
| One-frame RPE RMSE (m) | 0.034139 | 0.034204 |

Applying the KITTI-specific correction reduced translation
drift by approximately 42%.

The original paper reports a translation drift of 0.51% for
KITTI Sequence 00 using its adaptive threshold method.

The corrected experiment achieved 0.5283%, a difference of
0.0183 percentage points.

These results provide a close numerical reproduction of the
paper's Sequence 00 translation accuracy.

However, the evaluation covers only one sequence and does
not constitute a complete reproduction of the KITTI benchmark.
Detailed measurements: [`results/metrics.md`](results/metrics.md).

## Published Method Comparison

The project compares the published results of KISS-ICP  and GenZ-ICP. KISS-ICP uses robust point-to-point ICP with adaptive correspondence thresholding, GenZ-ICP adaptively combines point-to-point and point-to-plane residuals based on local geometry.

| Dataset / relative translation error | KISS-ICP | GenZ-ICP |
|---|---:|---:|
| KITTI sequences 00–10 (average) | **0.50%** | 0.51% |
| Newer College short | 0.51% | **0.46%** |
| Newer College long | 0.96% | **0.94%** |

Both methods report competitive accuracy in general environments. In GenZ-ICP's published SubT-MRS Long Corridor evaluation, GenZ-ICP achieved 1.99 m APE RMSE versus 8.72 m for KISS-ICP. These are **published measurements**, not results of our own GenZ-ICP run.

The full comparison, including MulRan results, corridor experiments, interpretation and fairness limitations, is in [`docs/method_comparison.md`](docs/method_comparison.md).

## Voxel-Size Parameter Change Study

An additional experiment varied KISS-ICP's mapping voxel size on KITTI Sequence 00, retaining the 0.205-degree correction. Three configurations were evaluated: 0.5 m, 1.0 m (default), and 2.0 m.

| Metric | 0.5 m | 1.0 m | 2.0 m |
|---|---:|---:|---:|
| Translation drift (%) | 0.5329 | **0.5283** | 0.6327 |
| Rotation drift (deg/m) | 0.001948 | **0.001891** | 0.002521 |
| ATE RMSE (m) | 3.832775 | 3.500571 | **3.178733** |
| One-frame RPE RMSE (m) | **0.030078** | 0.034204 | 0.046352 |

The default voxel size achieved the lowest KITTI drift, 0.5 m the lowest one-frame RPE, and 2.0 m the lowest aligned ATE. No single configuration was best on every metric.

The successful 0.5 m and 2.0 m recordings used 0.5× bag playback; the original 1.0 m control used normal-speed playback. Initial normal-speed 0.5 m recordings were incomplete. The cause was not isolated, and runtime/memory performance was not formally measured.

- Full study: [`docs/parameter_change_study.md`](docs/parameter_change_study.md)
- Configurations: [`config/voxel_0.5.yaml`](config/voxel_0.5.yaml), [`config/voxel_2.0.yaml`](config/voxel_2.0.yaml)
- Raw KITTI statistics: [`results/voxel_0.5_stats.txt`](results/voxel_0.5_stats.txt), [`results/voxel_2.0_stats.txt`](results/voxel_2.0_stats.txt)

## Visualization

The trajectory comparison figure is available at:

[Final Trajectory Comparison](results/kitti00_final_comparison.pdf)

It compares:

- KITTI ground truth
- Baseline KISS-ICP trajectory
- KITTI-corrected KISS-ICP trajectory

### Screenshots: [KISS-ICP RViz visualization](results/rviz)
### Screen Recording: [KISS-ICP RViz Demo](https://drive.google.com/file/d/1ZEX7zrfSyE4QLonuQ0yz3Hs3TCDp04PD/view?usp=sharing)

## Reproduction

### 1. Obtain KISS-ICP

Clone the original implementation:

```bash
git clone https://github.com/PRBonn/kiss-icp.git
cd kiss-icp
git checkout 1ffa7d7512f10bfc8b1185095011fa31184019e3
```

### 2. Apply the KITTI correction

For Experiment B, apply:

```bash
git apply /path/to/KISS-ICP-Replication/patches/kitti_correction.patch
```

The patch modifies the ROS 2 point-cloud preprocessing.

To reproduce Experiment A, use the unmodified source.

### 3. Build KISS-ICP

Place the KISS-ICP source in a ROS 2 workspace.

From the workspace root:

```bash
source /opt/ros/jazzy/setup.bash

colcon build \
  --base-paths src \
  --packages-select kiss_icp \
  --symlink-install

source install/setup.bash
```

### 4. Prepare KITTI Sequence 00

Download KITTI Odometry Sequence 00 from:

https://www.cvlibs.net/datasets/kitti/

The experiments used a ROS 2 recording containing the
Sequence 00 Velodyne point clouds.

The original recording is not included in this repository.

### 5. Run the pipeline and record odometry
To ensure the recorder is subscribed before playback starts, use separate terminals.

**Terminal 1: Launch the odometry node**

```bash
ros2 launch kiss_icp odometry.launch.py   topic:=velodyne_points   visualize:=false
```

For the corrected experiment, build the patched source first. For a voxel-size experiment, add the appropriate `config_file:=/absolute/path/to/config/voxel_0.5.yaml` (or `voxel_2.0.yaml`) argument.

**Terminal 2: Start the recorder**

```bash
ros2 bag record -o kitti00_experiment --topics /kiss/odometry
```

**Terminal 3: Play the input bag after the recorder subscribes**

```bash
ros2 bag play /path/to/kitti_sequence_00_ros2_bag --clock
```

For the successful 0.5 m and 2.0 m runs, playback used `--rate 0.5 --clock`. Stop recording only after the odometry node has finished processing the sequence. Use a unique output name for each run.

### 6. Evaluate the trajectory

The repository includes scripts for:

- Extracting and sorting odometry messages
- Converting ground truth into LiDAR coordinates
- Converting estimated LiDAR poses into camera coordinates

The scripts preserve the paths used during our experiments.
Adjust their input and output paths when using another workspace.

KITTI translation and rotation drift were calculated using
the KITTI Odometry Development Kit.

ATE and one-frame RPE were calculated using EVO.

## Repository Structure

```text
KISS-ICP-Replication/
├── README.md
├── .gitignore
├── config/
│   ├── voxel_0.5.yaml
│   └── voxel_2.0.yaml
├── docs/
│   ├── methodology.md
│   ├── method_comparison.md
│   └── parameter_change_study.md
├── patches/
│   └── kitti_correction.patch
├── results/
│   ├── metrics.md
│   ├── baseline_stats.txt
│   ├── corrected_stats.txt
│   ├── voxel_0.5_stats.txt
│   ├── voxel_2.0_stats.txt
│   ├── kitti00_trajectory.pdf
│   └── kitti00_final_comparison.pdf
└── scripts/
    ├── convert_ground_truth.py
    ├── convert_estimated_to_camera.py
    ├── convert_corrected_to_camera.py
    ├── sort_odometry.py
    └── sort_odometry_corrected.py
```

## Limitations

1. Only KITTI Sequence 00 was evaluated.
2. The experiments used the ROS 2 integration rather than
   the dedicated Python KITTI dataset pipeline.
3. Recorded trajectories required timestamp-based sorting.
4. Real-time processing performance was not formally benchmarked.
5. The upstream research paper evaluated additional sequences
   and experimental configurations.

## References

1. Vizzo et al. (2023), KISS-ICP:
   https://arxiv.org/abs/2209.15397

2. KISS-ICP source code:
   https://github.com/PRBonn/kiss-icp

3. KITTI Odometry Benchmark:
   https://www.cvlibs.net/datasets/kitti/