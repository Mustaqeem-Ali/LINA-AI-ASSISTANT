# core/listener.py - The wake word detection thread.

import os
import struct
import pvporcupine
import pyaudio
import threading

# Import events from the central shared module
from .shared import wake_word_event, stop_program_event

from config import PICOVOICE_ACCESS_KEY, WAKE_WORD_FILE, MICROPHONE_INDEX

def listener_thread():
    """Initializes and runs the wake word listener."""
    
    porcupine = None
    pa = None
    audio_stream = None

    try:
        print("[DEBUG] Listener: Initializing Porcupine...")
        porcupine = pvporcupine.create(
            access_key=PICOVOICE_ACCESS_KEY,
            keyword_paths=[WAKE_WORD_FILE] 
        )
        print("[DEBUG] Listener: Porcupine initialized.")

        pa = pyaudio.PyAudio()
        audio_stream = pa.open(
            rate=porcupine.sample_rate,
            channels=1,
            format=pyaudio.paInt16,
            input=True,
            frames_per_buffer=porcupine.frame_length,
            input_device_index=MICROPHONE_INDEX
        )

        print(f"Listener started. Say your wake word to activate LINA.")

        while not stop_program_event.is_set():
            pcm = audio_stream.read(porcupine.frame_length, exception_on_overflow=False)
            pcm = struct.unpack_from("h" * porcupine.frame_length, pcm)
            keyword_index = porcupine.process(pcm)

            if keyword_index >= 0:
                print("Wake word detected!")
                # --- NEW DEBUGGING ---
                print("[DEBUG] Listener: Setting wake_word_event...")
                wake_word_event.set()
                print(f"[DEBUG] Listener: wake_word_event is now set -> {wake_word_event.is_set()}")

    except pvporcupine.PorcupineError as e:
        print(f"🔴 FATAL: Porcupine error: {e}")
    except Exception as e:
        if not stop_program_event.is_set():
            print(f"🔴 FATAL: Listener thread error: {e}")
    finally:
        if audio_stream is not None:
            audio_stream.close()
        if pa is not None:
            pa.terminate()
        if porcupine is not None:
            porcupine.delete()
        print("Listener thread shut down.")

