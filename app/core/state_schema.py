from typing import Optional, List, Dict
from pydantic import BaseModel

class State(BaseModel):
    """
    Defines the shared state that flows between all agents in the graph.
    Each agent updates specific fields.
    """
    query: Optional[str] = None            # User query
    intent: Optional[str] = None           # Identified intent (e.g., 'generate_test_cases')
    jira_data: Optional[Dict] = None       # Jira story data fetched via MCP
    summary: Optional[str] = None          # Summarized story details
    test_cases: Optional[List[Dict]] = None# Generated test cases
    response: Optional[str] = None         # Final aggregated response for user
    entities: Optional[Dict[str, str]] = None

    def ensure_complete(self):
        """
        Ensures a full valid state is always returned to LangGraph.
        Prevents STATE_KEY_MISSING errors.
        """
        if self.query is None:
            self.query = ""
        if self.intent is None:
            self.intent = "unknown"
        if self.entities is None:
            self.entities = {}
        if self.jira_data is None:
            self.jira_data = {}
        if self.summary is None:
            self.summary = ""
        if self.test_cases is None:
            self.test_cases = []
        if self.response is None:
            self.response = ""
        return self
