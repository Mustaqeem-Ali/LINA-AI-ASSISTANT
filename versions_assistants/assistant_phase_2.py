def remove_asterisks(text: str) -> str:
    if not text:
        return text  # Return as is if None or empty
    return text.replace('*', '')

# assistant.py (Phase 2: Voice Enabled with Offline Neural TTS)

import os
import google.generativeai as genai
import speech_recognition as sr
from TTS.api import TTS # NEW: Importing from Coqui TTS
import pygame
import time
import torch # The TTS library runs on PyTorch
from dotenv import load_dotenv
load_dotenv()  # Load environment variables from a .env file if present


# Initialize pygame mixer ONCE at program start
pygame.mixer.init()
# --- NEW: espeak PATH configuration and validation for Windows ---
# This helps the TTS library find the espeak-ng installation.
if os.name == 'nt': # 'nt' is the name for the Windows operating system
    espeak_path = r'C:\Program Files\eSpeak NG\libespeak-ng.dll'
    print(f"[DEBUG] Checking for espeak-ng at: {espeak_path}")
    if not os.path.exists(espeak_path):
        print(f"🔴 FATAL: espeak-ng library not found at the specified path.")
        print("🔴 Please verify your espeak-ng installation directory and update the 'espeak_path' variable in this script if it's different.")
        exit()
    os.environ['ESPEAK_LIBRARY'] = espeak_path
    print("[DEBUG] espeak-ng path set successfully.")


# --- Configuration ---
try:
    api_key = os.getenv("GOOGLE_API_KEY")
except KeyError:
    print("🔴 Error: GOOGLE_API_KEY environment variable not set.")
    print("Please set the key using 'export GOOGLE_API_KEY=YOUR_KEY'")
    exit()

genai.configure(api_key=api_key)

# --- AI Model Setup ---
model = genai.GenerativeModel(
    model_name='gemini-1.5-flash',
    system_instruction="You are LINA, a witty, and sophisticated AI assistant, delivering clear and concise answers infused with natural expressiveness. Your responses should include appropriate tone indicators using punctuation and subtle symbolic cues such as ellipses (...), dashes (—), and emphasis (e.g., italics or slight emphasis denoted by underscores) to guide vocal inflection.Compose your replies to sound engaging and lively when spoken aloud by a TTS voice, maintaining helpfulness with a touch of dry humor."

)

# --- NEW: Offline Neural TTS Engine Setup ---
try:
    # Set up the device (use GPU if available, otherwise CPU)
    device = "cuda" if torch.cuda.is_available() else "cpu"
    print(f"[DEBUG] TTS is using device: {device}")

    # Load a pre-trained TTS model
    # The first time you run this, it will download the model files.
    print("[DEBUG] Loading TTS model... (This may take a moment on first run)")
    # UPDATED: Using the higher-quality, multi-speaker VITS model
    tts_model = TTS("tts_models/en/vctk/vits").to(device)
    print("[DEBUG] TTS model loaded successfully.")

except Exception as e:
    print(f"🔴 FATAL: Error initializing Coqui TTS engine: {e}")
    exit()


def speak(text):
    """
    Uses Coqui TTS to generate speech, saves it as a WAV file,
    plays it with pygame, and then deletes the file.
    """
    if not text or text.isspace():
        return
        
    print(f"LINA: {text}")
    try:
        # Define the output file path
        speech_file = "response.wav"
        
        # Generate speech and save to file
        # UPDATED: Added the speaker parameter to select a specific voice.
        # You can experiment with other speakers like "p234", "p250", "p262"
        tts_model.tts_to_file(text=text, speaker="p273", file_path=speech_file)
        
        # Use pygame to play the audio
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
    """Listens for a command from the user via the microphone."""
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
        speak("I'm sorry, I didn't catch that. Could you please repeat?")
        return None
    except sr.RequestError as e:
        speak(f"Could not request results from the speech recognition service. Error: {e}")
        return None
    except Exception as e:
        speak(f"An unexpected error occurred during speech recognition: {e}")
        return None


# --- The Main Conversational Loop ---
speak("LINA Initialized!! hello boss!! how is your day going?")
print("-" * 60)

chat = model.start_chat(history=[])

while True:
    user_input = listen_for_command()

    if user_input is None:
        continue

    if "exit" in user_input.lower() or "shutdown" in user_input.lower():
        speak("It was a pleasure. Shutting down.")
        break

    try:
        response = chat.send_message(user_input)
        response_text = remove_asterisks(response.text)
        speak(response_text)

    except Exception as e:
        error_message = f"An error occurred with the AI service: {e}"
        print(f"🔴 {error_message}")
        speak("I seem to be having trouble connecting to my core systems. Please check the console for errors.")

    print("-" * 60)
# On program exit, quit pygame mixer
pygame.mixer.quit()
