import threading
import time
import signal
import queue
import tkinter as tk
from tkinter import filedialog

# Import the thread target functions and shared events
from core.listener import listener_thread, stop_program_event
from core.assistant import assistant_thread
# UPDATED: Using the new, more descriptive queue names
from core.shared import file_request_queue, file_response_queue

def main():
    """Initializes and runs the main application threads."""
    print("[Main] Starting application...")

    def signal_handler(sig, frame):
        print("\n[Main] Shutdown signal received. Cleaning up...")
        stop_program_event.set()

    signal.signal(signal.SIGINT, signal_handler)

    print("[Main] Creating listener thread...")
    listener = threading.Thread(target=listener_thread, name="ListenerThread", daemon=True)
    
    print("[Main] Creating assistant thread...")
    assistant = threading.Thread(target=assistant_thread, name="AssistantThread", daemon=True)

    print("[Main] Starting threads...")
    listener.start()
    assistant.start()

    # --- Main GUI and Shared Queue Loop ---
    # This loop keeps the main thread alive and handles tasks that require the GUI,
    # like the file dialog for email attachments.
    while not stop_program_event.is_set():
        try:
            # Check the request queue for any messages from the assistant thread
            request = file_request_queue.get(timeout=1)
            
            if request == 'open_dialog':
                print("[Main] Received request to open file dialog...")
                root = tk.Tk()
                root.withdraw() # Hide the main tkinter window
                
                # Open the file dialog and allow multiple files to be selected
                file_paths = filedialog.askopenfilenames() 
                
                # Send the selected file paths back to the assistant thread
                file_response_queue.put(list(file_paths))
                root.destroy()

        except queue.Empty:
            # This is normal, just means no requests from the assistant.
            # We use a timeout so the loop doesn't block forever and can check the shutdown event.
            continue
        except KeyboardInterrupt:
            signal_handler(None, None)
            
    print("[Main] Waiting for threads to shut down...")
    listener.join(timeout=2)
    assistant.join(timeout=2)
    print("[Main] Application shut down successfully.")

if __name__ == "__main__":
    main()

