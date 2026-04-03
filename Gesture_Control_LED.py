import cv2
import mediapipe as mp
import pyfirmata
import time

# --- 1. Arduino Setup ---
PORT = 'COM3'  # Update this to your Arduino port!
try:
    print(f"Connecting to Arduino on {PORT}...")
    board = pyfirmata.Arduino(PORT)
    print("Arduino connected successfully!")
except Exception as e:
    print(f"Failed to connect to Arduino: {e}")
    exit()

led_pin = 13
led_is_on = False  # Track LED state to prevent spamming the Arduino board

# --- 2. MediaPipe Setup ---
mp_hands = mp.solutions.hands
# We only need to track 1 hand for this, with decent confidence thresholds
hands = mp_hands.Hands(max_num_hands=1, min_detection_confidence=0.7, min_tracking_confidence=0.7)
mp_draw = mp.solutions.drawing_utils

# --- 3. OpenCV Setup ---
print("Starting webcam...")
cap = cv2.VideoCapture(0)
print("Setup complete! Hold up your index finger to turn the LED on. Press 'q' to quit.")

# --- 4. Main Loop ---
try:
    while True:
        ret, frame = cap.read()
        if not ret:
            break
            
        # Flip the frame horizontally for a natural (selfie-view) display
        frame = cv2.flip(frame, 1)
        
        # MediaPipe needs RGB images, but OpenCV reads in BGR
        img_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        
        # Process the frame and detect hands
        results = hands.process(img_rgb)
        
        finger_is_up = False
        
        # If a hand is detected in the frame
        if results.multi_hand_landmarks:
            for hand_landmarks in results.multi_hand_landmarks:
                # Draw the skeleton/landmarks on the hand
                mp_draw.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)
                
                # Get the coordinates for the Index Finger Tip (Landmark 8) 
                # and the Index Finger PIP Joint (Landmark 6 - the middle knuckle)
                index_tip_y = hand_landmarks.landmark[8].y
                index_pip_y = hand_landmarks.landmark[6].y
                
                # In OpenCV/MediaPipe, the Y-axis starts at 0 at the TOP of the screen 
                # and goes UP as you go DOWN the screen. 
                # So if the tip's Y is LESS than the knuckle's Y, the finger is pointing UP.
                if index_tip_y < index_pip_y:
                    finger_is_up = True

        # --- 5. Arduino Logic ---
        if finger_is_up:
            if not led_is_on:
                board.digital[led_pin].write(1)
                led_is_on = True
                print("Index finger UP -> LED ON")
        else:
            if led_is_on:
                board.digital[led_pin].write(0)
                led_is_on = False
                print("Hand closed / No hand -> LED OFF")

        # Show the camera feed
        cv2.imshow('MediaPipe Hand Tracking LED Control', frame)

        # Press 'q' to exit
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

except KeyboardInterrupt:
    print("\nProgram stopped by user.")

finally:
    # --- 6. Clean Up ---
    print("Cleaning up...")
    cap.release()
    cv2.destroyAllWindows()
    board.digital[led_pin].write(0)
    board.exit()
    print("Done.")