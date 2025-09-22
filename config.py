# config.py - Main configuration for the LINA AI Assistant.
# This file contains non-secret settings and references to your secret API keys.

import json
import os
from dotenv import load_dotenv
import pyaudio

# Load secret keys from the .env file into environment variables
load_dotenv()

# --- Core API Keys (from .env file) ---

GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
PICOVOICE_ACCESS_KEY = os.getenv("PICOVOICE_ACCESS_KEY")
OPENWEATHER_API_KEY = os.getenv("OPENWEATHER_API_KEY")

# --- Contact List Configuration ---
def load_contacts():
    """Loads contact information from the contacts.json file."""
    try:
        with open('contacts.json', 'r') as f:
            contacts = json.load(f)
            # Convert all keys to lowercase for case-insensitive matching
            return {k.lower(): v for k, v in contacts.items()}
    except FileNotFoundError:
        print("🔴 WARNING: contacts.json not found. Email tool will have limited functionality.")
        return {}
    except json.JSONDecodeError:
        print("🔴 ERROR: Could not decode contacts.json. Please ensure it is a valid JSON file.")
        return {}

CONTACTS = load_contacts()
# --- Text-to-Speech Configuration ---
# The VITS model is high quality and has many speaker options.
TTS_MODEL = "tts_models/en/vctk/vits"

# 'p273' is a clear female voice from the VCTK model.
TTS_SPEAKER = "p273"

#WAKE WORD CONFIGURATION
WAKE_WORD_FILE = "Hey-Lina_en_windows_v3_0_0.ppn"

# --- Assistant Behavior ---
# The time in seconds LINA will wait for another command before going back to sleep.
# A value of 15 is a good starting point.
CONVERSATION_TIMEOUT = 15
# --- Microphone Auto-Detection ---
def find_microphone_index():
    """
    Scans for available microphones and intelligently selects the best one.
    Priority: 1. Headset, 2. Digital/Built-in, 3. Default.
    """
    pa = pyaudio.PyAudio()
    headset_index = None
    digital_mic_index = None
    
    print("[DEBUG] Scanning for microphones...")
    for i in range(pa.get_device_count()):
        info = pa.get_device_info_by_index(i)
        if info.get('maxInputChannels') > 0:
            device_name = info.get('name', '').lower()
            print(f"  - Found mic [{i}]: {info.get('name')}")
            if 'headset' in device_name:
                if headset_index is None: # Found the first headset
                    headset_index = i
            elif 'digital' in device_name or 'internal' in device_name:
                if digital_mic_index is None: # Found the first digital mic
                    digital_mic_index = i

    pa.terminate()

    if headset_index is not None:
        print(f"[DEBUG] Headset microphone detected. Using index: {headset_index}")
        return headset_index
    elif digital_mic_index is not None:
        print(f"[DEBUG] No headset found. Using built-in digital microphone. Index: {digital_mic_index}")
        return digital_mic_index
    else:
        print("[DEBUG] No specific headset or digital mic found. Using default device (None).")
        return None # Fallback to the system default

# You can manually override the auto-detection by setting a number here.
# For example: MANUAL_MICROPHONE_OVERRIDE = 1
MANUAL_MICROPHONE_OVERRIDE = None

# The final microphone index that the application will use.
MICROPHONE_INDEX = MANUAL_MICROPHONE_OVERRIDE if MANUAL_MICROPHONE_OVERRIDE is not None else find_microphone_index()

# --- Microphone Settings ---
# How long you can pause while speaking before LINA assumes you're done (in seconds).
MIC_PAUSE_THRESHOLD = 3.5
# The sensitivity of the microphone. Higher values mean it's less sensitive to background noise.
MIC_ENERGY_THRESHOLD = 50


# A list of websites to block when focus mode is enabled.
# Add or remove websites as you see fit.
BLOCKED_WEBSITES = [
    "www.facebook.com",
    "www.instagram.com",
    "www.twitter.com",
    "www.reddit.com",
    "www.netflix.com",
    "www.twitch.tv",
    "www.hulu.com",
    "www.pinterest.com",
    "www.tiktok.com",
    "www.amazon.com",
    "www.ebay.com",
    "www.flipkart.com",
    "www.snapchat.com",
    "www.amazon.in",
    "www.amazonprime.com",
    "www.hotstar.com",
    "www.espn.com",
    "www.ahavideo.com",
    "www.aniwatch.to",
    "www.crunchyroll.com",
    "www.funimation.com",
    "www.voot.com",
    "www.zomato.com",
    "www.swiggy.com",
    "www.ubereats.com",    
]

