#!/usr/bin/env python3
"""
MCP Server that provides city time lookup functionality.
This server exposes a tool that can get the current time in any city.
"""

import asyncio
import json
from datetime import datetime
from typing import Any
from zoneinfo import ZoneInfo, available_timezones

from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent


# Mapping of major cities to their timezones
CITY_TIMEZONES = {
    "new york": "America/New_York",
    "london": "Europe/London",
    "paris": "Europe/Paris",
    "tokyo": "Asia/Tokyo",
    "sydney": "Australia/Sydney",
    "los angeles": "America/Los_Angeles",
    "chicago": "America/Chicago",
    "toronto": "America/Toronto",
    "berlin": "Europe/Berlin",
    "moscow": "Europe/Moscow",
    "dubai": "Asia/Dubai",
    "singapore": "Asia/Singapore",
    "hong kong": "Asia/Hong_Kong",
    "mumbai": "Asia/Kolkata",
    "beijing": "Asia/Shanghai",
    "sao paulo": "America/Sao_Paulo",
    "mexico city": "America/Mexico_City",
    "seoul": "Asia/Seoul",
    "bangkok": "Asia/Bangkok",
    "istanbul": "Europe/Istanbul",
}


def get_city_time(city: str) -> dict[str, Any]:
    """Get the current time in a specific city."""
    city_lower = city.lower().strip()
    
    # Try to find the timezone for the city
    timezone_name = CITY_TIMEZONES.get(city_lower)
    
    if not timezone_name:
        # Try to find partial matches
        for city_name, tz in CITY_TIMEZONES.items():
            if city_lower in city_name or city_name in city_lower:
                timezone_name = tz
                break
    
    if not timezone_name:
        return {
            "error": f"City '{city}' not found in database",
            "available_cities": sorted(CITY_TIMEZONES.keys())
        }
    
    try:
        tz = ZoneInfo(timezone_name)
        current_time = datetime.now(tz)
        
        return {
            "city": city,
            "timezone": timezone_name,
            "current_time": current_time.strftime("%Y-%m-%d %H:%M:%S"),
            "time_12h": current_time.strftime("%I:%M:%S %p"),
            "date": current_time.strftime("%A, %B %d, %Y"),
            "utc_offset": current_time.strftime("%z"),
        }
    except Exception as e:
        return {"error": f"Error getting time for {city}: {str(e)}"}


# Create the MCP server
app = Server("city-time-server")


@app.list_tools()
async def list_tools() -> list[Tool]:
    """List available tools."""
    return [
        Tool(
            name="get_city_time",
            description="Get the current date and time in a specific city. Supports major cities worldwide.",
            inputSchema={
                "type": "object",
                "properties": {
                    "city": {
                        "type": "string",
                        "description": "Name of the city (e.g., 'New York', 'London', 'Tokyo')",
                    }
                },
                "required": ["city"],
            },
        )
    ]


@app.call_tool()
async def call_tool(name: str, arguments: Any) -> list[TextContent]:
    """Handle tool calls."""
    if name != "get_city_time":
        raise ValueError(f"Unknown tool: {name}")
    
    city = arguments.get("city")
    if not city:
        raise ValueError("Missing required argument: city")
    
    result = get_city_time(city)
    
    return [
        TextContent(
            type="text",
            text=json.dumps(result, indent=2)
        )
    ]


async def main():
    """Run the MCP server."""
    async with stdio_server() as (read_stream, write_stream):
        await app.run(
            read_stream,
            write_stream,
            app.create_initialization_options()
        )


if __name__ == "__main__":
    asyncio.run(main())
