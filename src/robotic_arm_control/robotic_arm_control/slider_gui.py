import time
import tkinter as tk
import rclpy
from rclpy.node import Node
from trajectory_msgs.msg import JointTrajectory, JointTrajectoryPoint
from builtin_interfaces.msg import Duration


class SliderGuiNode(Node):
    def __init__(self):
        super().__init__('arm_slider_gui')
        self.publisher_ = self.create_publisher(
            JointTrajectory,
            '/arm_controller/joint_trajectory',
            10
        )
        self.last_send_time = 0.0

    def send_angles(self, angles, force=False):
        now = time.time()
        if not force and (now - self.last_send_time) < 0.1:
            return
        self.last_send_time = now

        msg = JointTrajectory()
        msg.joint_names = ['joint1', 'joint2', 'joint3', 'joint4']
        point = JointTrajectoryPoint()
        point.positions = [float(a) for a in angles]
        point.time_from_start = Duration(sec=0, nanosec=400000000)
        msg.points = [point]
        self.publisher_.publish(msg)


def main(args=None):
    rclpy.init(args=args)
    node = SliderGuiNode()

    root = tk.Tk()
    root.title('ROS 2 Robotic Arm Trajectory Controller')
    root.geometry('420x320')

    sliders = []
    joint_labels = [
        'Joint 1 (Base Yaw)',
        'Joint 2 (Shoulder)',
        'Joint 3 (Elbow)',
        'Joint 4 (Wrist / EE)'
    ]

    def on_slider_change(_event=None):
        angles = [s.get() for s in sliders]
        node.send_angles(angles, force=False)

    def on_slider_release(_event=None):
        angles = [s.get() for s in sliders]
        node.send_angles(angles, force=True)

    for name in joint_labels:
        frame = tk.Frame(root, pady=6)
        frame.pack(fill='x', padx=15)
        tk.Label(frame, text=name, width=20, anchor='w').pack(side='left')
        slider = tk.Scale(
            frame,
            from_=-1.57,
            to=1.57,
            resolution=0.01,
            orient='horizontal',
            length=220,
            command=on_slider_change
        )
        slider.set(0.0)
        slider.bind('<ButtonRelease-1>', on_slider_release)
        slider.pack(side='right')
        sliders.append(slider)

    def reset_pose():
        for s in sliders:
            s.set(0.0)
        node.send_angles([0.0, 0.0, 0.0, 0.0], force=True)

    tk.Button(root, text='Reset to Home (0.0 rad)', command=reset_pose, pady=6).pack(pady=15)

    def ros_spin():
        rclpy.spin_once(node, timeout_sec=0.01)
        root.after(20, ros_spin)

    root.after(20, ros_spin)
    try:
        root.mainloop()
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
