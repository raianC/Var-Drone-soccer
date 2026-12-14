import cv2
import numpy as np


def goal_masks(frame):
    frame_hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
    
    blue = cv2.inRange(frame_hsv, (100, 120, 70), (130,255,255))

    red1 = cv2.inRange(frame_hsv, (0, 120, 70), (10,255,255))
    red2 = cv2.inRange(frame_hsv, (170, 120, 70), (180,255,255))
    red = cv2.bitwise_or(red1,red2)

    k = np.ones((5,5), np.uint8)
    #blue = cv2.morphologyEx(blue, cv2.MORPH_OPEN, k)
    #blue = cv2.morphologyEx(blue, cv2.MORPH_CLOSE, k) 
    #red = cv2.morphologyEx(red, cv2.MORPH_OPEN, k)
    #red = cv2.morphologyEx(red, cv2.MORPH_CLOSE, k)
    return blue,red


def find_goal(mask,min_area = 300):
    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    contours = [c for c in contours if cv2.contourArea(c)> min_area]
    if not contours:
        return None
    c = max(contours,key=cv2.contourArea)
    (x, y), r = cv2.minEnclosingCircle(c)
    return int(x), int(y), int(r)