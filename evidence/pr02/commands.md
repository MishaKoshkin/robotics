# ПР02 · Команды и результаты

Среда: Ubuntu, ROS 2 Lyrical (нативная установка `/opt/ros/lyrical`),
`ROS_DOMAIN_ID=16`. Корень репозитория = корень workspace:
`/home/misha/study/robotics`.

## 1. Три команды Linux

| Точная команда | Назначение | Мой результат |
|---|---|---|
| `cd "$(git rev-parse --show-toplevel)"` затем `pwd` | Перейти в корень Git-репозитория (он же корень workspace) и напечатать текущий каталог | `/home/misha/study/robotics` |
| `printenv ROS_DISTRO ROS_DOMAIN_ID` | Прочитать переменные окружения текущего терминала после `source` и `export` | `lyrical` и `16` |
| `colcon build --symlink-install --packages-select turtle_bringup 2>&1 \| tee evidence/pr02/build.txt` (после `set -o pipefail`) | Собрать только `turtle_bringup`, показать вывод в терминале и одновременно сохранить stdout+stderr в лог | `Summary: 1 package finished`, exit 0; лог в `build.txt` |

Дополнительно: `ros2 pkg prefix turtlesim` → `/opt/ros/lyrical` (установленный
пакет из системы), а `ros2 pkg prefix turtle_bringup` после
`source install/setup.bash` → `/home/misha/study/robotics/install/turtle_bringup`
(пакет моего workspace). Это не то же самое, что `pwd`: `pwd` показывает текущий
каталог терминала, а `prefix` — куда установлен пакет.

### `>` и `|`

- `>` перенаправляет stdout команды **в файл**; прежнее содержимое файла
  заменяется. `2>&1` дополнительно направляет stderr туда же, куда сейчас идёт
  stdout. Пример из ПР01: `ros2 doctor --report > evidence/pr01/doctor.txt 2>&1`.
- `|` передаёт stdout **на вход следующей программе**, файла не создаётся. В
  `colcon build ... 2>&1 | tee build.txt` программа `tee` читает поток, печатает
  его на экран и пишет в файл. Без `set -o pipefail` статус конвейера был бы
  статусом `tee` (почти всегда 0), и ошибка colcon терялась бы.

### `source` и запуск новой программы

`source /opt/ros/lyrical/setup.bash` выполняет скрипт **в текущем процессе
bash**: заданные им переменные (`ROS_DISTRO`, `AMENT_PREFIX_PATH`, `PATH`,
`PYTHONPATH`) остаются в этом терминале и наследуются всеми командами, которые
из него запускаются. Запуск `bash setup.bash` или `./script` создаёт
**дочерний процесс**: его изменения окружения исчезают вместе с ним, родительский
терминал их не видит. Поэтому `source` нужен в каждом новом терминале.
`source` и сборка не запускают нод: после `source install/setup.bash` пакет
`turtle_bringup` находится (`ros2 pkg prefix`), но в графе нод пусто, пока не
выполнен `ros2 launch`.

## 2. Пакет и сборка

```bash
cd src
ros2 pkg create --build-type ament_python --license Apache-2.0 \
  turtle_bringup --dependencies launch launch_ros turtlesim
cd ..
set -o pipefail
colcon build --symlink-install --packages-select turtle_bringup \
  2>&1 | tee evidence/pr02/build-empty.txt     # пустой пакет, exit 0
# добавлены launch/sim.launch.py и запись data_files в setup.py
colcon build --symlink-install --packages-select turtle_bringup \
  2>&1 | tee evidence/pr02/build.txt           # с launch, exit 0
python3 -m py_compile src/turtle_bringup/launch/sim.launch.py   # exit 0
```

## 3. Launch: запуск, проверка графа, остановка

Терминал A:

```text
$ source /opt/ros/lyrical/setup.bash && source install/setup.bash && export ROS_DOMAIN_ID=16
$ ros2 pkg prefix turtle_bringup
/home/misha/study/robotics/install/turtle_bringup
$ ls "$(ros2 pkg prefix turtle_bringup)/share/turtle_bringup/launch"
sim.launch.py
$ ros2 launch turtle_bringup sim.launch.py
```

