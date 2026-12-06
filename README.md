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

## Prerequisites and launch

Choose a Python and MediaPipe combination that exposes `mp.solutions.hands`. No Python version, requirements file, or lockfile is committed. Install only the packages for the script you intend to try, and configure the serial port before opening either hardware demo. The drawing demo is webcam-only.

```text
python -m pip install opencv-python numpy mediapipe pyfirmata pyserial
python Arial_Scribble.py
python Gesture_Control_LED.py
python Signal_Detection_Car.py
```

Run one script at a time. The LED demo expects [Arduino StandardFirmata](https://github.com/firmata/arduino). The signal demo expects a serial receiver at 9600 baud. There is no automated test suite. Commands and hardware were untested during this review.

## Sources and output

The two gesture scripts use [MediaPipe Hands](https://chuoling.github.io/mediapipe/solutions/hands.html) for hand landmarks and [OpenCV](https://opencv.org/) for the webcam and drawing. The signal script uses OpenCV masks, NumPy and pySerial, with no training data. The [drawing-tool illustration](Arial_Scribble_tools.jpeg) is committed without a source attribution.
