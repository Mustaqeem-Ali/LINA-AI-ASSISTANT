# assistant.py (Phase 3: Multi-Threaded Streaming)

import os
import google.generativeai as genai
import speech_recognition as sr
from TTS.api import TTS
import pygame
import time
import torch
from dotenv import load_dotenv
import platform
import subprocess
import webbrowser
import queue
import threading

# Load environment variables from a .env file if it exists
load_dotenv()

# Initialize pygame mixer ONCE at the start of the program
pygame.mixer.init()

# --- espeak PATH configuration for Windows ---
if os.name == 'nt': 
    espeak_path = r'C:\Program Files\eSpeak NG\libespeak-ng.dll'
    if os.path.exists(espeak_path):
        os.environ['ESPEAK_LIBRARY'] = espeak_path

# --- Configuration ---
try:
    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key:
        raise KeyError
except KeyError:
    print("🔴 Error: GOOGLE_API_KEY environment variable not set.")
    print("Please set the key in your terminal or in a .env file.")
    exit()

genai.configure(api_key=api_key)

# --- Tool Functions ---
def find_windows_app_path(exe_name):
    """Searches for an executable in common Windows installation directories as a fallback."""
    search_dirs = [
        os.environ.get("ProgramFiles", "C:\\Program Files"),
        os.environ.get("ProgramFiles(x86)", "C:\\Program Files (x86)")
    ]
    for dir_path in search_dirs:
        for root, _, files in os.walk(dir_path):
            if exe_name.lower() in (file.lower() for file in files):
                return os.path.join(root, exe_name)
    return None

def open_application(app_name: str):
    """Opens the specified application using a direct path mapping first."""
    system = platform.system()
    app_name_lower = app_name.lower()
    try:
        if system == "Windows":
            app_paths = {
                "vs code": r"C:\Users\karth\AppData\Local\Programs\Microsoft VS Code\Code.exe",
                "powerpoint": r"C:\Program Files\Microsoft Office\root\Office16\POWERPNT.EXE",
                "word": r"C:\Program Files\Microsoft Office\root\Office16\WINWORD.EXE",
                "excel": r"C:\Program Files\Microsoft Office\root\Office16\EXCEL.EXE",
                "brave": r"C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe",
                "telegram": r"C:\Program Files\WindowsApps\TelegramMessengerLLP.TelegramDesktop_6.0.2.0_x64__t4vj0pshhgkwm\Telegram.exe",
                "file explorer": "explorer.exe",
                "notepad": "notepad.exe"
            }
            command_to_run = app_paths.get(app_name_lower)
            if command_to_run:
                print(f"[DEBUG] Found direct command for '{app_name}': {command_to_run}")
                subprocess.Popen([command_to_run])
            else:
                exe_name = f"{app_name_lower}.exe"
                print(f"[DEBUG] App '{app_name}' not in custom paths. Trying '{exe_name}'...")
                try:
                    subprocess.Popen([exe_name])
                except FileNotFoundError:
                    print(f"[DEBUG] '{exe_name}' not in PATH. Searching Program Files...")
                    full_path = find_windows_app_path(exe_name)
                    if full_path:
                        print(f"[DEBUG] Found application at: {full_path}")
                        subprocess.Popen([full_path])
                    else:
                        raise FileNotFoundError
        elif system == "Darwin":
            subprocess.Popen(["open", "-a", app_name])
        elif system == "Linux":
            subprocess.Popen([app_name_lower])
        return f"Very well, starting {app_name}."
    except FileNotFoundError:
        return f"I'm sorry, I couldn't find the application '{app_name}'."
    except PermissionError:
        return f"I'm sorry, boss. I don't have the permissions to open '{app_name}'."
    except Exception as e:
        return f"I encountered an unexpected error trying to open {app_name}: {e}"

def search_web(query: str):
    """Performs a web search using the default browser."""
    print(f"Searching web for: '{query}'")
    try:
        webbrowser.open(f"https://www.google.com/search?q={query}")
        return f"I've brought up the search results for '{query}'."
    except Exception as e:
        return f"I ran into an error while trying to search the web: {e}"

def open_website(url: str):
    """Opens a given URL in the default browser."""
    print(f"Opening URL: {url}")
    try:
        if not url.startswith(('http://', 'https://')):
            url = 'https://' + url
        webbrowser.open(url)
        return f"Opening {url} now, boss."
    except Exception as e:
        return f"I couldn't open that website. An error occurred: {e}"

# --- AI Model Setup (Parallel Instances) ---
tool_model = genai.GenerativeModel(
    model_name='gemini-2.5-flash-preview-05-20',
    system_instruction="You are LINA... When a user requests an action, use available tools.",
    tools=[open_application, search_web, open_website]
)
stream_model = genai.GenerativeModel(
    model_name='gemini-2.5-flash-preview-05-20',
    system_instruction="You are LINA... Provide witty, sarcastic assistant, you short and cripst answers.")

# --- Offline Neural TTS Engine Setup ---
try:
    device = "cuda" if torch.cuda.is_available() else "cpu"
    print(f"[DEBUG] TTS is using device: {device}")
    print("[DEBUG] Loading TTS model...")
    tts_model = TTS("tts_models/en/vctk/vits").to(device)
    print("[DEBUG] TTS model loaded successfully.")
except Exception as e:
    print(f"🔴 FATAL: Error initializing Coqui TTS engine: {e}")
    exit()

# --- NEW: Queues and Worker Threads ---
text_queue = queue.Queue()
audio_queue = queue.Queue()
stop_threads = False

