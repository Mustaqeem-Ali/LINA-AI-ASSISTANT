# tools/system_monitor.py - Contains the logic for reporting system stats.

import psutil

def get_system_stats() -> str:
    """
    Retrieves and reports current system performance statistics.
    
    Returns:
        A formatted string with the current system statistics.
    """
    try:
        cpu_usage = psutil.cpu_percent(interval=1)
        ram = psutil.virtual_memory()
        disk = psutil.disk_usage('C:/')

        ram_total_gb = ram.total / (1024**3)
        ram_used_gb = ram.used / (1024**3)
        disk_total_gb = disk.total / (1024**3)
        disk_used_gb = disk.used / (1024**3)

        return (
            f"System status report, boss. "
            f"CPU load is at {cpu_usage} percent. "
            f"RAM usage is {ram.percent} percent, with {ram_used_gb:.2f} of {ram_total_gb:.2f} gigabytes in use. "
            f"The main drive is {disk.percent} percent full."
        )
    except Exception as e:
        return f"I'm sorry, I was unable to retrieve system statistics. Error: {e}"
