"""
OpenTelemetry tracing configuration following AutoGen documentation
"""
import os
from opentelemetry import trace
from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor


def configure_otlp_tracing(service_name: str = "my-service") -> trace.TracerProvider:
    """Configure OTLP tracing following AutoGen documentation"""
    # Check if tracing is disabled
    if os.getenv("OTEL_SDK_DISABLED", "").lower() == "true":
        from opentelemetry.trace import NoOpTracerProvider
        tracer_provider = NoOpTracerProvider()
        trace.set_tracer_provider(tracer_provider)
        return tracer_provider
    
    # Configure Tracing
    tracer_provider = TracerProvider(resource=Resource({"service.name": service_name}))
    processor = BatchSpanProcessor(OTLPSpanExporter())
    tracer_provider.add_span_processor(processor)
    trace.set_tracer_provider(tracer_provider)
    
    return tracer_provider