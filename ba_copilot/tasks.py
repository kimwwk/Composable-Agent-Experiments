"""
Task construction utilities
Handles the variable part of the Task/Agent separation per PRD Section 2
"""
from autogen_agentchat.messages import TextMessage
from .config import BAConfig


def create_analysis_task(requirement_text: str, 
                        max_stories: int = None, 
                        max_ac_per_story: int = None,
                        mode: str = None) -> TextMessage:
    """
    Create a TextMessage for requirement analysis
    
    Args:
        requirement_text: The messy requirement to analyze
        max_stories: Maximum stories to generate (default from config)
        max_ac_per_story: Maximum AC per story (default from config)
        mode: Analysis mode - "scoping" or "ticketing" (default from config)
        
    Returns:
        TextMessage with formatted task content and constraints
    """
    # Use defaults from config if not specified
    max_stories = max_stories or BAConfig.DEFAULT_MAX_STORIES
    max_ac_per_story = max_ac_per_story or BAConfig.DEFAULT_MAX_AC_PER_STORY
    mode = mode or BAConfig.DEFAULT_MODE
    
    # Mode-specific success criteria
    if mode == "scoping":
        mode_criteria = "- Focus on exploratory analysis with broader risks and concise descriptions"
    else:  # ticketing
        mode_criteria = "- Ensure strict schema compliance and fuller descriptions"
    
    task_content = f"""
Before analyzing the requirement, search for any relevant historical analysis, similar requirements, or established patterns that might inform your analysis. Use available search tools to find related business analysis work.

Analyze this requirement and extract user stories with acceptance criteria:

{requirement_text}

Constraints:
- Maximum {max_stories} stories
- Maximum {max_ac_per_story} acceptance criteria per story
- Analysis mode: {mode}

Success criteria:
- Stories follow INVEST principles
- Acceptance criteria use Gherkin Given/When/Then format
- Identify user roles, actions, and business value for each story
- Consider relationships to any previous requirements discussed in this session
{mode_criteria}
"""
    
    return TextMessage(
        content=task_content.strip(),
        source="User"
    )