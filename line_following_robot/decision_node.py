#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from std_msgs.msg import String
from line_following_robot.msg import Vision

class DecisionNode(Node):
    def __init__(self):
        super().__init__('decision_logic')
        self.state = 'FOLLOW_LINE'
        self.turn_time = None
        self.search_time = None
        self.turn_dur = 2.5
        self.search_dur = 3
        self.intersect = False
        self.dead_end = False
        self.create_subscription(Vision, '/line_follower/vision', self.vision_cb, 10)
        self.pub = self.create_publisher(String, '/line_follower/state', 10)
        self.create_timer(0.1, self.loop)

    def vision_cb(self, msg):
        self.intersect = msg.intersection
        self.dead_end = msg.dead_end

    def loop(self):
        now = self.get_clock().now()
        if self.state == 'FOLLOW_LINE':
            if self.intersect:
                self.state = 'TURN_LEFT'
                self.turn_time = now
            elif self.dead_end:
                self.state = 'TURN_BACK'
                self.turn_time = now
        elif self.state == 'TURN_LEFT':
            if (now - self.turn_time).nanoseconds / 1e9 >= self.turn_dur:
                self.state = 'SEARCH_LINE'
                self.search_time = now
        elif self.state == 'TURN_BACK':
            if (now - self.turn_time).nanoseconds / 1e9 >= self.turn_dur:
                self.state = 'SEARCH_LINE'
                self.search_time = now
        elif self.state == 'SEARCH_LINE':
            if self.intersect or not self.dead_end:
                self.state = 'FOLLOW_LINE'
            elif (now - self.search_time).nanoseconds / 1e9 > self.search_dur:
                self.state = 'FOLLOW_LINE'
        msg = String()
        msg.data = self.state
        self.pub.publish(msg)

def main(args=None):
    rclpy.init(args=args)
    node = DecisionNode()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
