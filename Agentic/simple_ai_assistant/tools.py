from datetime import datetime 
from urllib.parse import quote
import requests
from Utilities.utilities import log
import json

from rag import search

def get_current_time():
    return datetime.now();


def get_weather(city: str) -> str:
    url = f"https://wttr.in/{city}?format=3"
    response = requests.get(url, timeout=10)
    response.raise_for_status()
    return response.text.strip()


def get_city() -> str:
    return "Delhi"

def search_knowledge_base(query):
    result=search(query, top_k=2)
    log(f"knowledge base search for {query}")

    for r in result:
        log(f"{r['source']} -#{r['chunk_id']}-{r['score']:.2f}")

    blocks=[]
    for r in result:
        sourcefilename=r["source"]
        chunk_id=r["chunk_id"]
        chunktext=r["text"]

        header=f"[{sourcefilename} -#{chunk_id}]"
        block=f"{header}\n{chunktext}"
        blocks.append(block)

    return "\n\n".join(blocks)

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
    },
    {
        "type":"function",
        "function":
        {
            "name":"search_knowledge_base",
            "description":"searches the zorvex technology company knowledge base for relevant information like: leave, medical, HR, maternity, paternity, benefits, policies and returns the most relevant passage with their source",
            "parameters":{
                "type":"object",
                "properties":{"query":{"type":"string","description":"The users questions rewritten as self contained search query"}},
                "required":["query"]
            }
        }
    }
]


FUCNTION_NAME_TO_FUNCTION_MAP={
    "get_current_time":get_current_time,
    "get_weather":get_weather,
    "get_city":get_city,
    "search_knowledge_base":search_knowledge_base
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