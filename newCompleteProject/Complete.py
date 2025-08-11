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
import keyboard

# --- Configurazione Generale ---
wCam, hCam = 1280, 720  # Larghezza e altezza della videocamera
frameR = 180            # Riduzione del frame per il controllo del mouse
pTime = 0
plocX, plocY = 0, 0
clocX, clocY = 0, 0
cooldown = 1.5
lastGestureTime = 0
mode = None
prev_y_scroll = 0
dragging = False  # Variabile per il drag & drop

# --- Setup Telecamera e Rilevatore ---
cap = cv2.VideoCapture(0)
cap.set(3, wCam)
cap.set(4, hCam)
detector = htm.handDetector(maxHands=2, detectionCon=0.7)

# --- Setup Audio ---
try:
    device = AudioUtilities.GetSpeakers()
    interface = device.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
    volume = cast(interface, POINTER(IAudioEndpointVolume))
    volRange = volume.GetVolumeRange()
    minVol = volRange[0]
    maxVol = volRange[1]
except Exception as e:
    print(f"Errore durante l'inizializzazione dell'audio: {e}")
    volume = None

# --- Setup Mouse Virtuale ---
wScr, hScr = autopy.screen.size()

while True:
    # 1. Trova i landmark di tutte le mani
    success, img = cap.read()
    img = detector.findHands(img, draw=True)
    allHands, allTypes = detector.findPosition(img, draw=False)
    currentTime = time.time()
    leftHandFingers = []
    rightHandFingers = []
    for lmList, handType in zip(allHands, allTypes):
            fingers = detector.fingersUp(lmList)
            if handType == 'Left':
                leftHandFingers = fingers
                leftLmList = lmList
            elif handType == 'Right':
                rightHandFingers = fingers
                rightLmList = lmList
        # Logica per la mano sinistra (Controllo del Volume e Mouse)
    
    if len(rightHandFingers) > 0:
        if rightHandFingers == [1, 1, 1 , 1, 1]:
            mode = 'none'
            for id, nome in zip([4, 8, 12, 16, 20], ["Pollice", "mouse", "volume", "media", "scroll"]):
                cx, cy = rightLmList[id][1], rightLmList[id][2]
                cv2.putText(img, nome, (cx-20, cy-20), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 0, 0), 2)
        elif rightHandFingers == [0, 1, 0 , 0, 0] or rightHandFingers == [1, 1, 0, 0, 0]:
            mode = 'mouse'
            cx, cy = rightLmList[8][1], rightLmList[8][2]
            cv2.putText(img, "mouse", (cx-20, cy-20), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 0, 0), 2)

        elif rightHandFingers == [0, 1, 1, 0, 0]:
            mode = 'volume'
            cx, cy = rightLmList[12][1], rightLmList[12][2] 
            cv2.putText(img, "volume", (cx-20, cy-20), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 0, 0), 2)

        elif rightHandFingers == [0, 1, 1, 1, 0]:
            mode = 'media'
            cx, cy = rightLmList[16][1], rightLmList[16][2]
            cv2.putText(img, "media", (cx-20, cy-20), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 0, 0), 2)

        elif rightHandFingers == [0, 1, 1, 1, 1]:
            mode = 'scroll'
            cx, cy = rightLmList[20][1], rightLmList[20][2]
            cv2.putText(img, "scroll", (cx-20, cy-20), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 0, 0), 2)


    
    if mode == 'mouse':
        # Controllo del Mouse Virtuale
        cv2.putText(img, "Modalita' Mouse", (400, 70), cv2.FONT_HERSHEY_SIMPLEX, 2, (255, 0, 0), 3)
        # Controllo Mouse Virtuale
        cv2.rectangle(img, (frameR, frameR), (wCam - frameR, hCam - frameR), (255, 0, 0), 2)
        
        # Modalità di movimento: solo l'indice è alzato
        if len(leftHandFingers) > 0 and leftHandFingers[1] and not leftHandFingers[2]:
            cv2.putText(img, "Modalita' Movimento", (400, 90), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 0, 0), 3)
            x1_idx, y1_idx = leftLmList[8][1:]
            x3 = np.interp(x1_idx, (frameR, wCam - frameR), (0, wScr))
            y3 = np.interp(y1_idx, (frameR, hCam - frameR), (0, hScr))
            
            smoothFactor = 3
            clocX = plocX + (x3 - plocX) / smoothFactor
            clocY = plocY + (y3 - plocY) / smoothFactor
            
            autopy.mouse.move(wScr - clocX, clocY)
            cv2.circle(img, (x1_idx, y1_idx), 15, (255, 0, 255), cv2.FILLED)
            plocX, plocY = clocX, clocY

        # Modalità di click: indice e medio alzati
        if len(leftHandFingers) > 0 and leftHandFingers[1] and leftHandFingers[2] and not leftHandFingers[3]:
            cv2.putText(img, "Modalita' Click Singolo", (400, 90), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 0, 0), 3)
            length = math.hypot(leftLmList[12][1] - leftLmList[8][1], leftLmList[12][2] - leftLmList[8][2])
            if length < 30 and (currentTime - lastGestureTime > cooldown):
                cv2.circle(img, (leftLmList[12][1], leftLmList[12][2]), 15, (0, 255, 0), cv2.FILLED)
                autopy.mouse.click()
                lastGestureTime = currentTime
            # Modalità di scroll: indice e medio alzati
      
        # Modalità di doppio click (indice, medio e anulare alzati)
        if len(leftHandFingers) > 0 and leftHandFingers[1] and leftHandFingers[2] and leftHandFingers[3] and not leftHandFingers[4]:
            cv2.putText(img, "Modalita' Doppio Click", (400, 120), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 0, 0), 3)
            length = math.hypot(leftLmList[12][1] - leftLmList[8][1], leftLmList[12][2] - leftLmList[8][2])
            if (currentTime - lastGestureTime) > cooldown and length < 30:
                cv2.circle(img, (leftLmList[12][1], leftLmList[12][2]), 15, (0, 255, 255), cv2.FILLED)
                autopy.mouse.click()
                time.sleep(0.05)  # Piccola pausa tra i due clic
                autopy.mouse.click()
                lastGestureTime = currentTime


        # Modalità Drag & Drop: pugno chiuso = trascina, rilascio = drop
        if len(leftHandFingers) > 0:
            if leftHandFingers == [0, 0, 0, 0, 0] and not dragging:
                cv2.putText(img, "Drag Iniziato", (400, 180), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 100, 0), 3)
                pyautogui.mouseDown()
                dragging = True

            elif dragging and leftHandFingers == [0, 1, 1, 1, 1]:  # rilascio quando tutte le dita sono alzate
                cv2.putText(img, "Drag Rilasciato", (400, 180), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 100, 0), 3)
                pyautogui.mouseUp()
                dragging = False


    elif mode == 'volume' and volume:
        # Controllo del Volume
        cv2.putText(img, "Modalita' Volume", (400, 70), cv2.FONT_HERSHEY_SIMPLEX, 3, (255, 0, 0), 2)
        currentTime = time.time()
        # Controllo Volume (con indice e pollice)
        x1, y1 = leftLmList[4][1], leftLmList[4][2]
        x2, y2 = leftLmList[8][1], leftLmList[8][2]
        cx, cy = (x1 + x2) // 2, (y1 + y2) // 2
        length = math.hypot(x2 - x1, y2 - y1)

        cv2.circle(img, (x1, y1), 10, (255, 0, 255), cv2.FILLED)
        cv2.circle(img, (x2, y2), 10, (0, 255, 0), cv2.FILLED)
        cv2.circle(img, (cx, cy), 10, (255, 0, 255), cv2.FILLED)
        cv2.line(img, (x1, y1), (x2, y2), (255, 0, 255), 3)
        
        if volume:
            vol = np.interp(length, [20, 250], [minVol, maxVol])
            volBar = np.interp(length, [20, 250], [400, 150])
            volPer = np.interp(length, [20, 250], [0, 100])
            volume.SetMasterVolumeLevel(vol, None)
            cv2.rectangle(img, (50, 150), (85, 400), (255, 0, 0), 3)
            cv2.rectangle(img, (50, int(volBar)), (85, 400), (255, 0, 0), cv2.FILLED)
            cv2.putText(img, f'Volume: {int(volPer)} %', (40, 450), cv2.FONT_HERSHEY_PLAIN, 1, (255, 0, 0), 2)
    elif mode == 'media':
        # Controllo dei Media
        cv2.putText(img, "Modalita' Media", (400, 70), cv2.FONT_HERSHEY_SIMPLEX, 3, (255, 0, 0), 2)
        if len(leftHandFingers) > 0:
            if currentTime - lastGestureTime > cooldown:
                if leftHandFingers == [0, 0, 0, 0, 0] or leftHandFingers == [1, 0, 0, 0, 0]:
                    cv2.putText(img, "Play/Pause", (400, 90), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 0, 0), 3)
                    pyautogui.press('playpause')
                    lastGestureTime = currentTime
    # elif mode == 'scroll':
    #     cv2.putText(img, "Modalita' Scroll", (400, 70), cv2.FONT_HERSHEY_SIMPLEX, 3, (255, 0, 0), 2)
        
    #     if len(leftHandFingers) > 0 and 'leftLmList' in locals():
    #         if leftHandFingers[1] and not leftHandFingers[2]:  # Solo indice alzato
    #             cv2.putText(img, "Scroll Attivo", (400, 90), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 3)
    #             y1_idx = leftLmList[8][2]
                
    #             if prev_y_scroll == 0:
    #                 prev_y_scroll = y1_idx
    #                 print("Scroll inizializzato")
    #             else:
    #                 scroll_amount = prev_y_scroll - y1_idx
                    
    #                 # Controllo per salti troppo grandi
    #                 if abs(scroll_amount) > 200:
    #                     print(f"Salto troppo grande rilevato: {scroll_amount}, ignorato")
    #                     prev_y_scroll = y1_idx
    #                 elif abs(scroll_amount) > 8:  # Soglia per scroll
    #                     # Scroll più potente - moltiplica per un fattore maggiore
    #                     if scroll_amount > 0:
    #                         scroll_clicks = max(1, scroll_amount // 8) * 3  # Moltiplica per 3
    #                     else:
    #                         scroll_clicks = min(-1, scroll_amount // 8) * 3  # Moltiplica per 3
                        
    #                     # Limita il massimo scroll per evitare salti troppo grandi
    #                     scroll_clicks = max(-15, min(15, scroll_clicks))
                        
    #                     print(f"Scrolling: {scroll_clicks} (movimento: {scroll_amount})")
    #                     pyautogui.scroll(scroll_clicks)
    #                     prev_y_scroll = y1_idx
                            
    #             # Visual feedback
    #             cv2.circle(img, (leftLmList[8][1], leftLmList[8][2]), 10, (0, 255, 0), cv2.FILLED)
    #             cv2.putText(img, f"Y: {y1_idx}", (leftLmList[8][1] + 20, leftLmList[8][2]), 
    #                     cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
    #         else:
    #             cv2.putText(img, "Gesto Scroll Non Attivo", (400, 90), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
    #     else:
    #         cv2.putText(img, "Mano Non Rilevata", (400, 90), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)

           
    # --- Visualizzazione ---
    cTime = time.time()
    fps = 1 / (cTime - pTime)
    pTime = cTime
    cv2.putText(img, f'FPS: {int(fps)}', (10, 70), cv2.FONT_HERSHEY_PLAIN, 3, (255, 0, 255), 3)
    cv2.imshow("Virtual Control", img)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()