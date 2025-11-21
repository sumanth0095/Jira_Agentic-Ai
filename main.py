from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from app.core.logger import get_logger
from app.core.state_schema import State
from app.core.langgraph_controller import LangGraphController
import uvicorn

logger = get_logger("MainApp")
app = FastAPI(title="Agentic Test Case Generation Chatbot")


# -----------------------------------------------------------
# Request Schema
# -----------------------------------------------------------
class AgentRequest(BaseModel):
    query: str


# -----------------------------------------------------------
# Initialize LangGraph Controller (once, globally)
# -----------------------------------------------------------
try:
    controller = LangGraphController()
    logger.info("LangGraphController initialized successfully inside main.py")
except Exception as ex:
    logger.error(f"Failed to initialize LangGraphController: {str(ex)}")
    raise ex


# -----------------------------------------------------------
# Health Check
# -----------------------------------------------------------
@app.get("/health")
async def health_check():
    return {"status": "ok"}


# -----------------------------------------------------------
# Run Agents Pipeline
# -----------------------------------------------------------
@app.post("/run-agent")
async def run_agent(request: AgentRequest):
    try:
        logger.info(f"Received API query: {request.query}")

        # Build initial state
        initial_state = State(
            query=request.query,
            intent=None,
            entities={},
            jira_data={},
            summary=None,
            test_cases=None,
            response=None,
        )

        # Run LangGraph pipeline
        final_state = controller.run(initial_state)

        logger.info(f"Pipeline finished. Final intent: {final_state.intent}")

        return {
            "intent": final_state.intent,
            "entities": final_state.entities,
            "jira_data": final_state.jira_data,
            "summary": final_state.summary,
            "test_cases": final_state.test_cases,
            "response": final_state.response,
        }

    except Exception as ex:
        logger.error(f"Error occurred in /run-agent: {str(ex)}")
        raise HTTPException(status_code=500, detail=str(ex))


# -----------------------------------------------------------
# Dev Server
# -----------------------------------------------------------
if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
