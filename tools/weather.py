# tools/weather.py - Contains the logic for fetching weather information.

import requests
from config import OPENWEATHER_API_KEY

def get_weather(city: str) -> str:
    """
    Fetches the current weather for a specified city using the OpenWeatherMap API.

    Args:
        city: The name of the city to get the weather for.

    Returns:
        A string describing the weather, or an error message.
    """
    if not OPENWEATHER_API_KEY:
        return "I'm sorry, the weather service is not configured. The API key is missing."

    base_url = "http://api.openweathermap.org/data/2.5/weather"
    params = {
        "q": city,
        "appid": OPENWEATHER_API_KEY,
        "units": "metric" # Use metric units (Celsius)
    }

    try:
        response = requests.get(base_url, params=params)
        response.raise_for_status()  # Raises an HTTPError for bad responses (4xx or 5xx)
        
        data = response.json()
        
        if data.get("cod") != 200:
            return f"I'm sorry, I couldn't find the weather for {city}. Reason: {data.get('message', 'Unknown error')}."

        main = data['main']
        weather = data['weather'][0]
        
        temp = main['temp']
        feels_like = main['feels_like']
        description = weather['description']
        
        # Format the response for LINA to speak
        weather_report = (
            f"The current weather in {city} is {description}. "
            f"The temperature is {temp:.1f} degrees Celsius, but it feels like {feels_like:.1f} degrees."
        )
        return weather_report

    except requests.exceptions.HTTPError as http_err:
        if response.status_code == 404:
            return f"I'm sorry, I couldn't find a city named {city}. Please check the spelling."
        else:
            print(f"🔴 HTTP error fetching weather: {http_err}")
            return f"I couldn't retrieve the weather data due to a server error."
    except Exception as e:
        print(f"🔴 An unexpected error occurred fetching weather: {e}")
        return "I'm sorry, I ran into an unexpected error while fetching the weather."

