# tools/deep_clean.py - A more thorough cleanup tool that combines temp file cleaning and emptying the recycle bin.

import platform

# The 'winshell' library is required for emptying the recycle bin.
# It's an optional dependency, so we handle its absence gracefully.
# If you don't have it, run: pip install winshell
try:
    import winshell
except ImportError:
    winshell = None

# Import the temp file cleaner from our other tool module.
# The '.' before 'system_cleanup' is important - it tells Python to look in the same directory (the 'tools' folder).
from .system_cleanup import clean_temp_files

def deep_clean_system() -> str:
    """
    Performs a deep clean by clearing temporary files AND emptying the recycle bin.

    Returns:
        A string summarizing all cleanup results for LINA to speak.
    """
    # Step 1: Run the standard temp file cleanup and get its summary.
    temp_clean_summary = clean_temp_files()

    # Step 2: Add the recycle bin functionality.
    recycle_bin_message = ""
    if platform.system() == "Windows":
        if winshell:
            try:
                print("[DEEP CLEAN] Emptying Recycle Bin...")
                # This command empties the bin without confirmation dialogs or sounds.
                winshell.recycle_bin().empty(confirm=False, show_progress=False, sound=False)
                recycle_bin_message = "I've also emptied the Recycle Bin."
            except Exception as e:
                recycle_bin_message = f"I encountered an error trying to empty the Recycle Bin: {e}"
        else:
            # Provide a helpful message if the required library isn't installed.
            recycle_bin_message = "To empty the recycle bin, please install the winshell library by running 'pip install winshell'."
    
    # Step 3: Combine the results into one final, coherent message.
    final_summary = f"{temp_clean_summary} {recycle_bin_message}"
    
    return

