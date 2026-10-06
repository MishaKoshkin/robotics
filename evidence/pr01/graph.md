# ПР01. Граф ROS 2: turtlesim, разрыв и восстановление связи

Среда: Ubuntu 26.04 (resolute), ROS 2 Lyrical, RMW `rmw_fastrtps_cpp`, запуск `native`.
Домены опыта: рабочий `16`, разорванный `17`.

## 1. Исправный граф (домен 16)

Терминал A: `ros2 run turtlesim turtlesim_node`
Терминал B: `ros2 run turtlesim turtle_teleop_key`
Терминал C: наблюдение.

### Ноды

```text
$ ros2 node list --no-daemon --spin-time 2
/teleop_turtle
/turtlesim
```

(Состав подтверждён выводом опыта 3 в домене 16 и `doctor.txt`.)

| Нода | Роль |
| --- | --- |
| `/turtlesim` | симулятор: подписан на `/turtle1/cmd_vel`, публикует `/turtle1/pose`, `/turtle1/color_sensor`, предоставляет сервисы (`/spawn`, `/kill`, `/clear`, `/reset`, `/turtle1/set_pen`, `/turtle1/teleport_*`) и action `/turtle1/rotate_absolute` |
| `/teleop_turtle` | управление с клавиатуры: публикует команды скорости в `/turtle1/cmd_vel`, клиент action `/turtle1/rotate_absolute` |

### Топики и типы

```text
$ ros2 topic list -t
/parameter_events [rcl_interfaces/msg/ParameterEvent]
/rosout [rcl_interfaces/msg/Log]
/turtle1/cmd_vel [geometry_msgs/msg/Twist]
/turtle1/color_sensor [turtlesim_msgs/msg/Color]
/turtle1/pose [turtlesim_msgs/msg/Pose]
```

Из `doctor.txt` (раздел TOPIC LIST и QOS COMPATIBILITY LIST):

| Топик | Тип | Издатель → подписчик |
| --- | --- | --- |
| `/turtle1/cmd_vel` | `geometry_msgs/msg/Twist` | `teleop_turtle` → `turtlesim` |
| `/turtle1/pose` | `turtlesim_msgs/msg/Pose` | `turtlesim` (подписчиков в момент отчёта нет) |
| `/turtle1/color_sensor` | `turtlesim_msgs/msg/Color` | `turtlesim` (подписчиков нет) |
| `/turtle1/rotate_absolute/_action/feedback` | `turtlesim_msgs/action/RotateAbsolute_FeedbackMessage` | `turtlesim` → `teleop_turtle` |
| `/turtle1/rotate_absolute/_action/status` | `action_msgs/msg/GoalStatusArray` | `turtlesim` → `teleop_turtle` |

Тип `/turtle1/color_sensor` (`turtlesim_msgs/msg/Color`) взят из вывода `ros2 topic list -t` выше.

```text
$ ros2 topic type /turtle1/pose
turtlesim_msgs/msg/Pose
$ POSE_TYPE=$(ros2 topic type /turtle1/pose)
```

```text
$ ros2 node info /turtlesim
/turtlesim
  Subscribers:
    /parameter_events: rcl_interfaces/msg/ParameterEvent
    /turtle1/cmd_vel: geometry_msgs/msg/Twist
  Publishers:
    /parameter_events: rcl_interfaces/msg/ParameterEvent
    /rosout: rcl_interfaces/msg/Log
    /turtle1/color_sensor: turtlesim_msgs/msg/Color
    /turtle1/pose: turtlesim_msgs/msg/Pose
  Service Servers:
    /clear: std_srvs/srv/Empty
    /kill: turtlesim_msgs/srv/Kill
    /reset: std_srvs/srv/Empty
    /spawn: turtlesim_msgs/srv/Spawn
    /turtle1/set_pen: turtlesim_msgs/srv/SetPen
    /turtle1/teleport_absolute: turtlesim_msgs/srv/TeleportAbsolute
    /turtle1/teleport_relative: turtlesim_msgs/srv/TeleportRelative
    /turtlesim/describe_parameters: rcl_interfaces/srv/DescribeParameters
    /turtlesim/get_parameter_types: rcl_interfaces/srv/GetParameterTypes
    /turtlesim/get_parameters: rcl_interfaces/srv/GetParameters
    /turtlesim/get_type_description: type_description_interfaces/srv/GetTypeDescription
    /turtlesim/list_parameters: rcl_interfaces/srv/ListParameters
    /turtlesim/set_parameters: rcl_interfaces/srv/SetParameters
    /turtlesim/set_parameters_atomically: rcl_interfaces/srv/SetParametersAtomically
  Service Clients:

  Action Servers:
    /turtle1/rotate_absolute: turtlesim_msgs/action/RotateAbsolute
  Action Clients:

```

### Одно сообщение позы

