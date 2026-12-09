import rclpy
from rclpy.node import Node
from trajectory_msgs.msg import JointTrajectory, JointTrajectoryPoint
from builtin_interfaces.msg import Duration


class TrajectoryPublisher(Node):
    def __init__(self):
        super().__init__('trajectory_publisher')
        self.publisher_ = self.create_publisher(
            JointTrajectory,
            '/arm_controller/joint_trajectory',
            10
        )
        self.waypoints = [
            [0.0, 0.0, 0.0, 0.0],
            [0.8, 0.5, -0.6, 0.4],
            [-0.8, 0.7, -0.4, -0.5],
            [0.4, -0.4, 0.6, 0.2],
            [0.0, 0.0, 0.0, 0.0],
        ]
        self.step = 0
        self.timer = self.create_timer(3.0, self.publish_next_pose)
        self.get_logger().info('Trajectory Publisher started. Publishing to /arm_controller/joint_trajectory...')

    def publish_next_pose(self):
        msg = JointTrajectory()
        msg.joint_names = ['joint1', 'joint2', 'joint3', 'joint4']

        point = JointTrajectoryPoint()
        point.positions = self.waypoints[self.step]
        point.time_from_start = Duration(sec=2, nanosec=0)

        msg.points = [point]
        self.publisher_.publish(msg)

        self.get_logger().info(f'Published waypoint {self.step}: {point.positions}')
        self.step = (self.step + 1) % len(self.waypoints)


def main(args=None):
    rclpy.init(args=args)
    node = TrajectoryPublisher()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
