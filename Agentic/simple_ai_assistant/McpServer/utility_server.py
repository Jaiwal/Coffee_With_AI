from datetime import datetime
from fastmcp import FastMCP


mcp=FastMCP("Utlity Server")

@mcp.tool()
def get_current_time():
    """Returns the current date and time as formatted string"""
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

@mcp.tool()
def get_user_city():
    """Returns the city where user lives"""
    return "Delhi"

mcp.run(show_banner=False)