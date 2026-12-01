# patrol/test/test_validation.py
import math
from patrol.patrol import (
    validate_linear_speed, validate_turn_rate, validate_publish_hz)


class TestPublishHz:
    def test_normal_change_10_to_5(self):
        assert validate_publish_hz(10.0) is True
        assert validate_publish_hz(5.0) is True

    def test_zero_rejected(self):
        assert validate_publish_hz(0.0) is False

    def test_negative_rejected(self):
        assert validate_publish_hz(-3.0) is False

    def test_nan_rejected(self):
        assert validate_publish_hz(float('nan')) is False

    def test_inf_rejected(self):
        assert validate_publish_hz(float('inf')) is False

    def test_bounds(self):
        assert validate_publish_hz(1.0) is True
        assert validate_publish_hz(30.0) is True
        assert validate_publish_hz(0.99) is False
        assert validate_publish_hz(30.01) is False


class TestLinearSpeed:
    def test_range(self):
        assert validate_linear_speed(0.0) is True
        assert validate_linear_speed(1.0) is True
        assert validate_linear_speed(-0.1) is False
        assert validate_linear_speed(1.1) is False
        assert validate_linear_speed(float('nan')) is False


class TestTurnRate:
    def test_range(self):
        assert validate_turn_rate(-1.0) is True
        assert validate_turn_rate(1.0) is True
        assert validate_turn_rate(-1.1) is False
        assert validate_turn_rate(1.1) is False
        assert validate_turn_rate(float('nan')) is False