"""
Data models for Flow Manager system.
"""

from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field
from enum import Enum


class TaskStatus(str, Enum):
    """Task execution status."""
    PENDING = "pending"
    RUNNING = "running"
    SUCCESS = "success"
    FAILURE = "failure"
    SKIPPED = "skipped"


class TaskResult(BaseModel):
    """Result of a task execution."""
    task_name: str
    status: TaskStatus
    result: Optional[Dict[str, Any]] = None
    error: Optional[str] = None
    execution_time: Optional[float] = None


class Task(BaseModel):
    """Task definition."""
    name: str
    description: str
    task_type: Optional[str] = None  # e.g., "fetch", "process", "store"


class Condition(BaseModel):
    """Condition for flow control."""
    name: str
    description: str
    source_task: str = Field(..., description="Task whose result is evaluated")
    outcome: str = Field(..., description="Expected outcome: 'success' or 'failure'")
    target_task_success: str = Field(..., description="Next task if condition is met")
    target_task_failure: str = Field(..., description="Next task if condition is not met")


class Flow(BaseModel):
    """Flow definition."""
    id: str
    name: str
    start_task: str
    tasks: List[Task]
    conditions: List[Condition]


class FlowRequest(BaseModel):
    """Request model for flow execution."""
    flow: Flow


class FlowExecutionResult(BaseModel):
    """Result of flow execution."""
    flow_id: str
    flow_name: str
    status: str
    task_results: List[TaskResult]
    execution_time: Optional[float] = None
    final_message: Optional[str] = None

