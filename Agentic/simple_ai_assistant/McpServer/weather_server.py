from fastmcp import FastMCP
import requests

mcp=FastMCP("Weather Server")

@mcp.tool()
def get_weather(city: str) -> str:
    """returns current weather for a given city"""
    url = f"https://wttr.in/{city}?format=3"
    response = requests.get(url, timeout=10)
    response.raise_for_status()
    return response.text.strip()

mcp.run(show_banner=False)