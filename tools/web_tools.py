# tools/web_tools.py - Contains logic for web searches and opening websites.

import webbrowser

def search_web(query: str) -> str:
    """
    Searches the web using the default browser.
    """
    webbrowser.open(f"https://www.google.com/search?q={query}")
    return f"Results for '{query}'."

def open_website(url: str) -> str:
    """
    Opens a specific website URL in the default browser.
    """
    if not url.startswith(('http://', 'https://')):
        url = 'https://' + url
    webbrowser.open(url)
    return f"Opening {url} now."
