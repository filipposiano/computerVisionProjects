import cv2
import numpy as np
import time

cap = cv2.VideoCapture(0)
print("Esci dall'inquadratura! Catturo lo sfondo tra 3 secondi...")
time.sleep(3)

# Cattura lo sfondo (fa più scatti per far stabilizzare la luce della webcam)
for _ in range(30):
    ret, background = cap.read()
background = np.flip(background, axis=1)
print("Sfondo catturato! Ora puoi entrare con il telo blu.")

while cap.isOpened():
    ret, frame = cap.read()
    if not ret:
        break

    frame = np.flip(frame, axis=1)
    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)

    # Intervallo colore BLU in HSV (puoi cambiarlo per verde o rosso)
    lower_blue = np.array([94, 80, 2])
    upper_blue = np.array([126, 255, 255])

    # Crea la maschera per il telo e pulisce il rumore
    mask = cv2.inRange(hsv, lower_blue, upper_blue)
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    mask = cv2.dilate(mask, np.ones((3, 3), np.uint8), iterations=1)
    mask_inv = cv2.bitwise_not(mask)

    # Unisce lo sfondo (dove c'è il telo) con il video live (dove non c'è)
    res1 = cv2.bitwise_and(background, background, mask=mask)
    res2 = cv2.bitwise_and(frame, frame, mask=mask_inv)
    final_output = cv2.addWeighted(res1, 1, res2, 1, 0)

    cv2.imshow("Mantello dell'Invisibilita", final_output)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()