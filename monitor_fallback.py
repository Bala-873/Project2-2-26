import cv2
import pandas as pd
from datetime import datetime
import os

# --- CONFIGURATION ---
LOG_FILE = "violations.csv"

# Initialize Log File
if not os.path.exists(LOG_FILE):
    df = pd.DataFrame(columns=["Timestamp", "Violation", "Status"])
    df.to_csv(LOG_FILE, index=False)

def log_violation(violation):
    """Logs violation to CSV."""
    now = datetime.now().strftime("%H:%M:%S")
    # Simple append to avoid complex file locking
    with open(LOG_FILE, "a") as f:
        f.write(f"{now},{violation},Active\n")

# --- LOAD OPENCV CLASSIFIERS ---
# These are built-in to OpenCV, so they WILL load without error.
face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
eye_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_eye.xml')

cap = cv2.VideoCapture(0)

print("Starting Basic Monitor... Press 'q' to quit.")

while cap.isOpened():
    ret, frame = cap.read()
    if not ret: break
    
    # Preprocessing (Grayscale is faster for Haar Cascades)
    frame = cv2.flip(frame, 1)
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    
    # Detect Face
    faces = face_cascade.detectMultiScale(gray, 1.3, 5)
    
    status = "Searching..."
    color = (255, 0, 0) # Blue

    if len(faces) == 0:
        # If no face is found, student is looking away or absent
        status = "LOOKING AWAY / ABSENT"
        color = (0, 0, 255) # Red
        log_violation("Student Looking Away")
    else:
        for (x, y, w, h) in faces:
            # Draw Face Box
            cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 0), 2)
            
            # Focus on the face area to find eyes
            roi_gray = gray[y:y+h, x:x+w]
            roi_color = frame[y:y+h, x:x+w]
            
            # Detect Eyes (Proxy for Drowsiness)
            eyes = eye_cascade.detectMultiScale(roi_gray, 1.1, 4)
            
            if len(eyes) == 0:
                # If face is there but eyes are not detected, eyes are likely closed/down
                status = "SLEEPING / DROWSY"
                color = (0, 0, 255) # Red
                log_violation("Sleeping")
            else:
                status = "ATTENTIVE"
                color = (0, 255, 0) # Green
                
                # Draw Eye Boxes
                for (ex, ey, ew, eh) in eyes:
                    cv2.rectangle(roi_color, (ex, ey), (ex+ew, ey+eh), (255, 0, 0), 2)

    # Display Status
    cv2.putText(frame, f"Status: {status}", (20, 50), cv2.FONT_HERSHEY_SIMPLEX, 0.8, color, 2)
    cv2.imshow('Classroom Monitor (Basic Mode)', frame)
    
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
