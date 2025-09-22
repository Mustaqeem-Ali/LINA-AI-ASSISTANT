# tools/screenshot.py - Contains the logic for taking screenshots.

import os
from datetime import datetime
try:
    import pyautogui
except ImportError:
    pyautogui = None

def take_screenshot() -> str:
    """
    Captures a screenshot and saves it to a specific user-defined folder.
    
    Returns:
        A string confirming the action or reporting an error.
    """
    if pyautogui is None:
        return "I can't take a screenshot because the 'pyautogui' library is not installed. Please run 'pip install pyautogui'."
        
    try:
        # --- UPDATED: Using the user's specific path for reliability ---
        screenshots_folder = r"C:\Users\karth\OneDrive\Pictures\Screenshots"
        
        # Ensure the target directory exists
        os.makedirs(screenshots_folder, exist_ok=True)
            
        # Create a unique filename with a timestamp
        timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        file_name = f"Screenshot_{timestamp}.png"
        save_path = os.path.join(screenshots_folder, file_name)
        
        # Capture and save the screenshot
        screenshot = pyautogui.screenshot()
        screenshot.save(save_path)
        
        return f"Done. I've saved the screenshot to your Pictures folder."
    except Exception as e:
        return f"I'm sorry, I couldn't take a screenshot. An error occurred: {e}"

