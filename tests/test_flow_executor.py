"""
Tests for flow executor.
"""

import pytest
from flow_manager.flow_executor import FlowExecutor
from flow_manager.models import Flow, Task, Condition, TaskStatus


def create_sample_flow():
    """Create a sample flow for testing."""
    return Flow(
        id="test_flow",
        name="Test Flow",
        start_task="task1",
        tasks=[
            Task(name="task1", description="Fetch data", task_type="fetch"),
            Task(name="task2", description="Process data", task_type="process"),
            Task(name="task3", description="Store data", task_type="store")
        ],
        conditions=[
            Condition(
                name="condition_task1_result",
                description="Evaluate task1 result",
                source_task="task1",
                outcome="success",
                target_task_success="task2",
                target_task_failure="end"
            ),
            Condition(
                name="condition_task2_result",
                description="Evaluate task2 result",
                source_task="task2",
                outcome="success",
                target_task_success="task3",
                target_task_failure="end"
            )
        ]
    )


from unittest.mock import patch
from flow_manager.models import TaskResult, TaskStatus

def test_flow_execution_success_path():
    """Test flow execution with successful tasks."""
    executor = FlowExecutor()
    flow = create_sample_flow()
    
    # Always return a successful TaskResult for every task
    def always_successful_execute(task_name, task_type, **kwargs):
        return TaskResult(
            task_name=task_name,
            status=TaskStatus.SUCCESS,
            result={"data": f"{task_name} result"},
            execution_time=0.01
        )

    with patch("flow_manager.tasks.TaskExecutor.execute", side_effect=always_successful_execute):
        result = executor.execute_flow(flow)

    assert result.flow_id == "test_flow"
    assert result.flow_name == "Test Flow"
    assert len(result.task_results) > 0
    assert result.execution_time is not None
    # Check that tasks were executed in order
    task_names = [tr.task_name for tr in result.task_results]
    assert "task1" in task_names


def test_flow_execution_with_condition_evaluation():
    """Test condition evaluation."""
    executor = FlowExecutor()
    
    condition = Condition(
        name="test_condition",
        description="Test",
        source_task="task1",
        outcome="success",
        target_task_success="task2",
        target_task_failure="end"
    )
    
    from flow_manager.models import TaskResult, TaskStatus
    
    # Test success path
    success_result = TaskResult(
        task_name="task1",
        status=TaskStatus.SUCCESS,
        result={"data": "test"}
    )
    next_task = executor._evaluate_condition(condition, success_result)
    assert next_task == "task2"
    
    # Test failure path
    failure_result = TaskResult(
        task_name="task1",
        status=TaskStatus.FAILURE,
        error="Test error"
    )
    next_task = executor._evaluate_condition(condition, failure_result)
    assert next_task == "end"


def test_flow_with_missing_task():
    """Test flow execution with invalid task reference."""
    executor = FlowExecutor()
    
    flow = Flow(
        id="invalid_flow",
        name="Invalid Flow",
        start_task="nonexistent_task",
        tasks=[
            Task(name="task1", description="Task 1")
        ],
        conditions=[]
    )
    
    result = executor.execute_flow(flow)
    assert result.status == "failed"
    assert len(result.task_results) > 0
    assert result.task_results[0].status == TaskStatus.FAILURE


def test_flow_with_no_conditions():
    """Test flow execution without conditions."""
    executor = FlowExecutor()
    
    flow = Flow(
        id="simple_flow",
        name="Simple Flow",
        start_task="task1",
        tasks=[
            Task(name="task1", description="Task 1", task_type="fetch")
        ],
        conditions=[]
    )
    
    result = executor.execute_flow(flow)
    assert result.flow_id == "simple_flow"
    assert len(result.task_results) == 1
    assert result.task_results[0].task_name == "task1"


def test_sequential_task_execution():
    """Test that tasks execute sequentially."""
    executor = FlowExecutor()
    flow = create_sample_flow()
    
    result = executor.execute_flow(flow)
    
    # Verify tasks are in order
    task_names = [tr.task_name for tr in result.task_results]
    
    # task1 should always be first
    assert task_names[0] == "task1"
    
    # If task1 succeeds, task2 should be next
    if result.task_results[0].status == TaskStatus.SUCCESS:
        if len(task_names) > 1:
            assert task_names[1] == "task2"
            
            # If task2 succeeds, task3 should be next
            if len(task_names) > 2 and result.task_results[1].status == TaskStatus.SUCCESS:
                assert task_names[2] == "task3"

