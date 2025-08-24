"""
Main entry point for the AgentBase application.
This script sets up the team of agents and provides an interactive console chat interface.
"""
import sys
from pathlib import Path

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent / "src"))

from src.agent.orchestrator import create_team
from console_chat import chat_loop


def main():
    """Main function to run the interactive chat."""
    chat_loop()
    
    # team = create_team(debug_mode=True)
    # team.print_response(
    #     "what is the last review for a perfumery product?",
    # )
    # team.print_response(
    #     "who left this review?",
    # )
    # team.print_response(
    #     "ok thanks",
    # )

def run_agent(question: str):
    team = create_team(debug_mode=False)
    response = team.run(question)
    return response

if __name__ == "__main__":
    main()
