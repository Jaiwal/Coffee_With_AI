from datetime import datetime 
from urllib.parse import quote
from urllib.request import urlopen


def get_current_time():
    return datetime.now();


def get_weather(city: str) -> str:
    url = f"https://wttr.in/{quote(city.strip())}?format=3"
    with urlopen(url, timeout=10) as response:
        return response.read().decode("utf-8").strip()


def get_city() -> str:
    return "Delhi"


TOOLS=[
    {
        "type":"function",
        "function":
        {
            "name":"get_current_time",
            "description":"returns current time",
            "parameters":{"type":"object","properties":{}}
        }
    },
    {
        "type":"function",
        "function":
        {
            "name":"get_weather",
            "description":"returns current weather for a city",
            "parameters":{
                "type":"object",
                "properties":{"city":{"type":"string","description":"The city to get weather for"}},
                "required":["city"]
            }
        }
    },
    {
        "type":"function",
        "function":
        {
            "name":"get_city",
            "description":"returns the default city, Delhi",
            "parameters":{"type":"object","properties":{}}
        }
    }
]


FUCNTION_NAME_TO_FUNCTION_MAP={
    "get_current_time":get_current_time,
    "get_weather":get_weather,
    "get_city":get_city
}