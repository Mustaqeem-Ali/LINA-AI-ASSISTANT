# core/shared.py - Defines shared objects for inter-thread communication.

import queue
import threading

# Queue for the assistant thread to request a file dialog from the main thread
file_request_queue = queue.Queue()

# Queue for the main thread to send back the selected file paths
file_response_queue = queue.Queue()

stop_program_event = threading.Event()
wake_word_event = threading.Event()

