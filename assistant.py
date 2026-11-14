import speech_recognition as sr
import pyttsx3
import datetime
import wikipedia
import webbrowser
import pywhatkit
import pyjokes
import os
import time
import requests
import re
import random
import subprocess
from gtts import gTTS
import pygame
from langdetect import detect
from googletrans import Translator
import docx
from pptx import Presentation
from tkinter import Tk
from tkinter.filedialog import askopenfilename
import uuid
import json


# Translator & TTS
translator = Translator()
engine = pyttsx3.init()
engine.setProperty('rate', 150)

# Memory file
memory_file = "assistant_memory.txt"

# Weather API key
WEATHER_API_KEY = "a5ea770e3d42ef45d98a56eaccf0aa98"

# Custom sites
custom_sites = {
    "stack overflow": "https://stackoverflow.com",
    "github": "https://github.com",
    "chatgpt": "https://chat.openai.com"
}

quotes = [
    "Push yourself, because no one else is going to do it for you.",
    "Success doesn’t just find you. You have to go out and get it.",
    "Don’t stop when you’re tired. Stop when you’re done.",
    "The harder you work for something, the greater you’ll feel when you achieve it."
]

def detect_language(text):
    try:
        return detect(text)
    except:
        return 'en'
    
assistant_name_file = "assistant_name.txt"

def get_assistant_name():
    if os.path.exists(assistant_name_file):
        with open(assistant_name_file, 'r') as f:
            return f.read().strip()
    return "Smart Assistant"

def set_assistant_name(name):
    with open(assistant_name_file, 'w') as f:
        f.write(name.strip())


def speak(text):
    print(f"Assistant: {text}")
    engine.say(text)
    engine.runAndWait()

def speak_gtts(text, lang='en'):
    try:
        filename = f"temp_{uuid.uuid4()}.mp3"
        tts = gTTS(text=text, lang=lang)
        tts.save(filename)

        pygame.mixer.init()
        pygame.mixer.music.load(filename)
        pygame.mixer.music.play()
        while pygame.mixer.music.get_busy():
            pygame.time.Clock().tick(10)
        pygame.mixer.quit()
        os.remove(filename)
    except Exception as e:
        print(f"Error using gTTS: {e}")
        speak("Sorry, I couldn't speak that translation.")

def get_meaning(word):
    url = f"https://api.dictionaryapi.dev/api/v2/entries/en/{word}"
    try:
        response = requests.get(url)
        if response.status_code == 200:
            data = response.json()
            meanings = data[0]["meanings"]
            definition = meanings[0]["definitions"][0]["definition"]
            example = meanings[0]["definitions"][0].get("example", None)

            speak(f"The meaning of {word} is: {definition}")
            if example:
                speak(f"For example: {example}")
        else:
            speak(f"Sorry, I couldn't find the meaning of {word}.")
    except Exception as e:
        print(f"Error fetching meaning: {e}")
        speak("Sorry, something went wrong while fetching the meaning.")


def wish_user():
    hour = datetime.datetime.now().hour
    if 0 <= hour < 12:
        speak("Good Morning!")
    elif 12 <= hour < 18:
        speak("Good Afternoon!")
    else:
        speak("Good Evening!")
    speak("Hi, I am your Smart Assistant. How can I help you today?")

def take_voice_command():
    recognizer = sr.Recognizer()
    with sr.Microphone() as source:
        print("Listening...")
        recognizer.pause_threshold = 1
        audio = recognizer.listen(source)
    try:
        print("Recognizing...")
        command = recognizer.recognize_google(audio, language='en-in')
        print(f"You said: {command}")
    except Exception:
        print("Sorry, I didn't catch that.")
        return "none"
    return command.lower()

def take_text_command():
    return input("Type your command: ").lower()

def remember_this(statement):
    with open(memory_file, "a") as file:
        file.write(statement + "\n")
    speak("Okay, I've remembered that.")

def recall_memory():
    if not os.path.exists(memory_file) or os.stat(memory_file).st_size == 0:
        speak("I don't have anything stored yet.")
        return
    with open(memory_file, "r") as file:
        memories = file.readlines()
        speak("Here's what I remember:")
        for m in memories:
            speak(m.strip())

def forget_everything():
    open(memory_file, "w").close()
    speak("Okay, I've forgotten everything.")

def get_weather(city):
    if not city:
        speak("Please tell me the city name.")
        return
    city = city.strip()
    url = f"http://api.openweathermap.org/data/2.5/weather?q={city}&appid={WEATHER_API_KEY}&units=metric"
    response = requests.get(url)
    data = response.json()
    if data.get("cod") != 200:
        speak("Sorry, I couldn't find that city.")
    else:
        weather = data["weather"][0]["description"]
        temp = data["main"]["temp"]
        speak(f"It is currently {temp} degrees Celsius with {weather} in {city}.")

