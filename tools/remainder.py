# tools/reminder.py - Contains the logic for setting a simple reminder.

import threading
import time
import subprocess
import shutil

def _speak_reminder(message: str):
    """
    Speaks the reminder message using the system's 'espeak-ng' command-line tool.
    This avoids conflicting with the main assistant's complex TTS engine.
    """
    # First, check if espeak-ng is available in the system's PATH
    if not shutil.which("espeak-ng"):
        print("🔴 Reminder Alert Failed: 'espeak-ng' command not found.")
        print("🔴 Please ensure espeak-ng is installed and accessible in your system's PATH.")
        return

    try:
        # Construct the command to speak the message
        command = ["espeak-ng", f"Boss, here is your reminder: {message}"]
        
        # Run the command. This will speak the text directly.
        subprocess.run(command, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        
    except Exception as e:
        print(f"🔴 An unexpected error occurred in the reminder alert: {e}")

def set_reminder(duration: int, unit: str, message: str) -> str:
    """
    Sets a timer that will trigger a verbal reminder after a specified duration and unit.

    Args:
        duration: The number of units for the reminder (e.g., 10 or 1).
        unit: The time unit ('seconds', 'minutes', 'hours').
        message: The message to be spoken as the reminder.

    Returns:
        A confirmation string that the reminder has been set.
    """
    if not isinstance(duration, int) or duration <= 0:
        return "I'm sorry, please provide a valid, positive number for the duration."
    
    unit_lower = unit.lower()
    
    # Dictionary to convert units to seconds
    unit_multipliers = {
        "second": 1,
        "seconds": 1,
        "minute": 60,
        "minutes": 60,
        "hour": 3600,
        "hours": 3600
    }

    if unit_lower not in unit_multipliers:
        return f"I'm sorry, I don't recognize the time unit '{unit}'. Please use seconds, minutes, or hours."

    try:
        delay_seconds = duration * unit_multipliers[unit_lower]
        
        # Run the reminder in a separate, non-blocking thread.
        reminder_thread = threading.Timer(delay_seconds, _speak_reminder, args=[message])
        reminder_thread.daemon = True
        reminder_thread.start()
        
        # Make the unit singular for the confirmation message if the duration is 1
        display_unit = unit_lower
        if duration == 1 and display_unit.endswith('s'):
            display_unit = display_unit[:-1]
            
        return f"Understood. I will remind you about '{message}' in {duration} {display_unit}."
        
    except Exception as e:
        print(f"🔴 Error setting reminder: {e}")
        return "I'm sorry, I encountered an error while setting the reminder."

