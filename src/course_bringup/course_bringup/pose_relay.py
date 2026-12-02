import math

import rclpy
from rclpy.node import Node
from rclpy.qos import (
    QoSProfile, ReliabilityPolicy, HistoryPolicy,
)
from geometry_msgs.msg import Twist
from turtlesim_msgs.msg import Pose


class PoseRelay(Node):
    def __init__(self) -> None:
        super().__init__('pose_relay')

        self.declare_parameter('role', 'relay')
        self.declare_parameter('reliability', 'reliable')
        self.declare_parameter('rate_hz', 10.0)

        role = self.get_parameter('role').value
        if role == 'sensor':
            self._setup_sensor()
        else:
            self._setup_relay()

    # ---------- роль sensor: публикуем сенсорный поток best_effort ----------
    def _setup_sensor(self) -> None:
        qos = QoSProfile(
            reliability=ReliabilityPolicy.BEST_EFFORT,
            history=HistoryPolicy.KEEP_LAST,
            depth=10,
        )
        self._pub = self.create_publisher(Pose, 'sensor_pose', qos)
        rate = float(self.get_parameter('rate_hz').value)
        self._t = 0.0
        self._timer = self.create_timer(1.0 / rate, self._publish_pose)
        self.get_logger().info(
            f'sensor role: publishing /.../sensor_pose with BEST_EFFORT at {rate} Hz')

    def _publish_pose(self) -> None:
        msg = Pose()
        self._t += 0.1
        msg.x = 5.5 + math.cos(self._t)
        msg.y = 5.5 + math.sin(self._t)
        msg.theta = self._t
        self._pub.publish(msg)

    # ---------- роль relay: подписываемся с настраиваемым QoS ----------
    def _setup_relay(self) -> None:
        mode = self.get_parameter('reliability').value
        reliability = (
            ReliabilityPolicy.BEST_EFFORT
            if mode == 'best_effort'
            else ReliabilityPolicy.RELIABLE
        )
        qos = QoSProfile(
            reliability=reliability,
            history=HistoryPolicy.KEEP_LAST,
            depth=10,
        )
        self._sub = self.create_subscription(
            Pose, 'sensor_pose', self._on_pose, qos)
        self._cmd_pub = self.create_publisher(Twist, 'cmd_vel', 10)
        self.get_logger().info(
            f'relay role: subscribing /.../sensor_pose with {mode.upper()}')

    def _on_pose(self, msg: Pose) -> None:
        cmd = Twist()
        cmd.linear.x = 0.5
        cmd.angular.z = 0.3
        self._cmd_pub.publish(cmd)


def main(args=None) -> None:
    rclpy.init(args=args)
    node = PoseRelay()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()