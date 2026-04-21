import cv2
import numpy as np
from ai_text import predict_text
from hand_tracking import detect_hand
from gesture_logic import get_gesture
from reportlab.pdfgen import canvas as pdf
import time

cap = cv2.VideoCapture(0)

if not cap.isOpened():
    print("Camera not opening")
    exit()

text = ""
canvas = np.zeros((480, 640, 3), dtype=np.uint8)

prev_gesture = None
count = 0

prev_x, prev_y = 0, 0
last_write_time = 0

def save_pdf(text):
    c = pdf.Canvas("output/notes.pdf")
    c.drawString(100, 750, text)
    c.save()

while True:
    success, frame = cap.read()

    if not success:
        cap.release()
        cap = cv2.VideoCapture(0)
        continue

    if frame is None:
        continue

    frame = cv2.resize(frame, (640, 480))
    frame = cv2.flip(frame, 1)

    frame, landmarks = detect_hand(frame)
    gesture = get_gesture(landmarks)

    #stability
    if gesture == prev_gesture:
        count += 1
    else:
        count = 0

    prev_gesture = gesture
    stable_gesture = gesture if count > 3 else None

    # UI TOP BAR
    cv2.rectangle(frame, (0,0), (640,80), (50,50,50), -1)
    cv2.putText(frame, "Gesture AI + Prediction", (130,50),
                cv2.FONT_HERSHEY_SIMPLEX, 0.9, (255,255,255), 2)

    # SHOW CURRENT GESTURE
    if stable_gesture:
        cv2.putText(frame, f"Gesture: {stable_gesture}", (50, 110),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0,255,0), 2)

    # DRAWING
    if landmarks:
        x, y = landmarks[8][1], landmarks[8][2]

        if landmarks[8][2] < landmarks[6][2]:  
            if prev_x == 0 and prev_y == 0:
                prev_x, prev_y = x, y

            cv2.line(canvas, (prev_x, prev_y), (x, y), (255,255,255), 5)
            prev_x, prev_y = x, y
        else:
            prev_x, prev_y = 0, 0

    # ACTIONS
    if stable_gesture:

        # WRITE
        if stable_gesture == "WRITE":
            if time.time() - last_write_time > 1:
                text += "A"
                last_write_time = time.time()

        elif stable_gesture == "SPACE":
            text += " "

        elif stable_gesture == "ERASE":
            canvas = np.zeros((480, 640, 3), dtype=np.uint8)
            text = text[:-1]

        elif stable_gesture == "SAVE":
            with open("output/notes.txt", "w") as f:
                f.write(text)
            save_pdf(text)

    # merge drawing
    frame = cv2.add(frame, canvas)

    # 👉 show text
    cv2.putText(frame, text, (50, 180),
                cv2.FONT_HERSHEY_SIMPLEX, 1, (255,255,255), 2)

    # AI PREDICTION 
    suggestions = predict_text(text)

    y = 230
    for s in suggestions:
        cv2.putText(frame, f"-> {s}", (50, y),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0,255,255), 2)
        y += 30

    cv2.imshow("Gesture AI", frame)

    key = cv2.waitKey(10)

    if key == 27 or key == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()