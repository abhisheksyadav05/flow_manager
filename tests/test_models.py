"""
Tests for data models.
"""

import pytest
from flow_manager.models import (
    Task, Condition, Flow, TaskStatus, TaskResult, FlowRequest
)


def test_task_creation():
    """Test task model creation."""
    task = Task(name="task1", description="Test task")
    assert task.name == "task1"
    assert task.description == "Test task"
    assert task.task_type is None


def test_condition_creation():
    """Test condition model creation."""
    condition = Condition(
        name="condition1",
        description="Test condition",
        source_task="task1",
        outcome="success",
        target_task_success="task2",
        target_task_failure="end"
    )
    assert condition.source_task == "task1"
    assert condition.outcome == "success"
    assert condition.target_task_success == "task2"
    assert condition.target_task_failure == "end"


def test_flow_creation():
    """Test flow model creation."""
    tasks = [
        Task(name="task1", description="Task 1"),
        Task(name="task2", description="Task 2")
    ]
    conditions = [
        Condition(
            name="cond1",
            description="Condition 1",
            source_task="task1",
            outcome="success",
            target_task_success="task2",
            target_task_failure="end"
        )
    ]
    flow = Flow(
        id="flow1",
        name="Test Flow",
        start_task="task1",
        tasks=tasks,
        conditions=conditions
    )
    assert flow.id == "flow1"
    assert len(flow.tasks) == 2
    assert len(flow.conditions) == 1


def test_task_result():
    """Test task result model."""
    result = TaskResult(
        task_name="task1",
        status=TaskStatus.SUCCESS,
        result={"data": "test"}
    )
    assert result.task_name == "task1"
    assert result.status == TaskStatus.SUCCESS
    assert result.result == {"data": "test"}


def test_flow_request():
    """Test flow request model."""
    flow = Flow(
        id="flow1",
        name="Test Flow",
        start_task="task1",
        tasks=[Task(name="task1", description="Task 1")],
        conditions=[]
    )
    request = FlowRequest(flow=flow)
    assert request.flow.id == "flow1"

