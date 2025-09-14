# Workbench (and MCP)[#](#workbench-and-mcp "Link to this heading")

A [`Workbench`](../../../reference/python/autogen_core.tools.html#autogen_core.tools.Workbench "autogen_core.tools.Workbench") provides a collection of tools that share state and resources. Different from [`Tool`](../../../reference/python/autogen_core.tools.html#autogen_core.tools.Tool "autogen_core.tools.Tool"), which provides an interface to a single tool, a workbench provides an interface to call different tools and receive results as the same types.

## Using Workbench[#](#using-workbench "Link to this heading")

Here is an example of how to create an agent using [`Workbench`](../../../reference/python/autogen_core.tools.html#autogen_core.tools.Workbench "autogen_core.tools.Workbench").

import json
from dataclasses import dataclass
from typing import List

from autogen\_core import (
    FunctionCall,
    MessageContext,
    RoutedAgent,
    message\_handler,
)
from autogen\_core.model\_context import ChatCompletionContext
from autogen\_core.models import (
    AssistantMessage,
    ChatCompletionClient,
    FunctionExecutionResult,
    FunctionExecutionResultMessage,
    LLMMessage,
    SystemMessage,
    UserMessage,
)
from autogen\_core.tools import ToolResult, Workbench

Copy to clipboard

@dataclass
class Message:
    content: str

class WorkbenchAgent(RoutedAgent):
    def \_\_init\_\_(
        self, model\_client: ChatCompletionClient, model\_context: ChatCompletionContext, workbench: Workbench
    ) \-> None:
        super().\_\_init\_\_("An agent with a workbench")
        self.\_system\_messages: List\[LLMMessage\] \= \[SystemMessage(content\="You are a helpful AI assistant.")\]
        self.\_model\_client \= model\_client
        self.\_model\_context \= model\_context
        self.\_workbench \= workbench

    @message\_handler
    async def handle\_user\_message(self, message: Message, ctx: MessageContext) \-> Message:
        \# Add the user message to the model context.
        await self.\_model\_context.add\_message(UserMessage(content\=message.content, source\="user"))
        print("---------User Message-----------")
        print(message.content)

        \# Run the chat completion with the tools.
        create\_result \= await self.\_model\_client.create(
            messages\=self.\_system\_messages + (await self.\_model\_context.get\_messages()),
            tools\=(await self.\_workbench.list\_tools()),
            cancellation\_token\=ctx.cancellation\_token,
        )

        \# Run tool call loop.
        while isinstance(create\_result.content, list) and all(
            isinstance(call, FunctionCall) for call in create\_result.content
        ):
            print("---------Function Calls-----------")
            for call in create\_result.content:
                print(call)

            \# Add the function calls to the model context.
            await self.\_model\_context.add\_message(AssistantMessage(content\=create\_result.content, source\="assistant"))

            \# Call the tools using the workbench.
            print("---------Function Call Results-----------")
            results: List\[ToolResult\] \= \[\]
            for call in create\_result.content:
                result \= await self.\_workbench.call\_tool(
                    call.name, arguments\=json.loads(call.arguments), cancellation\_token\=ctx.cancellation\_token
                )
                results.append(result)
                print(result)

            \# Add the function execution results to the model context.
            await self.\_model\_context.add\_message(
                FunctionExecutionResultMessage(
                    content\=\[
                        FunctionExecutionResult(
                            call\_id\=call.id,
                            content\=result.to\_text(),
                            is\_error\=result.is\_error,
                            name\=result.name,
                        )
                        for call, result in zip(create\_result.content, results, strict\=False)
                    \]
                )
            )

            \# Run the chat completion again to reflect on the history and function execution results.
            create\_result \= await self.\_model\_client.create(
                messages\=self.\_system\_messages + (await self.\_model\_context.get\_messages()),
                tools\=(await self.\_workbench.list\_tools()),
                cancellation\_token\=ctx.cancellation\_token,
            )

        \# Now we have a single message as the result.
        assert isinstance(create\_result.content, str)

        print("---------Final Response-----------")
        print(create\_result.content)

        \# Add the assistant message to the model context.
        await self.\_model\_context.add\_message(AssistantMessage(content\=create\_result.content, source\="assistant"))

        \# Return the result as a message.
        return Message(content\=create\_result.content)

Copy to clipboard

In this example, the agent calls the tools provided by the workbench in a loop until the model returns a final answer.

## MCP Workbench[#](#mcp-workbench "Link to this heading")

[Model Context Protocol (MCP)](https://modelcontextprotocol.io/) is a protocol for providing tools and resources to language models. An MCP server hosts a set of tools and manages their state, while an MCP client operates from the side of the language model and communicates with the server to access the tools, and to provide the language model with the context it needs to use the tools effectively.

In AutoGen, we provide [`McpWorkbench`](../../../reference/python/autogen_ext.tools.mcp.html#autogen_ext.tools.mcp.McpWorkbench "autogen_ext.tools.mcp.McpWorkbench") that implements an MCP client. You can use it to create an agent that uses tools provided by MCP servers.

## Web Browsing Agent using Playwright MCP[#](#web-browsing-agent-using-playwright-mcp "Link to this heading")

Here is an example of how we can use the [Playwright MCP server](https://github.com/microsoft/playwright-mcp) and the `WorkbenchAgent` class to create a web browsing agent.

You may need to install the browser dependencies for Playwright.

\# npx playwright install chrome

Copy to clipboard

Start the Playwright MCP server in a terminal.

\# npx @playwright/mcp@latest --port 8931

Copy to clipboard

Then, create the agent using the `WorkbenchAgent` class and [`McpWorkbench`](../../../reference/python/autogen_ext.tools.mcp.html#autogen_ext.tools.mcp.McpWorkbench "autogen_ext.tools.mcp.McpWorkbench") with the Playwright MCP server URL.

from autogen\_core import AgentId, SingleThreadedAgentRuntime
from autogen\_core.model\_context import BufferedChatCompletionContext
from autogen\_ext.models.openai import OpenAIChatCompletionClient
from autogen\_ext.tools.mcp import McpWorkbench, SseServerParams

playwright\_server\_params \= SseServerParams(
    url\="http://localhost:8931/sse",
)

\# Start the workbench in a context manager.
\# You can also start and stop the workbench using \`workbench.start()\` and \`workbench.stop()\`.
async with McpWorkbench(playwright\_server\_params) as workbench:  \# type: ignore
    \# Create a single-threaded agent runtime.
    runtime \= SingleThreadedAgentRuntime()

    \# Register the agent with the runtime.
    await WorkbenchAgent.register(
        runtime\=runtime,
        type\="WebAgent",
        factory\=lambda: WorkbenchAgent(
            model\_client\=OpenAIChatCompletionClient(model\="gpt-4.1-nano"),
            model\_context\=BufferedChatCompletionContext(buffer\_size\=10),
            workbench\=workbench,
        ),
    )

    \# Start the runtime.
    runtime.start()

    \# Send a message to the agent.
    await runtime.send\_message(
        Message(content\="Use Bing to find out the address of Microsoft Building 99"),
        recipient\=AgentId("WebAgent", "default"),
    )

    \# Stop the runtime.
    await runtime.stop()