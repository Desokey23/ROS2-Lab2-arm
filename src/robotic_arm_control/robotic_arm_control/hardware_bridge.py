import time
import math
import serial
import rclpy
from rclpy.node import Node
from trajectory_msgs.msg import JointTrajectory
from sensor_msgs.msg import JointState


class HardwareBridge(Node):
    def __init__(self):
        super().__init__('hardware_bridge')
        self.declare_parameter('serial_port', '/dev/ttyACM0')
        self.declare_parameter('baud_rate', 115200)
        self.declare_parameter('follow_moveit', False)

        port = self.get_parameter('serial_port').get_parameter_value().string_value
        baud = self.get_parameter('baud_rate').get_parameter_value().integer_value
        self.follow_moveit = self.get_parameter('follow_moveit').get_parameter_value().bool_value

        self.last_sent = None
        self.last_send_time = 0.0

        self.ser = None
        try:
            self.ser = serial.Serial(port, baud, timeout=1.0)
            self.get_logger().info(f'Connected to microcontroller on {port} at {baud} baud.')
        except serial.SerialException as e:
            self.get_logger().warn(f'Serial port {port} unavailable ({e}). Running in dry-run log mode.')

        # Default assignment mode: subscribe to /arm_controller/joint_trajectory
        self.traj_sub = self.create_subscription(
            JointTrajectory,
            '/arm_controller/joint_trajectory',
            self.trajectory_callback,
            10
        )

        # Optional MoveIt 2 mode: mirror live /joint_states during trajectory execution
        if self.follow_moveit:
            self.state_sub = self.create_subscription(
                JointState,
                '/joint_states',
                self.joint_state_callback,
                10
            )
            self.get_logger().info('MoveIt 2 mode ENABLED: mirroring /joint_states to servos.')

    @staticmethod
    def rad_to_servo_deg(rad_val: float) -> int:
        deg = round(math.degrees(rad_val) + 90.0)
        return max(0, min(180, deg))

    def send_to_arduino(self, j1_rad: float, j2_rad: float, force: bool = False):
        deg1 = self.rad_to_servo_deg(j1_rad)
        deg2 = self.rad_to_servo_deg(j2_rad)

        now = time.time()
        if not force:
            if (deg1, deg2) == self.last_sent or (now - self.last_send_time) < 0.05:
                return

        self.last_sent = (deg1, deg2)
        self.last_send_time = now

        payload = f'{deg1},{deg2}\n'
        self.get_logger().info(
            f'Joints (rad): j1={j1_rad:.2f}, j2={j2_rad:.2f} -> Serial CSV: {payload.strip()}'
        )

        if self.ser and self.ser.is_open:
            try:
                self.ser.write(payload.encode('utf-8'))
            except serial.SerialException as e:
                self.get_logger().error(f'Failed to write to serial: {e}')

    def trajectory_callback(self, msg: JointTrajectory):
        if not msg.points:
            return
        target_positions = msg.points[-1].positions
        joint_map = dict(zip(msg.joint_names, target_positions))
        self.send_to_arduino(
            joint_map.get('joint1', 0.0),
            joint_map.get('joint2', 0.0),
            force=True
        )

    def joint_state_callback(self, msg: JointState):
        if not msg.name or not msg.position:
            return
        joint_map = dict(zip(msg.name, msg.position))
        if 'joint1' in joint_map and 'joint2' in joint_map:
            self.send_to_arduino(
                joint_map['joint1'],
                joint_map['joint2'],
                force=False
            )

    def destroy_node(self):
        if self.ser and self.ser.is_open:
            self.ser.close()
        super().destroy_node()


def main(args=None):
    rclpy.init(args=args)
    node = HardwareBridge()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
