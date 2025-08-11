import cv2
import numpy as np
import time
import os 
import mediapipe as mp

import handTrackingModule as htm

folderPath = 'VirtualPainterProject/immagini'
myList = os.listdir(folderPath)
print(myList)
overlayList = []



for imPath in myList:
    image = cv2.imread(f'{folderPath}/{imPath}')
    overlayList.append(image)
print(len(overlayList))

header = overlayList[0]

brushThickness = 15
xp, yp = 0, 0  # Previous x and y coordinates for drawing
drawColor = (255, 0, 0)

imgCanvas = np.zeros((720, 1280, 3), np.uint8)  # Create a black canvas


cap = cv2.VideoCapture(0)

cap.set(3, 1280)
cap.set(4, 720)

detector = htm.handDetector(detectionCon=0.7)

while True:
    # import image
    success, img = cap.read()
    img = cv2.flip(img, 1)

    # find hand landmarks
    img = detector.findHands(img)
    lmList = detector.findPosition(img, draw=False)

    if len(lmList) != 0:
        #tip of index and middle finger
        x1, y1 = lmList[8][1:]
        x2, y2 = lmList[12][1:]

        fingers = detector.fingersUp()   

    # if selection mode - two fingers up

        if fingers[1] and fingers[2]:
            
            xp, yp = 0, 0  # Reset previous coordinates

            if y1 < 125:
                if 250 < x1 < 450:
                    header = overlayList[0]
                    drawColor = (255, 0, 0)
                elif 550 < x1 < 750:
                    header = overlayList[1]
                    drawColor = (0, 0, 255)
                elif 800 < x1 < 950:
                    header = overlayList[2]
                    drawColor = (255, 0, 255)
                elif 1050 < x1 < 1200:
                    header = overlayList[3]
                    drawColor = (0, 0, 0)

            cv2.rectangle(img, (x1,y1-25), (x2,y2+25), drawColor, cv2.FILLED)
            cv2.putText(img, "Selection Mode", (45, 375), cv2.FONT_HERSHEY_PLAIN, 3, drawColor, 3)


    # if drawing mode - index finger up
        if fingers[1] and not fingers[2]:

            cv2.circle(img, (x1, y1), 15, drawColor, cv2.FILLED)
            cv2.putText(img, "Drawing Mode", (45, 375), cv2.FONT_HERSHEY_PLAIN, 3, drawColor, 3)

            if xp == 0 and yp == 0:
                xp, yp = x1, y1

            if drawColor == (0, 0, 0):
                cv2.line(img, (xp, yp), (x1, y1), drawColor, brushThickness + 25)
                cv2.line(imgCanvas, (xp, yp), (x1, y1), drawColor, brushThickness + 25)
            else:
                cv2.line(img, (xp, yp), (x1, y1), drawColor, brushThickness)
                cv2.line(imgCanvas, (xp, yp), (x1, y1), drawColor, brushThickness)

            xp, yp = x1, y1  # Update previous coordinates

    # Creiamo una maschera per il canvas (bianco dove NON c'è disegno)
    imgGray = cv2.cvtColor(imgCanvas, cv2.COLOR_BGR2GRAY)
    _, imgInv = cv2.threshold(imgGray, 20, 255, cv2.THRESH_BINARY_INV)
    imgInv = cv2.cvtColor(imgInv, cv2.COLOR_GRAY2BGR)

    # Manteniamo la webcam solo nelle aree senza disegno
    imgBackground = cv2.bitwise_and(img, imgInv)

    # Sovrapponiamo il disegno (opaco) sopra la webcam
    img = cv2.bitwise_or(imgBackground, imgCanvas)

    # setting the header image
    img[0:125, 0:1280] = header

    #img = cv2.addWeighted(img, 0.5, imgCanvas, 0.5, 0)
    cv2.imshow("Image", img)
    cv2.waitKey(1)

