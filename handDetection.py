import cv2
print(cv2.__version__)
import mediapipe as mp
import time
import serial

from mediapipe.tasks import python
from mediapipe.tasks.python import vision

esp32 = serial.Serial(
    port="/dev/cu.usbserial-0001",
    baudrate=9600,
    timeout=1
)
# esp32.write(b'3\n')

MODEL_PATH = "models/hand_landmarker.task"
base_options = python.BaseOptions(model_asset_path=MODEL_PATH)
options = vision.HandLandmarkerOptions(base_options=base_options, running_mode=vision.RunningMode.VIDEO,num_hands=1)
detector = vision.HandLandmarker.create_from_options(options)



camera = cv2.VideoCapture(0)

if not camera.isOpened():
    print("Camera not found")
    exit()

#----Mediapipe-----


while True:

    success, frame = camera.read()

    if not success:
        print("Camera not found")
        break

    

    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

    mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb_frame)

    timestamp_ms = int(time.time()*1000)
    results = detector.detect_for_video(mp_image, timestamp_ms)

    frame = cv2.flip(frame, 1)

    if results.hand_landmarks:
        hand = results.hand_landmarks[0]
        thumb_tip = hand[4]
        middle_finger_tip = hand[12]
        ring_finger_tip = hand[16]
        index_finger_tip = hand[8]
        pinky_tip = hand[20]
        # print(index_finger_tip.x, index_finger_tip.y)
        # print(middle_finger_tip.x, middle_finger_tip.y)
        # print(ring_finger_tip.x, ring_finger_tip.y)
        # print(thumb_tip.x, thumb_tip.y)
        # print(pinky_tip.x, pinky_tip.y)


        print("Hand landmarks detected")

        index_up = index_finger_tip.y < hand[6].y
        middle_up = middle_finger_tip.y < hand[10].y
        ring_up = ring_finger_tip.y < hand[14].y
        pinky_up = pinky_tip.y < hand[18].y

        print(index_up, middle_up, ring_up, pinky_up)

        #for thumb tip, we need to check if it is to the left or right of the hand, depending on which hand it is
        hand_label = results.handedness[0][0].category_name
        print("Hand label:", hand_label)

        if hand_label == "Right":
            thumbs_up = thumb_tip.x > hand[3].x
        else:
            thumbs_up = thumb_tip.x < hand[3].x

        print("Thumbs up:", thumbs_up)

        fingers_count = (
                    thumbs_up+
                    index_up+
                    middle_up+
                    ring_up+
                    pinky_up
                    
                )
        esp32.write(f"G:{fingers_count}\n".encode())
        
        print("Fingers count:", fingers_count)

        h,w,c = frame.shape

        for landmark in hand:
            x = int((1-landmark.x) *w)
            y = int(landmark.y *h)
            cv2.circle(frame, (x,y), 5, (0,255,0), -1)

        for connection in vision.HandLandmarksConnections.HAND_CONNECTIONS:
            start_idx = connection.start
            end_idx = connection.end
            start_landmark = hand[start_idx]
            end_landmark = hand[end_idx]
            start_x = int((1-start_landmark.x) *w)
            start_y = int(start_landmark.y *h)
            end_x = int((1-end_landmark.x) *w)
            end_y = int(end_landmark.y *h)
            cv2.line(frame, (start_x, start_y), (end_x, end_y), (255,0,0), 2)
        

        cv2.putText(frame, f"Fingers: {fingers_count}", (30, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 0), 2)
        
        # print("Index finger up:", index_up)
    else:
        print("No hand landmarks detected")
        esp32.write(b'0\n')

    
    
    cv2.imshow("Camera", frame)
    

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

print(vision.HandLandmarksConnections.HAND_CONNECTIONS)
    
camera.release()
cv2.destroyAllWindows()
esp32.close()
