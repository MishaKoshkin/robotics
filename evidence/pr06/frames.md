# TF frames

Корневой фрейм: `base_link`.

| Joint | Parent frame | Child frame | Type | XYZ (m) | RPY (rad) |
|---|---|---|---|---|---|
| `front_left_steering_joint` | `base_link` | `front_left_knuckle` | revolute | `0.4 0.31 0` | `0 0 0` |
| `front_right_steering_joint` | `base_link` | `front_right_knuckle` | revolute | `0.4 -0.31 0` | `0 0 0` |
| `front_left_wheel_joint` | `front_left_knuckle` | `front_left_wheel` | continuous | `0 0 0` | `1.570796 0 0` |
| `front_right_wheel_joint` | `front_right_knuckle` | `front_right_wheel` | continuous | `0 0 0` | `1.570796 0 0` |
| `rear_left_wheel_joint` | `base_link` | `rear_left_wheel` | continuous | `-0.4 0.31 0` | `1.570796 0 0` |
| `rear_right_wheel_joint` | `base_link` | `rear_right_wheel` | continuous | `-0.4 -0.31 0` | `1.570796 0 0` |
| `camera_joint` | `base_link` | `camera_link` | fixed | `0.28 0.0 0.38` | `0 0 0` |
| `lidar_joint` | `base_link` | `lidar_link` | fixed | `0.28 0.0 0.38` | `0 0 0` |
| `imu_joint` | `base_link` | `imu_link` | fixed | `0.28 0.0 0.38` | `0 0 0` |

Все перечисленные связи образуют дерево с корнем `base_link`.
Сенсорные фреймы: `camera_link`, `lidar_link`, `imu_link`.
