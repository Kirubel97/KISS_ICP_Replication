# Experimental Methodology

## 1. Objective

This experiment investigates the accuracy of KISS-ICP on
KITTI Odometry Sequence 00.

Two configurations were evaluated:

- Experiment A: Original ROS 2 implementation
- Experiment B: ROS 2 implementation with KITTI-specific correction

The point was to reproduce the published Sequence 00
translation accuracy and investigate differences between the
ROS 2 and Python KITTI processing pipelines.

## 2. Experimental Environment

The experiments were conducted using:

- Ubuntu 24.04 under Windows Subsystem for Linux (WSL2)
- ROS 2 Jazzy
- KISS-ICP
- Python, NumPy, SciPy, EVO, and rosbags
- KITTI Odometry Development Kit

KISS-ICP repository:

https://github.com/PRBonn/kiss-icp

Upstream commit:

1ffa7d7512f10bfc8b1185095011fa31184019e3

## 3. Dataset Preparation

KITTI Odometry Sequence 00 was selected.

The experiment used 4,541 Velodyne LiDAR scans.

The dataset was prepared as a ROS 2 bag containing
sensor_msgs/msg/PointCloud2 messages.

The point-cloud topic was: velodyne_points

The original ROS recording was intended for ROS 1 and so it was converted into a ROS 2
compatible recording using the rosbags Python library.

Ground truth poses and calibration files were obtained
separately from KITTI.

The ground-truth trajectory contained 4,541 poses as well.

## 4. Baseline Experiment

KISS-ICP was first executed using its ROS 2 wrapper.

Command was used:

```bash
ros2 launch kiss_icp odometry.launch.py \
  bagfile:=/path/to/00_ros2 \
  topic:=velodyne_points \
  visualize:=false
```

The estimated poses were published on:

/kiss/odometry

These messages were recorded into a separate MCAP file.

## 5. Trajectory Ordering

During initial evaluation, unusually large movements
between consecutive estimated poses were observed.

The original MCAP message ordering contained:

- 271 backward header-timestamp transitions
- 285 timestamp gaps greater than 0.2 seconds

This produced artificial trajectory discontinuities
when poses were exported in recording order.

The estimated trajectory initially had an apparent
path length of approximately 12,868.799 meters.

To correct the evaluation ordering, odometry messages
were sorted according to their original header timestamps.

After sorting: all 4,541 poses were preserved. No backward timestamp transitions remained. The estimated path length became 3,724.862 meters.

This was consistent with the ground-truth path length
of approximately 3,723.242 meters.


## 6. Coordinate Transformation

KITTI ground-truth poses are represented using the
camera coordinate convention.

KISS-ICP estimates motion using the LiDAR coordinate
convention.

The calibration matrix Tr describes the transformation
from Velodyne coordinates to camera coordinates.

For EVO evaluation, ground truth was expressed in the
LiDAR coordinate system:

T_lidar = inverse(Tr) @ T_camera @ Tr

For the KITTI development-kit evaluation, the estimated
trajectory was converted to camera coordinates:

T_camera = Tr @ T_lidar @ inverse(Tr)

Each pose was represented as a 3x4 transformation matrix
stored as 12 values per line.

## 7. Evaluation Metrics

Two evaluation tools were used.

### 7.1 EVO

EVO was used to calculate: Absolute Trajectory Error (ATE) and Relative Pose Error (RPE)

ATE was calculated using rigid SE(3) alignment
without scale correction.

RPE measured translational error between consecutive poses.

### 7.2 KITTI Development Kit

The KITTI C++ evaluation program was compiled and
configured to evaluate Sequence 00.

The evaluation used trajectory segments of 100, 200, 300, 400, 500, 600, 700, and 800 meters.

The resulting metrics were:

- Relative translation drift (%)
- Relative rotation drift (degrees/meter)

The same evaluation procedure was applied to both experiments.

## 8. Investigation of the Accuracy Difference

The baseline experiment produced a translation drift
of 0.9109%.

The published KISS-ICP paper reports approximately
0.51% translation drift on Sequence 00.

Then source code  inspection revealed that the Python
KITTI dataset loader applies a 0.205-degree
vertical-angle correction.

The ROS 2 wrapper did not explicitly apply this
dataset-specific correction. Because of this difference, the experiment had to be redone.

## 9. Corrected Experiment

Experiment B modified the ROS 2 point-cloud
processing callback.

The correction was applied after conversion from
PointCloud2 into Eigen vectors and before registration.

The correction code is preserved in patches/kitti_correction.patch

The core ICP registration algorithm was not modified.

The corrected ROS 2 implementation was rebuilt using colcon.

The same KITTI Sequence 00 ROS bag was processed again.

The corrected experiment produced 4,541 estimated poses.

The trajectory was sorted using its header timestamps,
converted into KITTI camera coordinates, and evaluated
using the same methods as the baseline.

## 10. Experimental Results

| Metric | Baseline | Corrected |
|--------|----------|-----------|
| Translation drift (%) | 0.9109 | 0.5283 |
| Rotation drift (deg/m) | 0.003896 | 0.001891 |
| ATE RMSE (m) | 4.084200 | 3.500571 |
| RPE RMSE (m) | 0.034139 | 0.034204 |

The corrected experiment achieved approximately:

- 42% lower translation drift
- 51.5% lower rotation drift
- 14.3% lower ATE RMSE

The one-frame RPE RMSE increased slightly.

## 11. Discussion

The results show that dataset specific
preprocessing has a substantial effect on the
evaluated accuracy of KISS-ICP.

The initial ROS 2 experiment produced a larger
translation drift than the published reference.

Applying the vertical-angle correction substantially
reduced this difference.

The final translation drift of 0.5283% was close to
the paper's reported 0.51% for Sequence 00.

These findings support a close numerical reproduction
of the Sequence 00 translation result.

They do not establish exact equivalence with the
original paper's full experimental configuration.

## 12. Limitations

The experiment has several limitations.

1. Only KITTI Sequence 00 was evaluated.

2. The ROS 2 implementation was used rather than the
   original Python KITTI evaluation workflow.

3. The estimated trajectories required timestamp sorting.

5. Runtime performance was not formally evaluated.

6. The experiment does not reproduce every dataset from the original paper.

## 13. Conclusion

KISS-ICP was successfully executed and evaluated on
KITTI Odometry Sequence 00.

The baseline experiment produced 0.9109% translation
drift.

After applying the KITTI-specific vertical-angle
correction, translation drift decreased to 0.5283%.

The corrected result closely matches the published
Sequence 00 translation accuracy of approximately 0.51%.

The experiment highlights the importance of consistent
dataset preprocessing and careful trajectory evaluation
when replicating LiDAR odometry research.

## References

1. KISS-ICP research paper:
   https://arxiv.org/abs/2209.15397

2. Original implementation:
   https://github.com/PRBonn/kiss-icp

3. KITTI Odometry Benchmark:
   https://www.cvlibs.net/datasets/kitti/eval_odometry.php

4. KISS-ICP KITTI calibration discussion:
   https://github.com/PRBonn/kiss-icp/pull/115