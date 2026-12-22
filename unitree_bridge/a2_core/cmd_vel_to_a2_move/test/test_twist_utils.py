from cmd_vel_to_go2_move.twist_utils import is_zero_twist


def test_zero_twist_detects_zeros():
    assert is_zero_twist(0.0, 0.0, 0.0)
    assert is_zero_twist(0.0005, -0.0005, 0.0009)


def test_zero_twist_rejects_motion():
    assert not is_zero_twist(0.1, 0.0, 0.0)
    assert not is_zero_twist(0.0, 0.0, 0.2)
    assert not is_zero_twist(0.0, -0.1, 0.0)


def test_zero_twist_respects_threshold():
    assert is_zero_twist(0.05, 0.0, 0.0, threshold=0.1)
    assert not is_zero_twist(0.05, 0.0, 0.0, threshold=0.01)
