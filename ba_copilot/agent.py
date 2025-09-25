"""
Core BA agent creation and management
"""
from autogen_agentchat.agents import AssistantAgent
from autogen_ext.models.openai import OpenAIChatCompletionClient
from .config import BAConfig, BA_AGENT_SYSTEM_PROMPT
from .workbench import create_pinecone_workbench


def create_ba_agent(memory=None, model=None):
    """
    Create a BA Copilot agent with specified configuration and Pinecone workbench
    
    Args:
        memory: Optional memory instance (ListMemory, ChromaDBVectorMemory, etc.)
        model: Optional model name override (default: gpt-4o)
    
    Returns:
        tuple: (agent, model_client, workbench) for proper resource management
    """
    # Create model client
    model_client = OpenAIChatCompletionClient(
        model=model or BAConfig.DEFAULT_MODEL,
    )
    
    # Create Pinecone workbench (will only work if PINECONE_API_KEY and PINECONE_INDEX are set)
    workbench = None
    try:
        workbench = create_pinecone_workbench()
    except ValueError as e:
        # Pinecone not configured - agent will work without tools
        print(f"Pinecone workbench not available: {e}")
    
    # Create agent with optional memory and workbench
    agent_kwargs = {
        "name": BAConfig.AGENT_NAME,
        "model_client": model_client,
        "system_message": BA_AGENT_SYSTEM_PROMPT,
        "max_tool_iterations": 10,
        "reflect_on_tool_use": True
    }
    
    if memory is not None:
        # Memory parameter expects a list of Memory instances
        agent_kwargs["memory"] = [memory] if not isinstance(memory, list) else memory
    
    if workbench is not None:
        agent_kwargs["workbench"] = workbench
    
    agent = AssistantAgent(**agent_kwargs)
    
    return agent, model_client, workbench