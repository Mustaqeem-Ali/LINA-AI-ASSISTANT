# tools/system_cleanup.py - Contains the logic for cleaning up the PC.

import os
import shutil
import platform

# The 'winshell' library is required for emptying the recycle bin.
# If you don't have it, run: pip install winshell
try:
    import winshell
except ImportError:
    winshell = None

def _delete_files_in_folder(folder_path):
    """Helper function to delete all files and subfolders in a directory."""
    deleted_count = 0
    freed_space = 0
    if not os.path.exists(folder_path):
        return 0, 0, f"Directory not found: {folder_path}"

    for item in os.listdir(folder_path):
        item_path = os.path.join(folder_path, item)
        try:
            item_size = os.path.getsize(item_path)
            if os.path.isfile(item_path) or os.path.islink(item_path):
                os.unlink(item_path)
                deleted_count += 1
                freed_space += item_size
            elif os.path.isdir(item_path):
                # Recursively delete subdirectories
                shutil.rmtree(item_path)
                deleted_count += 1 # Count the folder as one item
                freed_space += item_size # This size is often minimal for the folder itself
        except PermissionError:
            print(f"[CLEANUP] Skipped (in use): {item_path}")
            continue
        except FileNotFoundError:
            # File might have been deleted by another process
            continue
        except Exception as e:
            print(f"[CLEANUP] Error deleting {item_path}: {e}")
    
    return deleted_count, freed_space, None

def clean_temp_files() -> str:
    """
    Cleans up the PC by deleting temporary files from multiple locations 
    and emptying the recycle bin.

    Returns:
        A string summarizing the cleanup results.
    """
    system = platform.system()
    total_deleted = 0
    total_freed_space_bytes = 0
    messages = []

    if system == "Windows":
        # List of temporary directories to clean
        temp_dirs = [
            os.environ.get("TEMP"),
            os.path.join(os.environ.get("SystemRoot", "C:\\Windows"), "Temp")
        ]
        
        for dir_path in temp_dirs:
            if dir_path and os.path.isdir(dir_path):
                print(f"[CLEANUP] Cleaning directory: {dir_path}")
                deleted, freed, error = _delete_files_in_folder(dir_path)
                if error:
                    messages.append(error)
                else:
                    total_deleted += deleted
                    total_freed_space_bytes += freed
        
        # Empty the recycle bin
        if winshell:
            try:
                print("[CLEANUP] Emptying Recycle Bin...")
                winshell.recycle_bin().empty(confirm=False, show_progress=False, sound=False)
                messages.append("Recycle Bin emptied.")
            except Exception as e:
                messages.append(f"Could not empty Recycle Bin: {e}")
        else:
            messages.append("Winshell library not installed, cannot empty Recycle Bin.")

    else:
        # Basic implementation for macOS/Linux (can be expanded)
        # Be very careful with these paths on non-Windows systems
        temp_dir = "/tmp"
        deleted, freed, _ = _delete_files_in_folder(temp_dir)
        total_deleted += deleted
        total_freed_space_bytes += freed

    # Format the freed space into a human-readable format (MB or GB)
    if total_freed_space_bytes > 1024 * 1024 * 1024: # Greater than 1GB
        freed_space_str = f"{total_freed_space_bytes / (1024**3):.2f} GB"
    else:
        freed_space_str = f"{total_freed_space_bytes / (1024**2):.2f} MB"

    summary = f"Cleanup complete. I deleted {total_deleted} items and freed up {freed_space_str} of space."
    final_message = summary + " " + " ".join(messages)
    
    return final_message.strip()

