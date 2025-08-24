from datetime import datetime
from textwrap import dedent
from typing import List, Optional

from dotenv import load_dotenv
from agno.agent import Agent
from agno.models.openai import OpenAIChat
from prompts.prompt_manager import PromptManager
from prompts.models import SimpleAgentOutput

# Load environment variables from .env file
load_dotenv()


class SimpleAgent(Agent):
    """
    A simple agent that can answer questions and perform tasks.
    """
    
    def __init__(
        self, 
        model: Optional[str] = "gpt-4o",
        description_version: int = 1,
        instructions_version: int = 1,
        **kwargs
    ):
        """
        Initialize the Simple Agent.
        
        Args:
            model: The language model to use (default: gpt-4o)
            tools: List of tools to add to the agent
            version: Version of prompts to use
            **kwargs: Additional arguments passed to parent Agent class
        """
        prompt_manager = PromptManager(description_version=description_version, instructions_version=instructions_version)
        
        # Default instructions for the RAG agent
        instructions = dedent(prompt_manager.instructions.QUESTION_ANSWER_INSTRUCTIONS)
        description = dedent(prompt_manager.description.QUESTION_ANSWER_DESCRIPTION)
        
        # Expected output format
        response_model = SimpleAgentOutput
        
        # Initialize the parent Agent class
        super().__init__(
            model=OpenAIChat(id=model),
            description= dedent(description),
            instructions=dedent(instructions),
            response_model=response_model,
            markdown=True,
            add_datetime_to_instructions=True,
            **kwargs
        )
        
        # Store configuration
        self.model_name = model

    def get_info(self) -> dict:
        """Get information about the agent configuration."""
        return {
            "agent_type": "SimpleAgent",
            "model": self.model_name,
            "version": self.version,
        }
