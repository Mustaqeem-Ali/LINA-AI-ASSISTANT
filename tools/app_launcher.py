# tools/app_launcher.py - Contains the logic for opening applications.

import os
import platform
import subprocess

def open_application(app_name: str) -> str:
    """
    Opens a specified application. Handles different OS and known paths.
    
    Args:
        app_name: The name of the application to open.
        
    Returns:
        A string confirming the action or reporting an error.
    """
    system = platform.system()
    app_name_lower = app_name.lower()
    
    try:
        if system == "Windows":
            app_paths = {
                "vs code": r"C:\Users\karth\AppData\Local\Programs\Microsoft VS Code\Code.exe",
                "powerpoint": r"C:\Program Files\Microsoft Office\root\Office16\POWERPNT.EXE",
                "word": r"C:\Program Files\Microsoft Office\root\Office16\WINWORD.EXE",
                "excel": r"C:\Program Files\Microsoft Office\root\Office16\EXCEL.EXE",
                "brave": r"C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe",
                "telegram": r"C:\Program Files\WindowsApps\TelegramMessengerLLP.TelegramDesktop_6.0.2.0_x64__t4vj0pshhgkwm\Telegram.exe",
                "whatsapp":r"C:\Program Files\WindowsApps\5319275A.WhatsAppDesktop_2.2534.2.0_x64__cv1g1gvanyjgm\WhatsApp.exe",
                "photos":r"C:\Program Files\WindowsApps\Microsoft.Windows.Photos_2025.11070.8001.0_x64__8wekyb3d8bbwe\Photos.exe",
                "camera":r"C:\Program Files\WindowsApps\Microsoft.WindowsCamera_2025.2505.2.0_x64__8wekyb3d8bbwe\WindowsCamera.exe",
                "file explorer": "explorer.exe",
                "notepad": "notepad.exe"
            }
            command_to_run = app_paths.get(app_name_lower)
            if command_to_run:
                subprocess.Popen([command_to_run])
            else:
                subprocess.Popen([f"{app_name_lower}.exe"])
        elif system == "Darwin": # macOS
            subprocess.run(["open", "-a", app_name])
        else: # Linux
            subprocess.Popen([app_name_lower])
        return f"Very well, starting {app_name}."
    except FileNotFoundError:
        return f"I'm sorry, I couldn't find the application '{app_name}'."
    except PermissionError:
        return f"I'm sorry, boss. I don't have the permissions to open '{app_name}'. It might be in a protected folder."
    except Exception as e:
        return f"I encountered an unexpected error trying to open {app_name}: {e}"
