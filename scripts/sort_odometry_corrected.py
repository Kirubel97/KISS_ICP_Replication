from pathlib import Path

import numpy as np
from scipy.spatial.transform import Rotation
from rosbags.highlevel import AnyReader

bag_path = Path("kitti00_corrected")
output_path = Path("kiss_odometry_corrected_sorted.kitti")

records = []

with AnyReader([bag_path]) as reader:

    connections = [
        c for c in reader.connections
        if c.topic == "/kiss/odometry"
    ]

    for connection, timestamp, rawdata in reader.messages(
        connections=connections
    ):

        msg = reader.deserialize(rawdata, connection.msgtype)

        # Original frame timestamp
        stamp = msg.header.stamp
        time_ns = stamp.sec * 1_000_000_000 + stamp.nanosec

        # Position
        p = msg.pose.pose.position

        translation = np.array([
            p.x,
            p.y,
            p.z
        ])

        # Orientation quaternion
        q = msg.pose.pose.orientation

        quaternion = [
            q.x,
            q.y,
            q.z,
            q.w
        ]

        rotation = Rotation.from_quat(quaternion).as_matrix()

        # Construct 4x4 transformation
        T = np.eye(4)
        T[:3, :3] = rotation
        T[:3, 3] = translation

        records.append((time_ns, T))


# Sort poses using original sensor timestamps
records.sort(key=lambda item: item[0])

timestamps = np.array([item[0] for item in records], dtype=np.int64)

if len(np.unique(timestamps)) != len(timestamps):
    raise ValueError("Duplicate timestamps detected")

# Save in KITTI format
poses = np.array([
    T[:3, :].reshape(12)
    for _, T in records
])

np.savetxt(
    output_path,
    poses,
    fmt="%.12e"
)

# Verify timestamp ordering
dt = np.diff(timestamps) / 1e9

print("Total poses:", len(poses))
print("Backward timestamps:", np.sum(dt < 0))
print("Minimum interval:", dt.min())
print("Maximum interval:", dt.max())

# Check consecutive movement
positions = poses.reshape(-1, 3, 4)[:, :, 3]

steps = np.linalg.norm(
    np.diff(positions, axis=0),
    axis=1
)

print("Maximum step:", steps.max())
print("Mean step:", steps.mean())
print("Total path length:", steps.sum())

print("Saved:", output_path)
