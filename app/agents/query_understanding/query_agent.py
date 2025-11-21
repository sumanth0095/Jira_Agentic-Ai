import json
from app.core.state_schema import State
from app.core.logger import get_logger
from app.core.llm_client import LLMClient
from app.utils.constants import (
    INTENT_CLASSIFICATION_SYSTEM_PROMPT,
    INTENT_CLASSIFICATION_USER_PROMPT_TEMPLATE,
)
from app.agents.query_understanding.query_schema import QueryUnderstandingOutput


class QueryUnderstandingAgent:
    def __init__(self):
        self.logger = get_logger(self.__class__.__name__)
        self.llm = LLMClient()

    # -------------------------------------------------------------------
    # PUBLIC ENTRYPOINT — REQUIRED BY LANGGRAPH
    # -------------------------------------------------------------------
    def __call__(self, state: State) -> State:
        self.logger.info("QueryUnderstandingAgent triggered")

        try:
            self._validate_input(state)

            # LLM → rule → fallback
            result = self._process_query_with_fallback(state.query)

            # Update state
            state.intent = result.intent
            state.entities = result.entities
            state.response = None  # Query agent never writes final user response

            self.logger.info(f"Final identified intent: {state.intent}")
            return self._ensure_complete_state(state)

        except Exception as ex:
            self.logger.error(f"Fatal error in QueryUnderstandingAgent: {str(ex)}")

            # Return safe fallback state
            state.intent = "unknown"
            state.entities = {}
            state.response = "Failed to understand query."

            return self._ensure_complete_state(state)

    # -------------------------------------------------------------------
    # PRIVATE HELPERS
    # -------------------------------------------------------------------

    def _validate_input(self, state: State):
        """Checks query existence and logs it."""
        if not state.query:
            raise ValueError("Query cannot be empty.")
        self.logger.info(f"Processing user query: {state.query}")

    # ------------------ FALLBACK CHAIN -------------------

    def _process_query_with_fallback(self, query: str) -> QueryUnderstandingOutput:
        """
        LLM → rule-based → safe default
        """
        # 1️⃣ LLM
        llm_result = self._run_llm_classification(query)
        if llm_result and not llm_result.error:
            return llm_result

        # 2️⃣ Rule-based
        rule_result = self._rule_based_classification(query)
        if rule_result.intent != "unknown":
            return rule_result

        # 3️⃣ Final fallback
        return QueryUnderstandingOutput(
            intent="unknown",
            entities={},
            confidence=0.1,
        )

    # ------------------- LLM CLASSIFIER -------------------

    def _run_llm_classification(self, query: str) -> QueryUnderstandingOutput:
        try:
            user_prompt = INTENT_CLASSIFICATION_USER_PROMPT_TEMPLATE.format(query=query)

            llm_output = self.llm.chat_completion(
                system_prompt=INTENT_CLASSIFICATION_SYSTEM_PROMPT,
                user_prompt=user_prompt,
            )

            try:
                self.logger.info(f"Raw LLM output: {llm_output}")
            except:
                self.logger.info("Raw LLM output could not be logged")

            # If LLM failed
            if "error" in llm_output:
                raise ValueError(llm_output["error"])

            parsed = QueryUnderstandingOutput(
                intent=llm_output.get("intent", "unknown"),
                entities=llm_output.get("entities", {}),
                confidence=llm_output.get("confidence", 0.0),
            )

            self.logger.info(f"LLM detected intent: {parsed.intent}")
            return parsed

        except Exception as ex:
            self.logger.error(f"LLM classification failed: {str(ex)}")
            return QueryUnderstandingOutput(
                intent="error", entities={}, confidence=0.0, error=str(ex)
            )

    # ------------------- RULE BASED BACKUP -------------------

    def _rule_based_classification(self, query: str) -> QueryUnderstandingOutput:
        q = query.lower()

        if "test case" in q or "testcase" in q:
            return QueryUnderstandingOutput(
                intent="generate_test_cases", entities={}, confidence=0.60
            )

        if "summarize" in q:
            return QueryUnderstandingOutput(
                intent="summarize_story", entities={}, confidence=0.50
            )

        if "jira" in q or "issue" in q:
            return QueryUnderstandingOutput(
                intent="fetch_jira_issue", entities={}, confidence=0.55
            )

        return QueryUnderstandingOutput(intent="unknown", entities={}, confidence=0.10)

    # ------------------- STATE COMPLETENESS -------------------

    def _ensure_complete_state(self, state: State) -> State:
        """
        LangGraph requires every agent to return the FULL state.
        This method ensures all required keys exist.
        """
        safe_state = State(
            query=state.query,
            intent=state.intent,
            entities=state.entities if hasattr(state, "entities") else {},
            jira_data=state.jira_data if hasattr(state, "jira_data") else {},
            summary=state.summary,
            test_cases=state.test_cases,
            response=state.response,
        )

        self.logger.info("State validated & returned by QueryUnderstandingAgent")
        return safe_state
