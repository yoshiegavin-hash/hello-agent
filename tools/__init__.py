from tools.weather_tool import get_weather
from tools.attraction_tool import get_attraction

available_tools = {
    "get_weather": get_weather,
    "get_attraction": get_attraction,
}

print("[OK] Tools registered!")
