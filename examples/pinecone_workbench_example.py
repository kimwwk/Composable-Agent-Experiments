"""
Example of using Pinecone tool with AutoGen workbench and agents.

This example shows how an agent can autonomously use the Pinecone vector search tool
to retrieve relevant information based on user queries.
"""

import asyncio
import os
import sys
from pathlib import Path

# Add parent directory to path so we can import ba_copilot
sys.path.insert(0, str(Path(__file__).parent.parent))

from dotenv import load_dotenv
from autogen_core import AgentId, SingleThreadedAgentRuntime
from autogen_core.model_context import BufferedChatCompletionContext
from autogen_core.models import UserMessage
from autogen_ext.models.openai import OpenAIChatCompletionClient
from ba_copilot.workbench import create_pinecone_workbench

# Load environment variables
load_dotenv()

# Example message type for agent communication
from dataclasses import dataclass

@dataclass
class Message:
    content: str


class PineconeAgent:
    """Example agent that can use Pinecone tool autonomously."""
    
    def __init__(self, model_client, workbench):
        self.model_client = model_client
        self.workbench = workbench
        self.context = BufferedChatCompletionContext(buffer_size=10)
    
    async def handle_message(self, message: str) -> str:
        """Handle user message and use Pinecone tool if needed."""
        
        # Add user message to context
        await self.context.add_message(UserMessage(content=message, source="user"))
        
        # Get available tools from workbench
        available_tools = await self.workbench.list_tools()
        
        # Get messages for model
        messages = await self.context.get_messages()
        
        # Let the model decide if it needs to use tools
        result = await self.model_client.create(
            messages=messages,
            tools=available_tools
        )
        
        # If model wants to use tools, execute them
        if hasattr(result, 'content') and isinstance(result.content, list):
            # Model made function calls - execute them
            tool_results = []
            for call in result.content:
                if hasattr(call, 'name') and call.name == 'pinecone_search':
                    # Execute Pinecone search
                    import json
                    args = json.loads(call.arguments)
                    tool_result = await self.workbench.call_tool(
                        'pinecone_search',
                        arguments=args
                    )
                    tool_results.append(f"Pinecone search result: {tool_result.to_text()}")
            
            # Get final response from model with tool results
            if tool_results:
                final_message = f"Based on the search results: {'; '.join(tool_results)}"
                return final_message
        
        # Return direct model response if no tools were used
        return str(result.content) if hasattr(result, 'content') else "No response"


async def main():
    """Example usage of Pinecone tool with AutoGen."""
    
    # Verify required environment variables
    required_vars = ["PINECONE_API_KEY", "PINECONE_INDEX", "OPENAI_API_KEY"]
    missing_vars = [var for var in required_vars if not os.getenv(var)]
    
    if missing_vars:
        print(f"Missing required environment variables: {missing_vars}")
        print("Please set these in your .env file:")
        print("PINECONE_API_KEY=your_pinecone_api_key")
        print("PINECONE_INDEX=your_pinecone_index_name")
        print("OPENAI_API_KEY=your_openai_api_key")
        return
    
    # Create workbench with Pinecone tool
    print("Creating Pinecone workbench...")
    workbench = create_pinecone_workbench()
    
    # Create OpenAI client
    model_client = OpenAIChatCompletionClient(model="gpt-4o-mini")
    
    try:
        # Start workbench
        async with workbench:
            print("Workbench started successfully!")
            
            # List available tools
            tools = await workbench.list_tools()
            print(f"Available tools: {[tool['name'] for tool in tools]}")
            
            # Example: Direct tool usage
            print("\n=== Direct Tool Usage ===")
            try:
                # Example query vector (you would normally get this from an embedding model)
                # Using 1024 dimensions to match the index (adjust as needed for your index)
                example_vector = [0.1] * 1024
                
                result = await workbench.call_tool(
                    "pinecone_search",
                    arguments={
                        "query_text": "What are the security recommendations for password handling?",
                        "top_k": 3
                    }
                )
                
                print(f"Direct tool result: {result.to_text()}")
                
            except Exception as e:
                print(f"Direct tool usage failed: {e}")
                print("This is expected if your Pinecone index doesn't have the expected structure")
            
            # Example: Agent autonomous usage (commented out - requires more setup)
            # print("\n=== Agent Autonomous Usage ===")
            # agent = PineconeAgent(model_client, workbench)
            # response = await agent.handle_message(
            #     "Search for documents about Apple Inc. technology products"
            # )
            # print(f"Agent response: {response}")
    
    finally:
        await model_client.close()


if __name__ == "__main__":
    asyncio.run(main())