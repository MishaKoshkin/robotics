import math
import unittest

from turtlesim_msgs.msg import Pose

from patrol.patrol import (
    command_from_pose,
    validate_linear_speed,
    validate_turn_rate,
    validate_publish_hz,
)


class TestCommandFromPose(unittest.TestCase):
    def test_no_pose_zero(self):
        cmd = command_from_pose(None, 0.5, 0.3)
        self.assertEqual(cmd.linear.x, 0.0)
        self.assertEqual(cmd.angular.z, 0.0)

    def test_with_pose_uses_params(self):
        cmd = command_from_pose(Pose(), 0.5, 0.3)
        self.assertAlmostEqual(cmd.linear.x, 0.5)
        self.assertAlmostEqual(cmd.angular.z, 0.3)


class TestPublishHzValidation(unittest.TestCase):
    def test_normal_change_10_to_5(self):
        self.assertTrue(validate_publish_hz(10.0))
        self.assertTrue(validate_publish_hz(5.0))

    def test_zero_rejected(self):
        self.assertFalse(validate_publish_hz(0.0))

    def test_negative_rejected(self):
        self.assertFalse(validate_publish_hz(-3.0))

    def test_nan_rejected(self):
        self.assertFalse(validate_publish_hz(float('nan')))

    def test_inf_rejected(self):
        self.assertFalse(validate_publish_hz(float('inf')))


class TestOtherValidators(unittest.TestCase):
    def test_linear_speed(self):
        self.assertTrue(validate_linear_speed(0.0))
        self.assertTrue(validate_linear_speed(1.0))
        self.assertFalse(validate_linear_speed(-0.1))
        self.assertFalse(validate_linear_speed(1.1))
        self.assertFalse(validate_linear_speed(float('nan')))

    def test_turn_rate(self):
        self.assertTrue(validate_turn_rate(-1.0))
        self.assertTrue(validate_turn_rate(1.0))
        self.assertFalse(validate_turn_rate(-1.1))
        self.assertFalse(validate_turn_rate(1.1))
        self.assertFalse(validate_turn_rate(float('nan')))


if __name__ == '__main__':
    unittest.main()