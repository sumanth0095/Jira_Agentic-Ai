import traceback
from app.core.state_schema import State
from app.core.logger import get_logger


class JiraAgent:
    def __init__(self):
        self.logger = get_logger(self.__class__.__name__)

    # ---------------------------------------------------------------
    # MAIN ENTRY POINT (Called by LangGraph)
    # ---------------------------------------------------------------
    def __call__(self, state: State) -> State:
        self.logger.info("JiraAgent triggered")

        try:
            issue_key = self._extract_issue_key(state)
            self.logger.info(f"Extracted Jira issue key: {issue_key}")

            if not issue_key:
                self.logger.warning("No issue key found. Skipping Jira fetch.")
                state.jira_data = {}
                return self._ensure_complete_state(state)

            # Call MCP tool
            jira_response = self._fetch_jira_story(issue_key)
            self.logger.info(f"Jira MCP response received for {issue_key}")

            state.jira_data = jira_response

            return self._ensure_complete_state(state)

        except Exception as ex:
            self.logger.error(f"JiraAgent failed: {str(ex)}")
            self.logger.error(traceback.format_exc())

            # Fail gracefully
            state.jira_data = {}
            return self._ensure_complete_state(state)

    # ---------------------------------------------------------------
    # PRIVATE HELPERS
    # ---------------------------------------------------------------
    def _extract_issue_key(self, state: State) -> str:
        """
        Extract issue key from entities (e.g., PROJ-123)
        """
        if state.entities and "issue_key" in state.entities:
            return state.entities["issue_key"]

        # Rule-based fallback
        if state.query:
            import re
            match = re.search(r"[A-Z]+-\d+", state.query)
            if match:
                return match.group(0)

        return None

    def _fetch_jira_story(self, issue_key: str) -> dict:
        """
        Calls your Jira MCP tool.
        Replace this placeholder with real MCP call.
        """
        self.logger.info(f"Calling MCP to fetch Jira story: {issue_key}")

        # TODO: integrate real MCP call here.
        # Example:
        # response = mcp_tools.jira_get_issue(issue_key)

        # Placeholder response
        return {
            "issueKey": issue_key,
            "summary": "Sample Jira story content",
            "description": "This is placeholder Jira description.",
        }

    # ---------------------------------------------------------------
    # STATE COMPLETENESS
    # ---------------------------------------------------------------
    def _ensure_complete_state(self, state: State) -> State:
        """
        Ensure all fields exist for LangGraph.
        """
        return State(
            query=state.query,
            intent=state.intent,
            entities=state.entities or {},
            jira_data=state.jira_data or {},
            summary=state.summary,
            test_cases=state.test_cases,
            response=state.response,
        )
