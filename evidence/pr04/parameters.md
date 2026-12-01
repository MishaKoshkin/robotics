# PR04 — параметры, валидация, дефект и исправление

Окружение: ROS 2 Lyrical Luth, пакет `patrol` (ament_python).

## Стадия 1 — параметры управляют командой и таймером

Объявлены параметры:
- `linear_speed = 0.5` (0..1 м/с, finite)
- `turn_rate = 0.3` (-1..1 рад/с, finite)
- `publish_hz = 10.0` (1..30 Гц, finite)

Параметры управляют и `Twist` (`command_from_pose(pose, linear_speed, turn_rate)`),
и таймером (`create_timer(1.0 / publish_hz, ...)`). Валидация в
`_on_set_parameters` выполняется **до** мутации `self.*` и пересоздания
таймера: при отказе ни состояние, ни таймер не меняются.

Запуск с дефолтами и ремапом на топик черепахи:

```
$ ros2 run patrol patrol --ros-args -r cmd_vel:=/turtle1/cmd_vel
[INFO] [patrol]: patrol up: linear_speed=0.5 turn_rate=0.3 publish_hz=10.0
```

Проверка ремапа:

```
$ ros2 node info /patrol | grep -A2 Publishers
  Publishers:
    /turtle1/cmd_vel: geometry_msgs/msg/Twist
```

## Стадия 2 — дефект воспроизведён (коммит `break: disable publish_hz validation`)

В отдельном коммите ветки `lab_pr04` проверка `publish_hz` в
`_on_set_parameters` временно отключена. Значение 0.0 проходит валидацию,
таймер пересоздаётся с `1.0 / 0.0`, Python бросает `ZeroDivisionError`,
нода падает.

Reproducer (терминал A — черепаха, B — нода, C — сеттер параметра):

```
# B
$ ros2 run patrol patrol --ros-args -r cmd_vel:=/turtle1/cmd_vel \
    -p linear_speed:=0.4 -p turn_rate:=-0.2 -p publish_hz:=20.0
[INFO] [patrol]: patrol up: linear_speed=0.4 turn_rate=-0.2 publish_hz=20.0

# C
$ ros2 param set /patrol publish_hz 0.0
Set parameter successful

# B (в консоли ноды)
Traceback (most recent call last):
  ...
  File ".../patrol/patrol.py", line 147, in _recreate_timer
    self.timer = self.create_timer(1.0 / self.publish_hz, self.timer_callback)
                                   ~~~~^~~~~~~~~~~~~~~~~
ZeroDivisionError: division by zero
[ros2run]: Process exited with failure 1
```

Root cause: без проверки `publish_hz = 0.0` доходит до `_recreate_timer`,
деление `1.0 / 0.0` в Python бросает `ZeroDivisionError`, исключение
всплывает через `rclpy.spin()` и завершает процесс `ros2 run`.

## Стадия 2 fix — проверка возвращена (коммит `fix: restore publish_hz validation`)

Отдельный коммит, отменяющий break-коммит. Блок валидации `publish_hz`
снова активен.

Тот же тест (та же команда, та же нода, тот же параметр):

```
# C
$ ros2 param set /patrol publish_hz 0.0
Set parameter failure: publish_hz=0.0 rejected (out of range/not finite)

$ ros2 param get /patrol publish_hz
Double value is: 20.0

$ ros2 param set /patrol publish_hz 5.0
Set parameter successful
[INFO] [patrol]: publish_hz 20.0 -> 5.0, timer recreated
```

Тот же unit-тест подтверждает:

```
$ python3 -m pytest src/patrol/test/test_validation.py::TestPublishHz::test_zero_rejected -v
PASSED
```

## Стадия 3 — допустимое и недопустимое

Допустимая смена 10 → 5 Гц:

```
$ ros2 param set /patrol publish_hz 5.0
Set parameter successful
[INFO] [patrol]: publish_hz 10.0 -> 5.0, timer recreated
$ ros2 param get /patrol publish_hz
Double value is: 5.0
```

Ноль — отклонён, старое значение сохранено:

```
$ ros2 param set /patrol publish_hz 0.0
Set parameter failure: publish_hz=0.0 rejected (out of range/not finite)
$ ros2 param get /patrol publish_hz
Double value is: 5.0
```

Отрицательное — отклонено:

```
$ ros2 param set /patrol publish_hz -3.0
Set parameter failure: publish_hz=-3.0 rejected (out of range/not finite)
```

NaN — CLI не пропускает, проверяется unit-тестом чистой функции:

```
$ python3 -m pytest src/patrol/test/test_validation.py::TestPublishHz::test_nan_rejected -v
PASSED
```

Границы диапазонов (0/1 м/с, -1/1 рад/с, 1/30 Гц):

```
$ python3 -m pytest src/patrol/test/test_validation.py -v
PASSED
```

## /clear и /turtle1/rotate_absolute

```
$ ros2 service call /clear std_srvs/srv/Empty
$ ros2 action list -t
/turtle1/rotate_absolute [turtlesim_msgs/action/RotateAbsolute]
```

Сервис `/clear` — синхронный одноразовый **запрос**: request → response,
без промежуточного feedback и без возможности отменить выполнение.

Action `/turtle1/rotate_absolute` — **цель** (goal): асинхронная
длительная задача с feedback по ходу выполнения и итоговым результатом,
которую можно отменить до завершения.