# main_assistant.py (Phase 5: Unified Multi-Threaded Architecture)

import os
import struct
import subprocess
import pvporcupine
import pyaudio
import google.generativeai as genai
import speech_recognition as sr
from TTS.api import TTS
import pygame
import time
import torch
from dotenv import load_dotenv
import platform
import webbrowser
import queue
import threading

# --- Initial Setup ---
load_dotenv()
pygame.mixer.init()

# --- Global Synchronization Primitives ---
wake_word_event = threading.Event()
stop_program_event = threading.Event()

# --- espeak PATH Configuration for Windows ---
if os.name == 'nt': 
    espeak_path = r'C:\Program Files\eSpeak NG\libespeak-ng.dll'
    if os.path.exists(espeak_path):
        os.environ['ESPEAK_LIBRARY'] = espeak_path

# --- Configuration & API Keys ---
try:
    google_api_key = os.getenv("GOOGLE_API_KEY")
    picovoice_access_key = os.getenv("PICOVOICE_ACCESS_KEY")
    if not google_api_key or not picovoice_access_key:
        raise ValueError("API keys for Google or Picovoice are missing in your .env file.")
except ValueError as e:
    print(f"🔴 Error: {e}")
    exit()

genai.configure(api_key=google_api_key)

# --- Tool Functions ---
def open_application(app_name: str):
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
                subprocess.Popen([command_to_run])
            else:
                subprocess.Popen([f"{app_name_lower}.exe"])
        return f"Very well, starting {app_name}."
    except Exception as e:
        return f"I encountered an error trying to open {app_name}: {e}"

def search_web(query: str):
    webbrowser.open(f"https://www.google.com/search?q={query}")
    return f"Searching for '{query}'."

def open_website(url: str):
    if not url.startswith(('http://', 'https://')):
        url = 'https://' + url
    webbrowser.open(url)
    return f"Opening {url} now."

# --- Listener Thread Function (WITH DEBUGGING) ---
def listener_thread():
    """Listens for the wake word and sets an event."""
    porcupine = None
    pa = None
    audio_stream = None
    try:
        # --- 1. VERIFY WAKE WORD FILE ---
        keyword_path = 'Hey-Lina_en_windows_v3_0_0.ppn' # IMPORTANT: Double-check this filename!
        if not os.path.exists(keyword_path):
            raise FileNotFoundError(f"Wake word file not found: {keyword_path}. Please ensure the name matches exactly.")

        porcupine = pvporcupine.create(access_key=picovoice_access_key, keyword_paths=[keyword_path])
        
        # --- 2. INITIALIZE AND LIST MICROPHONES ---
        pa = pyaudio.PyAudio()
        
        print("--- Available Audio Input Devices ---")
        for i in range(pa.get_device_count()):
            dev = pa.get_device_info_by_index(i)
            if dev['maxInputChannels'] > 0:
                print(f"  Device {i}: {dev['name']}")
        print("-------------------------------------")
        
        # --- 3. OPEN AUDIO STREAM ---
        # If the listener isn't working, you may need to change the input_device_index
        # to the number of your microphone from the list above.
        audio_stream = pa.open(
            rate=porcupine.sample_rate,
            channels=1,
            format=pyaudio.paInt16,
            input=True,
            frames_per_buffer=porcupine.frame_length,
            input_device_index=None # Set to None to use default mic, or change to a specific device index
        )
        
        print(f"\nWake word listener is running, using device: {pa.get_default_input_device_info()['name']}")
        print("-" * 40)

        while not stop_program_event.is_set():
            pcm = audio_stream.read(porcupine.frame_length, exception_on_overflow=False)
            pcm = struct.unpack_from("h" * porcupine.frame_length, pcm)
            if porcupine.process(pcm) >= 0:
                print("Wake word detected!")
                wake_word_event.set()
    except Exception as e:
        if not stop_program_event.is_set():
            print(f"🔴 Error in listener thread: {e}")
    finally:
        if audio_stream: audio_stream.close()
        if pa: pa.terminate()
        if porcupine: porcupine.delete()

