def get_gesture(landmarks):
    if not landmarks:
        return None

    fingers = []

    # Thumb
    if landmarks[4][1] > landmarks[3][1]:
        fingers.append(1)
    else:
        fingers.append(0)

    # Other fingers
    tips = [8, 12, 16, 20]

    for tip in tips:
        if landmarks[tip][2] < landmarks[tip - 2][2]:
            fingers.append(1)
        else:
            fingers.append(0)

    total = sum(fingers)

    # 👉 More relaxed detection
    if total == 0:
        return "ERASE"

    elif fingers[1] == 1 and total <= 2:
        return "WRITE"   # index finger active

    elif total >= 4:
        return "SPACE"

    elif fingers[0] == 1 and total <= 2:
        return "SAVE"

    return None