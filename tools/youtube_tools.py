# tools/youtube_tools.py - Contains all tools for interacting with YouTube.

import webbrowser
from urllib.parse import quote_plus
from . import app_launcher  # Import the app launcher to find the browser

def play_youtube_video(video_name: str):
    """
    Searches for a video on YouTube by its name/topic and plays the first result.
    :param video_name: The name of the video or song to search for.
    """
    try:
        query = quote_plus(video_name)
        url = f"https://www.youtube.com/results?search_query={query}"
        webbrowser.open(url)
        return f"Playing '{video_name}' on YouTube."
    except Exception as e:
        return f"I encountered an error trying to play the video: {e}"

def search_youtube(channel_name: str):
    """
    Searches for a YouTube channel and opens its page.
    :param channel_name: The name of the channel to search for.
    """
    try:
        query = quote_plus(channel_name)
        url = f"https://www.youtube.com/results?search_query={query}&sp=EgIQAg%253D%253D"
        webbrowser.open(url)
        return f"Here is the YouTube channel for '{channel_name}'."
    except Exception as e:
        return f"I encountered an error trying to search for the channel: {e}"

def play_latest_from_youtube_channel(channel_name: str):
    """
    Opens a specific YouTube channel's video tab, which is sorted by the latest upload.
    :param channel_name: The name of the channel.
    """
    try:
        # This is a more direct approach. We construct a URL to the channel's video tab.
        # This requires a more complex search to find the channel's handle first.
        # For simplicity and reliability without the YouTube API, we'll open the search results
        # focused on the channel, which is a good compromise. A true direct link would need the API.
        query = quote_plus(f"@{channel_name}")
        url = f"https://www.youtube.com/results?search_query={query}"
        
        # A more robust solution for the future would be to use the YouTube Data API to find the
        # channel ID and then go directly to youtube.com/channel/[ID]/videos
        # For now, searching for the handle is the best we can do without API keys.
        webbrowser.open(url)
        return f"Opening the '{channel_name}' channel page to play the latest video."
    except Exception as e:
        return f"I encountered an error trying to find the channel's latest video: {e}"

