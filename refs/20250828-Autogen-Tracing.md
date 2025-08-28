# Open Telemetry[#](#open-telemetry "Link to this heading")

AutoGen has native support for [open telemetry](https://opentelemetry.io/). This allows you to collect telemetry data from your application and send it to a telemetry backend of your choosing.

These are the components that are currently instrumented:

*   Runtime ([`SingleThreadedAgentRuntime`](../../../reference/python/autogen_core.html#autogen_core.SingleThreadedAgentRuntime "autogen_core.SingleThreadedAgentRuntime") and [`GrpcWorkerAgentRuntime`](../../../reference/python/autogen_ext.runtimes.grpc.html#autogen_ext.runtimes.grpc.GrpcWorkerAgentRuntime "autogen_ext.runtimes.grpc.GrpcWorkerAgentRuntime")).
    
*   Tool ([`BaseTool`](../../../reference/python/autogen_core.tools.html#autogen_core.tools.BaseTool "autogen_core.tools.BaseTool")) with the `execute_tool` span in [GenAI semantic convention for tools](https://opentelemetry.io/docs/specs/semconv/gen-ai/gen-ai-spans/#execute-tool-span).
    
*   AgentChat Agents ([`BaseChatAgent`](../../../reference/python/autogen_agentchat.agents.html#autogen_agentchat.agents.BaseChatAgent "autogen_agentchat.agents.BaseChatAgent")) with the `create_agent` and `invoke_agent` spans in [GenAI semantic convention for agents](https://opentelemetry.io/docs/specs/semconv/gen-ai/gen-ai-agent-spans/#create-agent-span).
    

Note

To disable the agent runtime telemetry, you can set the `trace_provider` to `opentelemetry.trace.NoOpTracerProvider` in the runtime constructor.

Additionally, you can set the environment variable `AUTOGEN_DISABLE_RUNTIME_TRACING` to `true` to disable the agent runtime telemetry if you don’t have access to the runtime constructor. For example, if you are using `ComponentConfig`.

## Instrumenting your application[#](#instrumenting-your-application "Link to this heading")

To instrument your application, you will need an sdk and an exporter. You may already have these if your application is already instrumented with open telemetry.

## Clean instrumentation[#](#clean-instrumentation "Link to this heading")

If you do not have open telemetry set up in your application, you can follow these steps to instrument your application.

pip install opentelemetry-sdk

Copy to clipboard

Depending on your open telemetry collector, you can use grpc or http to export your telemetry.

\# Pick one of the following

pip install opentelemetry-exporter-otlp-proto-http
pip install opentelemetry-exporter-otlp-proto-grpc

Copy to clipboard

Next, we need to get a tracer provider:

from opentelemetry import trace
from opentelemetry.exporter.otlp.proto.grpc.trace\_exporter import OTLPSpanExporter
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor

def configure\_oltp\_tracing(endpoint: str \= None) \-> trace.TracerProvider:
    \# Configure Tracing
    tracer\_provider \= TracerProvider(resource\=Resource({"service.name": "my-service"}))
    processor \= BatchSpanProcessor(OTLPSpanExporter())
    tracer\_provider.add\_span\_processor(processor)
    trace.set\_tracer\_provider(tracer\_provider)

    return tracer\_provider

Copy to clipboard

Now you can send the trace\_provider when creating your runtime:

\# for single threaded runtime
single\_threaded\_runtime \= SingleThreadedAgentRuntime(tracer\_provider\=tracer\_provider)
\# or for worker runtime
worker\_runtime \= GrpcWorkerAgentRuntime(tracer\_provider\=tracer\_provider)

Copy to clipboard

And that’s it! Your application is now instrumented with open telemetry. You can now view your telemetry data in your telemetry backend.

### Existing instrumentation[#](#existing-instrumentation "Link to this heading")

If you have open telemetry already set up in your application, you can pass the tracer provider to the runtime when creating it:

from opentelemetry import trace

\# Get the tracer provider from your application
tracer\_provider \= trace.get\_tracer\_provider()

\# for single threaded runtime
single\_threaded\_runtime \= SingleThreadedAgentRuntime(tracer\_provider\=tracer\_provider)
\# or for worker runtime
worker\_runtime \= GrpcWorkerAgentRuntime(tracer\_provider\=tracer\_provider)

Copy to clipboard

### Examples[#](#examples "Link to this heading")

See [Tracing and Observability](../../agentchat-user-guide/tracing.html) for a complete example of how to set up open telemetry with AutoGen.

## Telemetry Backend[#](#telemetry-backend "Link to this heading")

To collect and view traces, you need to set up a telemetry backend. Several open-source options are available, including Jaeger, Zipkin. For this example, we will use Jaeger as our telemetry backend.

For a quick start, you can run Jaeger locally using Docker:

docker run \-d \--name jaeger \\
  \-e COLLECTOR\_OTLP\_ENABLED\=true \\
  \-p 16686:16686 \\
  \-p 4317:4317 \\
  \-p 4318:4318 \\
  jaegertracing/all-in-one:latest

Copy to clipboard

This command starts a Jaeger instance that listens on port 16686 for the Jaeger UI and port 4317 for the OpenTelemetry collector. You can access the Jaeger UI at `http://localhost:16686`.

## Source

[Link](https://microsoft.github.io/autogen/stable/user-guide/core-user-guide/framework/telemetry.html)