def evaluate_expression(expression):
    try:
        expression = expression.replace('plus', '+').replace('minus', '-')\
                               .replace('into', '*').replace('times', '*')\
                               .replace('divided by', '/')
        result = eval(expression)
        speak(f"The answer is {result}")
    except:
        speak("Sorry, I couldn't calculate that.")

def choose_file():
    Tk().withdraw()
    return askopenfilename()

def read_text_file(path=None):
    if not path:
        path = choose_file()
    try:
        with open(path, "r", encoding="utf-8") as file:
            content = file.read()
            speak(content)
    except Exception as e:
        speak("Sorry, I couldn't read the text file.")
        print(f"Error: {e}")

def read_input_text(mode='text'):
    speak("Please enter or speak the text you want me to read.")
    text = take_voice_command() if mode == "voice" else input("Enter the text (type multiple lines and press Enter twice to end):\n")
    
    # If using text mode, allow multiline entry until double Enter
    if mode == "text":
        lines = []
        while True:
            line = input()
            if line == "":
                break
            lines.append(line)
        text = '\n'.join([text] + lines)

    if text.strip():
        speak(text)
    else:
        speak("You didn't provide any text.")

def list_voices():
    voices = engine.getProperty('voices')
    for idx, voice in enumerate(voices):
        print(f"Voice {idx}: {voice.name} ({voice.gender if hasattr(voice, 'gender') else 'Unknown'})")

def set_voice(gender="female"):
    voices = engine.getProperty('voices')
    selected = None

    for voice in voices:
        if gender == "female" and "zira" in voice.id.lower():
            selected = voice
            break
        elif gender == "male" and "david" in voice.id.lower():
            selected = voice
            break

    if selected:
        engine.setProperty('voice', selected.id)
        speak(f"I will now speak in a {gender} voice.")
    else:
        speak("Sorry, I couldn't find that voice. I'll use the default one.")




def read_word_file(path=None):
    if not path:
        path = choose_file()
    try:
        doc = docx.Document(path)
        text = '\n'.join([para.text for para in doc.paragraphs])
        speak(text)
    except Exception as e:
        speak("Sorry, I couldn't read the Word document.")
        print(f"Error: {e}")

def read_ppt_file(path=None):
    if not path:
        path = choose_file()
    try:
        prs = Presentation(path)
        text_runs = []
        for slide in prs.slides:
            for shape in slide.shapes:
                if hasattr(shape, "text"):
                    text_runs.append(shape.text)
        speak('\n'.join(text_runs))
    except Exception as e:
        speak("Sorry, I couldn't read the presentation.")
        print(f"Error: {e}")

