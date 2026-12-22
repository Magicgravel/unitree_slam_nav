"""Pure helpers for interpreting geometry_msgs/Twist velocity commands."""


def is_zero_twist(vx, vy, vyaw, threshold=1e-3):
    """Return True when every velocity component is within threshold of zero.

    :param vx: linear.x (m/s)
    :param vy: linear.y (m/s)
    :param vyaw: angular.z (rad/s)
    :param threshold: absolute bound used for the zero comparison
    :return: True if all components are effectively zero
    """
    return (
        abs(vx) <= threshold
        and abs(vy) <= threshold
        and abs(vyaw) <= threshold
    )
