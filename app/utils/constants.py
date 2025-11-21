# -------- Query Understanding Agent --------
INTENT_CLASSIFICATION_SYSTEM_PROMPT = (
    "You are an intent classification agent. "
    "You MUST output ONLY valid JSON. "
    "No explanations. No text outside JSON. "
)

INTENT_CLASSIFICATION_USER_PROMPT_TEMPLATE = (
    'Classify the following query:\n"{query}"\n\n'
    'Return ONLY this JSON:\n'
    '{\n'
    '  "intent": "",\n'
    '  "entities": {},\n'
    '  "confidence": 0.0\n'
    '}\n'
)

INTENT_GENERATE_TESTCASES = "generate_test_cases"
INTENT_SUMMARIZE_STORY = "summarize_story"
INTENT_FETCH_JIRA = "fetch_jira_issue"

ENTITY_TYPE_STORY_ID = "story_id"
ENTITY_TYPE_MODULE = "module"
ENTITY_TYPE_SPRINT = "sprint"
