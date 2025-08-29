#!/usr/bin/env python3
"""
Basic AutoGen quickstart example to verify setup works.
Based on: https://microsoft.github.io/autogen/stable/user-guide/agentchat-user-guide/quickstart.html
"""

import asyncio
import os
from dotenv import load_dotenv
from autogen_agentchat.agents import AssistantAgent
from autogen_agentchat.ui import Console
from autogen_ext.models.openai import OpenAIChatCompletionClient

# Load environment variables from .env file
load_dotenv()


async def get_weather(city: str) -> str:
    """Get the weather for a given city."""
    return f"The weather in {city} is 73 degrees and Sunny."


async def main() -> None:
    # Define a model client
    model_client = OpenAIChatCompletionClient(
        model="gpt-4o",
        # api_key will be read from OPENAI_API_KEY env var
    )
    
    # Define an AssistantAgent with the model, tool, and system message
    agent = AssistantAgent(
        name="weather_agent",
        model_client=model_client,
        tools=[get_weather],
        system_message="You are a helpful assistant.",
        reflect_on_tool_use=True,
        model_client_stream=True,
    )
    
    # Run the agent and stream the messages to the console
    await Console(agent.run_stream(task="What is the weather in New York?"))
    await Console(agent.run_stream(task="What did you just say?"))
    agent_state = await agent.save_state()
    print(agent_state)
    
    # Close the connection to the model client
    await model_client.close()


if __name__ == "__main__":
    asyncio.run(main())