Перед запуском старые экземпляры `turtlesim_node` остановлены
(`pgrep -ax turtlesim_node` пуст). Открылось одно окно turtlesim.

Терминал B:

```text
$ ros2 node list --no-daemon --spin-time 2
/turtlesim
$ pgrep -ax turtlesim_node
91957 /opt/ros/lyrical/lib/turtlesim/turtlesim_node --ros-args
```

Ctrl+C в терминале A, вывод launch:

```text
[INFO] [launch]: All log files can be found below /home/misha/.ros/log/2026-11-27-10-55-45-775099-blya-91946
[INFO] [launch]: Default logging verbosity is set to INFO
[INFO] [turtlesim_node-1]: process started with pid [91957]
[turtlesim_node-1] [INFO] [1795751746.506014888] [turtlesim]: Starting turtlesim with node name /turtlesim
[turtlesim_node-1] [INFO] [1795751746.521503976] [turtlesim]: Spawning turtle [turtle1] at x=[5,544445], y=[5,544445], theta=[0,000000]
[turtlesim_node-1] [INFO] [1795751752.194529896] [rclcpp]: signal_handler(signum=2)
[INFO] [turtlesim_node-1]: process has finished cleanly [pid 91957]
```

После Ctrl+C `pgrep -ax turtlesim_node` ничего не находит: процесс, запущенный
launch, завершён. Для опытов ниже launch запущен повторно.

## 4. Команда → движение

```text
$ ros2 interface show geometry_msgs/msg/Twist
# This expresses velocity in free space broken into its linear and angular parts.

Vector3  linear
	float64 x
	float64 y
	float64 z
Vector3  angular
	float64 x
	float64 y
	float64 z
$ ros2 topic type /turtle1/pose
turtlesim_msgs/msg/Pose
$ ros2 topic type /turtle1/cmd_vel
geometry_msgs/msg/Twist
$ ros2 topic echo /turtle1/pose --once   # до
x: 5.544444561004639
y: 5.544444561004639
theta: 0.0
linear_velocity: 0.0
angular_velocity: 0.0
---
$ ros2 topic pub --once /turtle1/cmd_vel geometry_msgs/msg/Twist '{linear: {x: 1.0}, angular: {z: 0.5}}'
publisher: beginning loop
publishing #1: geometry_msgs.msg.Twist(linear=geometry_msgs.msg.Vector3(x=1.0, y=0.0, z=0.0), angular=geometry_msgs.msg.Vector3(x=0.0, y=0.0, z=0.5))

$ ros2 topic echo /turtle1/pose --once   # после
x: 6.509308815002441
y: 5.796990871429443
theta: 0.5040000081062317
linear_velocity: 0.0
angular_velocity: 0.0
---
```

Ожидание: `linear.x = 1.0` — вперёд вдоль текущего курса (θ = 0, т. е. вправо,
+x), `angular.z = 0.5` — поворот против часовой стрелки, поэтому черепаха
проходит дугу вправо-вверх. Одна команда действует около 1 с, затем turtlesim
останавливает черепаху.

| | x | y | θ |
|---|---|---|---|
| до | 5.544 | 5.544 | 0.000 |
| после одной команды | 6.509 | 5.797 | 0.504 |

Δθ ≈ 0.5 рад и Δx ≈ 0.96, Δy ≈ 0.25 — дуга около 1 с при v = 1, ω = 0.5,
как и ожидалось; итоговые скорости снова 0.

## 5. Сбой имени и исправление

### Сбой: тот же Twist в `/cmd_vel`

