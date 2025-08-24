from textwrap import dedent
from typing import List, Optional

from dotenv import load_dotenv
from agno.agent import Agent
from agno.models.openai import OpenAIChat
from prompts.prompt_manager import PromptManager
from prompts.models import SimpleAgentOutput

load_dotenv()


class RAGAgent(Agent):
    """
    A Research Assistant Agent (RAG) that can search for information 
    and generate comprehensive research reports.
    """
    
    def __init__(
        self, 
        model: Optional[str] = "gpt-4o",
        tools: Optional[List] = None,
        description_version: int = 1,
        instructions_version: int = 1,
        **kwargs
    ):
        """
        Initialize the RAG Agent.
        
        Args:
            model: The language model to use (default: gpt-4o)
            tools: List of tools to add to the agent
            version: Version of prompts to use
            **kwargs: Additional arguments passed to parent Agent class
        """
        prompt_manager = PromptManager(description_version=description_version, instructions_version=instructions_version)
        
        # Default instructions for the RAG agent
        instructions = dedent(prompt_manager.instructions.SEARCH_QUERIES_INSTRUCTIONS)
        description = dedent(prompt_manager.description.SEARCH_QUERIES_DESCRIPTION)
        
        # Set up tools - combine provided tools with Olist search tools
        rag_tools = tools or []
        
        # Initialize the parent Agent class (remove response_model to allow tool usage)
        super().__init__(
            model=OpenAIChat(id=model),
            tools=rag_tools,
            description= dedent(description),
            instructions=dedent(instructions),
            response_model=SimpleAgentOutput,
            markdown=True,
            show_tool_calls=True,
            add_datetime_to_instructions=True,
            **kwargs
        )
        
        # Store configuration
        self.model_name = model

    def get_info(self) -> dict:
        """Get information about the agent configuration."""
        return {
            "agent_type": "RAGAgent",
            "model": self.model_name,
            "version": self.version,
            "tools": [tool.__class__.__name__ for tool in self.tools],
        }
