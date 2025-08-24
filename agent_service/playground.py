import sys
from pathlib import Path


# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent / "src"))

from src.agent.orchestrator import create_team
from src.agent.orchestrator import create_team


from agno.playground import Playground


team = create_team(debug_mode=True)
playground_app = Playground(agents=[], teams=[team])
app = playground_app.get_app()

if __name__ == "__main__":
    playground_app.serve("playground:app", reload=True)