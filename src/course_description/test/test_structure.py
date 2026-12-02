from pathlib import Path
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


def test_required_links_exist():
    root = load_robot()

    links = {
        link.attrib['name']
        for link in root.findall('link')
    }

    expected = {
        'base_link',
        'camera_link',
        'lidar_link',
        'imu_link',
        'front_left_knuckle',
        'front_right_knuckle',
        'front_left_wheel',
        'front_right_wheel',
        'rear_left_wheel',
        'rear_right_wheel',
    }

    assert expected <= links


def test_required_joints_exist():
    root = load_robot()

    joints = {
        joint.attrib['name']
        for joint in root.findall('joint')
    }

    expected = {
        'camera_joint',
        'lidar_joint',
        'imu_joint',
        'front_left_steering_joint',
        'front_right_steering_joint',
        'front_left_wheel_joint',
        'front_right_wheel_joint',
        'rear_left_wheel_joint',
        'rear_right_wheel_joint',
    }

    assert expected <= joints


def test_sensor_parents():
    root = load_robot()

    expected = {
        'camera_joint': ('base_link', 'camera_link'),
        'lidar_joint': ('base_link', 'lidar_link'),
        'imu_joint': ('base_link', 'imu_link'),
    }

    for joint_name, (parent, child) in expected.items():
        joint = root.find(f"joint[@name='{joint_name}']")

        assert joint is not None
        assert joint.find('parent').attrib['link'] == parent
        assert joint.find('child').attrib['link'] == child


def test_sensor_offsets():
    root = load_robot()

    for joint_name in ('camera_joint', 'lidar_joint', 'imu_joint'):
        joint = root.find(f"joint[@name='{joint_name}']")
        origin = joint.find('origin')

        xyz = [
            float(value)
            for value in origin.attrib['xyz'].split()
        ]

        assert xyz == [0.28, 0.0, 0.38]


def test_robot_tree_is_connected_and_acyclic():
    root = load_robot()

    links = {
        link.attrib['name']
        for link in root.findall('link')
    }

    children = {}
    child_links = set()

    for joint in root.findall('joint'):
        parent = joint.find('parent').attrib['link']
        child = joint.find('child').attrib['link']

        assert parent in links
        assert child in links
        assert child not in child_links

        child_links.add(child)
        children.setdefault(parent, []).append(child)

    roots = links - child_links

    assert roots == {'base_link'}

    visited = set()

    def visit(link):
        assert link not in visited, f'Cycle detected at {link}'
        visited.add(link)

        for child in children.get(link, []):
            visit(child)

    visit('base_link')

    assert visited == links
