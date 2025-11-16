"""
FastAPI microservice for Flow Manager.
"""

from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse
from flow_manager.models import FlowRequest, FlowExecutionResult
from flow_manager.flow_executor import FlowExecutor

app = FastAPI(
    title="Flow Manager API",
    description="A microservice for managing sequential task execution with conditions",
    version="1.0.0"
)

# Initialize flow executor
flow_executor = FlowExecutor()


@app.get("/")
async def root():
    """Root endpoint with API information."""
    return {
        "service": "Flow Manager",
        "version": "1.0.0",
        "description": "A microservice for managing sequential task execution with conditions",
        "endpoints": {
            "POST /execute": "Execute a flow",
            "GET /health": "Health check",
            "GET /": "API information"
        }
    }


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "service": "flow_manager"}


@app.post("/execute", response_model=FlowExecutionResult)
async def execute_flow(flow_request: FlowRequest):
    """
    Execute a flow with sequential task execution and condition evaluation.
    
    Args:
        flow_request: Flow definition with tasks and conditions
        
    Returns:
        FlowExecutionResult with execution details
    """
    try:
        result = flow_executor.execute_flow(flow_request.flow)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Flow execution failed: {str(e)}")


@app.post("/execute/json")
async def execute_flow_json(flow_data: dict):
    """
    Execute a flow from raw JSON data.
    
    Args:
        flow_data: Raw JSON flow definition
        
    Returns:
        FlowExecutionResult with execution details
    """
    try:
        # Validate and parse the flow data
        if "flow" not in flow_data:
            raise HTTPException(status_code=400, detail="Missing 'flow' key in request")
        
        flow_request = FlowRequest(**flow_data)
        result = flow_executor.execute_flow(flow_request.flow)
        return result
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Invalid flow definition: {str(e)}")

