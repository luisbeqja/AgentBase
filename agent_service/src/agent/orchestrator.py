
import sys
from pathlib import Path
from textwrap import dedent

# Add src to path for imports when running this file directly
if __name__ == "__main__":
    src_path = str(Path(__file__).parent.parent)
    if src_path not in sys.path:
        sys.path.insert(0, src_path)

from agno.team import Team

from agent.rag_agent import RAGAgent
from agent.simple_agent import SimpleAgent
from tools.vector_search_tools import get_olist_search_tools


def create_team(debug_mode: bool = True):
    """Create and return a team of agents."""
    return Team(
        debug_mode=debug_mode,
        mode="route",
        add_history_to_messages=True,
        members=[
            RAGAgent(
                name="OlistDataAnalyst",
                description_version=1, 
                instructions_version=1,
                tools=get_olist_search_tools(),
                model="gpt-4o"
            ),
            SimpleAgent(
                name="GeneralAssistant",
                description_version=1, 
                instructions_version=1,
                model="gpt-4o"
            )
        ],

        instructions=dedent("""
        Route ALL queries to the appropriate team members:
        - Route e-commerce queries to OlistDataAnalyst
        - Route general knowledge questions, greetings, and queries that don't require specialized tools to GeneralAssistant
        - NEVER respond directly - always forward to a team member
        """),
        
    )


def main():
    """Main function to run the orchestrator."""    
    team = create_team()
    print(team.get_member_information())
    team.print_response("how are you?")


if __name__ == "__main__":
    main()