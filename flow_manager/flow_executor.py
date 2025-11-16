"""
Flow executor that manages sequential task execution with conditions.
"""

import time
from typing import Dict, List, Optional
from flow_manager.models import (
    Flow, Task, Condition, TaskResult, TaskStatus, FlowExecutionResult
)
from flow_manager.tasks import TaskExecutor


class FlowExecutor:
    """Executes flows with sequential task execution and condition evaluation."""
    
    def __init__(self):
        self.task_results: Dict[str, TaskResult] = {}
    
    def execute_flow(self, flow: Flow) -> FlowExecutionResult:
        """
        Execute a flow with sequential task execution and condition evaluation.
        
        Args:
            flow: Flow definition containing tasks and conditions
            
        Returns:
            FlowExecutionResult with execution details
        """
        start_time = time.time()
        self.task_results = {}
        task_results_list: List[TaskResult] = []
        
        # Create task lookup dictionary
        task_dict = {task.name: task for task in flow.tasks}
        
        # Create condition lookup dictionary (by source_task)
        condition_dict: Dict[str, Condition] = {}
        for condition in flow.conditions:
            condition_dict[condition.source_task] = condition
        
        # Start with the start_task
        current_task_name = flow.start_task
        
        while current_task_name and current_task_name != "end":
            if current_task_name not in task_dict:
                # Invalid task name
                error_result = TaskResult(
                    task_name=current_task_name,
                    status=TaskStatus.FAILURE,
                    error=f"Task '{current_task_name}' not found in flow definition"
                )
                task_results_list.append(error_result)
                break
            
            task = task_dict[current_task_name]
            
            # Get previous task result for context
            previous_result = None
            if task_results_list:
                last_result = task_results_list[-1]
                if last_result.status == TaskStatus.SUCCESS and last_result.result:
                    previous_result = last_result.result
            
            # Determine task type from name or description
            task_type = task.task_type
            if not task_type:
                # Infer from task name or description
                task_name_lower = task.name.lower()
                task_desc_lower = task.description.lower()
                if "fetch" in task_name_lower or "fetch" in task_desc_lower:
                    task_type = "fetch"
                elif "process" in task_name_lower or "process" in task_desc_lower:
                    task_type = "process"
                elif "store" in task_name_lower or "store" in task_desc_lower:
                    task_type = "store"
            
            # Execute the task
            task_result = TaskExecutor.execute(
                task_name=task.name,
                task_type=task_type or "generic",
                previous_result=previous_result
            )
            
            self.task_results[task.name] = task_result
            task_results_list.append(task_result)
            
            # Evaluate condition to determine next task
            if current_task_name in condition_dict:
                condition = condition_dict[current_task_name]
                current_task_name = self._evaluate_condition(condition, task_result)
            else:
                # No condition defined, flow ends
                current_task_name = "end"
        
        execution_time = time.time() - start_time
        
        # Determine overall flow status
        if task_results_list:
            last_result = task_results_list[-1]
            if last_result.status == TaskStatus.SUCCESS:
                flow_status = "completed"
                final_message = f"Flow '{flow.name}' completed successfully"
            else:
                flow_status = "failed"
                final_message = f"Flow '{flow.name}' failed at task '{last_result.task_name}': {last_result.error}"
        else:
            flow_status = "failed"
            final_message = "Flow execution produced no results"
        
        return FlowExecutionResult(
            flow_id=flow.id,
            flow_name=flow.name,
            status=flow_status,
            task_results=task_results_list,
            execution_time=execution_time,
            final_message=final_message
        )
    
    def _evaluate_condition(
        self, condition: Condition, task_result: TaskResult
    ) -> str:
        """
        Evaluate a condition based on task result.
        
        Args:
            condition: Condition to evaluate
            task_result: Result of the source task
            
        Returns:
            Next task name based on condition evaluation
        """
        # Check if the task result matches the expected outcome
        if condition.outcome == "success":
            if task_result.status == TaskStatus.SUCCESS:
                return condition.target_task_success
            else:
                return condition.target_task_failure
        elif condition.outcome == "failure":
            if task_result.status == TaskStatus.FAILURE:
                return condition.target_task_success
            else:
                return condition.target_task_failure
        else:
            # Unknown outcome type, default to failure path
            return condition.target_task_failure

