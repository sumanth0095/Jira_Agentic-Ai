import traceback
from app.core.state_schema import State
from app.core.logger import get_logger
from app.core.llm_client import LLMClient


class SummarizationAgent:
    def __init__(self):
        self.logger = get_logger(self.__class__.__name__)
        self.llm = LLMClient()

    # ---------------------------------------------------------------
    # MAIN ENTRY POINT
    # ---------------------------------------------------------------
    def __call__(self, state: State) -> State:
        self.logger.info("SummarizationAgent triggered")

        try:
            story_text = self._extract_story(state)

            if not story_text:
                self.logger.warning("No Jira story content found. Skipping summarization.")
                state.summary = None
                return self._ensure_complete_state(state)

            summary = self._summarize_text(story_text)
            state.summary = summary

            self.logger.info("Summarization completed successfully.")
            return self._ensure_complete_state(state)

        except Exception as ex:
            self.logger.error(f"SummarizationAgent error: {str(ex)}")
            self.logger.error(traceback.format_exc())

            # Fail gracefully
            state.summary = None
            return self._ensure_complete_state(state)

    # ---------------------------------------------------------------
    # PRIVATE HELPERS
    # ---------------------------------------------------------------
    def _extract_story(self, state: State) -> str:
        """Extracts Jira story content."""
        if not state.jira_data:
            return None

        # Jira MCP data structure: summary + description
        story = state.jira_data.get("description") or state.jira_data.get("summary")

        return story

    def _summarize_text(self, story_text: str) -> str:
        """Call LLM to summarize Jira story text."""
        self.logger.info("Calling LLM to summarize Jira story.")

        system_prompt = (
            "You are a professional agile assistant. "
            "Summarize the Jira story into 3–5 crisp bullet points."
        )

        user_prompt = f"Story:\n{story_text}\n\nGenerate a clear summary."

        llm_response = self.llm.chat_completion(
            system_prompt=system_prompt,
            user_prompt=user_prompt
        )

        if "error" in llm_response:
            raise ValueError(f"LLM summarization failed: {llm_response['error']}")

        return llm_response.get("summary", llm_response)

    # ---------------------------------------------------------------
    # ENSURE FULL STATE
    # ---------------------------------------------------------------
    def _ensure_complete_state(self, state: State) -> State:
        """Ensure LangGraph receives a full state object."""
        return State(
            query=state.query,
            intent=state.intent,
            entities=state.entities or {},
            jira_data=state.jira_data or {},
            summary=state.summary,
            test_cases=state.test_cases,
            response=state.response,
        )
