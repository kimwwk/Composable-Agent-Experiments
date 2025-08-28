# Messages[#](#messages "Link to this heading")

In AutoGen AgentChat, _messages_ facilitate communication and information exchange with other agents, orchestrators, and applications. AgentChat supports various message types, each designed for specific purposes.

## Types of Messages[#](#types-of-messages "Link to this heading")

At a high level, messages in AgentChat can be categorized into two types: agent-agent messages and an agent’s internal events and messages.

### Agent-Agent Messages[#](#agent-agent-messages "Link to this heading")

AgentChat supports many message types for agent-to-agent communication. They belong to subclasses of the base class [`BaseChatMessage`](../../../reference/python/autogen_agentchat.messages.html#autogen_agentchat.messages.BaseChatMessage "autogen_agentchat.messages.BaseChatMessage"). Concrete subclasses covers basic text and multimodal communication, such as [`TextMessage`](../../../reference/python/autogen_agentchat.messages.html#autogen_agentchat.messages.TextMessage "autogen_agentchat.messages.TextMessage") and [`MultiModalMessage`](../../../reference/python/autogen_agentchat.messages.html#autogen_agentchat.messages.MultiModalMessage "autogen_agentchat.messages.MultiModalMessage").

For example, the following code snippet demonstrates how to create a text message, which accepts a string content and a string source:

from autogen\_agentchat.messages import TextMessage

text\_message \= TextMessage(content\="Hello, world!", source\="User")

Copy to clipboard

Similarly, the following code snippet demonstrates how to create a multimodal message, which accepts a list of strings or [`Image`](../../../reference/python/autogen_core.html#autogen_core.Image "autogen_core.Image") objects:

from io import BytesIO

import requests
from autogen\_agentchat.messages import MultiModalMessage
from autogen\_core import Image as AGImage
from PIL import Image

pil\_image \= Image.open(BytesIO(requests.get("https://picsum.photos/300/200").content))
img \= AGImage(pil\_image)
multi\_modal\_message \= MultiModalMessage(content\=\["Can you describe the content of this image?", img\], source\="User")
img

The [`TextMessage`](../../../reference/python/autogen_agentchat.messages.html#autogen_agentchat.messages.TextMessage "autogen_agentchat.messages.TextMessage") and [`MultiModalMessage`](../../../reference/python/autogen_agentchat.messages.html#autogen_agentchat.messages.MultiModalMessage "autogen_agentchat.messages.MultiModalMessage") we have created can be passed to agents directly via the [`on_messages`](../../../reference/python/autogen_agentchat.base.html#autogen_agentchat.base.ChatAgent.on_messages "autogen_agentchat.base.ChatAgent.on_messages") method, or as tasks given to a team [`run()`](../../../reference/python/autogen_agentchat.teams.html#autogen_agentchat.teams.BaseGroupChat.run "autogen_agentchat.teams.BaseGroupChat.run") method. Messages are also used in the responses of an agent. We will explain these in more detail in [Agents](agents.html) and [Teams](teams.html).

### Internal Events[#](#internal-events "Link to this heading")

AgentChat also supports the concept of `events` - messages that are internal to an agent. These messages are used to communicate events and information on actions _within_ the agent itself, and belong to subclasses of the base class [`BaseAgentEvent`](../../../reference/python/autogen_agentchat.messages.html#autogen_agentchat.messages.BaseAgentEvent "autogen_agentchat.messages.BaseAgentEvent").

Examples of these include [`ToolCallRequestEvent`](../../../reference/python/autogen_agentchat.messages.html#autogen_agentchat.messages.ToolCallRequestEvent "autogen_agentchat.messages.ToolCallRequestEvent"), which indicates that a request was made to call a tool, and [`ToolCallExecutionEvent`](../../../reference/python/autogen_agentchat.messages.html#autogen_agentchat.messages.ToolCallExecutionEvent "autogen_agentchat.messages.ToolCallExecutionEvent"), which contains the results of tool calls.

Typically, events are created by the agent itself and are contained in the [`inner_messages`](../../../reference/python/autogen_agentchat.base.html#autogen_agentchat.base.Response.inner_messages "autogen_agentchat.base.Response.inner_messages") field of the [`Response`](../../../reference/python/autogen_agentchat.base.html#autogen_agentchat.base.Response "autogen_agentchat.base.Response") returned from [`on_messages`](../../../reference/python/autogen_agentchat.base.html#autogen_agentchat.base.ChatAgent.on_messages "autogen_agentchat.base.ChatAgent.on_messages"). If you are building a custom agent and have events that you want to communicate to other entities (e.g., a UI), you can include these in the [`inner_messages`](../../../reference/python/autogen_agentchat.base.html#autogen_agentchat.base.Response.inner_messages "autogen_agentchat.base.Response.inner_messages") field of the [`Response`](../../../reference/python/autogen_agentchat.base.html#autogen_agentchat.base.Response "autogen_agentchat.base.Response"). We will show examples of this in [Custom Agents](../custom-agents.html).

You can read about the full set of messages supported in AgentChat in the [`messages`](../../../reference/python/autogen_agentchat.messages.html#module-autogen_agentchat.messages "autogen_agentchat.messages") module.

## Custom Message Types[#](#custom-message-types "Link to this heading")

You can create custom message types by subclassing the base class [`BaseChatMessage`](../../../reference/python/autogen_agentchat.messages.html#autogen_agentchat.messages.BaseChatMessage "autogen_agentchat.messages.BaseChatMessage") or [`BaseAgentEvent`](../../../reference/python/autogen_agentchat.messages.html#autogen_agentchat.messages.BaseAgentEvent "autogen_agentchat.messages.BaseAgentEvent"). This allows you to define your own message formats and behaviors, tailored to your application. Custom message types are useful when you write custom agents.