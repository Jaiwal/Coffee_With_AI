from datetime import datetime 
from urllib.parse import quote
import requests
from Utilities.utilities import log
import json

def get_current_time():
    return datetime.now();


def get_weather(city: str) -> str:
    url = f"https://wttr.in/{city}?format=3"
    response = requests.get(url, timeout=10)
    response.raise_for_status()
    return response.text.strip()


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

def run_tool(tool_call):
    func_name=tool_call.function.name
    try:
        func_args=json.loads(tool_call.function.arguments or "{}")
        log(f"Calling 🔧{func_name} with args: {func_args}")
        fn=FUCNTION_NAME_TO_FUNCTION_MAP[func_name]
        result=fn(**func_args)
    except Exception as e:
        result=f"Error when running {func_name}:{e}"

    log(f" 👉🏻{func_name}: {result}")
    return result