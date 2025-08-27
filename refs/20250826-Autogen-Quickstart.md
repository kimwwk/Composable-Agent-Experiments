# Quickstart[#](#quickstart "Link to this heading")

Via AgentChat, you can build applications quickly using preset agents. To illustrate this, we will begin with creating a single agent that can use tools.

First, we need to install the AgentChat and Extension packages.

pip install \-U "autogen-agentchat" "autogen-ext\[openai,azure\]"

Copy to clipboard

This example uses an OpenAI model, however, you can use other models as well. Simply update the `model_client` with the desired model or model client class.

To use Azure OpenAI models and AAD authentication, you can follow the instructions [here](tutorial/models.html#azure-openai). To use other models, see [Models](tutorial/models.html).

from autogen\_agentchat.agents import AssistantAgent
from autogen\_agentchat.ui import Console
from autogen\_ext.models.openai import OpenAIChatCompletionClient

\# Define a model client. You can use other model client that implements
\# the \`ChatCompletionClient\` interface.
model\_client \= OpenAIChatCompletionClient(
    model\="gpt-4o",
    \# api\_key="YOUR\_API\_KEY",
)

\# Define a simple function tool that the agent can use.
\# For this example, we use a fake weather tool for demonstration purposes.
async def get\_weather(city: str) \-> str:
    """Get the weather for a given city."""
    return f"The weather in {city} is 73 degrees and Sunny."

\# Define an AssistantAgent with the model, tool, system message, and reflection enabled.
\# The system message instructs the agent via natural language.
agent \= AssistantAgent(
    name\="weather\_agent",
    model\_client\=model\_client,
    tools\=\[get\_weather\],
    system\_message\="You are a helpful assistant.",
    reflect\_on\_tool\_use\=True,
    model\_client\_stream\=True,  \# Enable streaming tokens from the model client.
)

\# Run the agent and stream the messages to the console.
async def main() \-> None:
    await Console(agent.run\_stream(task\="What is the weather in New York?"))
    \# Close the connection to the model client.
    await model\_client.close()

\# NOTE: if running this inside a Python script you'll need to use asyncio.run(main()).
await main()

Copy to clipboard

\---------- user ----------
What is the weather in New York?
---------- weather\_agent ----------
\[FunctionCall(id='call\_bE5CYAwB7OlOdNAyPjwOkej1', arguments='{"city":"New York"}', name='get\_weather')\]
---------- weather\_agent ----------
\[FunctionExecutionResult(content='The weather in New York is 73 degrees and Sunny.', call\_id='call\_bE5CYAwB7OlOdNAyPjwOkej1', is\_error=False)\]
---------- weather\_agent ----------
The current weather in New York is 73 degrees and sunny.

Copy to clipboard

## What’s Next?[#](#what-s-next "Link to this heading")

Now that you have a basic understanding of how to use a single agent, consider following the [tutorial](tutorial/index.html) for a walkthrough on other features of AgentChat.