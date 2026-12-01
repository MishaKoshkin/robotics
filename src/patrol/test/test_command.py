# patrol/test/test_command.py
from patrol.patrol import command_from_pose
from turtlesim_msgs.msg import Pose


def test_no_pose_gives_zero_command():
    cmd = command_from_pose(None, 0.5, 0.3)
    assert cmd.linear.x == 0.0
    assert cmd.angular.z == 0.0


def test_regular_pose_uses_passed_speeds():
    pose = Pose()
    pose.x = 5.5
    pose.y = 5.5
    pose.theta = 0.0

    cmd = command_from_pose(pose, 0.5, 0.3)
    assert cmd.linear.x == 0.5
    assert cmd.angular.z == 0.3


def test_pure_function_is_deterministic():
    pose = Pose()
    pose.x = 1.0
    pose.y = 2.0
    pose.theta = 0.5

    cmd1 = command_from_pose(pose, 0.5, 0.3)
    cmd2 = command_from_pose(pose, 0.5, 0.3)

    assert cmd1.linear.x == cmd2.linear.x
    assert cmd1.angular.z == cmd2.angular.z


def test_pure_function_with_non_default_speeds():
    """Параметры реально управляют командой, а не захардкожены."""
    cmd = command_from_pose(Pose(), 0.8, -0.2)
    assert cmd.linear.x == 0.8
    assert cmd.angular.z == -0.2