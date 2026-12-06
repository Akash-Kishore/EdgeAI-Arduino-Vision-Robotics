# Edge AI Arduino Vision Robotics

Three small computer-vision experiments exploring how webcam-based perception can interact with a user interface or an Arduino. The goal is to learn the path from image acquisition and simple decision logic to hardware commands.

## Projects

| Script | What it does |
| --- | --- |
| [Arial_Scribble.py](Arial_Scribble.py) | Uses MediaPipe hand landmarks and OpenCV to draw lines, shapes and freehand marks in the camera view |
| [Gesture_Control_LED.py](Gesture_Control_LED.py) | Detects a raised index finger and sends LED on/off commands over Firmata |
| [Signal_Detection_Car.py](Signal_Detection_Car.py) | Uses HSV color thresholds to detect red/green regions and sends stop/go bytes over serial |

## Getting started

A Python environment with OpenCV, NumPy, MediaPipe, pyFirmata and pySerial covers the scripts. Run them individually from the repository root with a webcam. For the hardware examples, configure the serial port and use compatible Arduino firmware (Firmata for the LED; matching serial receiver for the car example).

## Status

Educational prototypes. The signal detector is threshold-based rather than a trained traffic-light classifier. The Arduino receiver and complete vehicle safety logic are not provided in this checkout; do not rely on the demos for real road operation.
