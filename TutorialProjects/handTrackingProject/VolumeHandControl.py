import cv2
import time
import numpy as np
import handTrackingModule as htm
import math
from ctypes import cast, POINTER
from comtypes import CLSCTX_ALL
from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume
import pyautogui
import autopy

#############
wCam, hCam = 480, 640  # Width and height of the camera frame
###########


cap = cv2.VideoCapture(0)
cap.set(3, wCam)
cap.set(4, hCam)
pTime = 0

tipIds = [4, 8, 12, 16, 20]  # Thumb tip and finger tips

detector = htm.handDetector(detectionCon=0.7)

device = AudioUtilities.GetSpeakers()
interface = device.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
volume = cast(interface, POINTER(IAudioEndpointVolume))
volRange = volume.GetVolumeRange()
minVol = volRange[0]
maxVol = volRange[1]

lastGestureTime = 0
cooldown = 1.5

wScr, hScr = autopy.screen.size()  # Get screen size


while True:
    success, img = cap.read()
    img = detector.findHands(img)
    allHands, allTypes = detector.findPosition(img, draw=False)

    if len(allHands) != 0:
        for lmList, handType in zip(allHands, allTypes):
            fingers = detector.fingersUp(lmList)  # Assicurati che fingersUp riceva lmList

            if handType == 'Right':
                x1, y1 = lmList[4][1], lmList[4][2]
                x2, y2 = lmList[8][1], lmList[8][2]
                cx, cy = (x1 + x2) // 2, (y1 + y2) // 2

                # Disegni
                cv2.circle(img, (x1, y1), 10, (255, 0, 255), cv2.FILLED)
                cv2.circle(img, (x2, y2), 10, (0, 255, 0), cv2.FILLED)
                cv2.circle(img, (cx, cy), 10, (255, 0, 255), cv2.FILLED)
                cv2.line(img, (x1, y1), (x2, y2), (255, 0, 255), 3)

                length = math.hypot(x2 - x1, y2 - y1)

                vol = np.interp(length, [20, 250], [minVol, maxVol])
                volBar = np.interp(length, [20, 250], [400, 150])
                volPer = np.interp(length, [20, 250], [0, 100])
                volume.SetMasterVolumeLevel(vol, None)

                if length < 50:
                    cv2.circle(img, (cx, cy), 15, (0, 255, 0), cv2.FILLED)

                cv2.rectangle(img, (50, 150), (85, 400), (255, 0, 0), 3)
                cv2.rectangle(img, (50, int(volBar)), (85, 400), (255, 0, 0), cv2.FILLED)
                cv2.putText(img, f'Volume: {int(volPer)} %', (40, 450), cv2.FONT_HERSHEY_PLAIN, 1, (255, 0, 0), 2)

            elif handType == 'Left':
                currentTime = time.time()
                print(f"Fingers: {fingers}")
                if currentTime - lastGestureTime > cooldown:
                    if fingers == [0, 1, 1, 0, 0] or fingers == [1, 1, 1, 0, 0]:
                        pyautogui.press('k')  # play/pause
                        lastGestureTime = currentTime
                    elif fingers == [1, 1, 1, 1, 1] or fingers == [0, 1, 1, 1, 1]:
                        pyautogui.press('c')  # subtitles
                        lastGestureTime = currentTime
    else:
        print("No hand detected")

    cTime = time.time()
    fps = 1 / (cTime - pTime)
    pTime = cTime

    cv2.putText(img, f'FPS: {int(fps)}', (40, 50), cv2.FONT_HERSHEY_PLAIN, 1, (255, 0, 0), 3)
    cv2.imshow("Image", img)
    cv2.waitKey(1)
