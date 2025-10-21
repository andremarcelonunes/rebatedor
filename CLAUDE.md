# Claude.md - AI Assistant Context

## Project Overview

**Project Name**: Rebatedor - API Test Framework
**Type**: Python testing framework with WireMock integration
**Purpose**: RestAssured-style API testing with automatic test generation from recorded API calls

## What This Project Does

This project provides a complete solution for API testing that combines:

1. **RestAssured-style Testing**: Fluent API similar to Java's RestAssured library
2. **WireMock Integration**: Record real API calls and replay them as stubs
3. **Automatic Test Generation**: Generate pytest tests from WireMock recordings
4. **Request/Response Validation**: Automatic assertions for payloads

### The Complete Workflow

```
Record API Calls → Generate Tests → Execute Tests
     (WireMock)      (test_generator)     (pytest)
```

## Core Components

### 1. API Testing Framework (`api_test_framework.py`)

Provides fluent interface for writing API tests:

```python
from api_test_framework import given

(
    given()
    .base_uri("https://api.example.com")
    .content_type("application/json")
    .body({"key": "value"})
    .when()
    .post("/endpoint")
    .then()
    .status_code(201)
    .body("key", "value")
)
```

**Key Classes:**
- `ApiTest`: Request builder with method chaining
- `ResponseValidator`: Response assertion engine

**Supported HTTP Methods:**
- GET, POST, PUT, DELETE, PATCH

**Assertions:**
- Status codes
- Headers (including content-type)
- JSON body fields (with dot notation support)
- Response time
- Body not empty

### 2. Test Generator (`test_generator.py`)

Automatically generates pytest tests from WireMock mapping files.

**Features:**
- Reads WireMock mappings (`wiremock/mappings/*.json`)
- Reads response bodies (`wiremock/__files/*.json`)
- Generates one test file per endpoint
- Includes request payload in test
- Includes response payload assertions
- Adds print statements for debugging

**Command:**
```bash
python test_generator.py \
  --mappings-dir ./wiremock/mappings \
  --output-dir ./tests \
  --base-url https://api.example.com
```

**Generated Test Structure:**
```python
import json
import pytest
from api_test_framework import given

BASE_URL = "https://api.example.com"

def test_post_endpoint():
    response = (
        given()
        .base_uri(BASE_URL)
        .content_type("application/json")
        .body({"request": "data"})
        .when()
        .post("/endpoint")
        .then()
        .status_code(201)
        .extract()
    )

    # Request payload logging
    print("\nRequest Body:")
    print(json.dumps(request_data, indent=4))

    # Response payload assertions
    response_json = response.json()
    print("\nResponse Body:")
    print(json.dumps(response_json, indent=4))

    assert response_json["field"] == "expected_value"
    assert response.status_code == 201
```

### 3. WireMock Integration

Two Docker Compose configurations:

**Recording Mode** (`docker-compose-record.yml`):
- Acts as proxy to real API
- Records all requests/responses
- Saves mappings and response bodies
- Command: `docker-compose -f docker-compose-record.yml up -d`

**Simulation Mode** (`docker-compose-simulate.yml`):
- Replays recorded responses
- No internet connection needed
- Fast, deterministic tests
- Command: `docker-compose -f docker-compose-simulate.yml up -d`

## File Structure

```
rebatedor/
├── api_test_framework.py       # Core testing framework
├── test_generator.py           # Test generation engine
├── pyproject.toml              # Poetry dependencies
├── docker-compose-record.yml   # WireMock recording mode
├── docker-compose-simulate.yml # WireMock simulation mode
├── README.md                   # User documentation
├── CLAUDE.md                   # This file (AI context)
├── tests/                      # Generated tests (auto-created)
│   └── test_*.py
└── wiremock/
    ├── mappings/               # Request/response rules
    │   └── mapping-*.json
    ├── __files/                # Response body files
    │   └── body-*.json
    └── logs/                   # Execution logs
        ├── wiremock-record.log
        └── wiremock-simulate.log
```

## Key Features

### 1. Request/Response Payload Validation

Tests automatically include:
- Request payload sent
- Response payload received
- Assertions for each field in response

### 2. Payload Visibility During Testing

Run tests with `-s` flag to see request/response data:

```bash
poetry run pytest tests/ -v -s
```

Output shows:
```
Request Body:
{
    "title": "Test",
    "body": "Content",
    "userId": 10
}

Response Body:
{
    "title": "Test",
    "body": "Content",
    "userId": 10,
    "id": 101
}
PASSED
```

