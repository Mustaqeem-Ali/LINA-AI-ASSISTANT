# tools/focus_mode.py - Contains the logic for the focus mode feature.

import os
import platform
from config import BLOCKED_WEBSITES

def _get_hosts_path():
    """Returns the correct hosts file path for the current OS."""
    if platform.system() == "Windows":
        return r"C:\Windows\System32\drivers\etc\hosts"
    else: # macOS and Linux
        return "/etc/hosts"

def start_focus_mode() -> str:
    """
    Blocks distracting websites by modifying the system's hosts file.
    This is a persistent change until 'stop_focus_mode' is called.
    Requires the script to be run with administrative privileges.
    """
    hosts_path = _get_hosts_path()
    hosts_backup_path = hosts_path + ".backup"
    redirect_ip = "127.0.0.1"

    # Check if focus mode is already active by looking for the backup file
    if os.path.exists(hosts_backup_path):
        return "Focus mode is already active, boss."

    try:
        # 1. Create a backup of the original hosts file
        with open(hosts_path, 'r') as original_file, open(hosts_backup_path, 'w') as backup_file:
            backup_file.write(original_file.read())

        # 2. Append the blocked websites to the hosts file
        with open(hosts_path, 'a') as hosts_file:
            hosts_file.write("\n# LINA FOCUS MODE BLOCKLIST -- DO NOT EDIT\n")
            for website in BLOCKED_WEBSITES:
                hosts_file.write(f"{redirect_ip} {website}\n")
        
        return "Focus mode activated. Distracting websites are now blocked until you ask me to stop."

    except PermissionError:
        return "I can't do that, boss. I need administrative privileges to modify the system hosts file."
    except Exception as e:
        print(f"🔴 Error activating focus mode: {e}")
        # Clean up if something went wrong
        if os.path.exists(hosts_backup_path):
            os.remove(hosts_backup_path)
        return "I encountered an unexpected error while trying to activate focus mode."

def stop_focus_mode() -> str:
    """
    Unblocks websites by restoring the original hosts file from the backup.
    Requires the script to be run with administrative privileges.
    """
    hosts_path = _get_hosts_path()
    hosts_backup_path = hosts_path + ".backup"

    # Check if focus mode is actually active
    if not os.path.exists(hosts_backup_path):
        return "Focus mode is not currently active."

    try:
        # Restore the original hosts file from the backup
        with open(hosts_backup_path, 'r') as backup_file, open(hosts_path, 'w') as hosts_file:
            hosts_file.write(backup_file.read())
        
        # Clean up the backup file
        os.remove(hosts_backup_path)
        
        return "Focus mode deactivated. You are free to browse the web."

    except PermissionError:
        return "I need administrative privileges to restore the hosts file, boss."
    except Exception as e:
        print(f"🔴 Error deactivating focus mode: {e}")
        return "I ran into an unexpected error while deactivating focus mode."

