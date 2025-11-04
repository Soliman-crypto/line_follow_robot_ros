#!/usr/bin/env python3
from geometry_msgs.msg import Twist

class Controller:
    def __init__(self, kp=0.002, ki=0.0001, kd=0.00005):
        self.kp, self.ki, self.kd = kp, ki, kd
        self.integral = 0.0
        self.last_error = 0.0

    def _twist(self, linear, angular):
        msg = Twist()
        msg.linear.x = linear
        msg.angular.z = angular
        return msg

    def pid(self, deviation, dt=0.1, speed=0.22):
        self.integral += deviation * dt
        d = (deviation - self.last_error) / dt
        self.last_error = deviation
        ang = -(self.kp * deviation + self.ki * self.integral + self.kd * d)
        return self._twist(speed, ang)

    def pi(self, deviation, dt=0.1, speed=0.22):
        self.integral += deviation * dt
        ang = -(self.kp * deviation + self.ki * self.integral)
        return self._twist(speed, ang)

    def p(self, deviation, speed):
        ang = -(self.kp * deviation)
        return self._twist(speed, ang)
