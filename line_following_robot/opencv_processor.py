#!/usr/bin/env python3
import cv2
import numpy as np
from cv_bridge import CvBridge

class CvProcessor:
    def __init__(self):
        self.bridge = CvBridge()
        self.dev = 0
        self.inter = False
        self.dead = False
        self.low = np.array([0, 70, 50])
        self.high = np.array([10, 255, 255])
        self.min_area = 200

    def process(self, img):
        hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
        mask = cv2.inRange(hsv, self.low, self.high)
        h, w = mask.shape
        cnts, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        big = [c for c in cnts if cv2.contourArea(c) > self.min_area]
        n = len(big)
        self.inter = False
        self.dead = False
        if n >= 2:
            left, right = w * 0.33, w * 0.66
            flags = {'l': False, 'c': False, 'r': False}
            c_list = []
            for c in big:
                M = cv2.moments(c)
                if M['m00'] != 0:
                    cx = int(M['m10'] / M['m00'])
                    c_list.append((cx, c))
                    if cx < left:
                        flags['l'] = True
                    elif cx > right:
                        flags['r'] = True
                    else:
                        flags['c'] = True
            if flags['l']:
                self.inter = True
            sel = min(
                [x for x in c_list if flags['c'] and left <= x[0] <= right] or c_list,
                key=lambda x: abs(x[0] - w // 2)
            )
            cx, c_main = sel
        elif n == 1:
            c_main = big[0]
            M = cv2.moments(c_main)
            cx = int(M['m10'] / M['m00']) if M['m00'] else w // 2
        else:
            self.dead = True
            self.dev = 0
            return mask
        self.dev = cx - (w // 2)
        cv2.drawContours(img, [c_main], -1, (0, 255, 0), 3)
        M = cv2.moments(c_main)
        cv2.circle(img, (cx, int(M['m01'] / M['m00'])), 5, (255, 0, 0), -1)
        return mask

    def confidence(self, mask):
        h, w = mask.shape
        l, r = int(w * 0.3), int(w * 0.7)
        sections = [
            mask[int(h * .7):h, l:r],
            mask[int(h * .3):int(h * .7), l:r],
            mask[0:int(h * .3), l:r]
        ]
        def ratio(roi):
            return cv2.countNonZero(roi) / roi.size if roi.size else 0
        s = [ratio(x) for x in sections]
        return 0.1 * s[0] + 0.2 * s[1] + 0.7 * s[2]

    def deviation(self):
        return self.dev

    def intersection(self):
        return self.inter

    def dead_end(self):
        return self.dead