### 3. RestAssured-Style Fluent API

Method chaining for readable tests:
- `given()` - Start building request
- `when()` - Execute HTTP method
- `then()` - Start validations
- `extract()` - Get response object

### 4. Automatic Test Generation

No manual test writing needed for recorded endpoints.

## Common Use Cases

### Use Case 1: Testing New API Endpoint

```bash
# 1. Start recording
docker-compose -f docker-compose-record.yml up -d

# 2. Call your API endpoint
curl -X POST http://localhost:8080/api/endpoint \
  -H "Content-Type: application/json" \
  -d '{"data": "value"}'

# 3. Stop recording
docker-compose -f docker-compose-record.yml down

# 4. Generate test
python test_generator.py

# 5. Run test
poetry run pytest tests/ -v -s
```

### Use Case 2: Manual Test Writing

```python
from api_test_framework import given

def test_custom_scenario():
    response = (
        given()
        .base_uri("https://api.example.com")
        .header("Authorization", "Bearer token")
        .content_type("application/json")
        .body({"field": "value"})
        .when()
        .post("/protected/endpoint")
        .then()
        .status_code(200)
        .body("status", "success")
        .extract_json()
    )

    # Custom validation
    assert response["id"] > 0
    assert "data" in response
```

### Use Case 3: Offline Testing with Simulation

```bash
# Test without internet using recorded responses
docker-compose -f docker-compose-simulate.yml up -d
poetry run pytest tests/ -v -s
docker-compose -f docker-compose-simulate.yml down
```

## Important Commands

### Installation
```bash
pip install poetry
poetry install
```

### Recording Workflow
```bash
# Clean previous data
rm -rf wiremock/mappings/* wiremock/__files/* tests/*

# Start recording
docker-compose -f docker-compose-record.yml up -d

# Make API calls
curl http://localhost:8080/endpoint

# Stop recording
docker-compose -f docker-compose-record.yml down

# Generate tests
python test_generator.py \
  --mappings-dir ./wiremock/mappings \
  --output-dir ./tests \
  --base-url https://api.example.com

# Run tests
poetry run pytest tests/ -v -s
```

### Simulation Workflow
```bash
# Start simulation
docker-compose -f docker-compose-simulate.yml up -d

# Run tests (no internet needed)
poetry run pytest tests/ -v -s

# Stop simulation
docker-compose -f docker-compose-simulate.yml down
```

### Test Execution
```bash
# Run all tests
poetry run pytest tests/ -v

# Run with request/response output
poetry run pytest tests/ -v -s

# Run specific test
poetry run pytest tests/test_post_endpoint.py -v -s

# Run very verbose
poetry run pytest tests/ -vv -s

# Stop on first failure
poetry run pytest tests/ -v -s -x
```

### Debugging
```bash
# List mappings
ls -la wiremock/mappings/

# View mapping
cat wiremock/mappings/mapping-*.json

# View response body
cat wiremock/__files/body-*.json

# View logs
cat wiremock/logs/wiremock-record.log
cat wiremock/logs/wiremock-simulate.log

# Docker logs
docker logs rebatedor-wiremock-record
docker logs rebatedor-wiremock-simulate
```

## Technical Details

### Dependencies

**Runtime:**
- Python 3.8+
- `requests` library (HTTP client)
- `pytest` (testing framework)

**Docker:**
- `wiremock/wiremock:latest` image

**Package Manager:**
- Poetry (recommended)

### WireMock Configuration

**Recording Mode Flags:**
- `--record-mappings`: Save API calls as mappings
- `--proxy-all=URL`: Proxy target URL
- `--verbose`: Detailed logging
- `--enable-browser-proxying`: Support browser requests
- `--global-response-templating`: Dynamic responses

**Simulation Mode Flags:**
- `--verbose`: Detailed logging
- `--global-response-templating`: Dynamic responses

### Data Persistence

**Mappings** (`wiremock/mappings/mapping-*.json`):
```json
{
  "id": "unique-id",
  "request": {
    "url": "/endpoint",
    "method": "POST",
    "bodyPatterns": [{
      "equalToJson": "{...}",
      "ignoreArrayOrder": true,
      "ignoreExtraElements": true
    }]
  },
  "response": {
    "status": 201,
    "bodyFileName": "body-*.json",
    "headers": {...}
  }
}
```