```text
$ ros2 topic echo /turtle1/pose --once
x: 1.8496965169906616
y: 4.0105299949646
theta: -1.5024441480636597
linear_velocity: 0.0
angular_velocity: 0.0
---
```

Черепаха к этому моменту была сдвинута teleop (поза отличается от стартовой 5.544, 5.544, 0.0),
скорости нулевые — она стоит.

### Частота `/turtle1/pose`

```text
$ ros2 topic hz /turtle1/pose
WARNING: topic [/turtle1/pose] does not appear to be published yet
average rate: 62.514
        min: 0.015s max: 0.017s std dev: 0.00052s window: 62
average rate: 62.507
        min: 0.015s max: 0.017s std dev: 0.00050s window: 124
...
average rate: 62.500
        min: 0.013s max: 0.017s std dev: 0.00052s window: 1000
...
average rate: 62.501
        min: 0.013s max: 0.017s std dev: 0.00051s window: 2376
average rate: 62.501
        min: 0.013s max: 0.017s std dev: 0.00051s window: 2438
```

(Промежуточные строки опущены; все они в диапазоне 62.500–62.516 Гц.)

- Фактическая частота: **62.50 Гц** (ориентир 60–62,5 Гц, таймер turtlesim 16 мс); интервал между сообщениями 0.013–0.017 с, стандартное отклонение ≈ 0.5 мс.
- Длительность замера: **≈ 39 с** (2438 сообщений в последнем окне ÷ 62.5 Гц), больше требуемых 10 с.
- Предупреждение `does not appear to be published yet` — обычное сообщение `hz` до прихода первого сообщения, на результат не влияет.

## 2. Сбой: teleop перезапущен в домене 17

Симулятор A остаётся в домене 16. В B teleop остановлен и запущен заново с `ROS_DOMAIN_ID=17`;
стрелки больше не двигают черепаху. В C тоже `ROS_DOMAIN_ID=17`.

```text
$ export ROS_DOMAIN_ID=17
$ ros2 node list --no-daemon --spin-time 2
/teleop_turtle
$ timeout 5s ros2 topic echo /turtle1/pose "$POSE_TYPE" --once > evidence/pr01/pose-broken.txt 2>&1
[ble: exit 124]
$ cat evidence/pr01/pose-broken.txt
!rclpy.ok()
```

- Виден только `/teleop_turtle`, `/turtlesim` в домене 17 отсутствует.
- Код возврата `124` — сработал `timeout 5s`: сообщение позы за 5 с не пришло.
- Содержимое `pose-broken.txt` — строка `!rclpy.ok()`, а не данные позы. Это то, что успел напечатать
  `ros2 topic echo` при остановке по сигналу от `timeout`; позы в файле нет. Сбой именно по
  таймауту (`exit 124`), ошибки импорта нет.

## 3. Восстановление: teleop снова в домене 16

В B teleop остановлен и запущен заново с `ROS_DOMAIN_ID=16`. Тот же тест, изменён только домен и имя файла.

```text
$ export ROS_DOMAIN_ID=16
$ ros2 node list --no-daemon --spin-time 2
/teleop_turtle
/turtlesim
$ timeout 5s ros2 topic echo /turtle1/pose "$POSE_TYPE" --once > evidence/pr01/pose.txt 2>&1
$ cat evidence/pr01/pose.txt
x: 5.544444561004639
y: 5.544444561004639
theta: 0.0
linear_velocity: 0.0
angular_velocity: 0.0
---
```

ble не показала ненулевой код возврата, то есть `timeout` завершился с кодом `0`.


## 4. Сравнение до / сбой / после

| Этап | Домен A (turtlesim) | Домен B (teleop) | Домен C (CLI) | Ноды в C | Поза пришла | Код возврата |
| --- | --- | --- | --- | --- | --- | --- |
| До | 16 | 16 | 16 | `/teleop_turtle`, `/turtlesim` | да (`echo --once` и `hz`, 62.5 Гц) | 0 (команды без `timeout` завершились штатно) |
| Сбой | 16 | 17 | 17 | только `/teleop_turtle` | нет | 124 |
| После | 16 | 16 | 16 | `/teleop_turtle`, `/turtlesim` | да | 0 |

## 5. Объяснение

Домен — область обнаружения участников. `ROS_DOMAIN_ID` читается в момент старта процесса, когда
создаётся участник DDS; `export` в уже работающем терминале на запущенную ноду не влияет.
Поэтому для сбоя пришлось именно перезапустить teleop: пока он работал в старом домене, он продолжал
бы видеть `/turtlesim`. Новый teleop в домене 17 и CLI-подписчик в домене 17 нашли друг друга,
но не симулятор из домена 16, поэтому данные не пошли.

Симулятор и установку ROS менять не потребовалось: они исправны, неверной была только область
обнаружения у запущенных клиентов. Возврат teleop и CLI в домен 16 восстановил связь тем же
наблюдением (`node list` + `topic echo` с таймаутом).