```text
===== СБОЙ: /cmd_vel
$ ros2 topic echo /turtle1/pose --once   # до
x: 6.509308815002441
y: 5.796990871429443
theta: 0.5040000081062317
linear_velocity: 0.0
angular_velocity: 0.0
---
$ ros2 topic pub --rate 1 --wait-matching-subscriptions 0 /cmd_vel geometry_msgs/msg/Twist '{linear: {x: 1.0}, angular: {z: 0.5}}'
$ ros2 topic info /cmd_vel --verbose
Type: geometry_msgs/msg/Twist

Publisher count: 1

Node name: _ros2cli_92322
Node namespace: /
Topic type: geometry_msgs/msg/Twist
Topic type hash: RIHS01_9c45bf16fe0983d80e3cfe750d6835843d265a9a6c46bd2e609fcddde6fb8d2a
Endpoint type: PUBLISHER
GID: 01.0f.9e.20.a2.68.76.88.00.00.00.00.00.00.07.03
QoS profile:
  Reliability: RELIABLE
  History (Depth): KEEP_LAST (10)
  Durability: VOLATILE
  Lifespan: Infinite
  Deadline: Infinite
  Liveliness: AUTOMATIC
  Liveliness lease duration: Infinite

Subscription count: 0

$ ros2 topic info /turtle1/cmd_vel --verbose
Type: geometry_msgs/msg/Twist

Publisher count: 0

Subscription count: 1

Node name: turtlesim
Node namespace: /
Topic type: geometry_msgs/msg/Twist
Topic type hash: RIHS01_9c45bf16fe0983d80e3cfe750d6835843d265a9a6c46bd2e609fcddde6fb8d2a
Endpoint type: SUBSCRIPTION
GID: 01.0f.9e.20.a0.67.29.df.00.00.00.00.00.00.1c.04
QoS profile:
  Reliability: RELIABLE
  History (Depth): KEEP_LAST (7)
  Durability: VOLATILE
  Lifespan: Infinite
  Deadline: Infinite
  Liveliness: AUTOMATIC
  Liveliness lease duration: Infinite

$ ros2 topic echo /turtle1/pose --once   # во время публикации
x: 6.509308815002441
y: 5.796990871429443
theta: 0.5040000081062317
linear_velocity: 0.0
angular_velocity: 0.0
---
# издатель остановлен (Ctrl+C), вывод издателя:
publisher: beginning loop
publishing #1: geometry_msgs.msg.Twist(linear=geometry_msgs.msg.Vector3(x=1.0, y=0.0, z=0.0), angular=geometry_msgs.msg.Vector3(x=0.0, y=0.0, z=0.5))

publishing #2: geometry_msgs.msg.Twist(linear=geometry_msgs.msg.Vector3(x=1.0, y=0.0, z=0.0), angular=geometry_msgs.msg.Vector3(x=0.0, y=0.0, z=0.5))
$ ros2 topic echo /turtle1/pose --once   # после остановки
x: 6.509308815002441
y: 5.796990871429443
theta: 0.5040000081062317
linear_velocity: 0.0
angular_velocity: 0.0
---
```

### Исправление: изменено только имя на `/turtle1/cmd_vel`

Скорость, тип, домен и терминалы те же.

