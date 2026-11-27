# Робототехника · ROS 2 — личный репозиторий

Корень репозитория является корнем colcon workspace. Исходники пакетов лежат в
`src/`, результаты практик — в `evidence/prNN/`. Каталоги `build/`, `install/`,
`log/` и `.course-kit/` в Git не попадают.

## ПР01 — граф turtlesim

Команды и результаты опыта: [evidence/pr01/README.md](evidence/pr01/README.md).

## ПР02 — пакет `turtle_bringup` и launch turtlesim

Пакет `src/turtle_bringup` (ament_python) устанавливает `launch/sim.launch.py`,
который запускает готовую ноду `turtlesim/turtlesim_node`.

```bash
source /opt/ros/lyrical/setup.bash
export ROS_DOMAIN_ID=16
set -o pipefail
colcon build --symlink-install --packages-select turtle_bringup \
  2>&1 | tee evidence/pr02/build.txt
source install/setup.bash
ls "$(ros2 pkg prefix turtle_bringup)/share/turtle_bringup/launch"
ros2 launch turtle_bringup sim.launch.py
```

Во втором терминале (та же ROS и домен):

```bash
ros2 node list --no-daemon --spin-time 2
ros2 topic pub --once /turtle1/cmd_vel geometry_msgs/msg/Twist \
  '{linear: {x: 1.0}, angular: {z: 0.5}}'
ros2 topic echo /turtle1/pose --once
```

Проверки evidence:

```bash
python3 -m py_compile src/turtle_bringup/launch/sim.launch.py
python3 .course-kit/v1/tools/check_practice.py PR02 --submission .
```

## CI

`.github/workflows/ci.yml` в контейнере `osrf/ros:lyrical-desktop-full` собирает
`turtle_bringup`, проверяет наличие установленного `sim.launch.py`, скачивает
зафиксированный course kit (`v1-w05`, SHA-256 проверяется) и запускает
`check_practice.py PR02`.
