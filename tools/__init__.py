# tools/__init__.py - This file makes the 'tools' folder a Python package.

# Import functions from each module to make them easily accessible
from .app_launcher import open_application
from .screenshot import take_screenshot
from .system_cleanup import clean_temp_files
from .system_monitor import get_system_stats
from .web_tools import search_web, open_website
from .deep_clean import deep_clean_system
from .remainder import set_reminder
from .weather import get_weather
from .focus_mode import start_focus_mode, stop_focus_mode
from .maps_tools import get_directions, show_distance
from .youtube_tools import play_youtube_video, search_youtube, play_latest_from_youtube_channel
from .time_based_reminder import set_reminder_at_time
from .email_tool import (
    start_email_flow, 
    add_subject_to_draft, 
    add_body_to_draft, 
    add_attachment_to_draft, 
    send_final_draft,
    review_draft,
    discard_draft
)
__all__ = [
    'open_application',
    'take_screenshot',
    'clean_temp_files',
    'get_system_stats',
    'search_web',
    'open_website',
    'deep_clean_system',
    'set_reminder',
    'get_weather',
    'start_focus_mode',
    'stop_focus_mode',
    'get_directions',
    'show_distance',
    'play_youtube_video',
    'search_youtube',
    'start_email_flow',
    'add_subject_to_draft',
    'add_body_to_draft',
    'add_attachment_to_draft',
    'send_final_draft',
    'set_reminder_at_time',
    'play_latest_from_youtube_channel',
    'review_draft',
    'discard_draft'
]

print("Tools package initialized.")