def run_assistant():
    wish_user()
    speak("Please type voice or text to choose your input mode.")
    mode = input("Enter input mode (voice/text): ").strip().lower()
    if mode not in ['voice', 'text']:
        print("Invalid mode. Defaulting to text.")
        mode = 'text'

    while True:
        query = take_voice_command() if mode == "voice" else take_text_command()
        if query in ["none", ""]:
            continue

        query = query.strip().lower()

        if 'wikipedia' in query:
            speak("Searching Wikipedia...")
            topic = query.replace("wikipedia", "").strip()
            try:
                results = wikipedia.summary(topic, sentences=2)
                speak("According to Wikipedia")
                speak(results)
            except:
                speak("Sorry, I couldn't find information on that.")

        elif 'open youtube' in query:
            speak("Opening YouTube")
            webbrowser.open("https://youtube.com")

        elif 'open google' in query:
            speak("Opening Google")
            webbrowser.open("https://google.com")

        elif query == "open notepad":
            speak("Opening Notepad")
            subprocess.Popen(["notepad.exe"])

        elif 'open calculator' in query:
            speak("Opening Calculator")
            os.system("calc")

        elif 'open word' in query:
            speak("Opening Microsoft Word")
            os.startfile("C:\\Program Files\\Microsoft Office\\root\\Office16\\WINWORD.EXE")

        elif 'open excel' in query:
            speak("Opening Microsoft Excel")
            os.startfile("C:\\Program Files\\Microsoft Office\\root\\Office16\\EXCEL.EXE")

        elif 'open downloads' in query:
            speak("Opening Downloads folder")
            os.startfile(os.path.expanduser("~/Downloads"))

        elif 'meaning of' in query:
            word = query.replace("meaning of", "").strip()
            if not word:
                speak("Please tell me the word you'd like me to explain.")
                word = take_voice_command() if mode == "voice" else take_text_command()
            get_meaning(word)


        elif "translate" in query:
            speak("What would you like to translate?")
            phrase = take_voice_command() if mode == "voice" else take_text_command()
            if phrase:
                lang = detect_language(phrase)
                dest_lang = 'en' if lang != 'en' else 'ta'
                try:
                    result = translator.translate(phrase, dest=dest_lang)
                    speak(f"Translation in {dest_lang}:")
                    speak_gtts(result.text, lang=dest_lang)
                except Exception as e:
                    print(f"Translation error: {e}")
                    speak("Sorry, I couldn't translate that.")

        elif "change voice to female" in query:
                set_voice("female")

        elif "change voice to male" in query:
                set_voice("male")


        elif 'set timer' in query:
            speak("For how many seconds should I set the timer?")
            time_input = take_voice_command() if mode == "voice" else take_text_command()
            numbers = re.findall(r'\d+', time_input)
            if numbers:
                seconds = int(numbers[0])
                speak(f"Timer set for {seconds} seconds.")
                time.sleep(seconds)
                speak("Time's up!")
            else:
                speak("I couldn't understand the time duration.")

        elif query.startswith("play "):
            song = query.replace("play", "", 1).strip()
            speak(f"Playing {song}")
            pywhatkit.playonyt(song)

        elif 'time' in query:
            now = datetime.datetime.now().strftime("%I:%M %p")
            speak(f"The time is {now}")

        elif 'date' in query:
            today = datetime.datetime.now().strftime("%B %d, %Y")
            speak(f"Today's date is {today}")

        elif 'joke' in query:
            speak(pyjokes.get_joke())

        elif 'remember that' in query:
            statement = query.replace("remember that", "").strip()
            remember_this(statement)

        elif 'what do you remember' in query or 'recall memory' in query:
            recall_memory()

        elif 'forget everything' in query:
            forget_everything()

        elif 'thank you' in query or 'thanks' in query:
            speak(random.choice([
                "You're welcome!",
                "No problem at all!",
                "Anytime!",
                "Glad to help!",
                "Always here for you!"
            ]))

        elif 'sorry' in query:
            speak(random.choice([
                "That's alright, no worries!",
                "It's okay, we all make mistakes.",
                "No need to apologize!",
                "You're good, don't worry about it."
            ]))

        elif "i'm sad" in query or "i am sad" in query:
                speak(random.choice([
                    "I'm here for you. Things will get better.",
                    "Sending you a virtual hug.",
                    "It's okay to feel sad sometimes. Take a deep breath.",
                    "You're not alone. I'm always here to listen."
                ]))

        elif "i'm tired" in query or "i am tired" in query:
            speak(random.choice([
                "You've been working hard. Maybe it's time for a break.",
                "Rest is important too. You deserve it.",
                "Close your eyes for a moment and breathe. You're doing great.",
            ]))

        elif "i'm happy" in query or "i am happy" in query:
            speak(random.choice([
                "That's wonderful to hear!",
                "Yay! I'm happy for you!",
                "Keep smiling, it suits you!",
            ]))

        elif "i'm angry" in query or "i am angry" in query:
            speak(random.choice([
                "It's okay to feel angry sometimes. Just try not to let it control you.",
                "Take a deep breath. I'm here if you want to vent.",
                "Let’s try to calm down together. Deep breaths help.",
            ]))

        elif 'what is your name' in query or "what's your name" in query:
                speak(f"My name is {get_assistant_name()}. You can give me a new name if you want.")

        elif 'call you' in query:
                new_name = query.split("call you")[-1].strip()
                if new_name:
                    set_assistant_name(new_name)
                    speak(f"Okay, from now on you can call me {new_name}.")



        elif 'weather' in query:
            city_match = re.search(r'weather in (.+)', query)
            if city_match:
                get_weather(city_match.group(1))
            else:
                speak("Please tell me the city name.")

        elif 'quote' in query:
            speak(random.choice(quotes))

        elif 'calculate' in query:
            expression = query.replace("calculate", "").strip()
            evaluate_expression(expression)

        elif any(site in query for site in custom_sites):
            for site in custom_sites:
                if site in query:
                    speak(f"Opening {site}")
                    webbrowser.open(custom_sites[site])
                    break

        elif 'read this' in query or 'read input' in query:
            read_input_text(mode)

        elif 'read text' in query:
            read_text_file()

        elif 'read word' in query:
            read_word_file()

        elif 'read ppt' in query or 'read presentation' in query:
            read_ppt_file()

        elif 'stop' in query or 'bye' in query:
            speak("Goodbye! Have a great day!")
            break

        else:
            speak("Let me search that for you.")
            pywhatkit.search(query)

list_voices()
# Run the assistant
run_assistant()
