# Enhanced time and weather tool

from langchain.tools import tool
from datetime import datetime
import pytz
import requests
import json

@tool
def get_time(city: str) -> str:
    """Returns the current time in any major city worldwide."""
    try:
        # Expanded timezone database
        city_timezones = {
            # Americas
            "new york": "America/New_York", "nyc": "America/New_York",
            "los angeles": "America/Los_Angeles", "la": "America/Los_Angeles",
            "chicago": "America/Chicago", "toronto": "America/Toronto",
            "vancouver": "America/Vancouver", "mexico city": "America/Mexico_City",
            "sao paulo": "America/Sao_Paulo", "buenos aires": "America/Argentina/Buenos_Aires",
            
            # Europe
            "london": "Europe/London", "paris": "Europe/Paris",
            "berlin": "Europe/Berlin", "rome": "Europe/Rome",
            "madrid": "Europe/Madrid", "amsterdam": "Europe/Amsterdam",
            "moscow": "Europe/Moscow", "stockholm": "Europe/Stockholm",
            
            # Asia
            "tokyo": "Asia/Tokyo", "beijing": "Asia/Shanghai",
            "shanghai": "Asia/Shanghai", "hong kong": "Asia/Hong_Kong",
            "singapore": "Asia/Singapore", "mumbai": "Asia/Kolkata",
            "delhi": "Asia/Kolkata", "dubai": "Asia/Dubai",
            "seoul": "Asia/Seoul", "bangkok": "Asia/Bangkok",
            
            # Oceania
            "sydney": "Australia/Sydney", "melbourne": "Australia/Melbourne",
            "perth": "Australia/Perth", "auckland": "Pacific/Auckland",
            
            # Africa
            "cairo": "Africa/Cairo", "johannesburg": "Africa/Johannesburg",
            "lagos": "Africa/Lagos", "nairobi": "Africa/Nairobi"
        }
        
        city_key = city.lower().strip()
        if city_key not in city_timezones:
            return f"Sorry, I don't have timezone data for {city}. I support major cities worldwide including New York, London, Tokyo, Sydney, Paris, Berlin, and many more."

        timezone = pytz.timezone(city_timezones[city_key])
        now = datetime.now(timezone)
        current_time = now.strftime("%I:%M %p")
        current_date = now.strftime("%A, %B %d, %Y")
        
        return f"The current time in {city.title()} is {current_time} on {current_date}."
    except Exception as e:
        return f"Error getting time for {city}: {e}"

@tool
def get_weather(city: str) -> str:
    """Get current weather information for any city using OpenWeatherMap API."""
    try:
        # You'll need to get a free API key from https://openweathermap.org/api
        api_key = "YOUR_OPENWEATHER_API_KEY"  # Replace with actual API key
        
        if api_key == "YOUR_OPENWEATHER_API_KEY":
            return "Weather service requires an API key. Please get a free key from OpenWeatherMap and update the configuration."
        
        base_url = "http://api.openweathermap.org/data/2.5/weather"
        params = {
            "q": city,
            "appid": api_key,
            "units": "metric"
        }
        
        response = requests.get(base_url, params=params)
        data = response.json()
        
        if response.status_code == 200:
            temp = data["main"]["temp"]
            feels_like = data["main"]["feels_like"]
            humidity = data["main"]["humidity"]
            description = data["weather"][0]["description"]
            
            return f"Weather in {city.title()}: {description.title()}, {temp}°C (feels like {feels_like}°C), humidity {humidity}%"
        else:
            return f"Could not get weather data for {city}. Please check the city name."
            
    except Exception as e:
        return f"Error getting weather for {city}: {e}"
