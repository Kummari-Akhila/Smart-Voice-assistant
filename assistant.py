import speech_recognition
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
import docx
from pptx import Presentation
from tkinter import Tk, Frame, Label, Button, Text, Scrollbar, Entry, StringVar, OptionMenu, messagebox
from tkinter.filedialog import askopenfilename
from tkinter import simpledialog  # ADD THIS IMPORT
import uuid
import json
import threading
import openai

# Translator & TTS Initialization
engine = pyttsx3.init()
engine.setProperty('rate', 150)

# File paths and API keys
memory_file = "assistant_memory.txt"
assistant_name_file = "assistant_name.txt"
WEATHER_API_KEY = "WEATHER_API_KEY"
OPENAI_API_KEY = "OPENAI_API_KEY"  # Replace with your actual API key

# Set OpenAI API key
openai.api_key = OPENAI_API_KEY

# Custom shortcut sites
custom_sites = {
    "stack overflow": "https://stackoverflow.com",
    "github": "https://github.com",
    "chatgpt": "https://chat.openai.com"
}

quotes = [
    "Push yourself, because no one else is going to do it for you.",
    "Success doesn't just find you. You have to go out and get it.",
    "Don't stop when you're tired. Stop when you're done.",
    "The harder you work for something, the greater you'll feel when you achieve it."
]

class VoiceAssistantGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Smart Voice Assistant")
        self.root.geometry("900x700")
        self.root.configure(bg='#2C3E50')
        
        # Variables
        self.mode = StringVar(value="text")
        self.is_listening = False
        self.assistant_thinking = False
        
        self.setup_gui()
        self.wish_user()
        
    def setup_gui(self):
        # Header
        header_frame = Frame(self.root, bg='#34495E', height=80)
        header_frame.pack(fill='x', padx=10, pady=10)
        header_frame.pack_propagate(False)
        
        title_label = Label(header_frame, text="Smart Voice Assistant", 
                          font=('Arial', 20, 'bold'), fg='white', bg='#34495E')
        title_label.pack(pady=20)
        
        # Main content area
        main_frame = Frame(self.root, bg='#2C3E50')
        main_frame.pack(fill='both', expand=True, padx=10, pady=5)
        
        # Chat display area
        chat_frame = Frame(main_frame, bg='#34495E')
        chat_frame.pack(fill='both', expand=True, pady=(0, 10))
        
        # Create text widget and scrollbar
        self.chat_display = Text(chat_frame, wrap='word', font=('Arial', 11), 
                                bg='#1C2833', fg='white', state='disabled',
                                relief='flat', padx=15, pady=15)
        
        scrollbar = Scrollbar(chat_frame, command=self.chat_display.yview)
        self.chat_display.configure(yscrollcommand=scrollbar.set)
        
        # Pack chat display and scrollbar
        self.chat_display.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        # Configure tags for different message types
        self.chat_display.tag_configure("user", foreground="#85C1E9", font=('Arial', 11, 'bold'))
        self.chat_display.tag_configure("user_msg", foreground="white", font=('Arial', 11))
        self.chat_display.tag_configure("assistant", foreground="#F7DC6F", font=('Arial', 11, 'bold'))
        self.chat_display.tag_configure("assistant_msg", foreground="white", font=('Arial', 11))
        self.chat_display.tag_configure("system", foreground="#82E0AA", font=('Arial', 10, 'italic'))
        
        # Input area
        input_frame = Frame(main_frame, bg='#2C3E50', height=50)
        input_frame.pack(fill='x', pady=10)
        input_frame.pack_propagate(False)
        
        # Input entry field
        self.input_entry = Entry(input_frame, font=('Arial', 12), bg='#34495E', 
                                fg='white', insertbackground='white', relief='flat')
        self.input_entry.pack(side='left', fill='both', expand=True, padx=(0, 10))
        self.input_entry.bind('<Return>', self.process_text_command)
        self.input_entry.focus_set()
        
        # Send button
        send_btn = Button(input_frame, text="Send", command=self.process_text_command,
                         font=('Arial', 11, 'bold'), bg='#27AE60', fg='white',
                         relief='flat', padx=20, cursor='hand2')
        send_btn.pack(side='right')
        
        # Control buttons frame
        controls_frame = Frame(main_frame, bg='#2C3E50')
        controls_frame.pack(fill='x', pady=10)
        
        # Left side - Mode selection
        left_frame = Frame(controls_frame, bg='#2C3E50')
        left_frame.pack(side='left')
        
        Label(left_frame, text="Input Mode:", font=('Arial', 10, 'bold'), 
              fg='white', bg='#2C3E50').pack(side='left', padx=(0, 10))
        
        mode_menu = OptionMenu(left_frame, self.mode, "text", "voice")
        mode_menu.config(font=('Arial', 10), bg='#3498DB', fg='white', relief='flat')
        mode_menu.pack(side='left')
        
        # Right side - Action buttons
        right_frame = Frame(controls_frame, bg='#2C3E50')
        right_frame.pack(side='right')
        
        self.voice_btn = Button(right_frame, text="🎤 Start Listening", 
                               command=self.toggle_listening,
                               font=('Arial', 10, 'bold'), bg='#E74C3C', fg='white',
                               relief='flat', padx=15, cursor='hand2')
        self.voice_btn.pack(side='left', padx=5)
        
        Button(right_frame, text="Clear Chat", command=self.clear_chat,
               font=('Arial', 10), bg='#95A5A6', fg='white',
               relief='flat', padx=15, cursor='hand2').pack(side='left', padx=5)
        
        Button(right_frame, text="Exit", command=self.exit_app,
               font=('Arial', 10), bg='#E74C3C', fg='white',
               relief='flat', padx=15, cursor='hand2').pack(side='left', padx=5)
        
        # Quick actions frame
        quick_frame = Frame(main_frame, bg='#2C3E50')
        quick_frame.pack(fill='x', pady=15)
        
        quick_actions = [
            ("🌐 YouTube", self.open_youtube),
            ("🔍 Google", self.open_google),
            ("⏰ Time", self.show_time),
            ("📅 Date", self.show_date),
            ("😄 Joke", self.tell_joke),
            ("🌤️ Weather", self.ask_weather),
            ("📝 Read File", self.read_text_file_gui),
            ("🤖 ChatGPT", self.ask_chatgpt_direct),
            ("🎵 Play Music", self.play_music),
            ("📚 Wikipedia", self.search_wikipedia)
        ]
        
        # Create two rows of quick action buttons
        row1_frame = Frame(quick_frame, bg='#2C3E50')
        row1_frame.pack(pady=5)
        row2_frame = Frame(quick_frame, bg='#2C3E50')
        row2_frame.pack(pady=5)
        
        for i, (text, command) in enumerate(quick_actions):
            if i < 5:  # First row
                parent = row1_frame
            else:  # Second row
                parent = row2_frame
                
            btn = Button(parent, text=text, command=command,
                        font=('Arial', 9), bg='#2980B9', fg='white',
                        relief='flat', padx=12, pady=6, cursor='hand2')
            btn.pack(side='left', padx=5)
    
    def add_to_chat(self, sender, message):
        self.chat_display.config(state='normal')
        
        if sender == "You":
            prefix = "You: "
            tag_prefix = "user"
        elif sender == "System":
            prefix = "System: "
            tag_prefix = "system"
        else:
            prefix = f"{get_assistant_name()}: "
            tag_prefix = "assistant"
        
        # Insert message with proper formatting
        self.chat_display.insert('end', prefix, tag_prefix)
        self.chat_display.insert('end', message + '\n\n', tag_prefix + "_msg")
        
        self.chat_display.config(state='disabled')
        self.chat_display.see('end')
    
    def clear_chat(self):
        self.chat_display.config(state='normal')
        self.chat_display.delete('1.0', 'end')
        self.chat_display.config(state='disabled')
        self.add_to_chat("System", "Chat cleared. How can I help you?")
    
    def exit_app(self):
        if messagebox.askokcancel("Exit", "Are you sure you want to exit?"):
            self.root.destroy()
    
    def wish_user(self):
        hour = datetime.datetime.now().hour
        if hour < 12:
            greeting = "Good Morning!"
        elif hour < 18:
            greeting = "Good Afternoon!"
        else:
            greeting = "Good Evening!"
        
        welcome_msg = f"{greeting} Hi, I am your {get_assistant_name()}. How can I help you today?"
        self.add_to_chat("Assistant", welcome_msg)
        self.speak(welcome_msg)
    
    def process_text_command(self, event=None):
        command = self.input_entry.get().strip()
        if command:
            self.input_entry.delete(0, 'end')
            self.add_to_chat("You", command)
            threading.Thread(target=self.process_command, args=(command,), daemon=True).start()
    
    def toggle_listening(self):
        if not self.is_listening:
            self.is_listening = True
            self.voice_btn.config(text="🔴 Stop Listening", bg='#C0392B')
            threading.Thread(target=self.listen_voice_command, daemon=True).start()
        else:
            self.is_listening = False
            self.voice_btn.config(text="🎤 Start Listening", bg='#E74C3C')
    
    def listen_voice_command(self):
        recognizer = speech_recognition.Recognizer()
        with speech_recognition.Microphone() as source:
            self.add_to_chat("System", "Listening...")
            recognizer.pause_threshold = 1
            recognizer.adjust_for_ambient_noise(source)
            try:
                audio = recognizer.listen(source, timeout=10)
                command = recognizer.recognize_google(audio, language='en-in')
                self.add_to_chat("You", command)
                self.process_command(command)
            except speech_recognition.WaitTimeoutError:
                self.add_to_chat("System", "Listening timeout. No speech detected.")
            except speech_recognition.UnknownValueError:
                self.add_to_chat("System", "Sorry, I didn't catch that. Please try again.")
            except Exception as e:
                self.add_to_chat("System", f"Error: {str(e)}")
        
        self.is_listening = False
        self.voice_btn.config(text="🎤 Start Listening", bg='#E74C3C')
    
    def ask_chatgpt(self, question):
        """Get response from ChatGPT API"""
        try:
            # For openai >= 1.0.0
            from openai import OpenAI
            client = OpenAI(api_key=OPENAI_API_KEY)
            
            response = client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are a helpful assistant that provides concise and accurate answers."},
                    {"role": "user", "content": question}
                ],
                max_tokens=500,
                temperature=0.7
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            return f"Sorry, I couldn't connect to ChatGPT. Error: {str(e)}"
    
    def process_command(self, query):
        self.assistant_thinking = True
        try:
            query = query.strip().lower()
            
            # Handle mode switching
            if 'change mode to text' in query:
                self.mode.set("text")
                response = "Switched to text mode. You can now type your commands."
                self.add_to_chat("Assistant", response)
                self.speak(response)
                return
            elif 'change mode to voice' in query:
                self.mode.set("voice")
                response = "Switched to voice mode. Click the microphone button to speak."
                self.add_to_chat("Assistant", response)
                self.speak(response)
                return
            
            # ChatGPT integration for general questions
            if any(keyword in query for keyword in ['what is', 'how to', 'explain', 'why', 'tell me about', 'who is', 'can you', '?']):
                self.add_to_chat("System", "Thinking...")
                response = self.ask_chatgpt(query)
                self.add_to_chat("Assistant", response)
                self.speak(response)
                return
            
            elif 'wikipedia' in query:
                self.add_to_chat("System", "Searching Wikipedia...")
                topic = query.replace("wikipedia", "").strip()
                if not topic:
                    response = "Please specify what you want to search on Wikipedia."
                else:
                    try:
                        results = wikipedia.summary(topic, sentences=2)
                        response = f"According to Wikipedia: {results}"
                    except:
                        response = "Sorry, I couldn't find information on that topic."
                self.add_to_chat("Assistant", response)
                self.speak(response)
            
            elif 'open youtube' in query:
                self.add_to_chat("Assistant", "Opening YouTube")
                self.speak("Opening YouTube")
                webbrowser.open("https://youtube.com")
            
            elif 'open google' in query:
                self.add_to_chat("Assistant", "Opening Google")
                self.speak("Opening Google")
                webbrowser.open("https://google.com")
            
            elif 'time' in query:
                now = datetime.datetime.now().strftime("%I:%M %p")
                response = f"The current time is {now}"
                self.add_to_chat("Assistant", response)
                self.speak(response)
            
            elif 'date' in query:
                today = datetime.datetime.now().strftime("%B %d, %Y")
                response = f"Today's date is {today}"
                self.add_to_chat("Assistant", response)
                self.speak(response)
            
            elif 'joke' in query:
                joke = pyjokes.get_joke()
                self.add_to_chat("Assistant", joke)
                self.speak(joke)
            
            elif 'weather' in query:
                city_match = re.search(r'weather in (.+)', query)
                if city_match:
                    city = city_match.group(1)
                    self.get_weather_gui(city)
                else:
                    # FIXED: Use simpledialog instead of messagebox for askstring
                    city = simpledialog.askstring("Weather", "Enter city name:", parent=self.root)
                    if city:
                        self.add_to_chat("You", f"weather in {city}")
                        self.get_weather_gui(city)
                    else:
                        response = "Please specify a city name for weather information."
                        self.add_to_chat("Assistant", response)
                        self.speak(response)
            
            elif 'meaning of' in query:
                word = query.replace("meaning of", "").strip()
                if word:
                    self.get_meaning_gui(word)
                else:
                    response = "Please specify which word you want me to define."
                    self.add_to_chat("Assistant", response)
                    self.speak(response)
            
            elif 'calculate' in query:
                expression = query.replace("calculate", "").strip()
                if expression:
                    self.evaluate_expression_gui(expression)
                else:
                    response = "Please provide a mathematical expression to calculate."
                    self.add_to_chat("Assistant", response)
                    self.speak(response)
            
            elif 'play' in query and 'youtube' not in query:
                song = query.replace("play", "").strip()
                if song:
                    self.add_to_chat("Assistant", f"Playing {song} on YouTube")
                    self.speak(f"Playing {song}")
                    pywhatkit.playonyt(song)
                else:
                    response = "Please specify what you want to play."
                    self.add_to_chat("Assistant", response)
                    self.speak(response)
            
            elif 'stop' in query or 'bye' in query or 'exit' in query:
                response = "Goodbye! Have a great day!"
                self.add_to_chat("Assistant", response)
                self.speak(response)
                self.root.after(2000, self.root.destroy)
            
            else:
                # Use ChatGPT for any other general questions
                self.add_to_chat("System", "Thinking...")
                response = self.ask_chatgpt(query)
                self.add_to_chat("Assistant", response)
                self.speak(response)
                
        except Exception as e:
            error_msg = f"Error processing command: {str(e)}"
            self.add_to_chat("System", error_msg)
            print(f"Error: {e}")
        
        self.assistant_thinking = False
    
    def speak(self, text):
        print(f"Assistant: {text}")
        try:
            engine.say(text)
            engine.runAndWait()
        except Exception as e:
            print(f"Speech error: {e}")
    
    # Quick action methods - FIXED: All using simpledialog.askstring
    def open_youtube(self):
        self.add_to_chat("You", "open youtube")
        self.process_command("open youtube")
    
    def open_google(self):
        self.add_to_chat("You", "open google")
        self.process_command("open google")
    
    def show_time(self):
        self.add_to_chat("You", "what time is it")
        self.process_command("time")
    
    def show_date(self):
        self.add_to_chat("You", "what is today's date")
        self.process_command("date")
    
    def tell_joke(self):
        self.add_to_chat("You", "tell me a joke")
        self.process_command("joke")
    
    def play_music(self):
        # FIXED: Use simpledialog.askstring
        song = simpledialog.askstring("Play Music", "What song would you like to play?", parent=self.root)
        if song:
            self.add_to_chat("You", f"play {song}")
            self.process_command(f"play {song}")
    
    def search_wikipedia(self):
        # FIXED: Use simpledialog.askstring
        topic = simpledialog.askstring("Wikipedia Search", "What would you like to search on Wikipedia?", parent=self.root)
        if topic:
            self.add_to_chat("You", f"wikipedia {topic}")
            self.process_command(f"wikipedia {topic}")
    
    def ask_weather(self):
        # FIXED: Use simpledialog.askstring
        city = simpledialog.askstring("Weather", "Enter city name:", parent=self.root)
        if city:
            self.add_to_chat("You", f"weather in {city}")
            self.process_command(f"weather in {city}")
    
    def ask_chatgpt_direct(self):
        # FIXED: Use simpledialog.askstring
        question = simpledialog.askstring("ChatGPT", "Ask me anything:", parent=self.root)
        if question:
            self.add_to_chat("You", question)
            threading.Thread(target=self.process_command, args=(question,), daemon=True).start()
    
    def read_text_file_gui(self):
        file_path = askopenfilename(title="Select a text file to read", 
                                   filetypes=[("Text files", "*.txt"), ("All files", "*.*")])
        if file_path:
            self.add_to_chat("You", f"read text file {os.path.basename(file_path)}")
            threading.Thread(target=self.read_text_file, args=(file_path,), daemon=True).start()

    # GUI versions of your existing functions
    def get_weather_gui(self, city):
        try:
            url = f"http://api.openweathermap.org/data/2.5/weather?q={city}&appid={WEATHER_API_KEY}&units=metric"
            response = requests.get(url)
            data = response.json()
            if data.get("cod") != 200:
                response_text = "Sorry, I couldn't find that city. Please check the spelling."
            else:
                weather = data["weather"][0]["description"]
                temp = data["main"]["temp"]
                response_text = f"It is currently {temp}°C with {weather} in {city.title()}."
            
            self.add_to_chat("Assistant", response_text)
            self.speak(response_text)
        except Exception as e:
            error_msg = "Sorry, I couldn't fetch the weather information. Please check your internet connection."
            self.add_to_chat("Assistant", error_msg)
            self.speak(error_msg)

    def get_meaning_gui(self, word):
        try:
            url = f"https://api.dictionaryapi.dev/api/v2/entries/en/{word}"
            response = requests.get(url)
            if response.status_code == 200:
                data = response.json()
                meanings = data[0]["meanings"]
                definition = meanings[0]["definitions"][0]["definition"]
                example = meanings[0]["definitions"][0].get("example", None)
                
                response_text = f"The meaning of '{word}' is: {definition}"
                if example:
                    response_text += f"\nExample: {example}"
                
                self.add_to_chat("Assistant", response_text)
                self.speak(f"The meaning of {word} is: {definition}")
            else:
                response_text = f"Sorry, I couldn't find the meaning of '{word}'."
                self.add_to_chat("Assistant", response_text)
                self.speak(response_text)
        except Exception as e:
            error_msg = "Sorry, something went wrong while fetching the meaning."
            self.add_to_chat("Assistant", error_msg)
            self.speak(error_msg)

    def evaluate_expression_gui(self, expression):
        try:
            expression = (expression.replace('plus', '+').replace('minus', '-')
                          .replace('into', '*').replace('times', '*')
                          .replace('divided by', '/').replace('divide', '/'))
            result = eval(expression)
            response_text = f"The answer is {result}"
            self.add_to_chat("Assistant", response_text)
            self.speak(response_text)
        except Exception:
            response_text = "Sorry, I couldn't calculate that. Please check your expression."
            self.add_to_chat("Assistant", response_text)
            self.speak(response_text)

    def read_text_file(self, path):
        try:
            with open(path, "r", encoding="utf-8") as file:
                content = file.read()
                # Limit the content to avoid overwhelming the TTS
                if len(content) > 1000:
                    content = content[:1000] + "... [content truncated]"
                self.add_to_chat("Assistant", f"Reading file content:\n{content}")
                self.speak("Here's the content of the file:")
                # Speak in chunks to avoid long pauses
                words = content.split()
                for i in range(0, len(words), 20):
                    chunk = ' '.join(words[i:i+20])
                    self.speak(chunk)
        except Exception as e:
            error_msg = "Sorry, I couldn't read the text file."
            self.add_to_chat("Assistant", error_msg)
            self.speak(error_msg)

# Your existing helper functions
def get_assistant_name():
    if os.path.exists(assistant_name_file):
        with open(assistant_name_file, 'r') as f:
            return f.read().strip()
    return "Smart Assistant"

def set_assistant_name(name):
    with open(assistant_name_file, 'w') as f:
        f.write(name.strip())

def run_assistant():
    # Create and run the GUI
    root = Tk()
    app = VoiceAssistantGUI(root)
    root.mainloop()

if __name__ == "__main__":
    run_assistant()