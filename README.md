# Phishing Chat App - AI PhishShield

A **local chat application** with **AI-based phishing URL detection**.  
Malicious links are detected in real-time and trigger a **pop-up alert** and **red-colored messages** in the chat. Safe links display normally.

---

## **Features**

- AI-based phishing detection using a **Random Forest model** trained on `dataset.csv`.
- Thread-safe **pop-ups** for malicious links.
- Clickable URLs in chat.
- Colored messages: **red** for phishing links.
- Persistent **chat history** using SQLite.
- Fully **offline** after model training.

---

## **Setup Instructions**

1. Clone the repository:

```bash
git clone https://github.com/IdreesMohamed/Phishing-Detector.git
cd Phishing-Detector


from flask import Flask
import RPi.GPIO as GPIO

app = Flask(__name__)

GPIO.setmode(GPIO.BCM)
GPIO.setup(17, GPIO.OUT)

@app.route('/trigger')
def trigger():
    GPIO.output(17, True)
    return "ALERT TRIGGERED"

@app.route('/off')
def off():
    GPIO.output(17, False)
    return "OFF"

app.run(host='0.0.0.0', port=5000)
