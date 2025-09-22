# tools/maps_tools.py - Contains tools for Google Maps integration.

import webbrowser

def get_directions(destination: str, source: str = "my current location") -> str:
    """
    Opens Google Maps in the browser with directions from a source to a destination.
    If the source is not provided, it defaults to the user's current location.

    Args:
        destination: The destination address or place.
        source: The starting address or place. Defaults to "my current location".

    Returns:
        A confirmation string that the directions are being opened.
    """
    try:
        # Construct the Google Maps URL
        maps_url = f"https://www.google.com/maps/dir/{source}/{destination}"
        
        # Open the URL in the default web browser
        webbrowser.open(maps_url)
        
        return f"Alright, pulling up the directions from {source} to {destination}."
        
    except Exception as e:
        print(f"🔴 Error opening Google Maps: {e}")
        return "I'm sorry, I couldn't open Google Maps due to an error."

def show_distance(location_a: str, location_b: str) -> str:
    """
    Opens Google Maps to show the route and distance between two locations.
    It does not fetch the distance directly but opens the browser to display it.

    Args:
        location_a: The first location.
        location_b: The second location.

    Returns:
        A confirmation string that the map is being opened.
    """
    try:
        # This function re-uses the get_directions logic, as the directions page
        # is the best way to visualize distance.
        return get_directions(destination=location_b, source=location_a)
        
    except Exception as e:
        print(f"🔴 Error showing distance on map: {e}")
        return "I seem to have run into a problem showing the distance on the map."
