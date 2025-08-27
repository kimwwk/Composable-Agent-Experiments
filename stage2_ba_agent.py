#!/usr/bin/env python3
"""
Stage 2: Basic BA Domain Adaptation
Proper separation of Task (constraints) vs Agent (role/policies) per PRD Section 2
"""
import asyncio
from dotenv import load_dotenv
from autogen_agentchat.agents import AssistantAgent
from autogen_agentchat.ui import Console
from autogen_ext.models.openai import OpenAIChatCompletionClient

# Load environment variables from .env file
load_dotenv()


# Agent system prompt - static role & policies only
BA_AGENT_PROMPT = """
You are a Business Analyst Copilot.

Your responsibilities:
- Analyze requirements and identify user stories
- Create acceptance criteria for each story
- Assess story quality and dependencies

Your policies:
- Follow INVEST principles (Independent, Negotiable, Valuable, Estimable, Small, Testable)
- Write acceptance criteria in Gherkin format (Given/When/Then)
- Identify user roles, actions, and business value clearly
- Note any dependencies or risks between stories
"""


async def analyze_requirement(requirement_text: str, max_stories: int = 3, max_ac_per_story: int = 4):
    """
    Process a raw requirement using BA Copilot agent with task-specific constraints
    """
    # Create model client
    model_client = OpenAIChatCompletionClient(
        model="gpt-4o",
    )
    
    # Create BA agent with static system prompt
    ba_agent = AssistantAgent(
        name="ba_copilot",
        model_client=model_client,
        system_message=BA_AGENT_PROMPT,
    )
    
    # Task with variable constraints and success criteria
    task = f"""
Analyze this requirement and extract user stories with acceptance criteria:

{requirement_text}

Constraints:
- Maximum {max_stories} stories
- Maximum {max_ac_per_story} acceptance criteria per story

Success criteria:
- Stories follow INVEST principles
- Acceptance criteria use Gherkin Given/When/Then format
- Identify user roles, actions, and business value for each story
"""
    
    # Run the agent and stream to console
    await Console(ba_agent.run_stream(task=task))
    
    # Close the model client
    await model_client.close()


async def main():
    """Main function for Stage 2 testing"""
    print("Testing BA Copilot - Stage 2: Task/Agent Separation")
    print("=" * 60)
    
    # Sample messy requirement
    sample_requirement = """
    We need a user login system for our web application. Users should be able to register 
    with email and password, log in securely, and reset their password if they forget it. 
    The system should also remember users so they don't have to log in every time. 
    We want it to be secure but also easy to use. Also need admin users to be able to 
    manage other users somehow.
    """
    
    print("Input Requirement:")
    print(sample_requirement.strip())
    print("\n" + "-" * 60)
    print("BA Copilot Analysis (max 3 stories, 4 AC each):")
    print("-" * 60)
    
    await analyze_requirement(sample_requirement, max_stories=3, max_ac_per_story=4)
    
    print("\n" + "=" * 60)
    print("Stage 2 Complete: Task/Agent separation working!")
    print("Agent: Static role & policies")  
    print("Task: Variable constraints & success criteria")


if __name__ == "__main__":
    asyncio.run(main())