import cv2
import numpy as np
import serial
import time

arduino = serial.Serial('COM3', 9600)
time.sleep(2)

cap = cv2.VideoCapture(0)

while True:
    ret, frame = cap.read()
    if not ret:
        break

    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)

    # RED mask (two ranges)
    lower_red1 = np.array([0,120,70])
    upper_red1 = np.array([10,255,255])
    lower_red2 = np.array([170,120,70])
    upper_red2 = np.array([180,255,255])

    red_mask = cv2.inRange(hsv, lower_red1, upper_red1) + \
               cv2.inRange(hsv, lower_red2, upper_red2)

    # GREEN mask
    lower_green = np.array([40,70,70])
    upper_green = np.array([90,255,255])

    green_mask = cv2.inRange(hsv, lower_green, upper_green)

    red_area = np.sum(red_mask)
    green_area = np.sum(green_mask)

    # --- Simple logic ---
    if red_area > 200000:
        print("STOP")
        arduino.write(b'S')

    elif green_area > 200000:
        print("GO")
        arduino.write(b'F')

    cv2.imshow("Camera", frame)

    if cv2.waitKey(1) == 27:
        break

cap.release()
cv2.destroyAllWindows()