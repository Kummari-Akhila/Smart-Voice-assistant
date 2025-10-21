# Smart Voice Assistant 🎙️

A **voice-controlled assistant** built using **Python**, **SpeechRecognition**, and **pyttsx3** that can handle:
- 🔊 Time queries  
- 🌐 Web searches  
- 📖 Wikipedia lookups  
- 😂 Jokes  
- 🧩 App launches  
- 📂 File opening  
- 🌍 Translation  

---

## ⚡ Features
- Works offline for TTS (pyttsx3) with optional online fallback (gTTS)
- Multi-language input detection and auto-translation
- Modular skills system for easy extension
- Supports voice and text input modes
- Clean cross-platform design (Windows / macOS / Linux)

---

## 🚀 Setup
```bash
# 1️⃣ Clone the repo
git clone https://github.com/pujitha244/Smart-Voice-Assistant.git
cd Smart-Voice-Assistant

# 2️⃣ Create a virtual environment
python -m venv venv
# Activate:
# Windows
venv\Scripts\activate
# macOS/Linux
source venv/bin/activate

# 3️⃣ Install dependencies
pip install -r requirements.txt

# 4️⃣ Run
python assistant.py
