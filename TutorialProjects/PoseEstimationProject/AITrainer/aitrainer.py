import cv2
import numpy as np
import time
import PoseModule as pm

cap = cv2.VideoCapture("PoseEstimationProject/AITrainer/bicep.mp4")
detector = pm.poseDetector()

count = 0
dir = 0

pTime = 0

while True:
    success, img = cap.read()
    img = cv2.resize(img, (1280, 720))
    img = detector.findPose(img, draw=False)
    lmList = detector.findPosition(img, draw=False)
    if len(lmList) != 0:
        angle = detector.findAngle(img, 11, 13, 15)
        per = np.interp(angle, (210, 280), (0, 100))

        # check for dumbell curls
        if per == 100:
            if dir == 0:
                count += 0.5
                dir = 1

        if per == 0:
            if dir == 1:
                count += 0.5
                dir = 0

        #Draw the bar 
        bar = np.interp(angle, (210, 280), (650, 100))
        # Progress bar
        cv2.rectangle(img, (50, 100), (85, 650), (255, 0, 0), 3)
        cv2.rectangle(img, (50, int(bar)), (85, 650), (255, 0, 0), cv2.FILLED)
        cv2.putText(img, f'{int(per)}%', (40, 90), cv2.FONT_HERSHEY_PLAIN, 2, (255, 0, 0), 2)

        

        # Background rectangle for stats (draw before text so text appears on top)
        cv2.rectangle(img, (950, 50), (1270, 250), (255, 255, 255), cv2.FILLED)

        # Counter
        cv2.putText(img, f'Reps: {int(count)}', (1000, 120), cv2.FONT_HERSHEY_PLAIN, 4, (255, 0, 0), 4)

        # FPS
        cTime = time.time()
        fps = 1 / (cTime - pTime)
        pTime = cTime
        cv2.putText(img, f'FPS: {int(fps)}', (1000, 200), cv2.FONT_HERSHEY_PLAIN, 3, (255, 0, 0), 3)

    cv2.imshow("Image", img)
    cv2.waitKey(1)
