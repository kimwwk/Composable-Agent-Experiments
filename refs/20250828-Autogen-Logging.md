# Logging[#](#logging "Link to this heading")

AutoGen uses Python’s built-in [`logging`](https://docs.python.org/3/library/logging.html) module.

There are two kinds of logging:

*   **Trace logging**: This is used for debugging and is human readable messages to indicate what is going on. This is intended for a developer to understand what is happening in the code. The content and format of these logs should not be depended on by other systems.
    
    *   Name: [`TRACE_LOGGER_NAME`](../../../reference/python/autogen_core.html#autogen_core.TRACE_LOGGER_NAME "autogen_core.TRACE_LOGGER_NAME").
        
*   **Structured logging**: This logger emits structured events that can be consumed by other systems. The content and format of these logs can be depended on by other systems.
    
    *   Name: [`EVENT_LOGGER_NAME`](../../../reference/python/autogen_core.html#autogen_core.EVENT_LOGGER_NAME "autogen_core.EVENT_LOGGER_NAME").
        
    *   See the module [`autogen_core.logging`](../../../reference/python/autogen_core.logging.html#module-autogen_core.logging "autogen_core.logging") to see the available events.
        
*   [`ROOT_LOGGER_NAME`](../../../reference/python/autogen_core.html#autogen_core.ROOT_LOGGER_NAME "autogen_core.ROOT_LOGGER_NAME") can be used to enable or disable all logs.
    

## Enabling logging output[#](#enabling-logging-output "Link to this heading")

To enable trace logging, you can use the following code:

import logging

from autogen\_core import TRACE\_LOGGER\_NAME

logging.basicConfig(level\=logging.WARNING)
logger \= logging.getLogger(TRACE\_LOGGER\_NAME)
logger.addHandler(logging.StreamHandler())
logger.setLevel(logging.DEBUG)

Copy to clipboard

To enable structured logging, you can use the following code:

import logging

from autogen\_core import EVENT\_LOGGER\_NAME

logging.basicConfig(level\=logging.WARNING)
logger \= logging.getLogger(EVENT\_LOGGER\_NAME)
logger.addHandler(logging.StreamHandler())
logger.setLevel(logging.INFO)

Copy to clipboard

### Structured logging[#](#structured-logging "Link to this heading")

Structured logging allows you to write handling logic that deals with the actual events including all fields rather than just a formatted string.

For example, if you had defined this custom event and were emitting it. Then you could write the following handler to receive it.

import logging
from dataclasses import dataclass

@dataclass
class MyEvent:
    timestamp: str
    message: str

class MyHandler(logging.Handler):
    def \_\_init\_\_(self) \-> None:
        super().\_\_init\_\_()

    def emit(self, record: logging.LogRecord) \-> None:
        try:
            \# Use the StructuredMessage if the message is an instance of it
            if isinstance(record.msg, MyEvent):
                print(f"Timestamp: {record.msg.timestamp}, Message: {record.msg.message}")
        except Exception:
            self.handleError(record)

Copy to clipboard

And this is how you could use it:

logger \= logging.getLogger(EVENT\_LOGGER\_NAME)
logger.setLevel(logging.INFO)
my\_handler \= MyHandler()
logger.handlers \= \[my\_handler\]

Copy to clipboard

## Emitting logs[#](#emitting-logs "Link to this heading")

These two names are the root loggers for these types. Code that emits logs should use a child logger of these loggers. For example, if you are writing a module `my_module` and you want to emit trace logs, you should use the logger named:

import logging

from autogen\_core import TRACE\_LOGGER\_NAME
logger \= logging.getLogger(f"{TRACE\_LOGGER\_NAME}.my\_module")

Copy to clipboard

### Emitting structured logs[#](#emitting-structured-logs "Link to this heading")

If your event is a dataclass, then it could be emitted in code like this:

import logging
from dataclasses import dataclass
from autogen\_core import EVENT\_LOGGER\_NAME

@dataclass
class MyEvent:
    timestamp: str
    message: str

logger \= logging.getLogger(EVENT\_LOGGER\_NAME + ".my\_module")
logger.info(MyEvent("timestamp", "message"))

## Source

[Link](https://microsoft.github.io/autogen/stable/user-guide/core-user-guide/framework/logging.html)