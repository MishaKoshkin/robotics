# Робототехника, ПР01: окружение и граф ROS 2

Среда: Ubuntu 26.04, ROS 2 Lyrical, `turtlesim`, запуск native.
Рабочий домен `16`, домен для демонстрации сбоя `17`.

## Порядок запуска

В каждом из трёх терминалов:

```bash
source /opt/ros/lyrical/setup.bash
export ROS_DOMAIN_ID=16
```

Терминал C (корень репозитория):

```bash
mkdir -p evidence/pr01
ros2 doctor --report > evidence/pr01/doctor.txt 2>&1
```

1. Терминал A: `ros2 run turtlesim turtlesim_node`
2. Терминал B: `ros2 run turtlesim turtle_teleop_key`
3. Терминал C:
   ```bash
   ros2 node list --no-daemon --spin-time 2
   ros2 topic list -t
   ros2 node info /turtlesim
   POSE_TYPE=$(ros2 topic type /turtle1/pose)
   ros2 topic echo /turtle1/pose --once
   ros2 topic hz /turtle1/pose   # не менее 10 с, затем Ctrl+C
   ```

## Разрыв и восстановление

1. В B: `Ctrl+C`, затем `export ROS_DOMAIN_ID=17 && ros2 run turtlesim turtle_teleop_key`.
2. В C:
   ```bash
   export ROS_DOMAIN_ID=17
   ros2 node list --no-daemon --spin-time 2
   timeout 5s ros2 topic echo /turtle1/pose "$POSE_TYPE" --once > evidence/pr01/pose-broken.txt 2>&1
   printf 'exit=%s\n' "$?"   #124
   ```
3. В B: `Ctrl+C`, `export ROS_DOMAIN_ID=16`, снова `ros2 run turtlesim turtle_teleop_key`.
4. В C повторить тест с `ROS_DOMAIN_ID=16`, вывод в `evidence/pr01/pose.txt`; `exit=0`.

Результаты и объяснения: `evidence/pr01/graph.md`.