```text
===== ИСПРАВЛЕНИЕ: /turtle1/cmd_vel
$ ros2 topic echo /turtle1/pose --once   # до
x: 6.509308815002441
y: 5.796990871429443
theta: 0.5040000081062317
linear_velocity: 0.0
angular_velocity: 0.0
---
$ ros2 topic pub --rate 1 --wait-matching-subscriptions 0 /turtle1/cmd_vel geometry_msgs/msg/Twist '{linear: {x: 1.0}, angular: {z: 0.5}}'
$ ros2 topic info /cmd_vel --verbose
Unknown topic '/cmd_vel'
$ ros2 topic info /turtle1/cmd_vel --verbose
Type: geometry_msgs/msg/Twist

Publisher count: 1

Node name: _ros2cli_92463
Node namespace: /
Topic type: geometry_msgs/msg/Twist
Topic type hash: RIHS01_9c45bf16fe0983d80e3cfe750d6835843d265a9a6c46bd2e609fcddde6fb8d2a
Endpoint type: PUBLISHER
GID: 01.0f.9e.20.2f.69.b8.fe.00.00.00.00.00.00.07.03
QoS profile:
  Reliability: RELIABLE
  History (Depth): KEEP_LAST (10)
  Durability: VOLATILE
  Lifespan: Infinite
  Deadline: Infinite
  Liveliness: AUTOMATIC
  Liveliness lease duration: Infinite

Subscription count: 1

Node name: turtlesim
Node namespace: /
Topic type: geometry_msgs/msg/Twist
Topic type hash: RIHS01_9c45bf16fe0983d80e3cfe750d6835843d265a9a6c46bd2e609fcddde6fb8d2a
Endpoint type: SUBSCRIPTION
GID: 01.0f.9e.20.a0.67.29.df.00.00.00.00.00.00.1c.04
QoS profile:
  Reliability: RELIABLE
  History (Depth): KEEP_LAST (7)
  Durability: VOLATILE
  Lifespan: Infinite
  Deadline: Infinite
  Liveliness: AUTOMATIC
  Liveliness lease duration: Infinite

$ ros2 topic echo /turtle1/pose --once   # во время публикации
x: 5.173648357391357
y: 9.511259078979492
theta: -2.9631853103637695
linear_velocity: 1.0
angular_velocity: 0.5
---
# издатель остановлен (Ctrl+C), вывод издателя:
publisher: beginning loop
publishing #1: geometry_msgs.msg.Twist(linear=geometry_msgs.msg.Vector3(x=1.0, y=0.0, z=0.0), angular=geometry_msgs.msg.Vector3(x=0.0, y=0.0, z=0.5))

publishing #2: geometry_msgs.msg.Twist(linear=geometry_msgs.msg.Vector3(x=1.0, y=0.0, z=0.0), angular=geometry_msgs.msg.Vector3(x=0.0, y=0.0, z=0.5))
$ ros2 topic echo /turtle1/pose --once   # после остановки
x: 4.819915294647217
y: 9.411680221557617
theta: -2.7791852951049805
linear_velocity: 0.0
angular_velocity: 0.0
---
```

### Сравнение «до / сбой / после»

| | Топик издателя | `/cmd_vel` pub/sub | `/turtle1/cmd_vel` pub/sub | Поза |
|---|---|---|---|---|
| до (одна команда, шаг 4) | `/turtle1/cmd_vel` | — | 1 / 1 | (5.544, 5.544, 0.000) → (6.509, 5.797, 0.504) |
| сбой | `/cmd_vel` | 1 / **0** | 0 / 1 (`turtlesim`) | не изменилась: (6.509, 5.797, 0.504), скорости 0 |
| после исправления | `/turtle1/cmd_vel` | топика нет | 1 / 1 | во время публикации v = 1.0, ω = 0.5; после остановки издателя (4.820, 9.412, −2.779), скорости 0 |

### Почему правильного типа недостаточно

В обоих случаях тип `geometry_msgs/msg/Twist` и даже хэш типа
(`RIHS01_9c45bf...`) совпадают. Но обнаружение и доставка — разные этапы.
**Обнаружение**: издатель `_ros2cli_*` появился в графе, `ros2 topic info
/cmd_vel` его показывает — участник в домене 16 виден. **Доставка** происходит
только между конечными точками с одинаковым **полным именем топика** (и
совместимыми типом и QoS). turtlesim подписан на `/turtle1/cmd_vel`, а
`/cmd_vel` — другой топик, у которого `Subscription count: 0`. Сообщения
публиковались (`publishing #1`, `#2`, ...), но некому было их получать, поэтому
поза не менялась. После исправления только имени у `/turtle1/cmd_vel` стало
1 издатель и 1 подписчик `turtlesim`, сообщения дошли, черепаха поехала.

## Файл, нода, сообщение

- **Файл на диске**: `src/turtle_bringup/launch/sim.launch.py` — исходник; после
  `colcon build` он установлен в `install/turtle_bringup/share/turtle_bringup/launch/`
  (с `--symlink-install` — как ссылка). Файл сам ничего не делает.
- **Запущенная нода**: процесс `turtlesim_node` (pid 91957), который `ros2 launch`
  создал по описанию `Node(package='turtlesim', executable='turtlesim_node')`;
  в графе он виден как `/turtlesim`. Ctrl+C завершает launch и этот процесс.
- **Сообщение в графе**: значение `Twist`, отправленное в топик; оно доставляется
  только подписчикам с тем же полным именем топика.
