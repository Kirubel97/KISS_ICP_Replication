import numpy as np
from pathlib import Path
# input files
gt_path = Path.home() / "odometry_ws/datasets/kitti/ground_truth/dataset/poses/00.txt"

calib_path = Path.home() / "odometry_ws/datasets/kitti/calibration/dataset/sequences/00/calib.txt"

# Output file
output_path = Path.home() / "odometry_ws/results/kitti00_gt_lidar.kitti"


#Read the calibration matrix
with open(calib_path) as f:
    lines = f.readlines()

for line in lines:
    if line.startswith("Tr:"):
        values = np.array(
            [float(x) for x in line.split()[1:]]
        )
        break
else:
    raise ValueError("Tr calibration matrix not found")

Tr = np.eye(4)
Tr[:3, :] = values.reshape(3, 4)

Tr_inv = np.linalg.inv(Tr)


#Read ground-truth poses
poses = np.loadtxt(gt_path).reshape(-1, 3, 4)


#Convert every pose
converted = []

for pose in poses:

    T = np.eye(4)
    T[:3, :] = pose

    # Camera frame -> LiDAR frame
    T_lidar = Tr_inv @ T @ Tr

    converted.append(T_lidar[:3, :].reshape(12))


#Save in KITTI format
converted = np.array(converted)

np.savetxt(
    output_path,
    converted,
    fmt="%.12e"
)

print("Converted poses:", len(converted))
print("Saved to:", output_path)
