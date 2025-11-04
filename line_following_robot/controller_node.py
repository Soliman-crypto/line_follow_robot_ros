#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from std_msgs.msg import String
from line_following_robot.msg import Vision
from controller import Controller

class MotionNode(Node):
    def __init__(self):
        super().__init__('motion_controller')
        self.ctrl = Controller(kp=0.02, ki=0.0001, kd=0.00005)
        self.state = 'FOLLOW_LINE'
        self.dev = 0.0
        self.conf = 0.0
        self.create_subscription(String, '/line_follower/state', self.state_cb, 10)
        self.create_subscription(Vision, '/line_follower/vision', self.vision_cb, 10)
        self.pub = self.create_publisher(Twist, '/cmd_vel', 10)
        self.create_timer(0.1, self.loop)

    def state_cb(self, msg):
        self.state = msg.data

    def vision_cb(self, msg):
        self.dev = msg.deviation
        self.conf = msg.confidence

    def loop(self):
        vmin, vmax = 0.05, 0.30
        spd = vmin + (vmax - vmin) * self.conf
        twist = Twist()
        if self.state == 'FOLLOW_LINE':
            twist = self.ctrl.p(self.dev, spd)
        elif self.state == 'TURN_LEFT':
            twist.linear.x, twist.angular.z = 0.1, 0.5
        elif self.state == 'SEARCH_LINE':
            if abs(self.dev) > 20:
                twist = self.ctrl.p(self.dev, spd)
            else:
                twist.linear.x, twist.angular.z = 0.05, 0.6
        elif self.state == 'TURN_BACK':
            twist.linear.x, twist.angular.z = 0.05, 1.0
        self.pub.publish(twist)

def main(args=None):
    rclpy.init(args=args)
    node = MotionNode()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
