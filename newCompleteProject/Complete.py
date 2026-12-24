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
from FaceMeshBasics import FaceMeshDetector  # importa la classe dal file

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
faceMeshDetector = FaceMeshDetector()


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

click_down = False  # Variabile per il click continuo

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
            for id, nome in zip([4, 8, 12, 16, 20], ["Pollice", "mouse", "volume", "media", "eye"]):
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
            mode = 'eye'
            cx, cy = rightLmList[20][1], rightLmList[20][2]
            cv2.putText(img, "eye", (cx-20, cy-20), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 0, 0), 2)


    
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
        if len(leftHandFingers) > 0:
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
    # Versione corretta dell'eye tracking con rilevamento dell'iride

    elif mode == 'eye':
        cv2.putText(img, "Modalita' Eye Tracking", (400, 70), cv2.FONT_HERSHEY_SIMPLEX, 2, (255, 0, 0), 3)

        imgRGB = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        results = faceMeshDetector.faceMesh.process(imgRGB)

        if results.multi_face_landmarks:
            faceLms = results.multi_face_landmarks[0].landmark
            h, w, _ = img.shape
            
            # === RILEVAMENTO PRECISO DELL'IRIDE ===
            # Landmark per l'occhio destro (più precisi per l'iride)
            # Contorno completo dell'occhio destro
            right_eye_outline = [33, 7, 163, 144, 145, 153, 154, 155, 133, 173, 157, 158, 159, 160, 161, 246]
            
            # Punti chiave per calcolare il centro dell'occhio
            inner_corner = faceLms[133]  # Angolo interno occhio destro
            outer_corner = faceLms[33]   # Angolo esterno occhio destro  
            top_eyelid = faceLms[159]    # Palpebra superiore
            bottom_eyelid = faceLms[145] # Palpebra inferiore
            
            # Converti a coordinate pixel
            inner_x, inner_y = int(inner_corner.x * w), int(inner_corner.y * h)
            outer_x, outer_y = int(outer_corner.x * w), int(outer_corner.y * h)
            top_x, top_y = int(top_eyelid.x * w), int(top_eyelid.y * h)
            bottom_x, bottom_y = int(bottom_eyelid.x * w), int(bottom_eyelid.y * h)
            
            # Centro geometrico dell'occhio
            eye_center_x = (inner_x + outer_x) // 2
            eye_center_y = (top_y + bottom_y) // 2
            
            # === RILEVAMENTO DELL'IRIDE TRAMITE AREA PIÙ SCURA ===
            # Estrai una piccola regione attorno all'occhio
            eye_width = abs(outer_x - inner_x)
            eye_height = abs(bottom_y - top_y)
            
            # Definisci area di ricerca per l'iride (più piccola del contorno completo)
            search_margin = 0.3  # 30% di margine
            search_left = max(0, inner_x + int(eye_width * search_margin))
            search_right = min(w, outer_x - int(eye_width * search_margin))
            search_top = max(0, top_y + int(eye_height * search_margin))
            search_bottom = min(h, bottom_y - int(eye_height * search_margin))
            
            # Estrai la regione dell'occhio in scala di grigi
            if search_right > search_left and search_bottom > search_top:
                eye_region = cv2.cvtColor(img[search_top:search_bottom, search_left:search_right], cv2.COLOR_BGR2GRAY)
                
                # Trova il punto più scuro (probabile centro della pupilla/iride)
                min_val, max_val, min_loc, max_loc = cv2.minMaxLoc(eye_region)
                
                # Converti coordinate relative in coordinate assolute
                pupil_x = search_left + min_loc[0]
                pupil_y = search_top + min_loc[1]
            else:
                # Fallback: usa il centro dell'occhio
                pupil_x = eye_center_x
                pupil_y = eye_center_y
            
            # === VISUALIZZAZIONE DEBUG ===
            # Disegna i punti di riferimento
            cv2.circle(img, (inner_x, inner_y), 2, (255, 0, 0), -1)  # Blu
            cv2.circle(img, (outer_x, outer_y), 2, (255, 0, 0), -1)  # Blu
            cv2.circle(img, (top_x, top_y), 2, (0, 255, 0), -1)     # Verde
            cv2.circle(img, (bottom_x, bottom_y), 2, (0, 255, 0), -1) # Verde
            cv2.circle(img, (eye_center_x, eye_center_y), 3, (0, 255, 255), -1)  # Giallo (centro occhio)
            cv2.circle(img, (pupil_x, pupil_y), 4, (0, 0, 255), -1)  # Rosso (pupilla/iride)
            
            # Disegna l'area di ricerca
            cv2.rectangle(img, (search_left, search_top), (search_right, search_bottom), (255, 255, 0), 1)
            
            # === CALCOLO MOVIMENTO E MAPPATURA ===
            # Calcola l'offset della pupilla rispetto al centro dell'occhio
            offset_x = pupil_x - eye_center_x
            offset_y = pupil_y - eye_center_y
            
            # Normalizza rispetto alla dimensione dell'occhio
            if eye_width > 0 and eye_height > 0:
                normalized_offset_x = offset_x / (eye_width * 0.5)  # Range tipico: -1 a +1
                normalized_offset_y = offset_y / (eye_height * 0.5) # Range tipico: -1 a +1
            else:
                normalized_offset_x = 0
                normalized_offset_y = 0
            
            # Zona morta per evitare micro-movimenti
            dead_zone = 0.1
            sensitivity = 0.3  # Ridotta per movimento più controllato
            
            # Applica movimento solo se supera la zona morta
            if abs(normalized_offset_x) > dead_zone or abs(normalized_offset_y) > dead_zone:
                # CORREZIONE INVERSIONE: inverti normalized_offset_x
                screen_x = wScr // 2 - (normalized_offset_x * sensitivity * wScr)  # NOTA IL SEGNO MENO
                screen_y = hScr // 2 + (normalized_offset_y * sensitivity * hScr)
                
                # Clamp ai bordi dello schermo
                screen_x = max(0, min(wScr - 1, screen_x))
                screen_y = max(0, min(hScr - 1, screen_y))
                
                # Smoothing leggero
                smoothFactor = 4
                clocX = plocX + (screen_x - plocX) / smoothFactor
                clocY = plocY + (screen_y - plocY) / smoothFactor
                
                # Muovi il mouse
                try:
                    autopy.mouse.move(int(clocX), int(clocY))
                    plocX, plocY = clocX, clocY
                except Exception as e:
                    print(f"Errore movimento mouse: {e}")
            
            # === INFO DEBUG DETTAGLIATE ===
            cv2.putText(img, f'Offset norm: X={normalized_offset_x:.2f}, Y={normalized_offset_y:.2f}', (10, 480), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
            cv2.putText(img, f'Eye center: ({eye_center_x}, {eye_center_y})', (10, 500), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
            cv2.putText(img, f'Pupil: ({pupil_x}, {pupil_y})', (10, 520), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
            cv2.putText(img, f'Mouse: ({int(clocX)}, {int(clocY)})', (10, 540), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
            cv2.putText(img, f'Eye size: {eye_width}x{eye_height}', (10, 560), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)

        else:
            cv2.putText(img, "Nessun volto rilevato", (400, 100), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)


           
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