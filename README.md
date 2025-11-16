# Flow Manager

A microservice for managing sequential task execution with conditional flow control. The Flow Manager executes tasks in sequence and evaluates conditions after each task to determine whether to proceed to the next task or end the flow.

## Table of Contents

- [Overview](#overview)
- [Flow Design Explanation](#flow-design-explanation)
- [Installation](#installation)
- [Usage](#usage)
- [API Documentation](#api-documentation)
- [Testing](#testing)
- [Project Structure](#project-structure)

## Overview

The Flow Manager is a Python-based microservice built with FastAPI that allows you to define and execute workflows consisting of:

- **Tasks**: Individual units of work that can be executed
- **Conditions**: Rules that evaluate task results and determine the next step
- **Flows**: Collections of tasks and conditions that define a complete workflow

### Key Features

- Sequential task execution
- Conditional flow control based on task success/failure
- Generic design supporting any number of tasks and conditions
- RESTful API for flow execution
- Comprehensive error handling
- Task result tracking and reporting

## Flow Design Explanation

### How Tasks Depend on One Another

Tasks in a flow are executed **sequentially** based on the flow's conditions:

1. **Start Task**: The flow begins with a designated `start_task`
2. **Conditional Progression**: After each task completes, a condition evaluates its result
3. **Next Task Selection**: Based on the condition outcome:
   - If the condition is met (e.g., task succeeded), proceed to `target_task_success`
   - If the condition is not met (e.g., task failed), proceed to `target_task_failure`
4. **Flow Termination**: The flow ends when:
   - A condition directs to `"end"`
   - A task fails and its condition directs to `"end"`
   - No more tasks remain

### Task Dependencies Example

In the sample flow:
- `task1` (Fetch data) → executes first
- `task2` (Process data) → executes only if `task1` succeeds (receives `task1`'s result)
- `task3` (Store data) → executes only if `task2` succeeds (receives `task2`'s result)

Each task can access the result of the previous task through the `previous_result` parameter.

### How Success or Failure is Evaluated

Task success/failure is determined by:

1. **Task Execution**: Each task returns a `TaskResult` with:
   - `status`: `SUCCESS` or `FAILURE`
   - `result`: Data returned on success (optional)
   - `error`: Error message on failure (optional)

2. **Condition Evaluation**: Conditions check:
   - `source_task`: Which task's result to evaluate
   - `outcome`: Expected outcome (`"success"` or `"failure"`)
   - If the task's status matches the expected outcome → use `target_task_success`
   - If the task's status doesn't match → use `target_task_failure`

### What Happens if a Task Fails or Succeeds

**On Task Success:**
- Task result is stored with status `SUCCESS`
- Result data is passed to the next task (if any)
- Condition evaluates and routes to `target_task_success`

**On Task Failure:**
- Task result is stored with status `FAILURE`
- Error message is captured
- Condition evaluates and routes to `target_task_failure` (often `"end"`)
- Flow execution stops, and a failure report is generated

**Flow Status:**
- `"completed"`: All tasks executed successfully
- `"failed"`: A task failed and flow was terminated

## Installation

### Using pyenv (Recommended for Development)

1. **Install pyenv** (if not already installed):
   ```bash
   # macOS
   brew install pyenv
   
   # Linux
   curl https://pyenv.run | bash
   ```

2. **Install Python 3.11.0**:
   ```bash
   pyenv install 3.11.0
   ```

3. **Set local Python version**:
   ```bash
   pyenv local 3.11.0
   ```

4. **Create virtual environment**:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

5. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

## Usage

### Starting the Service

**With pyenv:**
```bash
# Activate virtual environment
source venv/bin/activate

# Start the server
uvicorn flow_manager.api:app --host 0.0.0.0 --port 8000 --reload
```

**With Docker:**
```bash
docker-compose up
```

The API will be available at `http://localhost:8000`

### Executing a Flow

#### Example Flow Definition

```json
{
  "flow": {
    "id": "flow123",
    "name": "Data processing flow",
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
        "description": "Evaluate the result of task1. If successful, proceed to task2; otherwise, end the flow.",
        "source_task": "task1",
        "outcome": "success",
        "target_task_success": "task2",
        "target_task_failure": "end"
      },
      {
        "name": "condition_task2_result",
        "description": "Evaluate the result of task2. If successful, proceed to task3; otherwise, end the flow.",
        "source_task": "task2",
        "outcome": "success",
        "target_task_success": "task3",
        "target_task_failure": "end"
      }
    ]
  }
}
```

#### Execute via API

```bash
curl -X POST "http://localhost:8000/execute" \
  -H "Content-Type: application/json" \
  -d @flow_example.json
```

#### Response Example

```json
{
  "flow_id": "flow123",
  "flow_name": "Data processing flow",
  "status": "completed",
  "execution_time": 0.45,
  "final_message": "Flow 'Data processing flow' completed successfully",
  "task_results": [
    {
      "task_name": "task1",
      "status": "success",
      "result": {
        "data": {
          "id": 12345,
          "name": "Sample Data",
          "value": 42
        },
        "records_count": 100
      },
      "execution_time": 0.1
    },
    {
      "task_name": "task2",
      "status": "success",
      "result": {
        "processed": true,
        "transformations": ["normalized", "validated", "enriched"]
      },
      "execution_time": 0.15
    },
    {
      "task_name": "task3",
      "status": "success",
      "result": {
        "stored": true,
        "storage_id": "storage_1234567890"
      },
      "execution_time": 0.1
    }
  ]
}
```

## API Documentation

### Endpoints

#### `GET /`
Returns API information and available endpoints.

#### `GET /health`
Health check endpoint. Returns service status.

**Response:**
```json
{
  "status": "healthy",
  "service": "flow_manager"
}
```

#### `POST /execute`
Execute a flow with full validation.

**Request Body:**
```json
{
  "flow": {
    "id": "string",
    "name": "string",
    "start_task": "string",
    "tasks": [...],
    "conditions": [...]
  }
}
```

**Response:** `FlowExecutionResult`

#### `POST /execute/json`
Execute a flow from raw JSON (less strict validation).

**Request Body:** Raw JSON flow definition

**Response:** `FlowExecutionResult`

### Interactive API Documentation

Once the service is running, visit:
- **Swagger UI**: `http://localhost:8000/docs`
- **ReDoc**: `http://localhost:8000/redoc`

## Testing

### Run All Tests

```bash
# With pyenv
pytest tests/ -v

# With Docker
docker-compose exec flow-manager pytest tests/ -v
```

### Test Coverage

```bash
pytest tests/ --cov=flow_manager --cov-report=html
```

### Test Files

- `tests/test_models.py`: Data model tests
- `tests/test_tasks.py`: Task execution tests
- `tests/test_flow_executor.py`: Flow execution logic tests
- `tests/test_api.py`: API endpoint tests



## Project Structure

```
flow_manager_project/
├── flow_manager/
│   ├── __init__.py          # Package initialization
│   ├── models.py            # Data models (Task, Condition, Flow, etc.)
│   ├── tasks.py             # Task execution implementations
│   ├── flow_executor.py     # Flow execution logic
│   └── api.py               # FastAPI application
├── tests/
│   ├── __init__.py
│   ├── test_models.py       # Model tests
│   ├── test_tasks.py        # Task execution tests
│   ├── test_flow_executor.py # Flow executor tests
│   └── test_api.py          # API tests
├── requirements.txt         # Python dependencies
├── .python-version          # pyenv Python version
├── flow_example.json        # Example flow definition
└── README.md                # This file
```

## Task Types

The system supports the following built-in task types:

- **`fetch`**: Fetch data from external sources
- **`process`**: Process/transform data (requires previous result)
- **`store`**: Store data (requires previous result)
- **`generic`**: Generic task execution (default for unknown types)

Task types can be specified explicitly in the task definition or inferred from the task name/description.

## Error Handling

- **Invalid Task Reference**: Returns failure status with error message
- **Missing Previous Result**: Tasks that require previous results will fail if not provided
- **Condition Evaluation Errors**: Defaults to failure path
- **API Errors**: Returns appropriate HTTP status codes (400, 500, etc.)

## Development

### Adding New Task Types

1. Add task type logic in `flow_manager/tasks.py`
2. Implement the task execution method
3. Update tests in `tests/test_tasks.py`

### Extending Conditions

Conditions can be extended to support more complex evaluation logic by modifying `FlowExecutor._evaluate_condition()`.

## License

This project is provided as-is for interview/assessment purposes.

