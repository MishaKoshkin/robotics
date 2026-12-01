from typing import Optional
from geometry_msgs.msg import Twist

import rclpy
from rclpy.node import Node
from turtlesim_msgs.msg import Pose


def command_from_pose(pose: Optional[Pose]) -> Twist:
    """
    Чистая функция: по последней позе вернуть команду скорости.

    Не читает состояние ноды и ничего не публикует — только вычисляет Twist.
    """
    cmd = Twist()
    if pose is None:
        cmd.linear.x = 0.0
        cmd.angular.z = 0.0
    else:
        cmd.linear.x = 0.5
        cmd.angular.z = 0.3
    return cmd


class Patrol(Node):

    def __init__(self):
        super().__init__('patrol')

        self.latest_pose = None

        self.subscription = self.create_subscription(
            Pose,
            '/turtle1/pose',
            self.pose_callback,
            10
        )

        self.cmd_pub = self.create_publisher(Twist, 'cmd_vel', 10)

        self.timer = self.create_timer(0.1, self.timer_callback)

        self.get_logger().info('Patrol node started')

    def pose_callback(self, msg: Pose):
        self.latest_pose = msg

    def timer_callback(self):
        cmd = command_from_pose(self.latest_pose)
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