from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from app.core.state_schema import State
from app.core.langgraph_controller import LangGraphController
from app.core.logger import get_logger

router = APIRouter()
logger = get_logger("Router")

# Initialize Controller
controller = LangGraphController()


# -----------------------------------------------------------
# Request model
# -----------------------------------------------------------
class QueryRequest(BaseModel):
    query: str


# -----------------------------------------------------------
# Health Check
# -----------------------------------------------------------
@router.get("/health")
def health_check():
    return {"status": "ok"}


# -----------------------------------------------------------
# Main pipeline route
# -----------------------------------------------------------
@router.post("/query")
def process_query(request: QueryRequest):
    try:
        logger.info(f"Received /query request: {request.query}")

        # Initial state for LangGraph
        state = State(
            query=request.query,
            intent=None,
            entities={},
            jira_data={},
            summary=None,
            test_cases=None,
            response=None
        )

        # Run pipeline
        final_state = controller.run(state)

        return {
            "intent": final_state.intent,
            "entities": final_state.entities,
            "jira_data": final_state.jira_data,
            "summary": final_state.summary,
            "test_cases": final_state.test_cases,
            "response": final_state.response,
        }

    except Exception as ex:
        logger.error(f"Error in /query: {str(ex)}")
        raise HTTPException(status_code=500, detail=str(ex))
