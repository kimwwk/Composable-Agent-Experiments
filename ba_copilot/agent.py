"""
Core BA agent creation and management
"""
from autogen_agentchat.agents import AssistantAgent
from autogen_ext.models.openai import OpenAIChatCompletionClient
from .config import BAConfig, BA_AGENT_SYSTEM_PROMPT


def create_ba_agent(memory=None, model=None):
    """
    Create a BA Copilot agent with specified configuration
    
    Args:
        memory: Optional memory instance (ListMemory, ChromaDBVectorMemory, etc.)
        model: Optional model name override (default: gpt-4o)
    
    Returns:
        tuple: (agent, model_client) for proper resource management
    """
    # Create model client
    model_client = OpenAIChatCompletionClient(
        model=model or BAConfig.DEFAULT_MODEL,
    )
    
    # Create agent with optional memory
    agent_kwargs = {
        "name": BAConfig.AGENT_NAME,
        "model_client": model_client,
        "system_message": BA_AGENT_SYSTEM_PROMPT,
    }
    
    if memory is not None:
        # Memory parameter expects a list of Memory instances
        agent_kwargs["memory"] = [memory] if not isinstance(memory, list) else memory
    
    agent = AssistantAgent(**agent_kwargs)
    
    return agent, model_client