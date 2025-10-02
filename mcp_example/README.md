# MCP + Ollama City Time Agent

A simple example of implementing the Model Context Protocol (MCP) with an AI agent powered by Ollama to find times in different cities.

## Overview

This example demonstrates:
- **MCP Server** (`mcp_server.py`): Provides a `get_city_time` tool that returns the current time in major cities
- **MCP Client** (`mcp_client.py`): An AI agent using Ollama that can use the MCP tools to answer questions

## Architecture

```
┌─────────────┐      ┌──────────────┐      ┌─────────────┐
│   User      │─────▶│ MCP Client   │─────▶│ Ollama AI   │
│             │      │ (Python)     │      │ localhost:  │
│             │      │              │      │   9090      │
└─────────────┘      └──────┬───────┘      └─────────────┘
                            │
                            │ stdio
                            │
                     ┌──────▼───────┐
                     │ MCP Server   │
                     │ (City Times) │
                     └──────────────┘
```

## Prerequisites

1. **Python 3.10+** (for zoneinfo support)
2. **Ollama** running on `localhost:9090`
   - Install Ollama from https://ollama.ai
   - Pull a model: `ollama pull llama3.2`
   - Run Ollama on port 9090: `OLLAMA_HOST=0.0.0.0:9090 ollama serve`

## Installation

```bash
cd mcp_example
pip install -r requirements.txt
```

## Usage

### Run the Interactive Demo

```bash
python mcp_client.py
```

This will:
1. Start the MCP server (as a subprocess)
2. Connect the Ollama AI agent to the server
3. Run example queries
4. Enter interactive mode where you can ask questions

### Example Queries

- "What time is it in Tokyo?"
- "What's the current time in London and New York?"
- "Tell me the time in Paris, Berlin, and Sydney"
- "Is it morning or evening in Singapore?"

### Run Just the MCP Server

You can also run the server standalone (it uses stdio protocol):

```bash
python mcp_server.py
```

## Supported Cities

The example includes major cities:
- New York, Los Angeles, Chicago, Toronto
- London, Paris, Berlin, Moscow, Istanbul
- Tokyo, Beijing, Seoul, Hong Kong, Singapore
- Dubai, Mumbai, Bangkok
- Sydney, São Paulo, Mexico City

## How It Works

1. **User asks a question** about city times
2. **Ollama AI** receives the question and decides to use the `get_city_time` tool
3. **MCP Client** calls the tool on the **MCP Server** via stdio
4. **MCP Server** looks up the timezone and returns the current time
5. **Ollama AI** receives the result and formulates a natural language response
6. **User** gets the answer

## Customization

### Change Ollama Model

Edit `mcp_client.py`:
```python
OLLAMA_MODEL = "llama3.2"  # Change to your preferred model
```

### Change Ollama URL

Edit `mcp_client.py`:
```python
OLLAMA_BASE_URL = "http://localhost:9090"  # Change to your Ollama instance
```

### Add More Cities

Edit `mcp_server.py` and add to the `CITY_TIMEZONES` dictionary:
```python
CITY_TIMEZONES = {
    # ... existing cities ...
    "your city": "Your/Timezone",
}
```

Find valid timezone names at: https://en.wikipedia.org/wiki/List_of_tz_database_time_zones

## Files

- `mcp_server.py` - MCP server that provides city time lookup tool
- `mcp_client.py` - MCP client with Ollama AI agent
- `requirements.txt` - Python dependencies
- `README.md` - This file

## Troubleshooting

**Connection Error to Ollama:**
- Make sure Ollama is running on port 9090
- Check with: `curl http://localhost:9090/api/tags`

**ModuleNotFoundError:**
- Make sure you've installed dependencies: `pip install -r requirements.txt`

**City Not Found:**
- Check the supported cities list in the error message
- Add your city to `CITY_TIMEZONES` in `mcp_server.py`

**No Response from AI:**
- The model might not support tool calling well
- Try a different model like `llama3.2` or newer

## License

MIT