def tts_worker():
    """Takes text from text_queue, converts to audio, puts file path in audio_queue."""
    while not stop_threads:
        try:
            text, index = text_queue.get(timeout=1)
            print(f"[TTS Thread] Got text item {index}: '{text[:30]}...'")
            speech_file = f"response_{index}.wav"
            tts_model.tts_to_file(text=text, speaker="p273", file_path=speech_file)
            audio_queue.put(speech_file)
            print(f"[TTS Thread] Finished processing item {index}.")
            text_queue.task_done()
        except queue.Empty:
            continue

def audio_player_worker():
    """Takes audio file path from audio_queue, plays it, then deletes it."""
    while not stop_threads:
        try:
            audio_file = audio_queue.get(timeout=1)
            print(f"[Audio Thread] Got audio file: {audio_file}")
            pygame.mixer.music.load(audio_file)
            pygame.mixer.music.play()
            while pygame.mixer.music.get_busy():
                time.sleep(0.1)
            pygame.mixer.music.unload()
            os.remove(audio_file)
            print(f"[Audio Thread] Finished playing and deleted {audio_file}.")
            audio_queue.task_done()
        except queue.Empty:
            continue

# --- Helper Functions ---
def remove_asterisks(text: str) -> str:
    if not text: return text
    return text.replace('*', '')

def speak(text):
    """This function is now only used for simple, non-streamed responses."""
    print(f"LINA: {text}")
    try:
        speech_file = "response_single.wav"
        tts_model.tts_to_file(text=text, speaker="p273", file_path=speech_file)
        pygame.mixer.music.load(speech_file)
        pygame.mixer.music.play()
        while pygame.mixer.music.get_busy():
            time.sleep(0.1)
        pygame.mixer.music.unload()
        os.remove(speech_file)
    except Exception as e:
        print(f"🔴 An error occurred in the speak function: {e}")

# --- Speech-to-Text (STT) Setup ---
recognizer = sr.Recognizer()
def listen_for_command():
    with sr.Microphone() as source:
        print("\nListening for your command...")
        recognizer.adjust_for_ambient_noise(source, duration=0.5)
        try:
            audio = recognizer.listen(source, timeout=5, phrase_time_limit=10)
        except sr.WaitTimeoutError:
            return None
    try:
        print("Recognizing...")
        command = recognizer.recognize_google(audio)
        print(f"You: {command}")
        return command
    except sr.UnknownValueError:
        speak("I'm sorry, I didn't catch that.")
        return None
    except sr.RequestError as e:
        speak(f"Could not request results. Error: {e}")
        return None
    except Exception as e:
        speak(f"An unexpected error occurred during recognition: {e}")
        return None

# --- The Main Conversational Loop ---
speak("LINA Initialized! Hello boss, how is your day going?")
print("-" * 60)

tool_chat = tool_model.start_chat(enable_automatic_function_calling=True)
stream_chat = stream_model.start_chat()

ACTION_KEYWORDS = ["open", "launch", "initiate", "run", "start", "search for"]

# Start the worker threads
tts_thread = threading.Thread(target=tts_worker, daemon=True)
audio_thread = threading.Thread(target=audio_player_worker, daemon=True)
tts_thread.start()
audio_thread.start()

while True:
    user_input = listen_for_command()
    if user_input is None: continue
    if "exit" in user_input.lower() or "shutdown" in user_input.lower():
        speak("It was a pleasure. Shutting down.")
        break
        
    try:
        is_action_command = any(keyword in user_input.lower() for keyword in ACTION_KEYWORDS)
        
        # Reset the audio index for each new command
        audio_file_index = 0

        if is_action_command:
            print("[Main Thread] Action command detected. Using Tool Model.")
            stream_chat.history.append({'role': 'user', 'parts': [{'text': user_input}]})
            response = tool_chat.send_message(user_input)
            response_text = remove_asterisks(response.text)
            stream_chat.history.append({'role': 'model', 'parts': [{'text': response_text}]})
            speak(response_text) # Use simple speak for single tool responses
        else:
            print("[Main Thread] Conversational command detected. Using Stream Model.")
            tool_chat.history.append({'role': 'user', 'parts': [{'text': user_input}]})
            response_stream = stream_chat.send_message(user_input, stream=True)
            
            full_response_text = ""
            sentence_buffer = ""
            for chunk in response_stream:
                text_chunk = remove_asterisks(chunk.text)
                full_response_text += text_chunk
                sentence_buffer += text_chunk

                if any(p in sentence_buffer for p in ".?!"):
                    sentence_to_speak = ""
                    remaining_buffer = ""
                    for i, char in enumerate(sentence_buffer):
                        if char in ".?!":
                            sentence_to_speak = sentence_buffer[:i+1].strip()
                            remaining_buffer = sentence_buffer[i+1:]
                            break
                    if sentence_to_speak:
                        print(f"[Main Thread] Putting text item {audio_file_index} into queue.")
                        text_queue.put((sentence_to_speak, audio_file_index))
                        audio_file_index += 1
                        sentence_buffer = remaining_buffer
            if sentence_buffer.strip():
                print(f"[Main Thread] Putting final text item {audio_file_index} into queue.")
                text_queue.put((sentence_buffer.strip(), audio_file_index))
            
            # Wait for all processing to finish before listening for the next command
            text_queue.join()
            audio_queue.join()
            print("[Main Thread] All queues processed. Ready for next command.")
            
            tool_chat.history.append({'role': 'model', 'parts': [{'text': full_response_text}]})

    except Exception as e:
        error_message = f"An error occurred with the AI service: {e}"
        print(f"🔴 {error_message}")
        speak("I seem to be having trouble connecting to my core systems.")
    print("-" * 60)

# Clean shutdown
stop_threads = True
tts_thread.join()
audio_thread.join()
pygame.mixer.quit()
