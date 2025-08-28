"""
Generic AutoGen trace logging configuration
Simple, readable logging for debugging and monitoring
"""
import logging
from autogen_core import TRACE_LOGGER_NAME


def setup_autogen_logging(prefix: str = "APP", level: int = logging.INFO):
    """
    Set up AutoGen trace logging globally with custom prefix
    
    Args:
        prefix: Log message prefix (e.g., "BA", "AUTH", "API")
        level: Logging level (default: INFO)
    """
    # Configure root logging to suppress other noise
    logging.basicConfig(level=logging.WARNING)
    
    # Set up the root AutoGen trace logger
    root_logger = logging.getLogger(TRACE_LOGGER_NAME)
    
    # Only add handler if none exists (avoid duplicates)
    if not root_logger.handlers:
        handler = logging.StreamHandler()
        handler.setFormatter(
            logging.Formatter(f'[{prefix}] %(levelname)s: %(message)s')
        )
        root_logger.addHandler(handler)
        root_logger.setLevel(level)
        root_logger.propagate = False