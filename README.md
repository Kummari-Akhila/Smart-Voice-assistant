# Smart Voice Assistant 🎙️

A Python-based Smart Voice Assistant that interacts with users through voice and text commands. It performs everyday tasks such as web searches, application launching, weather updates, multilingual translation, document reading, calculations, and more using speech recognition and text-to-speech technologies.

## Features

- **Voice & Text Commands:** Interact with the assistant using voice or text input.
- **Web Search:** Search Google, Wikipedia, and YouTube.
- **Application Launching:** Open Microsoft Word, Excel, Notepad, Calculator, and Downloads folder.
- **Weather Updates:** Get real-time weather information using the OpenWeatherMap API.
- **Text-to-Speech:** Convert text into speech using `pyttsx3` and Google Text-to-Speech.
- **Speech Recognition:** Recognize spoken commands using the SpeechRecognition library.
- **Multilingual Translation:** Translate text into different languages using Google Translate.
- **Document Reading:** Read text files, Microsoft Word documents, and PowerPoint presentations aloud.
- **Dictionary:** Retrieve word meanings and definitions.
- **Music Playback:** Search and play songs on YouTube.
- **Time & Date:** Get the current time and date.
- **Calculator:** Perform mathematical calculations using voice or text commands.
- **Timer:** Set a timer for a specified number of seconds.
- **Personalized Assistant:** Change the assistant's name and voice (male/female).
- **Memory Management:** Remember information, recall saved memories, and clear stored information.
- **Entertainment:** Generate jokes, motivational quotes, and friendly responses.

## Technologies Used

- **Programming Language:** Python
- **Speech Recognition:** SpeechRecognition
- **Text-to-Speech:** pyttsx3, gTTS
- **Audio Processing:** Pygame
- **Translation:** Googletrans
- **Web Search:** Wikipedia, PyWhatKit, Webbrowser
- **Weather API:** OpenWeatherMap
- **Document Processing:** python-docx, python-pptx
- **GUI:** Tkinter
- **Other Libraries:** Requests, PyJokes, Langdetect, Subprocess, JSON, UUID

## Project Structure

```text
Smart-Voice-Assistant/
│
├── main.py
├── assistant_memory.txt
├── assistant_name.txt
├── README.md
└── requirements.txt
```

## Installation & Setup

### 1. Clone the Repository

```bash
git clone https://github.com/your-username/Smart-Voice-Assistant.git
```

### 2. Navigate to the Project Folder

```bash
cd Smart-Voice-Assistant
```

### 3. Install Required Libraries

```bash
pip install SpeechRecognition pyttsx3 wikipedia webbrowser pywhatkit pyjokes requests gTTS pygame langdetect googletrans==4.0.0-rc1 python-docx python-pptx
```

### 4. Configure Weather API

- Create an account on [OpenWeatherMap](https://openweathermap.org/api).
- Generate an API key.
- Add your API key to the `WEATHER_API_KEY` variable in the Python file.

### 5. Run the Assistant

```bash
python main.py
```

## Example Commands

| Command | Action |
|---|---|
| Open YouTube | Opens YouTube |
| Open Google | Opens Google |
| Open Word | Launches Microsoft Word |
| What is the time? | Tells the current time |
| What is the date? | Tells today's date |
| Weather in Hyderabad | Provides weather updates |
| Meaning of Python | Explains the word |
| Translate | Translates entered text |
| Set timer | Starts a countdown |
| Play Shape of You | Plays the song on YouTube |
| Tell me a joke | Tells a random joke |
| Give me a quote | Provides a motivational quote |
| Remember that I have an exam | Saves information |
| What do you remember? | Recalls saved information |
| Read Word | Reads a Word document |
| Read PPT | Reads a PowerPoint presentation |
| Change voice to female | Changes assistant voice |
| Stop | Exits the assistant |

## How It Works

1. The assistant greets the user based on the current time.
2. The user selects voice or text input mode.
3. The assistant receives and processes the command.
4. It identifies the requested task and executes the corresponding function.
5. The result is displayed and communicated through speech.

## Future Enhancements

- Integrate AI-powered conversational capabilities.
- Add email and calendar management.
- Improve speech recognition accuracy.
- Support additional regional languages.
- Add a graphical user interface (GUI).
- Implement advanced personalized memory management.
