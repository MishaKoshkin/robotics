# ПР02 · Типы и поля сообщений

Типы получены командами `ros2 topic type` в среде ROS 2 Lyrical:

```text
$ ros2 topic type /turtle1/cmd_vel
geometry_msgs/msg/Twist
$ ros2 topic type /turtle1/pose
turtlesim_msgs/msg/Pose
```

| Топик | Тип | Кто публикует / подписан | Назначение |
|---|---|---|---|
| `/turtle1/cmd_vel` | `geometry_msgs/msg/Twist` | подписан `/turtlesim`; публикуют teleop или `ros2 topic pub` | команда скорости черепахи |
| `/turtle1/pose` | `turtlesim_msgs/msg/Pose` | публикует `/turtlesim` | текущая поза и скорости черепахи |

В Lyrical тип позы — `turtlesim_msgs/msg/Pose` (в Jazzy был `turtlesim/msg/Pose`).

## `geometry_msgs/msg/Twist`

```text
Vector3  linear
	float64 x
	float64 y
	float64 z
Vector3  angular
	float64 x
	float64 y
	float64 z
```

| Поле | Единицы | Смысл для turtlesim |
|---|---|---|
| `linear.x` | м/с | скорость вперёд вдоль курса черепахи (используется) |
| `linear.y` | м/с | боковая скорость; черепаха — неголономная модель, на практике 0 |
| `linear.z` | м/с | вертикальная скорость; на плоскости не используется |
| `angular.x` | рад/с | крен; не используется |
| `angular.y` | рад/с | тангаж; не используется |
| `angular.z` | рад/с | рыскание: поворот вокруг вертикали, > 0 — против часовой стрелки (используется) |

В опыте отправлялось `{linear: {x: 1.0}, angular: {z: 0.5}}` — движение по дуге
против часовой стрелки.

## `turtlesim_msgs/msg/Pose`

| Поле | Тип | Смысл |
|---|---|---|
| `x`, `y` | float32 | положение в окне, м (центр ≈ 5.544, 5.544) |
| `theta` | float32 | курс, рад (0 — вдоль +x) |
| `linear_velocity` | float32 | текущая линейная скорость |
| `angular_velocity` | float32 | текущая угловая скорость |
