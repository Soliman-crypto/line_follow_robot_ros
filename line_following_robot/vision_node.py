#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from line_following_robot.msg import Vision
import cv2
from opencv_processor import CvProcessor

class Vision(Node):
    def __init__(self):
        super().__init__('vision_processor')
        self.proc = CvProcessor()
        self.pub = self.create_publisher(Vision, '/line_follower/vision', 10)
        self.create_subscription(Image, '/downward_camera/image_raw', self.cb, 10)

    def cb(self, msg):
        img = self.proc.bridge.imgmsg_to_cv2(msg, desired_encoding='bgr8')
        mask = self.proc.process(img)
        data = Vision()
        data.header.stamp = self.get_clock().now().to_msg()
        data.deviation = float(self.proc.deviation())
        data.confidence = float(self.proc.confidence(mask))
        data.intersection = self.proc.intersection()
        data.dead_end = self.proc.dead_end()
        self.pub.publish(data)
        cv2.imshow('view', img)
        cv2.waitKey(1)

def main(args=None):
    rclpy.init(args=args)
    node = Vision()
    rclpy.spin(node)
    node.destroy_node()
    cv2.destroyAllWindows()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
