# core/assistant.py - The main assistant logic, including conversation, TTS, and STT.

import os
import google.generativeai as genai
import speech_recognition as sr
from TTS.api import TTS
import pygame
import time
import torch
import queue
import threading
from core.shared import stop_program_event, wake_word_event

# NEW: Import specific types for manual tool creation
from google.generativeai.types import FunctionDeclaration

# Import shared events and configuration
from config import (
    GOOGLE_API_KEY, TTS_MODEL, TTS_SPEAKER, CONVERSATION_TIMEOUT,
    MIC_PAUSE_THRESHOLD, MIC_ENERGY_THRESHOLD, MICROPHONE_INDEX
)
# Import ALL tools from the tools package
from tools import *

# --- Helper Functions ---
def remove_asterisks(text: str) -> str:
    """Removes asterisks from the AI's response text."""
    if not text:
        return text
    return text.replace('*', '')

# --- Main Assistant Thread Function ---
def assistant_thread():
    """Initializes and runs the main assistant logic when woken up."""
    
    is_speaking_event = threading.Event()

    print("Initializing assistant components...")
    genai.configure(api_key=GOOGLE_API_KEY)
    device = "cuda" if torch.cuda.is_available() else "cpu"
    print(f"[DEBUG] TTS using device: {device}")
    
    tts_model = TTS(TTS_MODEL).to(device)
    
    # --- BUG FIX: Manually create FunctionDeclaration objects to avoid API limit issues ---
    # Passing a direct list of function declarations is more robust for a large number of tools.
    all_functions = [
        open_application, take_screenshot, clean_temp_files, get_system_stats,
        search_web, open_website, deep_clean_system,
        set_reminder, set_reminder_at_time,
        get_weather, start_focus_mode, stop_focus_mode,
        get_directions, play_youtube_video, search_youtube, play_latest_from_youtube_channel,
        start_email_flow, add_subject_to_draft, add_body_to_draft,
        add_attachment_to_draft, send_final_draft, review_draft, discard_draft
    ]
    # Create a list of FunctionDeclaration objects directly.
    all_tools = [FunctionDeclaration.from_function(f) for f in all_functions]
    
    tool_model = genai.GenerativeModel(model_name='gemini-2.5-flash-preview-05-20',
                                        system_instruction="you are an ai assistant, you give me clear and summarised responses and detailed answers only when asked. You are smart enough to fill out the necessary details", 
                                        tools=all_tools)
    stream_model = genai.GenerativeModel(model_name='gemini-2.5-flash-preview-05-20')
    
    recognizer = sr.Recognizer()
    recognizer.pause_threshold = MIC_PAUSE_THRESHOLD
    recognizer.energy_threshold = MIC_ENERGY_THRESHOLD
    
    pygame.mixer.init()
    print("Assistant is ready and sleeping.")

    text_queue = queue.Queue()
    audio_queue = queue.Queue()
    
    def tts_worker():
        while not stop_program_event.is_set():
            try:
                text, index = text_queue.get(timeout=1)
                speech_file = f"response_{index}.wav"
                tts_model.tts_to_file(text=text, speaker=TTS_SPEAKER, file_path=speech_file)
                audio_queue.put(speech_file)
                text_queue.task_done()
            except queue.Empty: continue
            except Exception as e:
                if not stop_program_event.is_set(): print(f"🔴 TTS worker error: {e}")

    def audio_player_worker():
        while not stop_program_event.is_set():
            try:
                audio_file = audio_queue.get(timeout=1)
                is_speaking_event.set()
                pygame.mixer.music.load(audio_file)
                pygame.mixer.music.play()
                while pygame.mixer.music.get_busy() and not stop_program_event.is_set(): time.sleep(0.1)
                pygame.mixer.music.unload()
                if os.path.exists(audio_file): os.remove(audio_file)
                audio_queue.task_done()
            except queue.Empty: continue
            except Exception as e:
                if not stop_program_event.is_set(): print(f"🔴 Audio worker error: {e}")
            finally:
                is_speaking_event.clear()

    tts_w = threading.Thread(target=tts_worker, daemon=True); tts_w.start()
    audio_w = threading.Thread(target=audio_player_worker, daemon=True); audio_w.start()

    def speak(text):
        if not text: return
        print(f"LINA: {text}")
        is_speaking_event.set()
        speech_file = "response_single.wav"
        tts_model.tts_to_file(text=text, speaker=TTS_SPEAKER, file_path=speech_file)
        pygame.mixer.music.load(speech_file)
        pygame.mixer.music.play()
        while pygame.mixer.music.get_busy(): time.sleep(0.1)
        pygame.mixer.music.unload()
        if os.path.exists(speech_file): os.remove(speech_file)
        is_speaking_event.clear()

    def listen():
        with sr.Microphone(device_index=MICROPHONE_INDEX) as source:
            print("Listening for command...")
            try:
                audio = recognizer.listen(source, timeout=5, phrase_time_limit=15)
                print("Recognizing...")
                return recognizer.recognize_google(audio)
            except sr.WaitTimeoutError:
                print("Listen timeout.")
                return None
            except sr.UnknownValueError:
                return None
            except sr.RequestError:
                speak("I'm having trouble with my speech recognition service.")
                return None

    tool_chat = tool_model.start_chat(enable_automatic_function_calling=True)
    stream_chat = stream_model.start_chat()

    while not stop_program_event.is_set():
        wake_word_event.wait(timeout=1)
        
        if wake_word_event.is_set():
            print("Assistant thread woken up. Entering conversation mode.")
            speak("Yes, boss?")
            
            last_interaction_time = time.time()

            while time.time() - last_interaction_time < CONVERSATION_TIMEOUT:
                if stop_program_event.is_set(): break

                if not is_speaking_event.is_set():
                    user_input = listen()
                    
                    if user_input:
                        print(f"You: {user_input}")
                        if any(word in user_input.lower() for word in ["exit", "shutdown", "terminate", "stop"]):
                            speak("Understood. Shutting down all systems.")
                            stop_program_event.set()
                            break
                        
                        ACTION_KEYWORDS = [
                            "open", "launch", "search", "start", "run", "initiate", "website",
                            "clean", "stats", "screenshot", "weather", "remind",
                            "focus", "directions", "play", "youtube", "email", "mail", "send",
                            "attachment", "subject", "body", "review", "discard"
                        ]
                        is_action = any(k in user_input.lower() for k in ACTION_KEYWORDS)

                        try:
                            if is_action:
                                response = tool_chat.send_message(user_input)
                                response_text = remove_asterisks(response.text)
                                speak(response_text)
                            else:
                                response_stream = stream_chat.send_message(user_input, stream=True)
                                sentence_buffer = ""
                                audio_idx = 0
                                for chunk in response_stream:
                                    if stop_program_event.is_set(): break
                                    text_chunk = remove_asterisks(chunk.text)
                                    sentence_buffer += text_chunk
                                    if any(p in sentence_buffer for p in ".?!"):
                                        parts = sentence_buffer.split('.')
                                        for i, part in enumerate(parts[:-1]):
                                            sentence_to_speak = (part.strip() + '.').strip()
                                            if sentence_to_speak:
                                                text_queue.put((sentence_to_speak, audio_idx))
                                                audio_idx += 1
                                        sentence_buffer = parts[-1]
                                if sentence_buffer.strip() and not stop_program_event.is_set():
                                    text_queue.put((sentence_buffer.strip(), audio_idx))
                                
                                text_queue.join()
                                audio_queue.join()
                            
                            last_interaction_time = time.time()
                        except Exception as e:
                            if not stop_program_event.is_set():
                                print(f"🔴 Error during AI interaction: {e}")
                                speak("I seem to have encountered a problem with my core systems.")
            
            if not stop_program_event.is_set():
                speak("Going back to sleep.")
                wake_word_event.clear()
                print("Assistant going to sleep. Listener is active.")
                
    print("Assistant thread shut down.")

