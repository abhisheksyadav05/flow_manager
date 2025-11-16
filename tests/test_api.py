"""
Tests for API endpoints.
"""

import pytest
from fastapi.testclient import TestClient
from flow_manager.api import app
from flow_manager.models import Flow, Task, Condition

client = TestClient(app)


def test_root_endpoint():
    """Test root endpoint."""
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert "service" in data
    assert data["service"] == "Flow Manager"


def test_health_endpoint():
    """Test health check endpoint."""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"


def test_execute_flow_endpoint():
    """Test flow execution endpoint."""
    flow_data = {
        "flow": {
            "id": "test_flow",
            "name": "Test Flow",
            "start_task": "task1",
            "tasks": [
                {
                    "name": "task1",
                    "description": "Fetch data",
                    "task_type": "fetch"
                },
                {
                    "name": "task2",
                    "description": "Process data",
                    "task_type": "process"
                },
                {
                    "name": "task3",
                    "description": "Store data",
                    "task_type": "store"
                }
            ],
            "conditions": [
                {
                    "name": "condition_task1_result",
                    "description": "Evaluate task1 result",
                    "source_task": "task1",
                    "outcome": "success",
                    "target_task_success": "task2",
                    "target_task_failure": "end"
                },
                {
                    "name": "condition_task2_result",
                    "description": "Evaluate task2 result",
                    "source_task": "task2",
                    "outcome": "success",
                    "target_task_success": "task3",
                    "target_task_failure": "end"
                }
            ]
        }
    }
    
    response = client.post("/execute", json=flow_data)
    assert response.status_code == 200
    data = response.json()
    assert "flow_id" in data
    assert "status" in data
    assert "task_results" in data
    assert data["flow_id"] == "test_flow"


def test_execute_flow_json_endpoint():
    """Test flow execution with JSON endpoint."""
    flow_data = {
        "flow": {
            "id": "test_flow",
            "name": "Test Flow",
            "start_task": "task1",
            "tasks": [
                {
                    "name": "task1",
                    "description": "Fetch data"
                }
            ],
            "conditions": []
        }
    }
    
    response = client.post("/execute/json", json=flow_data)
    assert response.status_code == 200
    data = response.json()
    assert "flow_id" in data


def test_execute_flow_invalid_request():
    """Test flow execution with invalid request."""
    response = client.post("/execute", json={"invalid": "data"})
    assert response.status_code == 422  # Validation error


def test_execute_flow_missing_flow_key():
    """Test JSON endpoint with missing flow key."""
    response = client.post("/execute/json", json={"invalid": "data"})
    assert response.status_code == 400

