"""
Session management with memory integration
Handles the lifecycle of BA analysis sessions with context preservation
"""
from autogen_core.memory import ListMemory
from autogen_agentchat.ui import Console
from .agent import create_ba_agent
from .tasks import create_analysis_task


class BASession:
    """BA Copilot session with memory integration"""
    
    def __init__(self, model=None):
        """
        Initialize BA session
        
        Args:
            model: Optional model name override
        """
        self.agent = None
        self.model_client = None
        self.memory = ListMemory()  # Session memory
        self.model = model
        
    async def start(self):
        """Initialize the BA agent with memory"""
        self.agent, self.model_client = create_ba_agent(
            memory=self.memory,
            model=self.model
        )
        
    async def analyze_requirement(self, 
                                requirement_text: str, 
                                max_stories: int = None, 
                                max_ac_per_story: int = None,
                                mode: str = None):
        """
        Analyze a requirement with session memory context
        
        Args:
            requirement_text: The requirement to analyze
            max_stories: Maximum stories to generate
            max_ac_per_story: Maximum AC per story  
            mode: Analysis mode ("scoping" or "ticketing")
        """
        if not self.agent:
            raise RuntimeError("Session not started. Call start() first.")
            
        # Create task with constraints
        task = create_analysis_task(
            requirement_text=requirement_text,
            max_stories=max_stories,
            max_ac_per_story=max_ac_per_story,
            mode=mode
        )
        
        # Run the agent - memory automatically captures context
        await Console(self.agent.run_stream(task=task))
        
    async def close(self):
        """Clean up resources"""
        if self.model_client:
            await self.model_client.close()
            self.model_client = None
            self.agent = None