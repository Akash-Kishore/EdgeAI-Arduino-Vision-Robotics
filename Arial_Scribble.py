import mediapipe as mp
import cv2
import numpy as np
import time

# Constants
ml = 150
max_x, max_y = 250 + ml, 50
curr_tool = "select tool"
time_init = True
rad = 40
var_inits = False
thick = 4
prevx, prevy = 0, 0

# Get tools function
def getTool(x):
    if x < 50 + ml:
        return "line"
    elif x < 100 + ml:
        return "rectangle"
    elif x < 150 + ml:
        return "draw"
    elif x < 200 + ml:
        return "circle"
    else:
        return "erase"

def index_raised(yi, y9):
    if (y9 - yi) > 40:
        return True
    return False

# Initialize MediaPipe
hands = mp.solutions.hands
hand_landmark = hands.Hands(min_detection_confidence=0.6, min_tracking_confidence=0.6, max_num_hands=1)
draw = mp.solutions.drawing_utils

# Initialize video capture
cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)

# 1. Get screen dimensions dynamically to prevent array shape crashes
screen_width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
screen_height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

# 2. Initialize mask dynamically based on the exact camera resolution
mask = np.ones((screen_height, screen_width), dtype=np.uint8) * 255

# 3. Safely Load & Resize Drawing tools (Checking all possible extensions)
tools = cv2.imread("Arial_Scribble_tools.jpg")
if tools is None:
    tools = cv2.imread("Arial_Scribble_tools.jpeg")
if tools is None:
    tools = cv2.imread("Arial_Scribble_tools.png")

if tools is None:
    print("WARNING: 'tools' image not found. Generating a placeholder so the app can still run.")
    tools = np.zeros((max_y, max_x - ml, 3), dtype=np.uint8)
    cv2.putText(tools, "TOOLS MISSING", (20, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
else:
    # Force resize to exactly match the region of interest (250x50) to prevent addWeighted crash
    tools = cv2.resize(tools, (max_x - ml, max_y))

tools = tools.astype('uint8')

# Create window and set fullscreen
cv2.namedWindow("paint app", cv2.WND_PROP_FULLSCREEN)
cv2.setWindowProperty("paint app", cv2.WND_PROP_FULLSCREEN, cv2.WINDOW_FULLSCREEN)

while True:
    success, frm = cap.read()
    if not success:
        continue
        
    frm = cv2.flip(frm, 1)
    rgb = cv2.cvtColor(frm, cv2.COLOR_BGR2RGB)

    op = hand_landmark.process(rgb)

    if op.multi_hand_landmarks:
        for i in op.multi_hand_landmarks:
            draw.draw_landmarks(frm, i, hands.HAND_CONNECTIONS)
            
            # Index finger tip coordinates
            x, y = int(i.landmark[8].x * screen_width), int(i.landmark[8].y * screen_height)

            # Tool Selection Menu Logic
            if x < max_x and y < max_y and x > ml:
                if time_init:
                    ctime = time.time()
                    time_init = False
                ptime = time.time()

                cv2.circle(frm, (x, y), rad, (0, 255, 255), 2)
                rad -= 1

                if (ptime - ctime) > 0.8:
                    curr_tool = getTool(x)
                    print("Your current tool is set to:", curr_tool)
                    time_init = True
                    rad = 40
            else:
                time_init = True
                rad = 40

            # Drawing Logic
            if curr_tool == "draw":
                xi, yi = int(i.landmark[12].x * screen_width), int(i.landmark[12].y * screen_height)
                y9 = int(i.landmark[9].y * screen_height)

                if index_raised(yi, y9):
                    cv2.line(mask, (prevx, prevy), (x, y), 0, thick)
                    prevx, prevy = x, y
                else:
                    prevx = x
                    prevy = y

            elif curr_tool == "line":
                xi, yi = int(i.landmark[12].x * screen_width), int(i.landmark[12].y * screen_height)
                y9 = int(i.landmark[9].y * screen_height)

                if index_raised(yi, y9):
                    if not var_inits:
                        xii, yii = x, y
                        var_inits = True
                    cv2.line(frm, (xii, yii), (x, y), (50, 152, 255), thick)
                else:
                    if var_inits:
                        cv2.line(mask, (xii, yii), (x, y), 0, thick)
                        var_inits = False

            elif curr_tool == "rectangle":
                xi, yi = int(i.landmark[12].x * screen_width), int(i.landmark[12].y * screen_height)
                y9 = int(i.landmark[9].y * screen_height)

                if index_raised(yi, y9):
                    if not var_inits:
                        xii, yii = x, y
                        var_inits = True
                    cv2.rectangle(frm, (xii, yii), (x, y), (0, 255, 255), thick)
                else:
                    if var_inits:
                        cv2.rectangle(mask, (xii, yii), (x, y), 0, thick)
                        var_inits = False

            elif curr_tool == "circle":
                xi, yi = int(i.landmark[12].x * screen_width), int(i.landmark[12].y * screen_height)
                y9 = int(i.landmark[9].y * screen_height)

                if index_raised(yi, y9):
                    if not var_inits:
                        xii, yii = x, y
                        var_inits = True
                    radius = int(((xii - x) ** 2 + (yii - y) ** 2) ** 0.5)
                    cv2.circle(frm, (xii, yii), radius, (255, 255, 0), thick)
                else:
                    if var_inits:
                        radius = int(((xii - x) ** 2 + (yii - y) ** 2) ** 0.5)
                        cv2.circle(mask, (xii, yii), radius, (0, 255, 0), thick)
                        var_inits = False

            elif curr_tool == "erase":
                xi, yi = int(i.landmark[12].x * screen_width), int(i.landmark[12].y * screen_height)
                y9 = int(i.landmark[9].y * screen_height)

                if index_raised(yi, y9):
                    cv2.circle(frm, (x, y), 30, (0, 0, 0), -1)
                    cv2.circle(mask, (x, y), 30, 255, -1)

    # Apply the drawing mask to the frame
    op = cv2.bitwise_and(frm, frm, mask=mask)
    frm[:, :, 1] = op[:, :, 1]
    frm[:, :, 2] = op[:, :, 2]

    # Overlay the tools menu
    frm[:max_y, ml:max_x] = cv2.addWeighted(tools, 0.7, frm[:max_y, ml:max_x], 0.3, 0)

    # Display the active tool text
    cv2.putText(frm, curr_tool, (270 + ml, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
    
    cv2.imshow("paint app", frm)

    # Exit when Escape is pressed
    if cv2.waitKey(1) & 0xFF == 27:
        break

cv2.destroyAllWindows()
cap.release()