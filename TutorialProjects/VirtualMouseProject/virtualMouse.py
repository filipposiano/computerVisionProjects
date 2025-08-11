import handTrackingModule as htm
import cv2
import numpy as np
import time
import autopy

wCam, hCam = 1280, 720  # Width and height of the camera frame 
frameR = 100  # Frame reduction

cap = cv2.VideoCapture(0)
cap.set(3, wCam)  # Set width
cap.set(4, hCam)  # Set height
pTime = 0
plocX, plocY = 0, 0  # Previous location of the mouse
clocX, clocY = 0, 0  # Current location of the mouse



detector = htm.handDetector(maxHands=1, detectionCon=0.7)

wScr, hScr = autopy.screen.size()  # Get screen size



while True:
    # 1. Find hand landmarks
    success, img = cap.read()
    img = detector.findHands(img)
    lmList, bbox = detector.findPosition(img)
    current_time = time.time()
    

    if len(lmList) != 0:
        # 2. Get the tip of the index and middle finger
        x1, y1 = lmList[8][1:]
        x2, y2 = lmList[12][1:]



        # 3. check which fingers are up
        fingers = detector.fingersUp()

        cv2.rectangle(img, (frameR, frameR), (wCam-frameR, hCam-frameR), (255, 0, 0), 2)

        # 4. Only index finger: moving mode
        if fingers[1] and not fingers[2]:

            # 5. Convert coordinates to screen coordinates

            x3 = np.interp(x1, (frameR, wCam-frameR), (0, wScr))
            y3 = np.interp(y1, (frameR, hCam-frameR), (0, hScr))

            # 6. Smoothen Values

            smoothFactor = 3
            clocX = plocX + (x3 - plocX) / smoothFactor
            clocY = plocY + (y3 - plocY) / smoothFactor

            # 7. Move the mouse
            autopy.mouse.move(wScr-clocX, clocY)
            cv2.circle(img, (x1, y1), 15, (255, 0, 255), cv2.FILLED)
            plocX, plocY = clocX, clocY



    

          #8. Both Index and middle finger up: clicking mode

        if fingers[1] and fingers[2]:
            length, img, lineInfo = detector.findDistance(8, 12, img)
            print(length)
        #9. Find distance between fingers
            if length < 30:
                cv2.circle(img, (lineInfo[4], lineInfo[5]), 15, (0, 255, 0), cv2.FILLED)
                autopy.mouse.click()  
       

    #11. Frame rate
    cTime = time.time()
    fps = 1 / (cTime - pTime)
    pTime= cTime
    cv2.putText(img, str(int(fps)), (10, 70), cv2.FONT_HERSHEY_PLAIN, 3, (255, 0, 255), 3)

    #Display 
    cv2.imshow("Virtual Mouse", img)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()




