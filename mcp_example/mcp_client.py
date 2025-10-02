#!/usr/bin/env python3
"""
MCP Client that uses Ollama as an AI agent to interact with the MCP server.
The AI agent can use the city time lookup tool to answer questions.
"""

import asyncio
import json
from contextlib import AsyncExitStack

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
import httpx


OLLAMA_BASE_URL = "http://localhost:9090"
OLLAMA_MODEL = "llama3.2"  # You can change this to any model you have


class MCPOllamaAgent:
    """An AI agent that uses Ollama and MCP tools."""
    
    def __init__(self, ollama_url: str = OLLAMA_BASE_URL, model: str = OLLAMA_MODEL):
        self.ollama_url = ollama_url
        self.model = model
        self.session: ClientSession | None = None
        self.tools = []
        
    async def connect_to_server(self, server_script_path: str):
        """Connect to the MCP server."""
        server_params = StdioServerParameters(
            command="python",
            args=[server_script_path],
            env=None
        )
        
        stdio_transport = await self.exit_stack.enter_async_context(
            stdio_client(server_params)
        )
        self.stdio, self.write = stdio_transport
        self.session = await self.exit_stack.enter_async_context(
            ClientSession(self.stdio, self.write)
        )
        
        await self.session.initialize()
        
        # Get available tools
        tools_list = await self.session.list_tools()
        self.tools = tools_list.tools
        print(f"Connected to MCP server. Available tools: {[t.name for t in self.tools]}")
    
    async def call_tool(self, tool_name: str, arguments: dict) -> str:
        """Call a tool on the MCP server."""
        result = await self.session.call_tool(tool_name, arguments)
        # Extract text from the result
        if result.content:
            return result.content[0].text
        return ""
    
    def format_tools_for_ollama(self) -> list[dict]:
        """Format MCP tools for Ollama's tool calling format."""
        ollama_tools = []
        for tool in self.tools:
            ollama_tools.append({
                "type": "function",
                "function": {
                    "name": tool.name,
                    "description": tool.description,
                    "parameters": tool.inputSchema
                }
            })
        return ollama_tools
    
    async def chat(self, user_message: str) -> str:
        """Chat with the AI agent, which can use tools to answer questions."""
        messages = [{"role": "user", "content": user_message}]
        
        async with httpx.AsyncClient(timeout=60.0) as client:
            # Initial call to Ollama
            response = await client.post(
                f"{self.ollama_url}/api/chat",
                json={
                    "model": self.model,
                    "messages": messages,
                    "tools": self.format_tools_for_ollama(),
                    "stream": False
                }
            )
            response.raise_for_status()
            result = response.json()
            
            assistant_message = result["message"]
            messages.append(assistant_message)
            
            # Check if the model wants to call tools
            max_iterations = 5
            iteration = 0
            
            while assistant_message.get("tool_calls") and iteration < max_iterations:
                iteration += 1
                print(f"\n🔧 AI is using tools (iteration {iteration})...")
                
                # Execute each tool call
                for tool_call in assistant_message["tool_calls"]:
                    function_name = tool_call["function"]["name"]
                    function_args = tool_call["function"]["arguments"]
                    
                    print(f"   Calling tool: {function_name} with args: {function_args}")
                    
                    # Call the tool via MCP
                    tool_result = await self.call_tool(function_name, function_args)
                    print(f"   Tool result: {tool_result[:100]}...")
                    
                    # Add the tool result to messages
                    messages.append({
                        "role": "tool",
                        "content": tool_result
                    })
                
                # Get the next response from Ollama
                response = await client.post(
                    f"{self.ollama_url}/api/chat",
                    json={
                        "model": self.model,
                        "messages": messages,
                        "tools": self.format_tools_for_ollama(),
                        "stream": False
                    }
                )
                response.raise_for_status()
                result = response.json()
                assistant_message = result["message"]
                messages.append(assistant_message)
            
            # Return the final response
            return assistant_message.get("content", "No response")
    
    async def __aenter__(self):
        self.exit_stack = AsyncExitStack()
        await self.exit_stack.__aenter__()
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self.exit_stack.__aexit__(exc_type, exc_val, exc_tb)


async def main():
    """Main function to run the MCP client with Ollama."""
    import os
    
    # Get the path to the MCP server script
    server_script = os.path.join(os.path.dirname(__file__), "mcp_server.py")
    
    print("🚀 Starting MCP + Ollama Agent Demo")
    print("=" * 50)
    
    async with MCPOllamaAgent() as agent:
        await agent.connect_to_server(server_script)
        
        # Example queries
        queries = [
            "What time is it in Tokyo?",
            "What's the current time in London and New York?",
            "Tell me the time in Paris, Berlin, and Sydney",
        ]
        
        for query in queries:
            print(f"\n📝 User: {query}")
            print("-" * 50)
            response = await agent.chat(query)
            print(f"🤖 Assistant: {response}")
            print("=" * 50)
        
        # Interactive mode
        print("\n💬 Entering interactive mode (type 'quit' to exit)...")
        while True:
            try:
                user_input = input("\n📝 You: ")
                if user_input.lower() in ['quit', 'exit', 'q']:
                    break
                
                response = await agent.chat(user_input)
                print(f"🤖 Assistant: {response}")
            except KeyboardInterrupt:
                break
            except Exception as e:
                print(f"❌ Error: {e}")
    
    print("\n👋 Goodbye!")


if __name__ == "__main__":
    asyncio.run(main())
