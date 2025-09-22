# wake_word_listener.py

import os
import struct
import subprocess
import pvporcupine
import pyaudio
from dotenv import load_dotenv
import platform # NEW: To detect the operating system

# Load environment variables from .env file
load_dotenv()

def run_assistant():
    """Launches the main assistant script using the venv's python."""
    print("Wake word detected! Launching LINA...")
    try:
        # Determine the correct path to the python executable within the virtual environment
        if platform.system() == "Windows":
            python_executable = os.path.join(os.getcwd(), 'venv', 'Scripts', 'python.exe')
        else: # macOS/Linux
            python_executable = os.path.join(os.getcwd(), 'venv', 'bin', 'python')

        if not os.path.exists(python_executable):
            print(f"🔴 Error: Could not find the python executable in the virtual environment at '{python_executable}'")
            print("🔴 Please ensure you are running this listener from the root of your project directory ('MyJarvisProject').")
            return

        # Use the venv's python executable to run the assistant script.
        # UPDATED: Changed "assistant.py" to the user's filename "assistant_phase_4.py"
        subprocess.run([python_executable, "assistant_phase_4.py"], check=True)
        
    except subprocess.CalledProcessError as e:
        print(f"Error running assistant_phase_4.py: {e}")
    except FileNotFoundError:
        print("Error: 'assistant_phase_4.py' not found. Make sure it's in the same directory.")

try:
    # Securely get the access key from environment variables
    access_key = os.getenv("PICOVOICE_ACCESS_KEY")
    if not access_key:
        raise ValueError("PICOVOICE_ACCESS_KEY not found in environment variables or .env file.")
except ValueError as e:
    print(f"🔴 Error: {e}")
    exit()

# --- Main Wake Word Detection Loop ---
porcupine = None
pa = None
audio_stream = None

try:
    # --- IMPORTANT ---
    # Replace 'your-wake-word.ppn' with the actual filename you downloaded from Picovoice.
    keyword_path = 'Hey-Lina_en_windows_v3_0_0.ppn'

    if not os.path.exists(keyword_path):
        raise FileNotFoundError(f"Wake word file not found at '{keyword_path}'. Please check the filename.")

    # Initialize Porcupine with your custom wake word file.
    porcupine = pvporcupine.create(
        access_key=access_key,
        keyword_paths=[keyword_path] 
    )

    # Initialize PyAudio
    pa = pyaudio.PyAudio()
    audio_stream = pa.open(
        rate=porcupine.sample_rate,
        channels=1,
        format=pyaudio.paInt16,
        input=True,
        frames_per_buffer=porcupine.frame_length
    )

    print(f"Wake word listener started. Say your custom wake word to activate.")
    print("-" * 60)

    while True:
        # Read a chunk of audio data
        pcm = audio_stream.read(porcupine.frame_length)
        pcm = struct.unpack_from("h" * porcupine.frame_length, pcm)

        # Check the audio chunk for the wake word
        keyword_index = porcupine.process(pcm)

        if keyword_index >= 0:
            # Wake word detected!
            run_assistant()
            print("\nListener active again. Say your custom wake word...")
            print("-" * 60)

except FileNotFoundError as e:
    print(f"🔴 Error: {e}")
except pvporcupine.PorcupineError as e:
    print(f"Porcupine error: {e}")
except Exception as e:
    print(f"An unexpected error occurred: {e}")
finally:
    # Cleanup resources
    if audio_stream is not None:
        audio_stream.close()
    if pa is not None:
        pa.terminate()
    if porcupine is not None:
        porcupine.delete()