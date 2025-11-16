# Quick Start Guide

## Setup with pyenv (Recommended)

1. **Install Python 3.11.0 using pyenv:**
   ```bash
   pyenv install 3.11.0
   pyenv local 3.11.0
   ```

2. **Create and activate virtual environment:**
   ```bash
   python -m venv venv
   source venv/bin/activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run tests:**
   ```bash
   pytest tests/ -v
   ```

5. **Start the server:**
   ```bash
   uvicorn flow_manager.api:app --host 0.0.0.0 --port 8000 --reload
   ```

6. **Test the API:**
   ```bash
   # Health check
   curl http://localhost:8000/health
   
   # Execute a flow
   curl -X POST "http://localhost:8000/execute" \
     -H "Content-Type: application/json" \
     -d @flow_example.json
   ```

7. **View API documentation:**
   - Swagger UI: http://localhost:8000/docs
   - ReDoc: http://localhost:8000/redoc

## Setup with Docker

```bash
# Build and run
docker-compose up --build

# Or build manually
docker build -t flow-manager .
docker run -p 8000:8000 flow-manager
```

## Example Flow Execution

The `flow_example.json` file contains a complete example flow definition that you can use to test the system.

