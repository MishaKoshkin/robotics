# PR03 — патрульная нода на turtlesim

## Состав пакета

Пакет `patrol` создан командой:

```
ros2 pkg create --build-type ament_python --node-name patrol patrol \
  --dependencies rclpy geometry_msgs
```

Структура:

- `patrol/patrol.py` — код ноды и чистая функция `command_from_pose`;
- `package.xml` — зависимости: `rclpy`, `geometry_msgs`, `turtlesim`, `turtlesim_msgs`;
- `setup.py` — регистрирует точку входа `patrol = patrol.patrol:main`;
- `test/test_command.py` — тесты чистой функции.

## Минимальная нода и роли rclpy.init / spin / callback / Ctrl+C

- **`rclpy.init()`** — инициализирует клиентскую библиотеку ROS 2 для Python. Без неё нельзя создать ни паблишер, ни сабскрайбер, ни таймер: контекст не поднят, DDS не настроен.
- **`rclpy.spin(node)`** — цикл обработки событий. Он блокирует поток и ждёт событий (приход сообщения в подписку, срабатывание таймера). Когда событие приходит, `spin` вызывает соответствующий callback. Без `spin` все callback'и остались бы «мёртвым кодом».
- **Callback** — функция, которую вызывает не пользователь, а `spin` при событии. В `patrol` их две: `pose_callback` (новое сообщение в `/turtle1/pose`) и `timer_callback` (каждые 0.1 с). Только они делают полезную работу: сохраняют позу и публикуют `Twist`.
- **`Ctrl+C`** — посылает `SIGINT`. В коде он перехватывается блоком `except KeyboardInterrupt`, после чего исполняется `finally`: `destroy_node()` и `shutdown()`. Это корректное завершение, освобождающее ресурсы DDS.

## Подписка на /turtle1/pose и чистая функция

- `self.subscription = self.create_subscription(Pose, '/turtle1/pose', self.pose_callback, 10)` — подписку сохраняем как поле объекта, иначе её соберёт GC.
- `self.latest_pose = None` — начальное значение. `pose_callback` перезаписывает его при каждом сообщении.
- `command_from_pose(pose) -> Twist` — чистая функция: результат зависит только от аргумента, побочных эффектов нет. Это позволяет тестировать её без ROS-контекста (см. `test/test_command.py`).
- Таймер: `self.timer = self.create_timer(0.1, self.timer_callback)` — 10 Гц.
- Издатель: `self.cmd_pub = self.create_publisher(Twist, 'cmd_vel', 10)` — **относительное** имя.

## Тесты

`test/test_command.py` покрывает:

1. `command_from_pose(None)` → `linear.x == 0.0`, `angular.z == 0.0` (случай отсутствующей позы);
2. `command_from_pose(valid_pose)` → `linear.x == 0.5`, `angular.z == 0.3` (обычное сообщение);
3. детерминированность: один и тот же вход → один и тот же выход (подтверждает чистоту).

Запуск:

```
colcon test --packages-select patrol --event-handlers console_direct+
```

Результат: `5 passed, 1 skipped` (skipped — `test_copyright`, так как лицензия в `package.xml` = `TODO`). Вывод сохранён в `evidence/pr03/tests.txt`.

## Дефект «разрыв имени»

### Воспроизведение

`patrol` создаёт издателя с относительным именем `'cmd_vel'`. Так как нода запущена в корневом namespace `/`, имя разрешается в `/cmd_vel`. `turtlesim` же подписан на `/turtle1/cmd_vel`.

Запуск без remapping:

```
ros2 run patrol patrol
```

Диагностика (в другом терминале):

```
ros2 topic list | grep cmd_vel
# /cmd_vel
# /turtle1/cmd_vel

ros2 topic info /cmd_vel --verbose
# Publisher count: 1   (patrol)
# Subscription count: 0

ros2 topic info /turtle1/cmd_vel --verbose
# Publisher count: 0
# Subscription count: 1   (turtlesim)
```

`patrol` исправно публикует в `/cmd_vel` (это видно и в `ros2 topic echo /cmd_vel` — идут `linear.x: 0.5`, `angular.z: 0.3`), но подписчиков там нет. `turtlesim` ждёт в `/turtle1/cmd_vel`, где издателей нет. Данные не доставляются, черепашка стоит. Ошибок ROS 2 не выдаёт: с точки зрения системы оба топика валидны, просто разные.

### Причина

DDS связывает издателя и подписчика только при совпадении **полного имени топика**, типа и QoS. Совпадение типа `geometry_msgs/msg/Twist` недостаточно: `/cmd_vel` и `/turtle1/cmd_vel` — два разных топика, а не один. Обнаружение ноды в графе (`Publisher count: 1`) означает лишь, что издатель зарегистрирован, но не гарантирует доставку.

### Исправление

Перепривязка имени при запуске:

```
ros2 run patrol patrol --ros-args -r cmd_vel:=/turtle1/cmd_vel
```

Слева — исходное имя без слэша, справа — абсолютное целевое. Тип, скорость, домен не меняются.

После исправления:

```
ros2 topic info /turtle1/cmd_vel --verbose
# Publisher count: 1   (patrol)
# Subscription count: 1   (turtlesim)
```

`/cmd_vel` из списка исчезает, черепашка едет по дуге (`linear.x=0.5`, `angular.z=0.3`).

## Частота команды

Измерение в отдельном терминале, пока `patrol` работает:

```
ros2 topic hz /turtle1/cmd_vel
```

Вывод:

```
average rate: 10.000
        min: 0.100s max: 0.100s std dev: 0.00013s window: 59
```

Средняя частота — **10.000 Гц**, что соответствует заданному периоду таймера `0.1 с` (`1 / 0.1 = 10`). Интервал стабилен: min/max = 0.100 с, стандартное отклонение ≈ 0.13 мс.

## Остановка

После `Ctrl+C` нода `patrol` завершается, но **черепашка не останавливается мгновенно**. `turtlesim` продолжает выполнять последнюю полученную команду (`linear.x=0.5`, `angular.z=0.3`) и по инерции едет по дуге, пока либо не упрётся, либо ты не закроешь симулятор.

Это нормальное поведение: исчезновение процесса-паблишера ≠ команда торможения. В `turtlesim` нет «watchdog по таймауту», он просто хранит последнюю `Twist` и продолжает её применять. Мгновенная остановка требовала бы явной публикации нулевого `Twist` перед выходом (в `finally`) — в текущей версии этого нет по условию задания.

## Сборка и запуск (шпаргалка)

```
export ROS_DOMAIN_ID=16
source /opt/ros/lyrical/setup.bash
cd ~/study/robotics
colcon build --packages-select patrol
source install/setup.bash

# терминал 1
ros2 run turtlesim turtlesim_node

# терминал 2
ros2 run patrol patrol --ros-args -r cmd_vel:=/turtle1/cmd_vel

# терминал 3
ros2 topic hz /turtle1/cmd_vel
```