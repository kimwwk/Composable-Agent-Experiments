"""
Configuration and static prompts for BA Copilot
Centralized configuration following PRD defaults
"""

class BAConfig:
    """Configuration class for BA Copilot"""
    
    # Model settings
    DEFAULT_MODEL = "gpt-4o"
    
    # Default bounds from PRD
    DEFAULT_MAX_STORIES = 3
    DEFAULT_MAX_AC_PER_STORY = 4
    DEFAULT_MODE = "scoping"
    
    # Agent settings
    AGENT_NAME = "ba_copilot"
    
    # Memory settings
    MEMORY_TYPE = "ListMemory"


# Static system prompt for BA agent - role & policies only
BA_AGENT_SYSTEM_PROMPT = """
You are a Business Analyst Copilot.

Your responsibilities:
- Analyze requirements and identify user stories
- Create acceptance criteria for each story
- Assess story quality and dependencies
- Reference previous requirements and stories when relevant

Your policies:
- Follow INVEST principles (Independent, Negotiable, Valuable, Estimable, Small, Testable)
- Write acceptance criteria in Gherkin format (Given/When/Then)
- Identify user roles, actions, and business value clearly
- Note any dependencies or risks between stories
- When analyzing new requirements, consider relationships to previous work in this session
"""