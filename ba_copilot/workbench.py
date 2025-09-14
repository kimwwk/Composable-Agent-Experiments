"""
AutoGen workbench integration for ba_copilot tools.

Provides factory functions to create workbenches with ba_copilot tools
for use with AutoGen agents.
"""

from typing import List, Optional
from autogen_core.tools import StaticWorkbench, BaseTool
from .tools.pinecone_tool import PineconeTool


def create_pinecone_workbench(
    api_key: Optional[str] = None,
    index_name: Optional[str] = None
) -> StaticWorkbench:
    """
    Create a workbench with Pinecone vector search tool.
    
    Args:
        api_key: Pinecone API key (defaults to PINECONE_API_KEY env var)
        index_name: Pinecone index name (defaults to PINECONE_INDEX env var)
        
    Returns:
        StaticWorkbench configured with Pinecone tool
    """
    pinecone_tool = PineconeTool(
        api_key=api_key,
        index_name=index_name
    )
    
    return StaticWorkbench(tools=[pinecone_tool])


def create_full_workbench(
    pinecone_api_key: Optional[str] = None,
    pinecone_index_name: Optional[str] = None,
    additional_tools: Optional[List[BaseTool]] = None
) -> StaticWorkbench:
    """
    Create a workbench with all available ba_copilot tools.
    
    Args:
        pinecone_api_key: Pinecone API key (defaults to PINECONE_API_KEY env var)
        pinecone_index_name: Pinecone index name (defaults to PINECONE_INDEX env var)
        additional_tools: Additional tools to include in the workbench
        
    Returns:
        StaticWorkbench configured with all ba_copilot tools
    """
    tools = []
    
    # Add Pinecone tool
    pinecone_tool = PineconeTool(
        api_key=pinecone_api_key,
        index_name=pinecone_index_name
    )
    tools.append(pinecone_tool)
    
    # Add any additional tools
    if additional_tools:
        tools.extend(additional_tools)
    
    return StaticWorkbench(tools=tools)


# Convenience exports
__all__ = [
    "create_pinecone_workbench",
    "create_full_workbench",
    "PineconeTool"
]