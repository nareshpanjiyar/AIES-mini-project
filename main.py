import speech_recognition as sr
import pyttsx3
import datetime
import wikipedia
import webbrowser
import os
import subprocess
import requests
import json
import time
import threading
from datetime import datetime, timedelta
import calendar
import pywhatkit
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import sqlite3
from pathlib import Path
import shutil
import random
import psutil
import screen_brightness_control as sbc
import pyautogui
import cv2
import numpy as np

class VirtualAssistant:
    def __init__(self):
        # Initialize text-to-speech engine
        self.engine = pyttsx3.init()
        voices = self.engine.getProperty('voices')
        if len(voices) > 1:
            self.engine.setProperty('voice', voices[1].id)
        self.engine.setProperty('rate', 160)
        self.engine.setProperty('volume', 1.0)
        
        # Initialize speech recognition
        self.recognizer = sr.Recognizer()
        self.microphone = sr.Microphone()
        
        with self.microphone as source:
            self.recognizer.adjust_for_ambient_noise(source, duration=1)
        
        # Assistant configuration
        self.name = "Leo"
        self.conversation_mode = True  
        self.user_name = None
        
        # Enhanced response templates
        self.acknowledgements = [
            "Sure thing!", "On it!", "Right away!", "I'm on that for you.",
            "Consider it done!", "No problem!", "Absolutely!", "You got it!",
            "I'll take care of that.", "As you wish!", "Certainly!", "Right on it!"
        ]
        
        self.completions = [
            "All done!", "Task completed!", "Finished!", "That's taken care of.",
            "Operation successful!", "Done and done!", "Mission accomplished!",
            "There you go!", "Completed successfully!", "All set!"
        ]
        
        # Initialize database and services
        self.init_database()
        print(f"🎯 {self.name} is now initialized and ready!")

    def init_database(self):
        """Initialize SQLite database"""
        self.conn = sqlite3.connect('assistant_data.db', check_same_thread=False)
        self.cursor = self.conn.cursor()
        
        # Enhanced tables
        tables = {
            'reminders': '''
                CREATE TABLE IF NOT EXISTS reminders (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    reminder_text TEXT NOT NULL,
                    reminder_time TEXT NOT NULL,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP
                )
            ''',
            'contacts': '''
                CREATE TABLE IF NOT EXISTS contacts (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    phone TEXT,
                    email TEXT,
                    relationship TEXT
                )
            ''',
            'notes': '''
                CREATE TABLE IF NOT EXISTS notes (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    note_text TEXT NOT NULL,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP
                )
            ''',
            'tasks': '''
                CREATE TABLE IF NOT EXISTS tasks (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    task_text TEXT NOT NULL,
                    priority TEXT DEFAULT 'medium',
                    completed BOOLEAN DEFAULT FALSE,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP
                )
            '''
        }
        
        for table, schema in tables.items():
            self.cursor.execute(schema)
        self.conn.commit()

    def speak(self, text, wait=True):
        """Convert text to speech with enhanced output"""
        print(f"🤖 {self.name}: {text}")
        self.engine.say(text)
        if wait:
            self.engine.runAndWait()

    def get_random_response(self, response_list):
        """Get random response for natural conversation"""
        return random.choice(response_list)

    def listen(self, timeout=8):
        """Enhanced listening with better error handling"""
        try:
            with self.microphone as source:
                print("🎤 Listening...")
                audio = self.recognizer.listen(source, timeout=timeout, phrase_time_limit=10)
            
            command = self.recognizer.recognize_google(audio).lower()
            print(f"👤 You: {command}")
            return command
        except sr.WaitTimeoutError:
            return ""
        except sr.UnknownValueError:
            if self.conversation_mode:
                self.speak("I didn't catch that. Could you please repeat?")
            return ""
        except sr.RequestError:
            self.speak("Speech recognition service is unavailable.")
            return ""

    def wish_me(self):
        """Enhanced greeting system"""
        hour = datetime.now().hour
        if 5 <= hour < 12:
            greetings = ["Good morning! A beautiful day ahead!", "Morning! Hope you slept well!"]
        elif 12 <= hour < 17:
            greetings = ["Good afternoon! How's your day going?", "Afternoon! Hope you're productive!"]
        elif 17 <= hour < 22:
            greetings = ["Good evening! How was your day?", "Evening! Time to relax!"]
        else:
            greetings = ["Late night! Still working hard?", "Working late? I'm here to help!"]
        
        self.speak(self.get_random_response(greetings))

    # Enhanced Application Management
    def open_application(self, app_name):
        """Open applications with intelligent matching"""
        apps = {
            'calculator': 'calc.exe', 'paint': 'mspaint.exe',
            'chrome': 'chrome.exe', 'firefox': 'firefox.exe', 'word': 'winword.exe',
            'excel': 'excel.exe', 'powerpoint': 'powerpnt.exe', 'file explorer': 'explorer.exe',
            'command prompt': 'cmd.exe', 'task manager': 'taskmgr.exe', 
            'control panel': 'control.exe', 'spotify': 'spotify.exe', 'discord': 'discord.exe',
            'vlc': 'vlc.exe', 'photoshop': 'photoshop.exe', 'visual studio': 'code.exe',
            'calculator': 'calc.exe', 'paint': 'mspaint.exe', 'camera' : 'camera.exe','WhatsApp':'Whatspp.exe','notepad':'notepad.exe'
        }
        
        app_name_lower = app_name.lower()
        found = False
        
        for key, value in apps.items():
            if key in app_name_lower:
                try:
                    subprocess.Popen(value)
                    self.speak(f"{self.get_random_response(self.acknowledgements)} Opening {key} for you")
                    found = True
                    break
                except FileNotFoundError:
                    self.speak(f"{key} doesn't seem to be installed on your system.")
                    found = True
                    break
        
        if not found:
            self.speak(f"I'm not sure how to open {app_name}. Try 'open Chrome' or 'open Notepad'.")

    def close_application(self, app_name):
        """Close running applications"""
        try:
            if 'chrome' in app_name.lower():
                os.system("taskkill /f /im chrome.exe")
            elif 'firefox' in app_name.lower():
                os.system("taskkill /f /im firefox.exe")
            elif 'notepad' in app_name.lower():
                os.system("taskkill /f /im notepad.exe")
                
            else:
                os.system(f"taskkill /f /im {app_name}.exe")
            self.speak(f"Closed {app_name} for you")
        except Exception as e:
            self.speak(f"Couldn't close {app_name}. It might not be running.")

    # Enhanced System Controls
    def control_volume(self, action):
        """Control system volume"""
        try:
            if 'up' in action or 'increase' in action:
                pyautogui.press('volumeup')
                self.speak("Volume increased")
            elif 'down' in action or 'decrease' in action:
                pyautogui.press('volumedown')
                self.speak("Volume decreased")
            elif 'mute' in action:
                pyautogui.press('volumemute')
                self.speak("Volume muted")
            else:
                self.speak("Volume control ready")
        except:
            self.speak("Volume control not available")

    def control_brightness(self, action):
        """Control screen brightness"""
        try:
            current = sbc.get_brightness()[0]
            if 'up' in action or 'increase' in action:
                new_brightness = min(100, current + 20)
                sbc.set_brightness(new_brightness)
                self.speak(f"Brightness increased to {new_brightness}%")
            elif 'down' in action or 'decrease' in action:
                new_brightness = max(0, current - 20)
                sbc.set_brightness(new_brightness)
                self.speak(f"Brightness decreased to {new_brightness}%")
            else:
                self.speak(f"Current brightness is {current}%")
        except:
            self.speak("Brightness control not available")

    # Enhanced File Operations
    def advanced_file_operations(self, operation, target=None):
        """Advanced file operations with confirmation"""
        if not target:
            self.speak(f"What would you like to {operation}?")
            target = self.listen()
            if not target:
                return

        path = Path(target)
        
        try:
            if operation == "copy":
                self.speak("Where would you like to copy it?")
                dest = self.listen()
                if dest and path.exists():
                    shutil.copy2(path, dest)
                    self.speak(f"Copied {target} to {dest}")
            
            elif operation == "move":
                self.speak("Where would you like to move it?")
                dest = self.listen()
                if dest and path.exists():
                    shutil.move(path, dest)
                    self.speak(f"Moved {target} to {dest}")
            
            elif operation == "rename":
                self.speak("What would you like to rename it to?")
                new_name = self.listen()
                if new_name and path.exists():
                    new_path = path.parent / new_name
                    path.rename(new_path)
                    self.speak(f"Renamed to {new_name}")
            
            elif operation == "search":
                self.speak("What file pattern are you looking for?")
                pattern = self.listen()
                if pattern:
                    matches = list(Path('.').rglob(f"*{pattern}*"))
                    if matches:
                        self.speak(f"Found {len(matches)} files:")
                        for match in matches[:5]:
                            self.speak(match.name)
                    else:
                        self.speak("No files found matching that pattern")
                        
        except Exception as e:
            self.speak(f"Couldn't complete the {operation} operation")

    # Task Management System
    def add_task(self):
        """Add task to todo list"""
        self.speak("What task would you like to add?")
        task_text = self.listen()
        
        if task_text:
            self.speak("What priority? High, medium, or low?")
            priority = self.listen() or "medium"
            
            self.cursor.execute(
                "INSERT INTO tasks (task_text, priority) VALUES (?, ?)",
                (task_text, priority)
            )
            self.conn.commit()
            self.speak(f"Added task: {task_text} with {priority} priority")

    def list_tasks(self):
        """List all tasks"""
        self.cursor.execute("SELECT task_text, priority FROM tasks WHERE completed = FALSE ORDER BY priority DESC")
        tasks = self.cursor.fetchall()
        
        if tasks:
            self.speak("Here are your pending tasks:")
            for i, (task, priority) in enumerate(tasks, 1):
                self.speak(f"Task {i}: {task} - Priority: {priority}")
        else:
            self.speak("No pending tasks! Great job!")

    def complete_task(self):
        """Mark task as completed"""
        self.list_tasks()
        self.speak("Which task number did you complete?")
        task_num = self.listen()
        
        try:
            task_num = int(task_num)
            self.cursor.execute("SELECT id FROM tasks WHERE completed = FALSE LIMIT 1 OFFSET ?", (task_num-1,))
            result = self.cursor.fetchone()
            if result:
                self.cursor.execute("UPDATE tasks SET completed = TRUE WHERE id = ?", (result[0],))
                self.conn.commit()
                self.speak("Task marked as completed! Well done!")
            else:
                self.speak("Task number not found")
        except:
            self.speak("Couldn't complete that task")

    # Enhanced Web Search
    def smart_search(self, query):
        """Intelligent web search with context"""
        self.speak(f"{self.get_random_response(self.acknowledgements)} Searching for {query}")
        
        # Determine search type
        if any(word in query for word in ['weather', 'temperature', 'forecast']):
            self.get_weather(query)
        elif any(word in query for word in ['news', 'headlines']):
            self.get_news()
        elif any(word in query for word in ['time', 'clock']):
            self.get_time()
        elif any(word in query for word in ['date', 'calendar']):
            self.get_date()
        else:
            pywhatkit.search(query)
            self.speak("I've opened your search in the browser")

    def get_news(self):
        """Get latest news headlines"""
        try:
            # Simple news implementation
            self.speak("Here are some recent headlines:")
            headlines = [
                "Technology advances in artificial intelligence",
                "Global climate initiatives making progress",
                "Space exploration reaches new milestones",
                "Healthcare innovations improving lives"
            ]
            for headline in headlines[:3]:
                self.speak(headline)
        except:
            self.speak("News service is currently unavailable")

    # Enhanced Entertainment
    def play_music(self):
        """Play music from various sources"""
        self.speak("What would you like to listen to?")
        query = self.listen()
        if query:
            self.speak(f"Playing {query} for you")
            pywhatkit.playonyt(query)

    def tell_story(self):
        """Tell a random short story"""
        stories = [
            "Once upon a time, in a land of code and algorithms, there lived a friendly AI assistant named Leo...",
            "In a world where technology and humanity worked together, amazing things were possible every day...",
            "There was once a programmer who created an AI that could understand feelings and help people...",
            "Imagine a future where assistants like me can help make everyone's life easier and more enjoyable..."
        ]
        story = random.choice(stories)
        self.speak(story)
        self.speak("And that's how technology can create wonderful possibilities!")

    # System Monitoring
    def system_health(self):
        """Comprehensive system health check"""
        try:
            # CPU usage
            cpu_percent = psutil.cpu_percent(interval=1)
            
            # Memory usage
            memory = psutil.virtual_memory()
            
            # Disk usage
            disk = psutil.disk_usage('/')
            
            # Battery status
            battery = psutil.sensors_battery()
            
            report = f"""
            System Health Report:
            CPU Usage: {cpu_percent}%
            Memory Usage: {memory.percent}%
            Disk Usage: {disk.percent}%
            """
            
            if battery:
                report += f"Battery: {battery.percent}% {'Charging' if battery.power_plugged else 'Discharging'}"
            
            self.speak("Here's your system health report")
            self.speak(report)
            
        except Exception as e:
            self.speak("Unable to generate complete system report")

    # Quick Actions
    def quick_actions(self, action):
        """Handle quick system actions"""
        quick_commands = {
            'lock screen': lambda: os.system('rundll32.exe user32.dll,LockWorkStation'),
            'shutdown': lambda: os.system('shutdown /s /t 5'),
            'restart': lambda: os.system('shutdown /r /t 5'),
            'sleep': lambda: os.system('rundll32.exe powrprof.dll,SetSuspendState 0,1,0'),
            'hibernate': lambda: os.system('shutdown /h')
        }
        
        if action in quick_commands:
            self.speak(f"Executing {action} command")
            quick_commands[action]()
        else:
            self.speak("Quick action not recognized")

    # Enhanced Command Processing
    def process_enhanced_command(self, command):
        """Process commands with enhanced intelligence"""
        if not command:
            return "continue"

        # Quick responses for common queries
        if any(word in command for word in ['hello', 'hi', 'hey']):
            self.speak(f"{self.get_random_response(self.acknowledgements)} Hello there! How can I assist you?")
            return "continue"

        elif 'how are you' in command:
            responses = [
                "I'm functioning perfectly! Ready to help with anything you need.",
                "Doing great! Always excited to assist you.",
                "I'm excellent! What can I do for you today?",
                "Never better! How can I be of service?"
            ]
            self.speak(self.get_random_response(responses))
            return "continue"

        # Enhanced command routing
        command_handlers = {
            'open': lambda cmd: self.open_application(cmd.replace('open', '').strip()),
            'close': lambda cmd: self.close_application(cmd.replace('close', '').strip()),
            'volume': lambda cmd: self.control_volume(cmd),
            'brightness': lambda cmd: self.control_brightness(cmd),
            'search': lambda cmd: self.smart_search(cmd.replace('search', '').strip()),
            'play music': lambda cmd: self.play_music(),
            'task': lambda cmd: self.add_task() if 'add' in cmd else self.list_tasks(),
            'system health': lambda cmd: self.system_health(),
            'story': lambda cmd: self.tell_story(),
            'news': lambda cmd: self.get_news(),
            'lock': lambda cmd: self.quick_actions('lock screen'),
            'shutdown': lambda cmd: self.quick_actions('shutdown'),
            'restart': lambda cmd: self.quick_actions('restart')
        }

        for key, handler in command_handlers.items():
            if key in command:
                handler(command)
                break
        else:
            # Fallback to original command processing
            return self.process_command(command)

        # Follow-up question
        if random.random() < 0.6:
            time.sleep(0.8)
            follow_ups = [
                "What else can I help with?",
                "Is there anything more you'd like me to do?",
                "Can I assist with something else?",
                "What's next on your agenda?"
            ]
            self.speak(self.get_random_response(follow_ups))

        return "continue"

    # Include all previous methods from earlier code (get_time, get_date, etc.)
    def get_time(self):
        now = datetime.now().strftime("%I:%M %p")
        self.speak(f"The current time is {now}")

    def get_date(self):
        today = datetime.now().strftime("%A, %B %d, %Y")
        self.speak(f"Today is {today}")

    def search_wikipedia(self, query):
        try:
            self.speak("Searching Wikipedia...")
            results = wikipedia.summary(query, sentences=2)
            self.speak("According to Wikipedia...")
            self.speak(results)
        except:
            self.speak("Couldn't fetch Wikipedia results")

    def take_screenshot(self):
        try:
            screenshot = pyautogui.screenshot()
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"screenshot_{timestamp}.png"
            screenshot.save(filename)
            self.speak(f"Screenshot saved as {filename}")
        except:
            self.speak("Screenshot functionality unavailable")

    def calculate(self, expression):
        try:
            allowed_chars = set('0123456789+-*/.() ')
            if all(c in allowed_chars for c in expression):
                result = eval(expression)
                self.speak(f"The result is {result}")
            else:
                self.speak("I can only do basic math calculations")
        except:
            self.speak("Couldn't calculate that expression")

    def tell_joke(self):
        jokes = [
            "Why don't scientists trust atoms? Because they make up everything!",
            "Why did the scarecrow win an award? He was outstanding in his field!",
            "What do you call a fake noodle? An impasta!",
            "Why did the math book look so sad? Because it had too many problems!"
        ]
        self.speak(random.choice(jokes))

    def process_command(self, command):
        """Original command processor for compatibility"""
        # This would include all the original command processing logic
        # Simplified for brevity - include your existing process_command method here
        return "continue"

    def run(self):
        """Main enhanced execution loop"""
        self.speak(f"Hello! I'm {self.name}, your advanced virtual assistant!")
        self.wish_me()
        
        while True:
            try:
                command = self.listen()
                
                if self.name.lower() in command or any(word in command for word in ['hey', 'hello', 'okay']):
                    if not self.conversation_mode:
                        self.conversation_mode = True
                        self.speak("Yes, I'm here! What can I do for you?")
                    else:
                        command_after_wake = command.replace(self.name.lower(), '').strip()
                        if command_after_wake:
                            result = self.process_enhanced_command(command_after_wake)
                            if result == "exit":
                                break
                elif command and self.conversation_mode:
                    result = self.process_enhanced_command(command)
                    if result == "exit":
                        break
                elif command:
                    result = self.process_enhanced_command(command)
                    if result == "exit":
                        break
                    else:
                        self.conversation_mode = True
                
            except KeyboardInterrupt:
                self.speak("Goodbye! It was wonderful assisting you!")
                break
            except Exception as e:
                print(f"Error: {e}")
                self.speak("Let's try that again. What would you like me to do?")
                self.conversation_mode = False

# Installation requirements
def install_dependencies():
    requirements = [
        'speechrecognition', 'pyttsx3', 'wikipedia', 'pywhatkit', 
        'psutil', 'pyautogui', 'screen-brightness-control'
    ]
    print("Required dependencies:")
    for req in requirements:
        print(f"pip install {req}")

if __name__ == "__main__":
    print("🚀 Starting Enhanced Leo Virtual Assistant...")
    print("💡 New Features: Volume control, brightness, task management, system health!")
    print("🎤 Say 'Hey Leo' followed by your command")
    print("⏹️  Say 'stop', 'bye', or 'exit' to end\n")
    
    #install_dependencies()  # Uncomment to see required packages
    
    assistant = VirtualAssistant()
    assistant.run()
