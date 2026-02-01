IMPORTANT TO READ IT IS THE STEP BY STEP GUIDE TO IMPLEMENT ON ANY SYSTEM

---//MARKDOWN//---

# AI-Based Classroom Behavior Monitoring System (AI Sentinel)

## 📌 Project Overview
The **AI Sentinel** is a lightweight, real-time computer vision system designed to monitor student attentiveness in classrooms and examination halls. Optimized for low-end hardware (running smoothly on i3 processors with 4GB RAM), it detects behaviors such as **drowsiness**, **looking away**, and **absence** without requiring expensive GPUs.

The system features a **Cyberpunk-themed Web Dashboard** that logs violations in real-time, allowing invigilators to monitor the class remotely via a laptop or mobile phone.

## 🚀 Key Features
* **Real-Time Face Tracking:** Detects if a student is present and facing the screen.
* **Drowsiness Detection:** Monitors eye states to flag sleeping or inattentive students.
* **Head Pose Analysis:** Detects when a student looks away (left/right) for suspicious duration.
* **Live Dashboard:** A Flask-based web interface with auto-refreshing logs and charts.
* **Low Latency:** Uses optimized Haar Cascades for high performance on CPU.
* **Violation Logging:** Automatically saves all incidents to a CSV file for reporting.

## 🛠️ Tech Stack
* **Language:** Python 3.x
* **Computer Vision:** OpenCV (`opencv-python`)
* **Web Framework:** Flask
* **Data Handling:** Pandas, NumPy
* **Frontend:** HTML5, CSS3 (Neon/Cyberpunk Theme), Chart.js

## 📂 Project Structure
```text
AI-Classroom-Monitor/
│
├── monitor_fallback.py   # Main AI Logic (Camera & Detection)
├── app.py                # Web Dashboard (Flask Server)
├── violations.csv        # Auto-generated log file (Database)
├── requirements.txt      # List of dependencies
└── README.md             # Project Documentation



---/installation guide/---
step1:
1.Set Up a Virtual Environment (Recommended)
  # Linux/Mac:
   python3 -m venv venv
   source venv/bin/activate

  # Windows:
   python -m venv venv
   venv\Scripts\activate
step2:
2.Install Dependencies
 install the required library using pip:
   pip install opencv-python flask pandas numpy
step3:
---/ How to Run /--- 
​You need to run two separate terminals simultaneously: one for the camera (Backend) and one for the dashboard (Frontend).
 ​Terminal 1: Start the AI Monitor
​  This script opens the camera and starts detecting behavior.

python3 monitor_fallback.py

   ​Green Box: Attentive / Active.
   ​Red Box: Violation Detected (Sleeping / Looking Away).
   ​Keep this window running in the background.
Terminal 2: Start the Web Dashboard
​This script launches the local web server.:

python3 app.py

View the Dashboard
​Open your web browser and go to:
​https://www.google.com/search?q=http://127.0.0.1:5000
​📱 Mobile / Remote Monitoring (Optional)
​To view the dashboard on your smartphone connected to the same WiFi:

  Open app.py and modify the last line to:
 app.run(debug=True, port=5000, host='0.0.0.0')

Find your laptop's IP address:
​Linux: Run hostname -I
​Windows: Run ipconfig
On your phone browser, type:http://YOUR_LAPTOP_IP:5000

Troubleshooting
​1. "Camera not opening"
​Ensure no other app (Zoom, Teams) is using the webcam.
​If using an external webcam, try changing cv2.VideoCapture(0) to cv2.VideoCapture(1) in monitor_fallback.py.
​2. "ModuleNotFoundError"
​Make sure you activated your virtual environment (source venv/bin/activate) before running the scripts.
​Re-run the installation command: pip install -r requirements.txt.
​3. "Dashboard not updating"
​The dashboard auto-refreshes every 2 seconds. If it freezes, refresh the page manually (F5).
​🔮 Future Enhancements
​[ ] Integration with a formal SQL Database.
​[ ] Multi-student support (Classroom wide view).
​[ ] Email alerts to teachers for repeated violations.
​👥 Team
​Developer: [Your Name]
​Institution: RVS College of Engineering and Technology
​<!-- end list -->