**Response Bodies** (`wiremock/__files/body-*.json`):
```json
{
  "field1": "value1",
  "field2": "value2",
  "id": 123
}
```

## Design Patterns

### 1. Builder Pattern
Used in `ApiTest` class for fluent interface

### 2. Method Chaining
Enables readable test syntax: `given().when().then()`

### 3. Proxy Pattern
WireMock acts as transparent proxy in recording mode

### 4. Stub Pattern
WireMock returns pre-recorded responses in simulation mode

## Evolution History

### Initial Version
- Basic RestAssured-style framework
- Manual test writing only

### V2 - WireMock Integration
- Added recording mode
- Added simulation mode
- Automatic mapping generation

### V3 - Test Generation
- Automatic pytest test generation
- One test file per endpoint

### V4 - Payload Validation (Current)
- Request payload logging
- Response payload assertions
- Visible output during test execution

## Future Enhancements

Potential areas for improvement:

1. **Authentication Support**
   - OAuth/JWT helpers
   - API key management

2. **Additional Protocols**
   - GraphQL support
   - WebSocket support

3. **File Operations**
   - File upload support
   - Multipart form data

4. **Advanced Matchers**
   - Regex matchers
   - JSON schema validation
   - Custom assertion helpers

5. **Reporting**
   - HTML test reports
   - Coverage reports
   - Performance metrics

## Troubleshooting Tips

### Common Issues

**Tests not generated:**
- Check if WireMock was in recording mode
- Verify mappings were created: `ls wiremock/mappings/`
- Check WireMock logs for errors

**WireMock match failures:**
- View simulation logs: `cat wiremock/logs/wiremock-simulate.log`
- Check for exact URL/method/body matches
- Consider using `ignoreExtraElements: true`

**Import errors:**
- Run `poetry install`
- Verify you're in project directory

**Docker issues:**
- Ensure Docker Desktop is running
- Check port 8080 is available
- View container logs: `docker logs rebatedor-wiremock-record`

## API Reference Quick Sheet

### Request Building
```python
given()
.base_uri(url)              # Set base URL
.header(key, value)          # Add header
.content_type(type)          # Set Content-Type
.accept(type)                # Set Accept header
.query_param(key, value)     # Add query parameter
.query_params(dict)          # Add multiple params
.body(dict_or_string)        # Set request body
.when()                      # Transition to execution
.get(path)                   # HTTP GET
.post(path)                  # HTTP POST
.put(path)                   # HTTP PUT
.delete(path)                # HTTP DELETE
.patch(path)                 # HTTP PATCH
```

### Response Validation
```python
.then()
.status_code(code)           # Assert status code
.header(key, value)          # Assert header value
.header_exists(key)          # Check header exists
.content_type(type)          # Assert Content-Type
.body(key, value)            # Assert JSON field (supports dot notation)
.body_contains(key)          # Check key exists
.body_not_empty()            # Assert body not empty
.time_less_than(ms)          # Assert response time
.log()                       # Print response details
.extract()                   # Get Response object
.extract_json()              # Get JSON dict
```

## Project Philosophy

### Goals
1. **Simplicity**: Easy to use, minimal boilerplate
2. **Readability**: Tests should read like documentation
3. **Automation**: Reduce manual test writing
4. **Flexibility**: Support both automated and manual testing
5. **Efficiency**: Fast feedback with simulation mode

### Non-Goals
- Not a load testing tool (use Locust/JMeter instead)
- Not an API mocking framework (WireMock handles that)
- Not a contract testing tool (use Pact instead)

## Summary for AI Assistants

When working with this project:

1. **Main workflow**: Record → Generate → Test
2. **Key files**: `api_test_framework.py`, `test_generator.py`
3. **Docker modes**: recording vs simulation
4. **Test visibility**: Use `pytest -v -s` to see payloads
5. **Generated tests**: Located in `tests/` directory
6. **Mappings**: Located in `wiremock/mappings/`
7. **Response bodies**: Located in `wiremock/__files/`

**Common user requests:**
- "Start recording" → `docker-compose -f docker-compose-record.yml up -d`
- "Generate tests" → `python test_generator.py`
- "Run tests" → `poetry run pytest tests/ -v -s`
- "See payloads" → Use `-s` flag with pytest
- "Simulate API" → Use docker-compose-simulate.yml

**Important**: Always use `-s` flag to show request/response payloads during test execution.
