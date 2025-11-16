"""
Task implementations for the Flow Manager.
"""

import time
import random
from typing import Dict, Any, Optional
from flow_manager.models import TaskResult, TaskStatus


class TaskExecutor:
    """Base class for task execution."""
    
    @staticmethod
    def execute(task_name: str, task_type: str, **kwargs) -> TaskResult:
        """
        Execute a task based on its type.
        
        Args:
            task_name: Name of the task
            task_type: Type of task (fetch, process, store)
            **kwargs: Additional parameters for task execution
            
        Returns:
            TaskResult object with execution details
        """
        start_time = time.time()
        
        try:
            if task_type == "fetch":
                result = TaskExecutor._fetch_data(**kwargs)
            elif task_type == "process":
                result = TaskExecutor._process_data(**kwargs)
            elif task_type == "store":
                result = TaskExecutor._store_data(**kwargs)
            else:
                # Generic task execution
                result = TaskExecutor._generic_task(task_name, **kwargs)
            
            execution_time = time.time() - start_time
            
            return TaskResult(
                task_name=task_name,
                status=TaskStatus.SUCCESS,
                result=result,
                execution_time=execution_time
            )
        except Exception as e:
            execution_time = time.time() - start_time
            return TaskResult(
                task_name=task_name,
                status=TaskStatus.FAILURE,
                error=str(e),
                execution_time=execution_time
            )
    
    @staticmethod
    def _fetch_data(**kwargs) -> Dict[str, Any]:
        """Simulate fetching data."""
        # Simulate network delay
        time.sleep(0.1)
        
        # Simulate occasional failures (10% chance)
        if random.random() < 0.1:
            raise Exception("Network error: Failed to fetch data")
        
        return {
            "data": {
                "id": 12345,
                "name": "Sample Data",
                "value": 42,
                "timestamp": time.time()
            },
            "source": "external_api",
            "records_count": 100
        }
    
    @staticmethod
    def _process_data(**kwargs) -> Dict[str, Any]:
        """Simulate processing data."""
        # Get data from previous task if available
        previous_result = kwargs.get("previous_result")
        
        if not previous_result:
            raise Exception("No data to process: previous task result is missing")
        
        # Simulate processing delay
        time.sleep(0.15)
        
        # Simulate occasional failures (10% chance)
        if random.random() < 0.1:
            raise Exception("Processing error: Data validation failed")
        
        processed_data = {
            "processed": True,
            "original_data": previous_result.get("data", {}),
            "transformations": ["normalized", "validated", "enriched"],
            "processed_count": previous_result.get("records_count", 0)
        }
        
        return processed_data
    
    @staticmethod
    def _store_data(**kwargs) -> Dict[str, Any]:
        """Simulate storing data."""
        # Get processed data from previous task
        previous_result = kwargs.get("previous_result")
        
        if not previous_result:
            raise Exception("No data to store: previous task result is missing")
        
        # Simulate storage delay
        time.sleep(0.1)
        
        # Simulate occasional failures (5% chance - storage is more reliable)
        if random.random() < 0.05:
            raise Exception("Storage error: Database connection failed")
        
        return {
            "stored": True,
            "storage_id": f"storage_{int(time.time())}",
            "data": previous_result,
            "location": "database://primary/storage"
        }
    
    @staticmethod
    def _generic_task(task_name: str, **kwargs) -> Dict[str, Any]:
        """Generic task execution for unknown task types."""
        time.sleep(0.1)
        return {
            "task": task_name,
            "completed": True,
            "message": f"Generic task {task_name} executed successfully"
        }

