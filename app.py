import cv2
import mediapipe as mp
from time import sleep
import cvzone
from pynput.keyboard import Controller

from pywinauto import Application
from pywinauto.findwindows import find_windows

# Find windows with a specific title
def close_window(window_title):
    try:
        # Locate the window
        window_handles = find_windows(title=window_title)
        if window_handles:
            app = Application().connect(handle=window_handles[0])
            window = app.window(handle=window_handles[0])
            # Close the window
            window.close()
            print(f"Closed window with title: {window_title}")
        else:
            print(f"No window found with title: {window_title}")
    except Exception as e:
        print(f"An error occurred: {e}")

# Example usage


# Initialize video capture
cap = cv2.VideoCapture(0)
cap.set(3, 1280)  # Width
cap.set(4, 720)  # Height

# Initialize Mediapipe Hands
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(static_image_mode=False, max_num_hands=1, min_detection_confidence=0.8,
                       min_tracking_confidence=0.5)
mp_drawing = mp.solutions.drawing_utils

# Define keys for the virtual keyboard
keys = [["Q", "W", "E", "R", "T", "Y", "U", "I", "O", "P"],
        ["A", "S", "D", "F", "G", "H", "J", "K", "L", ";"],
        ["Z", "X", "C", "V", "B", "N", "M", ",", ".", "/"],
        ["*"]]
finalText = ""
tabs = ["Untitled - Notepad","Documents","Downloads","Pictures","Home","WhatsApp"]
# Initialize keyboard controller
keyboard = Controller()


class Button:
    def __init__(self, pos, text, size=(85, 85)):
        self.pos = pos
        self.size = size
        self.text = text


def draw(img, buttons):
    for but in buttons:
        x, y = but.pos
        w, h = but.size
        cvzone.cornerRect(img, (x, y, w, h), 20, rt=0)
        cv2.rectangle(img, but.pos, (x + w, y + h), (255, 0, 255), cv2.FILLED)
        cv2.putText(img, but.text, (x + 20, y + 65), cv2.FONT_HERSHEY_PLAIN, 4, (255, 255, 255), 4)
    return img


# Create list of button objects
buttonList = []
for i in range(len(keys)):
    for j, key in enumerate(keys[i]):
        buttonList.append(Button([120 * j + 50, 120 * i + 50], key))

while True:
    success, img = cap.read()
    if not success:
        break

    # Convert the BGR image to RGB for Mediapipe
    img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)

    # Find hands and return the image with drawn hands
    results = hands.process(img_rgb)

    # Draw the virtual keyboard buttons
    img = draw(img, buttonList)

    if results.multi_hand_landmarks:
        for hand_landmarks in results.multi_hand_landmarks:
            lmList = [[int(lm.x * img.shape[1]), int(lm.y * img.shape[0])] for lm in hand_landmarks.landmark]
            if lmList:
                for button in buttonList:
                    x, y = button.pos
                    w, h = button.size
                    if 50<lmList[8][0]<135 and 400<lmList[8][1]<550:
                        for k in tabs:
                            close_window(k)  # Replace with the title of the window you want to close
                            print(lmList[8][0], lmList[8][1])
                        break
                    if x < lmList[8][0] < x + w and y < lmList[8][1] < y + h:
                        cv2.rectangle(img, (x - 5, y - 5), (x + w + 5, y + h + 5), (175, 0, 175), cv2.FILLED)
                        cv2.putText(img, button.text, (x + 20, y + 65), cv2.FONT_HERSHEY_PLAIN, 4, (255, 255, 255), 4)

                        # Calculate distance between index and middle finger
                        l = ((lmList[8][0] - lmList[12][0]) ** 2 + (lmList[8][1] - lmList[12][1]) ** 2) ** 0.5

                        # When clicked
                        if l < 30:
                            keyboard.press(button.text)
                            cv2.rectangle(img, button.pos, (x + w, y + h), (0, 255, 0), cv2.FILLED)
                            cv2.putText(img, button.text, (x + 20, y + 65), cv2.FONT_HERSHEY_PLAIN, 4, (255, 255, 255),
                                        4)
                            finalText += button.text
                            sleep(1.0)

    # Draw the final text box on the screen
    cv2.rectangle(img, (50, 650), (1200, 750), (175, 0, 175), cv2.FILLED)
    cv2.putText(img, finalText, (60, 730), cv2.FONT_HERSHEY_PLAIN, 5, (255, 255, 255), 5)

    # Display the image
    cv2.imshow("Image", img)
    if cv2.waitKey(1) & 0xFF == 27:
        break

cap.release()
cv2.destroyAllWindows()

