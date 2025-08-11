import cv2
import mediapipe as mp
import time
import PoseEstimationProject.AITrainer.PoseModule as pm


cap = cv2.VideoCapture('PoseEstimationProject/PoseVideos/video.mp4')
pTime = 0
detector = pm.poseDetector()
while True:
    success, img = cap.read()
    detector.findPose(img)
    lmList = detector.findPosition(img)
    if len(lmList) != 0:
        # Print the position of the 14th landmark (e.g., left elbow)
        print(lmList[14])
    cv2.circle(img, (lmList[14][1], lmList[14][2]), 10, (0, 255, 0), cv2.FILLED)
    cTime = time.time()
    fps = 1 / (cTime - pTime) 
    pTime = cTime
    img = cv2.resize(img, (1920, 1080))
    cv2.putText(img, str(int(fps)), (70, 50), cv2.FONT_HERSHEY_PLAIN, 3, (255, 0, 0), 3)
    cv2.imshow("Image", img)
    cv2.waitKey(1)