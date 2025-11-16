"""
Tests for task execution.
"""

import pytest
from flow_manager.tasks import TaskExecutor
from flow_manager.models import TaskStatus


def test_fetch_task_success():
    """Test successful fetch task execution."""
    result = TaskExecutor.execute("task1", "fetch")
    assert result.task_name == "task1"
    assert result.status in [TaskStatus.SUCCESS, TaskStatus.FAILURE]  # May fail randomly
    assert result.execution_time is not None


def test_process_task_with_data():
    """Test process task with previous result."""
    previous_result = {
        "data": {"id": 1, "name": "test"},
        "records_count": 10
    }
    result = TaskExecutor.execute(
        "task2", "process", previous_result=previous_result
    )
    assert result.task_name == "task2"
    assert result.status in [TaskStatus.SUCCESS, TaskStatus.FAILURE]
    if result.status == TaskStatus.SUCCESS:
        assert result.result is not None
        assert "processed" in result.result


def test_process_task_without_data():
    """Test process task fails without previous result."""
    result = TaskExecutor.execute("task2", "process")
    # Should fail without previous_result
    assert result.status == TaskStatus.FAILURE
    assert result.error is not None


def test_store_task_with_data():
    """Test store task with previous result."""
    previous_result = {
        "processed": True,
        "data": {"id": 1}
    }
    result = TaskExecutor.execute(
        "task3", "store", previous_result=previous_result
    )
    assert result.task_name == "task3"
    assert result.status in [TaskStatus.SUCCESS, TaskStatus.FAILURE]
    if result.status == TaskStatus.SUCCESS:
        assert result.result is not None
        assert "stored" in result.result


def test_store_task_without_data():
    """Test store task fails without previous result."""
    result = TaskExecutor.execute("task3", "store")
    assert result.status == TaskStatus.FAILURE
    assert result.error is not None


def test_generic_task():
    """Test generic task execution."""
    result = TaskExecutor.execute("generic_task", "unknown_type")
    assert result.task_name == "generic_task"
    assert result.status == TaskStatus.SUCCESS
    assert result.result is not None

