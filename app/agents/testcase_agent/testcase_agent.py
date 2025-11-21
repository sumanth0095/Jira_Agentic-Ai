import traceback
from app.core.state_schema import State
from app.core.logger import get_logger
from app.core.llm_client import LLMClient


class TestCaseAgent:
    def __init__(self):
        self.logger = get_logger(self.__class__.__name__)
        self.llm = LLMClient()

    # ---------------------------------------------------------------
    # MAIN ENTRY POINT (Called by LangGraph)
    # ---------------------------------------------------------------
    def __call__(self, state: State) -> State:
        self.logger.info("TestCaseAgent triggered")

        try:
            if not state.summary:
                self.logger.warning("No summary found — cannot generate test cases.")
                state.test_cases = []
                state.response = "No summary provided — unable to generate test cases."
                return self._ensure_complete_state(state)

            test_cases = self._generate_test_cases(state.summary)
            state.test_cases = test_cases

            state.response = f"Generated {len(test_cases)} test cases."
            self.logger.info("Test case generation completed successfully.")

            return self._ensure_complete_state(state)

        except Exception as ex:
            self.logger.error(f"TestCaseAgent failed: {str(ex)}")
            self.logger.error(traceback.format_exc())

            state.test_cases = []
            state.response = "Test case generation failed."
            return self._ensure_complete_state(state)

    # ---------------------------------------------------------------
    # PRIVATE HELPERS
    # ---------------------------------------------------------------
    def _generate_test_cases(self, summary: str):
        """Uses LLM to generate structured test cases based on summary."""
        self.logger.info("Calling LLM to generate test cases.")

        system_prompt = (
            "You are a Senior QA Engineer. Generate detailed, structured test cases.\n"
            "Output MUST be valid JSON with this structure:\n"
            "[\n"
            "  {\n"
            '    "id": 1,\n'
            '    "title": "",\n'
            '    "steps": [],\n'
            '    "expected_result": ""\n'
            "  }\n"
            "]"
        )

        user_prompt = (
            f"Generate test cases for this Jira story summary:\n\n{summary}\n\n"
            "Create 5–8 detailed test cases."
        )

        llm_response = self.llm.chat_completion(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
        )

        if "error" in llm_response:
            raise ValueError(llm_response["error"])

        # Expecting already parsed JSON (list of dicts)
        if isinstance(llm_response, list):
            return llm_response

        # If the LLM wrapped JSON inside a key
        return llm_response.get("test_cases", [])

    # ---------------------------------------------------------------
    # ENSURE FULL STATE
    # ---------------------------------------------------------------
    def _ensure_complete_state(self, state: State) -> State:
        """Ensures LangGraph receives a complete state object."""
        return State(
            query=state.query,
            intent=state.intent,
            entities=state.entities or {},
            jira_data=state.jira_data or {},
            summary=state.summary,
            test_cases=state.test_cases or [],
            response=state.response,
        )
