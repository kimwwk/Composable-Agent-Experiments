"""
Session management with memory integration
Handles the lifecycle of BA analysis sessions with context preservation
"""
import datetime
import logging
from autogen_core.memory import ListMemory, MemoryContent
from autogen_agentchat.ui import Console
from autogen_core import TRACE_LOGGER_NAME
from .agent import create_ba_agent
from .tasks import create_analysis_task
from .logging_config import setup_autogen_logging
from .tracing_config import configure_otlp_tracing

# Standard Python logging pattern
logger = logging.getLogger(f"{TRACE_LOGGER_NAME}.{__name__}")


class BASession:
    """BA Copilot session with memory integration"""
    
    def __init__(self, model=None, enable_logging=True, enable_tracing=True):
        """
        Initialize BA session
        
        Args:
            model: Optional model name override
            enable_logging: Enable AutoGen logging (default: True)
            enable_tracing: Enable OpenTelemetry tracing (default: True)
        """
        self.agent = None
        self.model_client = None
        self.workbench = None
        self.memory = ListMemory()  # Session memory
        self.model = model
        self.session_id = f"ba_session_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        # Set up logging globally if enabled
        if enable_logging:
            setup_autogen_logging(prefix="BA")
            
        # Set up tracing globally if enabled (AutoGen will use this automatically)
        if enable_tracing:
            configure_otlp_tracing(service_name="ba-copilot")
        
    async def start(self):
        """Initialize the BA agent with memory"""
        logger.info(f"Starting BA session {self.session_id}")

        content = MemoryContent(content="User prefers formal language", mime_type="text/plain")
        await self.memory.add(content)
        
        self.agent, self.model_client, self.workbench = create_ba_agent(
            memory=self.memory,
            model=self.model
        )
        
        # Start workbench if available
        if self.workbench:
            await self.workbench.start()
            logger.info("Pinecone workbench started successfully")
        
        logger.info(f"BA agent initialized for session {self.session_id}")
        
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
        
        # Log analysis start
        req_preview = requirement_text[:80] + "..." if len(requirement_text) > 80 else requirement_text
        logger.info(f"Starting analysis for: {req_preview}")
        logger.debug(f"Analysis constraints - stories: {max_stories}, AC: {max_ac_per_story}, mode: {mode}")
        
        try:
            # Create task with constraints
            task = create_analysis_task(
                requirement_text=requirement_text,
                max_stories=max_stories,
                max_ac_per_story=max_ac_per_story,
                mode=mode
            )
            
            # Run the agent with TextMessage - memory automatically captures context
            await Console(self.agent.run_stream(task=task))
            
            # Log successful completion
            logger.info("Analysis completed successfully")
                
        except Exception as e:
            # Log error
            logger.error(f"Analysis failed: {str(e)}")
            raise
        
    async def close(self):
        """Clean up resources"""
        logger.info(f"Closing BA session {self.session_id}")
        
        # Close workbench if it exists
        if self.workbench:
            await self.workbench.stop()
            self.workbench = None
            
        if self.model_client:
            await self.model_client.close()
            self.model_client = None
            self.agent = None
            
        logger.info(f"BA session {self.session_id} closed")