# Tools[#](#tools "Link to this heading")

Tools are code that can be executed by an agent to perform actions. A tool can be a simple function such as a calculator, or an API call to a third-party service such as stock price lookup or weather forecast. In the context of AI agents, tools are designed to be executed by agents in response to model-generated function calls.

AutoGen provides the [`autogen_core.tools`](../../../reference/python/autogen_core.tools.html#module-autogen_core.tools "autogen_core.tools") module with a suite of built-in tools and utilities for creating and running custom tools.

## Built-in Tools[#](#built-in-tools "Link to this heading")

One of the built-in tools is the [`PythonCodeExecutionTool`](../../../reference/python/autogen_ext.tools.code_execution.html#autogen_ext.tools.code_execution.PythonCodeExecutionTool "autogen_ext.tools.code_execution.PythonCodeExecutionTool"), which allows agents to execute Python code snippets.

Here is how you create the tool and use it.

from autogen\_core import CancellationToken
from autogen\_ext.code\_executors.docker import DockerCommandLineCodeExecutor
from autogen\_ext.tools.code\_execution import PythonCodeExecutionTool

\# Create the tool.
code\_executor \= DockerCommandLineCodeExecutor()
await code\_executor.start()
code\_execution\_tool \= PythonCodeExecutionTool(code\_executor)
cancellation\_token \= CancellationToken()

\# Use the tool directly without an agent.
code \= "print('Hello, world!')"
result \= await code\_execution\_tool.run\_json({"code": code}, cancellation\_token)
print(code\_execution\_tool.return\_value\_as\_string(result))

Copy to clipboard

Hello, world!

Copy to clipboard

The [`DockerCommandLineCodeExecutor`](../../../reference/python/autogen_ext.code_executors.docker.html#autogen_ext.code_executors.docker.DockerCommandLineCodeExecutor "autogen_ext.code_executors.docker.DockerCommandLineCodeExecutor") class is a built-in code executor that runs Python code snippets in a subprocess in the command line environment of a docker container. The [`PythonCodeExecutionTool`](../../../reference/python/autogen_ext.tools.code_execution.html#autogen_ext.tools.code_execution.PythonCodeExecutionTool "autogen_ext.tools.code_execution.PythonCodeExecutionTool") class wraps the code executor and provides a simple interface to execute Python code snippets.

Examples of other built-in tools

*   [`LocalSearchTool`](../../../reference/python/autogen_ext.tools.graphrag.html#autogen_ext.tools.graphrag.LocalSearchTool "autogen_ext.tools.graphrag.LocalSearchTool") and [`GlobalSearchTool`](../../../reference/python/autogen_ext.tools.graphrag.html#autogen_ext.tools.graphrag.GlobalSearchTool "autogen_ext.tools.graphrag.GlobalSearchTool") for using [GraphRAG](https://github.com/microsoft/graphrag).
    
*   [`mcp_server_tools`](../../../reference/python/autogen_ext.tools.mcp.html#autogen_ext.tools.mcp.mcp_server_tools "autogen_ext.tools.mcp.mcp_server_tools") for using [Model Context Protocol (MCP)](https://modelcontextprotocol.io/introduction) servers as tools.
    
*   [`HttpTool`](../../../reference/python/autogen_ext.tools.http.html#autogen_ext.tools.http.HttpTool "autogen_ext.tools.http.HttpTool") for making HTTP requests to REST APIs.
    
*   [`LangChainToolAdapter`](../../../reference/python/autogen_ext.tools.langchain.html#autogen_ext.tools.langchain.LangChainToolAdapter "autogen_ext.tools.langchain.LangChainToolAdapter") for using LangChain tools.
    

## Custom Function Tools[#](#custom-function-tools "Link to this heading")

A tool can also be a simple Python function that performs a specific action. To create a custom function tool, you just need to create a Python function and use the [`FunctionTool`](../../../reference/python/autogen_core.tools.html#autogen_core.tools.FunctionTool "autogen_core.tools.FunctionTool") class to wrap it.

The [`FunctionTool`](../../../reference/python/autogen_core.tools.html#autogen_core.tools.FunctionTool "autogen_core.tools.FunctionTool") class uses descriptions and type annotations to inform the LLM when and how to use a given function. The description provides context about the function’s purpose and intended use cases, while type annotations inform the LLM about the expected parameters and return type.

For example, a simple tool to obtain the stock price of a company might look like this:

import random

from autogen\_core import CancellationToken
from autogen\_core.tools import FunctionTool
from typing\_extensions import Annotated

async def get\_stock\_price(ticker: str, date: Annotated\[str, "Date in YYYY/MM/DD"\]) \-> float:
    \# Returns a random stock price for demonstration purposes.
    return random.uniform(10, 200)

\# Create a function tool.
stock\_price\_tool \= FunctionTool(get\_stock\_price, description\="Get the stock price.")

\# Run the tool.
cancellation\_token \= CancellationToken()
result \= await stock\_price\_tool.run\_json({"ticker": "AAPL", "date": "2021/01/01"}, cancellation\_token)

\# Print the result.
print(stock\_price\_tool.return\_value\_as\_string(result))

Copy to clipboard

143.83831971965762

Copy to clipboard

## Calling Tools with Model Clients[#](#calling-tools-with-model-clients "Link to this heading")

In AutoGen, every tool is a subclass of [`BaseTool`](../../../reference/python/autogen_core.tools.html#autogen_core.tools.BaseTool "autogen_core.tools.BaseTool"), which automatically generates the JSON schema for the tool. For example, to get the JSON schema for the `stock_price_tool`, we can use the [`schema`](../../../reference/python/autogen_core.tools.html#autogen_core.tools.BaseTool.schema "autogen_core.tools.BaseTool.schema") property.

stock\_price\_tool.schema

Copy to clipboard

{'name': 'get\_stock\_price',
 'description': 'Get the stock price.',
 'parameters': {'type': 'object',
  'properties': {'ticker': {'description': 'ticker',
    'title': 'Ticker',
    'type': 'string'},
   'date': {'description': 'Date in YYYY/MM/DD',
    'title': 'Date',
    'type': 'string'}},
  'required': \['ticker', 'date'\],
  'additionalProperties': False},
 'strict': False}

Copy to clipboard

Model clients use the JSON schema of the tools to generate tool calls.

Here is an example of how to use the [`FunctionTool`](../../../reference/python/autogen_core.tools.html#autogen_core.tools.FunctionTool "autogen_core.tools.FunctionTool") class with a [`OpenAIChatCompletionClient`](../../../reference/python/autogen_ext.models.openai.html#autogen_ext.models.openai.OpenAIChatCompletionClient "autogen_ext.models.openai.OpenAIChatCompletionClient"). Other model client classes can be used in a similar way. See [Model Clients](model-clients.html) for more details.

import json

from autogen\_core.models import AssistantMessage, FunctionExecutionResult, FunctionExecutionResultMessage, UserMessage
from autogen\_ext.models.openai import OpenAIChatCompletionClient

\# Create the OpenAI chat completion client. Using OPENAI\_API\_KEY from environment variable.
model\_client \= OpenAIChatCompletionClient(model\="gpt-4o-mini")

\# Create a user message.
user\_message \= UserMessage(content\="What is the stock price of AAPL on 2021/01/01?", source\="user")

\# Run the chat completion with the stock\_price\_tool defined above.
cancellation\_token \= CancellationToken()
create\_result \= await model\_client.create(
    messages\=\[user\_message\], tools\=\[stock\_price\_tool\], cancellation\_token\=cancellation\_token
)
create\_result.content

Copy to clipboard

\[FunctionCall(id='call\_tpJ5J1Xoxi84Sw4v0scH0qBM', arguments='{"ticker":"AAPL","date":"2021/01/01"}', name='get\_stock\_price')\]

Copy to clipboard

What is actually going on under the hood of the call to the [`create`](../../../reference/python/autogen_ext.models.openai.html#autogen_ext.models.openai.BaseOpenAIChatCompletionClient.create "autogen_ext.models.openai.BaseOpenAIChatCompletionClient.create") method? The model client takes the list of tools and generates a JSON schema for the parameters of each tool. Then, it generates a request to the model API with the tool’s JSON schema and the other messages to obtain a result.

Many models, such as OpenAI’s GPT-4o and Llama-3.2, are trained to produce tool calls in the form of structured JSON strings that conform to the JSON schema of the tool. AutoGen’s model clients then parse the model’s response and extract the tool call from the JSON string.

The result is a list of [`FunctionCall`](../../../reference/python/autogen_core.html#autogen_core.FunctionCall "autogen_core.FunctionCall") objects, which can be used to run the corresponding tools.

We use `json.loads` to parse the JSON string in the [`arguments`](../../../reference/python/autogen_core.html#autogen_core.FunctionCall.arguments "autogen_core.FunctionCall.arguments") field into a Python dictionary. The [`run_json()`](../../../reference/python/autogen_core.tools.html#autogen_core.tools.BaseTool.run_json "autogen_core.tools.BaseTool.run_json") method takes the dictionary and runs the tool with the provided arguments.

assert isinstance(create\_result.content, list)
arguments \= json.loads(create\_result.content\[0\].arguments)  \# type: ignore
tool\_result \= await stock\_price\_tool.run\_json(arguments, cancellation\_token)
tool\_result\_str \= stock\_price\_tool.return\_value\_as\_string(tool\_result)
tool\_result\_str

Copy to clipboard

'32.381250753393104'

Copy to clipboard

Now you can make another model client call to have the model generate a reflection on the result of the tool execution.

The result of the tool call is wrapped in a [`FunctionExecutionResult`](../../../reference/python/autogen_core.models.html#autogen_core.models.FunctionExecutionResult "autogen_core.models.FunctionExecutionResult") object, which contains the result of the tool execution and the ID of the tool that was called. The model client can use this information to generate a reflection on the result of the tool execution.

\# Create a function execution result
exec\_result \= FunctionExecutionResult(
    call\_id\=create\_result.content\[0\].id,  \# type: ignore
    content\=tool\_result\_str,
    is\_error\=False,
    name\=stock\_price\_tool.name,
)

\# Make another chat completion with the history and function execution result message.
messages \= \[
    user\_message,
    AssistantMessage(content\=create\_result.content, source\="assistant"),  \# assistant message with tool call
    FunctionExecutionResultMessage(content\=\[exec\_result\]),  \# function execution result message
\]
create\_result \= await model\_client.create(messages\=messages, cancellation\_token\=cancellation\_token)  \# type: ignore
print(create\_result.content)
await model\_client.close()

Copy to clipboard

The stock price of AAPL (Apple Inc.) on January 1, 2021, was approximately $32.38.

Copy to clipboard

## Tool-Equipped Agent[#](#tool-equipped-agent "Link to this heading")

Putting the model client and the tools together, you can create a tool-equipped agent that can use tools to perform actions, and reflect on the results of those actions.

Note

The Core API is designed to be minimal and you need to build your own agent logic around model clients and tools. For “pre-built” agents that can use tools, please refer to the [AgentChat API](../../agentchat-user-guide/index.html).

import asyncio
import json
from dataclasses import dataclass
from typing import List

from autogen\_core import (
    AgentId,
    FunctionCall,
    MessageContext,
    RoutedAgent,
    SingleThreadedAgentRuntime,
    message\_handler,
)
from autogen\_core.models import (
    ChatCompletionClient,
    LLMMessage,
    SystemMessage,
    UserMessage,
)
from autogen\_core.tools import FunctionTool, Tool
from autogen\_ext.models.openai import OpenAIChatCompletionClient

@dataclass
class Message:
    content: str

class ToolUseAgent(RoutedAgent):
    def \_\_init\_\_(self, model\_client: ChatCompletionClient, tool\_schema: List\[Tool\]) \-> None:
        super().\_\_init\_\_("An agent with tools")
        self.\_system\_messages: List\[LLMMessage\] \= \[SystemMessage(content\="You are a helpful AI assistant.")\]
        self.\_model\_client \= model\_client
        self.\_tools \= tool\_schema

    @message\_handler
    async def handle\_user\_message(self, message: Message, ctx: MessageContext) \-> Message:
        \# Create a session of messages.
        session: List\[LLMMessage\] \= self.\_system\_messages + \[UserMessage(content\=message.content, source\="user")\]

        \# Run the chat completion with the tools.
        create\_result \= await self.\_model\_client.create(
            messages\=session,
            tools\=self.\_tools,
            cancellation\_token\=ctx.cancellation\_token,
        )

        \# If there are no tool calls, return the result.
        if isinstance(create\_result.content, str):
            return Message(content\=create\_result.content)
        assert isinstance(create\_result.content, list) and all(
            isinstance(call, FunctionCall) for call in create\_result.content
        )

        \# Add the first model create result to the session.
        session.append(AssistantMessage(content\=create\_result.content, source\="assistant"))

        \# Execute the tool calls.
        results \= await asyncio.gather(
            \*\[self.\_execute\_tool\_call(call, ctx.cancellation\_token) for call in create\_result.content\]
        )

        \# Add the function execution results to the session.
        session.append(FunctionExecutionResultMessage(content\=results))

        \# Run the chat completion again to reflect on the history and function execution results.
        create\_result \= await self.\_model\_client.create(
            messages\=session,
            cancellation\_token\=ctx.cancellation\_token,
        )
        assert isinstance(create\_result.content, str)

        \# Return the result as a message.
        return Message(content\=create\_result.content)

    async def \_execute\_tool\_call(
        self, call: FunctionCall, cancellation\_token: CancellationToken
    ) \-> FunctionExecutionResult:
        \# Find the tool by name.
        tool \= next((tool for tool in self.\_tools if tool.name \== call.name), None)
        assert tool is not None

        \# Run the tool and capture the result.
        try:
            arguments \= json.loads(call.arguments)
            result \= await tool.run\_json(arguments, cancellation\_token)
            return FunctionExecutionResult(
                call\_id\=call.id, content\=tool.return\_value\_as\_string(result), is\_error\=False, name\=tool.name
            )
        except Exception as e:
            return FunctionExecutionResult(call\_id\=call.id, content\=str(e), is\_error\=True, name\=tool.name)

Copy to clipboard

When handling a user message, the `ToolUseAgent` class first use the model client to generate a list of function calls to the tools, and then run the tools and generate a reflection on the results of the tool execution. The reflection is then returned to the user as the agent’s response.

To run the agent, let’s create a runtime and register the agent with the runtime.

\# Create the model client.
model\_client \= OpenAIChatCompletionClient(model\="gpt-4o-mini")
\# Create a runtime.
runtime \= SingleThreadedAgentRuntime()
\# Create the tools.
tools: List\[Tool\] \= \[FunctionTool(get\_stock\_price, description\="Get the stock price.")\]
\# Register the agents.
await ToolUseAgent.register(
    runtime,
    "tool\_use\_agent",
    lambda: ToolUseAgent(
        model\_client\=model\_client,
        tool\_schema\=tools,
    ),
)

Copy to clipboard

AgentType(type='tool\_use\_agent')

Copy to clipboard

This example uses the [`OpenAIChatCompletionClient`](../../../reference/python/autogen_ext.models.openai.html#autogen_ext.models.openai.OpenAIChatCompletionClient "autogen_ext.models.openai.OpenAIChatCompletionClient"), for Azure OpenAI and other clients, see [Model Clients](model-clients.html). Let’s test the agent with a question about stock price.

\# Start processing messages.
runtime.start()
\# Send a direct message to the tool agent.
tool\_use\_agent \= AgentId("tool\_use\_agent", "default")
response \= await runtime.send\_message(Message("What is the stock price of NVDA on 2024/06/01?"), tool\_use\_agent)
print(response.content)
\# Stop processing messages.
await runtime.stop()
await model\_client.close()

Copy to clipboard

The stock price of NVIDIA (NVDA) on June 1, 2024, was approximately $140.05.

Copy to clipboard