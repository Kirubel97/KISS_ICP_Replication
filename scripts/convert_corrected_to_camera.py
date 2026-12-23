import numpy as np
from pathlib import Path

home = Path.home()

# Input paths
est_path = home / "odometry_ws/results/kiss_odometry_corrected_sorted.kitti"

calib_path = home / "odometry_ws/datasets/kitti/calibration/dataset/sequences/00/calib.txt"

# Output path
output_path = Path("results/kiss_icp_corrected/data/00.txt")


# Read calibration
with open(calib_path) as f:
    for line in f:
        if line.startswith("Tr:"):
            values = np.array(
                [float(x) for x in line.split()[1:]]
            )
            break
    else:
        raise ValueError("Tr calibration not found")


Tr = np.eye(4)
Tr[:3, :] = values.reshape(3, 4)

Tr_inv = np.linalg.inv(Tr)


# Load estimated LiDAR trajectory
poses = np.loadtxt(est_path).reshape(-1, 3, 4)

converted = []

for pose in poses:

    T = np.eye(4)
    T[:3, :] = pose

    # LiDAR coordinate system -> Camera coordinate system
    T_camera = Tr @ T @ Tr_inv

    converted.append(T_camera[:3, :].reshape(12))


converted = np.array(converted)

np.savetxt(
    output_path,
    converted,
    fmt="%.12e"
)

print("Converted poses:", len(converted))
print("Saved to:", output_path)