# --- Assistant Thread Function ---
def assistant_thread():
    """Initializes and runs the main assistant logic when woken up."""
    # --- Heavy Initialization (Done only ONCE) ---
    print("Initializing assistant components...")
    device = "cuda" if torch.cuda.is_available() else "cpu"
    tts_model = TTS("tts_models/en/vctk/vits").to(device)
    tool_model = genai.GenerativeModel(model_name='gemini-2.5-flash-preview-05-20', tools=[open_application, search_web, open_website])
    stream_model = genai.GenerativeModel(model_name='gemini-2.5-flash-preview-05-20')
    recognizer = sr.Recognizer()
    print("Assistant is ready and sleeping.")

    # --- Queues and Workers for this thread ---
    text_queue = queue.Queue()
    audio_queue = queue.Queue()

    def tts_worker():
        while not stop_program_event.is_set():
            try:
                text, index = text_queue.get(timeout=1)
                speech_file = f"response_{index}.wav"
                tts_model.tts_to_file(text=text, speaker="p273", file_path=speech_file)
                audio_queue.put(speech_file)
                text_queue.task_done()
            except queue.Empty: continue

    def audio_player_worker():
        while not stop_program_event.is_set():
            try:
                audio_file = audio_queue.get(timeout=1)
                pygame.mixer.music.load(audio_file)
                pygame.mixer.music.play()
                while pygame.mixer.music.get_busy() and not stop_program_event.is_set(): 
                    time.sleep(0.1)
                pygame.mixer.music.unload()
                if os.path.exists(audio_file):
                    os.remove(audio_file)
                audio_queue.task_done()
            except queue.Empty: continue
    
    # --- Helper Functions ---
    def remove_asterisks(text: str) -> str:
        """Removes asterisks from the AI's response text."""
        if not text: return text
        return text.replace('*', '')

    def speak(text):
        """This function is used for simple, non-streamed, blocking speech."""
        if not text: return
        print(f"LINA: {text}")
        speech_file = "response_single.wav"
        tts_model.tts_to_file(text=text, speaker="p273", file_path=speech_file)
        pygame.mixer.music.load(speech_file)
        pygame.mixer.music.play()
        while pygame.mixer.music.get_busy(): time.sleep(0.1)
        pygame.mixer.music.unload()
        os.remove(speech_file)

    def listen():
        with sr.Microphone() as source:
            print("Listening for command...")
            recognizer.adjust_for_ambient_noise(source, duration=0.5)
            try:
                audio = recognizer.listen(source, timeout=5, phrase_time_limit=10)
                print("Recognizing...")
                return recognizer.recognize_google(audio)
            except (sr.WaitTimeoutError, sr.UnknownValueError):
                speak("I'm sorry, I didn't catch that.")
                return None
            except sr.RequestError:
                speak("I'm having trouble with my speech recognition service.")
                return None

    # --- Main Loop for Assistant ---
    tts_w = threading.Thread(target=tts_worker, daemon=True)
    audio_w = threading.Thread(target=audio_player_worker, daemon=True)
    tts_w.start()
    audio_w.start()

    tool_chat = tool_model.start_chat(enable_automatic_function_calling=True)
    stream_chat = stream_model.start_chat()

    while not stop_program_event.is_set():
        wake_word_event.wait(timeout=1) 
        
        if wake_word_event.is_set():
            print("Assistant thread woken up.")
            
            speak("Yes, boss?")
            user_input = listen()
            
            if user_input:
                # --- NEW: Check for shutdown command first ---
                if "exit" in user_input.lower() or "shutdown" in user_input.lower():
                    speak("Understood. Shutting down all systems.")
                    stop_program_event.set()
                    # We return here to exit the assistant thread immediately
                    return

                print(f"You: {user_input}")
                ACTION_KEYWORDS = ["open", "launch", "search for", "start", "run", "initiate"]
                is_action = any(k in user_input.lower() for k in ACTION_KEYWORDS)

                if is_action:
                    # Synchronize history
                    stream_chat.history.append({'role': 'user', 'parts': [{'text': user_input}]})
                    response = tool_chat.send_message(user_input)
                    response_text = remove_asterisks(response.text)
                    stream_chat.history.append({'role': 'model', 'parts': [{'text': response_text}]})
                    speak(response_text)
                else:
                    # Synchronize history
                    tool_chat.history.append({'role': 'user', 'parts': [{'text': user_input}]})
                    response_stream = stream_chat.send_message(user_input, stream=True)
                    
                    full_response_text = ""
                    sentence_buffer = ""
                    audio_idx = 0
                    for chunk in response_stream:
                        if stop_program_event.is_set(): break
                        text_chunk = remove_asterisks(chunk.text)
                        full_response_text += text_chunk
                        sentence_buffer += text_chunk

                        if any(p in sentence_buffer for p in ".?!"):
                            parts = sentence_buffer.split('.')
                            for i, part in enumerate(parts[:-1]):
                                sentence_to_speak = part.strip() + '.'
                                if sentence_to_speak and not sentence_to_speak.isspace():
                                    text_queue.put((sentence_to_speak, audio_idx))
                                    audio_idx += 1
                            sentence_buffer = parts[-1]
                    
                    if sentence_buffer.strip() and not stop_program_event.is_set():
                        text_queue.put((sentence_buffer.strip(), audio_idx))
                    
                    text_queue.join()
                    audio_queue.join()
                    tool_chat.history.append({'role': 'model', 'parts': [{'text': full_response_text}]})
            
            wake_word_event.clear() # Go back to sleep
            if not stop_program_event.is_set():
                print("Assistant going to sleep. Listener is active.")

# --- Main Program Execution ---
if __name__ == "__main__":
    listener = threading.Thread(target=listener_thread)
    assistant = threading.Thread(target=assistant_thread)

    try:
        listener.start()
        assistant.start()
        while assistant.is_alive() and listener.is_alive():
            time.sleep(1)
    except KeyboardInterrupt:
        print("\nShutdown signal received. Cleaning up...")
        stop_program_event.set()
        wake_word_event.set()
    finally:
        listener.join()
        assistant.join()
        pygame.mixer.quit()
        print("Shutdown complete.")

