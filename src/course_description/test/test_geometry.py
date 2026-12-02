from pathlib import Path
import math
import xml.etree.ElementTree as ET

import xacro


XACRO_FILE = (
    Path(__file__).resolve().parents[1]
    / 'urdf'
    / 'vehicle.urdf.xacro'
)


def load_robot():
    """Expand Xacro and return the resulting URDF root."""
    document = xacro.process_file(str(XACRO_FILE))
    return ET.fromstring(document.toxml())


def test_base_geometry():
    root = load_robot()

    base = root.find("link[@name='base_link']")

    assert base is not None

    visual = base.find('visual')
    collision = base.find('collision')

    assert visual is not None
    assert collision is not None

    visual_box = visual.find('geometry/box')
    collision_box = collision.find('geometry/box')

    assert visual_box is not None
    assert collision_box is not None

    expected_size = [1.05, 0.52, 0.22]

    visual_size = [
        float(value)
        for value in visual_box.attrib['size'].split()
    ]

    collision_size = [
        float(value)
        for value in collision_box.attrib['size'].split()
    ]

    assert visual_size == expected_size
    assert collision_size == expected_size


def test_wheel_geometry():
    root = load_robot()

    wheel_names = (
        'front_left_wheel',
        'front_right_wheel',
        'rear_left_wheel',
        'rear_right_wheel',
    )

    for name in wheel_names:
        wheel = root.find(f"link[@name='{name}']")

        assert wheel is not None

        visual = wheel.find('visual/geometry/cylinder')
        collision = wheel.find('collision/geometry/cylinder')

        assert visual is not None
        assert collision is not None

        assert math.isclose(
            float(visual.attrib['radius']), 0.12
        )
        assert math.isclose(
            float(visual.attrib['length']), 0.07
        )

        assert visual.attrib == collision.attrib


def test_all_masses_are_positive():
    root = load_robot()

    for link in root.findall('link'):
        inertial = link.find('inertial')

        if inertial is None:
            continue

        mass = float(inertial.find('mass').attrib['value'])

        assert math.isfinite(mass)
        assert mass > 0.0


def test_inertia_is_physically_possible():
    root = load_robot()

    for link in root.findall('link'):
        inertial = link.find('inertial')

        if inertial is None:
            continue

        inertia = inertial.find('inertia')

        ixx = float(inertia.attrib['ixx'])
        iyy = float(inertia.attrib['iyy'])
        izz = float(inertia.attrib['izz'])

        ixy = float(inertia.attrib['ixy'])
        ixz = float(inertia.attrib['ixz'])
        iyz = float(inertia.attrib['iyz'])

        values = [ixx, iyy, izz, ixy, ixz, iyz]

        assert all(math.isfinite(value) for value in values)

        assert ixx > 0.0
        assert iyy > 0.0
        assert izz > 0.0

        assert ixx + iyy >= izz
        assert ixx + izz >= iyy
        assert iyy + izz >= ixx

        assert math.isfinite(
            float(inertial.find('mass').attrib['value'])
        )


def test_visual_and_collision_are_separate():
    root = load_robot()

    base = root.find("link[@name='base_link']")

    assert base.find('visual') is not None
    assert base.find('collision') is not None

    for name in (
        'front_left_wheel',
        'front_right_wheel',
        'rear_left_wheel',
        'rear_right_wheel',
    ):
        wheel = root.find(f"link[@name='{name}']")

        assert wheel.find('visual') is not None
        assert wheel.find('collision') is not None