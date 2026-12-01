from patrol.patrol import command_from_pose
from turtlesim_msgs.msg import Pose


def test_no_pose_gives_zero_command():
    """Случай отсутствующей позы: None → нулевая команда."""
    cmd = command_from_pose(None)
    assert cmd.linear.x == 0.0
    assert cmd.angular.z == 0.0


def test_regular_pose_gives_motion_command():
    """Случай обычного сообщения Pose → 0.5 / 0.3."""
    pose = Pose()
    pose.x = 5.5
    pose.y = 5.5
    pose.theta = 0.0

    cmd = command_from_pose(pose)
    assert cmd.linear.x == 0.5
    assert cmd.angular.z == 0.3


def test_pure_function_is_deterministic():
    """Повторный вызов с тем же входом даёт тот же результат (чистота)."""
    pose = Pose()
    pose.x = 1.0
    pose.y = 2.0
    pose.theta = 0.5

    cmd1 = command_from_pose(pose)
    cmd2 = command_from_pose(pose)

    assert cmd1.linear.x == cmd2.linear.x
    assert cmd1.angular.z == cmd2.angular.z