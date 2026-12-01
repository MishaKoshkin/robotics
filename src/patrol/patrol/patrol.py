import math
from typing import Optional

import rclpy
from rclpy.node import Node
from rclpy.parameter import Parameter as RclpyParameter
from rcl_interfaces.msg import SetParametersResult
from geometry_msgs.msg import Twist
from turtlesim_msgs.msg import Pose


def command_from_pose(pose: Optional[Pose],
                      linear_speed: float,
                      turn_rate: float) -> Twist:
    """
    Return a Twist command for the given Pose.
    
    Pure function: does not read node state and does not publish anything.
    """
    cmd = Twist()
    if pose is None:
        return cmd
    cmd.linear.x = float(linear_speed)
    cmd.angular.z = float(turn_rate)
    return cmd


def validate_linear_speed(v: float) -> bool:
    return math.isfinite(v) and 0.0 <= v <= 1.0


def validate_turn_rate(v: float) -> bool:
    return math.isfinite(v) and -1.0 <= v <= 1.0


def validate_publish_hz(v: float) -> bool:
    return math.isfinite(v) and 1.0 <= v <= 30.0


VALIDATORS = {
    'linear_speed': validate_linear_speed,
    'turn_rate': validate_turn_rate,
    'publish_hz': validate_publish_hz,
}

DEFAULTS = {
    'linear_speed': 0.5,
    'turn_rate': 0.3,
    'publish_hz': 10.0,
}



class Patrol(Node):
    def __init__(self):
        super().__init__('patrol')

        # Стадия 1: параметры со значениями по умолчанию
        for name, default in DEFAULTS.items():
            self.declare_parameter(name, default)

        # Активное (провалидированное) состояние
        self.latest_pose: Optional[Pose] = None
        self.linear_speed: float = DEFAULTS['linear_speed']
        self.turn_rate: float = DEFAULTS['turn_rate']
        self.publish_hz: float = DEFAULTS['publish_hz']
        self.timer = None

        self._seed_from_params()

        self.cmd_pub = self.create_publisher(Twist, 'cmd_vel', 10)
        self.subscription = self.create_subscription(
            Pose, '/turtle1/pose', self.pose_callback, 10)

        # Таймер по умолчанию
        self.timer = self.create_timer(1.0 / self.publish_hz, self.timer_callback)

        # Валидация ЛЮБОГО будущего изменения ДО мутации состояния/таймера
        self.add_on_set_parameters_callback(self._on_set_parameters)

        self.get_logger().info(
            f'patrol up: linear_speed={self.linear_speed} '
            f'turn_rate={self.turn_rate} publish_hz={self.publish_hz}')

    def _seed_from_params(self) -> None:
        """Если стартовое значение (например, из -p) невалидно — откатываем на default."""
        fixes = []
        for name, validator in VALIDATORS.items():
            value = self.get_parameter(name).value
            try:
                ok = validator(float(value))
            except (TypeError, ValueError):
                ok = False
            if ok:
                setattr(self, name, float(value))
            else:
                default = DEFAULTS[name]
                self.get_logger().warning(
                    f'initial {name}={value!r} invalid, resetting to {default}')
                fixes.append(RclpyParameter(name, value=default))
                setattr(self, name, default)
        if fixes:
            self.set_parameters(fixes)

    def _on_set_parameters(self, params):
        # 1) Сначала провалидировать ВСЁ
        for p in params:
            validator = VALIDATORS.get(p.name)
            if validator is None:
                continue
            if p.name == 'publish_hz':
                continue 
            try:
                ok = validator(float(p.value))
            except (TypeError, ValueError):
                ok = False
            if not ok:
                reason = f'{p.name}={p.value!r} rejected (out of range/not finite)'
                self.get_logger().warning(reason)
                return SetParametersResult(successful=False, reason=reason)

        # 2) Только теперь применять
        new_hz = self.publish_hz
        for p in params:
            if p.name == 'linear_speed':
                self.linear_speed = float(p.value)
            elif p.name == 'turn_rate':
                self.turn_rate = float(p.value)
            elif p.name == 'publish_hz':
                new_hz = float(p.value)

        if new_hz != self.publish_hz:
            old_hz = self.publish_hz
            self.publish_hz = new_hz
            self._recreate_timer()
            self.get_logger().info(
                f'publish_hz {old_hz} -> {new_hz}, timer recreated')

        return SetParametersResult(successful=True)

    def _recreate_timer(self) -> None:
        """Старый таймер останавливаем и уничтожаем — двух одновременно не остаётся."""
        if self.timer is not None:
            self.timer.cancel()
            self.destroy_timer(self.timer)
            self.timer = None
        self.timer = self.create_timer(1.0 / self.publish_hz, self.timer_callback)

    def pose_callback(self, msg: Pose) -> None:
        self.latest_pose = msg

    def timer_callback(self) -> None:
        cmd = command_from_pose(self.latest_pose, self.linear_speed, self.turn_rate)
        self.cmd_pub.publish(cmd)


def main(args=None):
    rclpy.init(args=args)
    node = Patrol()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()