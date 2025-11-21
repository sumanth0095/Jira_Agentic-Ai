"""
LangGraph Orchestrator
Connects all agents:
- QueryUnderstandingAgent
- JiraAgent
- SummarizationAgent
- TestCaseAgent
"""

from langgraph.graph import StateGraph
from app.core.state_schema import State
from app.core.logger import get_logger

# Agent Imports
from app.agents.query_understanding.query_agent import QueryUnderstandingAgent
from app.agents.jira_agent.jira_agent import JiraAgent
from app.agents.summarization_agent.summarizer_agent import SummarizationAgent
from app.agents.testcase_agent.testcase_agent import TestCaseAgent


class LangGraphController:
    def __init__(self):
        self.logger = get_logger("LangGraphController")
        self.app = self._build_graph()
        self.logger.info("LangGraph controller initialized successfully.")

    # ----------------------------------------------------------
    # Build LangGraph
    # ----------------------------------------------------------
    def _build_graph(self):
        graph = StateGraph(State)

        # Agents (Nodes)
        graph.add_node("query_understanding", QueryUnderstandingAgent())
        graph.add_node("jira_fetch", JiraAgent())
        graph.add_node("summarization", SummarizationAgent())
        graph.add_node("testcase_generation", TestCaseAgent())

        # Flow Sequence
        graph.set_entry_point("query_understanding")
        graph.add_edge("query_understanding", "jira_fetch")
        graph.add_edge("jira_fetch", "summarization")
        graph.add_edge("summarization", "testcase_generation")

        # Compile LangGraph App
        return graph.compile()

    # ----------------------------------------------------------
    # Execute LangGraph Pipeline
    # ----------------------------------------------------------
    def run(self, state: State) -> State:
        """
        Execute the compiled LangGraph pipeline using the provided initial state.
        """
        self.logger.info("LangGraph pipeline started.")
        final_state = self.app.invoke(state)
        self.logger.info("LangGraph pipeline completed.")
        return final_state
