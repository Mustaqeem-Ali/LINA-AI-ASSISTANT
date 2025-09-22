# tools/time_based_reminder.py - Sets reminders for a specific time of day.

import threading
import subprocess
from dateparser import parse
from datetime import datetime, timedelta

def set_reminder_at_time(time_string: str, message: str):
    """
    Sets a reminder for a specific time of day (e.g., "2 PM", "14:30").
    :param time_string: The time to set the reminder for, in natural language (e.g., "2 o'clock", "10:30pm").
    :param message: The message for the reminder.
    """
    now = datetime.now()
    target_time = parse(time_string, settings={'PREFER_DATES_FROM': 'future'})

    if not target_time:
        return f"I'm sorry, I couldn't understand the time '{time_string}'. Please be more specific."

    # If dateparser picks today but the time is in the past, assume it's for tomorrow.
    if target_time < now:
        target_time += timedelta(days=1)

    delay_seconds = (target_time - now).total_seconds()

    if delay_seconds <= 0:
        return f"The time '{time_string}' seems to be in the past. Please specify a future time."

    def reminder_alert():
        print(f"\n--- REMINDER: {message} ---")
        try:
            # Use espeak-ng for a simple, non-blocking verbal alert
            subprocess.run(["espeak-ng", f"Reminder boss: {message}"], check=True)
        except FileNotFoundError:
            print("🔴 espeak-ng not found. Cannot give verbal reminder.")
        except Exception as e:
            print(f"🔴 Error giving verbal reminder: {e}")

    timer = threading.Timer(delay_seconds, reminder_alert)
    timer.daemon = True # Allows the main program to exit even if the timer is active
    timer.start()

    return f"Understood. I'll remind you to '{message}' at {target_time.strftime('%I:%M %p')}."
