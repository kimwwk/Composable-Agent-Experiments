"""
BA Copilot - Business Analyst Copilot using AutoGen Framework

A lightweight Business Analyst agent that converts messy requirements into 
structured backlog artifacts (stories, AC, prioritization, Jira-ready drafts).
"""

from .agent import create_ba_agent
from .session import BASession
from .config import BAConfig
from .tasks import create_analysis_task

__version__ = "0.1.0"
__all__ = ["create_ba_agent", "BASession", "BAConfig", "create_analysis_task"]