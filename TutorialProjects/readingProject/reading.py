import cv2
import time
import keyboard
import handTrackingModule as htm

detector = htm.handDetector(maxHands=1, detectionCon=0.7)
cap = cv2.VideoCapture(0)

prev_action = None
cooldown = 1.0
last_time = 0

while True:
    success, img = cap.read()
    img = detector.findHands(img)
    lmList, bbox = detector.findPosition(img)

    if len(lmList) != 0:
        # Landmark pollice punta e base
        thumb_tip_x = lmList[4][1]
        thumb_base_x = lmList[3][1]

        # Landmark indice punta e base
        index_tip_x = lmList[8][1]
        index_base_x = lmList[7][1]

        # Calcolo direzione pollice
        thumb_dir = thumb_tip_x - thumb_base_x  # >0 verso destra, <0 verso sinistra
        # Calcolo direzione indice
        index_dir = index_tip_x - index_base_x

        current_time = time.time()

        # Soglia per evitare rumore
        threshold = 20

        action = None

        # Se pollice punta a destra
        if thumb_dir > threshold or index_dir > threshold:
            action = 'left'

        # Se pollice punta a sinistra
        elif thumb_dir < -threshold or index_dir < -threshold:
            action = 'right'

        # Premo il tasto solo se cambia azione e cooldown passato
        if action and action != prev_action and (current_time - last_time) > cooldown:
            keyboard.press_and_release(action)
            print(f"Premuto freccia {action}")
            prev_action = action
            last_time = current_time

        # Reset azione se nessun dito punta chiaramente
        if action is None:
            prev_action = None

    else:
        prev_action = None

    cv2.imshow("Image", img)
    if cv2.waitKey(1) & 0xFF == 27:
        break

cap.release()
cv2.destroyAllWindows()
