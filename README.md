# Rebatedor - RestAssured for Python

A Python testing framework inspired by Java's RestAssured, providing a fluent API for writing clean and readable API tests. **Perfect for Java engineers who want to write API tests in Python!**

Includes automatic test generation from WireMock recordings with complete request/response payload validation.

> **📚 Documentation:**
> - **[Testing Guide](TESTING_GUIDE.md)** - 50+ examples from basic to complex workflows with RestAssured comparisons
> - **[Quick Reference](QUICK_REFERENCE.md)** - Syntax cheat sheet for common patterns

## Features

- 🚀 **Fluent API** - RestAssured-style syntax for Python
- 🤖 **Auto-Generate Tests** - Create pytest tests from WireMock mappings
- 📦 **Request/Response Validation** - Automatic assertions for request and response payloads
- ✅ **Comprehensive Assertions** - Status codes, headers, JSON body, response time
- 📝 **Readable Tests** - Clean, self-documenting test code
- 🐳 **Docker Integration** - Works seamlessly with WireMock containers
- 🎯 **Pytest Compatible** - Full pytest integration with fixtures and parametrization
- 📊 **Payload Visibility** - See request/response bodies during test execution
- 📈 **Allure Reporting** - Beautiful HTML reports with request/response attachments

---

## Table of Contents

1. [Installation](#installation)
2. [Quick Start](#quick-start---complete-workflow)
3. [Architecture](#architecture)
4. [File Structure & Responsibilities](#file-structure--responsibilities)
5. [Complete Command Reference](#complete-command-reference)
6. [Manual Test Writing](#manual-test-writing)
7. [WireMock Workflows](#wiremock-workflows)
8. [Generated Test Examples](#generated-test-examples)
9. [Simulation Mode](#simulation-mode)
10. [Advanced Features](#advanced-features)
11. [Allure Reporting](#allure-reporting)
12. [Troubleshooting](#troubleshooting)

---

## Installation

### Prerequisites

- Python 3.8+
- Docker Desktop (for WireMock)
- Poetry (recommended) or pip

### Step 1: Install Poetry

```bash
# Windows (PowerShell)
pip install poetry

# Linux/macOS
curl -sSL https://install.python-poetry.org | python3 -
```

### Step 2: Install Project Dependencies

```bash
# Navigate to project directory
cd rebatedor

# Install dependencies
poetry install
```

### Alternative: Using pip

```bash
pip install requests pytest
```

---

## Quick Start - Complete Workflow

### Step 1: Start Recording Mode

```bash
# Start WireMock in recording mode
docker-compose -f docker-compose-record.yml up -d
```

**What happens:**
- WireMock starts on `http://localhost:8080`
- Acts as a proxy to `https://jsonplaceholder.typicode.com`
- Records all API calls automatically
- Saves logs to `./wiremock/logs/`

### Step 2: Make API Calls

```bash
# Example GET request
curl http://localhost:8080/users/1

# Example POST request
curl -X POST http://localhost:8080/posts \
  -H "Content-Type: application/json" \
  -d '{"title":"Test Post","body":"Testing API","userId":10}'
```

### Step 3: Stop Recording

```bash
# Stop WireMock container
docker-compose -f docker-compose-record.yml down
```

**What happens:**
- WireMock stops
- Mappings saved to `./wiremock/mappings/mapping-*.json`
- Response bodies saved to `./wiremock/__files/body-*.json`

### Step 4: Generate Tests

```bash
# Generate pytest tests from recordings
python test_generator.py \
  --mappings-dir ./wiremock/mappings \
  --output-dir ./tests \
  --base-url https://jsonplaceholder.typicode.com
```

**What happens:**
- Creates one test file per endpoint
- Includes request payload
- Includes response payload assertions
- Adds status code and content-type validations

### Step 5: Run Tests

```bash
# Run tests with verbose output
poetry run pytest tests/ -v

# Run tests and see request/response payloads
poetry run pytest tests/ -v -s

# Run specific test file
poetry run pytest tests/test_post_posts.py -v -s
```

**Output:**
```
Request Body:
{
    "title": "Test Post",
    "body": "Testing API",
    "userId": 10
}

Response Body:
{
    "title": "Test Post",
    "body": "Testing API",
    "userId": 10,
    "id": 101
}
PASSED
```

---

## Architecture

### System Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                    REBATEDOR - API TEST FRAMEWORK               │
└─────────────────────────────────────────────────────────────────┘

┌──────────────────┐      ┌──────────────────┐      ┌──────────────┐
│   1. RECORDING   │ ───> │  2. GENERATION   │ ───> │  3. TESTING  │
└──────────────────┘      └──────────────────┘      └──────────────┘
        │                          │                        │
        v                          v                        v
  WireMock Proxy            test_generator.py        pytest Runner
        │                          │                        │
        v                          v                        v
  Capture API Calls         Parse Mappings          Execute Tests
        │                          │                        │
        v                          v                        v
  Save Mappings            Generate Python          Validate APIs
        │                          │                        │
        v                          v                        v
 mappings/*.json          tests/*.py              Pass/Fail Results
 __files/*.json
```

### Component Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                     COMPONENT LAYERS                            │
├─────────────────────────────────────────────────────────────────┤
│  Layer 1: API Testing Framework (api_test_framework.py)        │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │  - ApiTest: Fluent request builder                       │  │
│  │  - ResponseValidator: Assertion engine                   │  │
│  │  - Method chaining: given() -> when() -> then()          │  │
│  └──────────────────────────────────────────────────────────┘  │
├─────────────────────────────────────────────────────────────────┤
│  Layer 2: Test Generator (test_generator.py)                   │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │  - WireMockTestGenerator: Parse mappings                 │  │
│  │  - Generate pytest files with assertions                 │  │
│  │  - Extract request/response payloads                     │  │
│  └──────────────────────────────────────────────────────────┘  │
├─────────────────────────────────────────────────────────────────┤
│  Layer 3: WireMock Integration (Docker)                        │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │  - docker-compose-record.yml: Proxy + Recording          │  │
│  │  - docker-compose-simulate.yml: Stub playback            │  │
│  └──────────────────────────────────────────────────────────┘  │
├─────────────────────────────────────────────────────────────────┤
│  Layer 4: Data Storage                                          │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │  - wiremock/mappings/: Request/response rules            │  │
│  │  - wiremock/__files/: Response bodies                    │  │
│  │  - wiremock/logs/: Execution logs                        │  │
│  │  - tests/: Generated pytest files                        │  │
│  └──────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
```

### Data Flow

```
User Action (cURL/Browser)
        │
        v
  WireMock Proxy (:8080)
        │
        ├─> Forward to Real API
        │   (https://jsonplaceholder.typicode.com)
        │
        ├─> Receive Response
        │
        ├─> Save Mapping File
        │   (mappings/mapping-*.json)
        │
        └─> Save Response Body
            (__files/body-*.json)

                │
                v
        test_generator.py
                │
                ├─> Read mapping files
                ├─> Read response bodies
                ├─> Extract request data
                ├─> Extract response data
                └─> Generate Python test
                    (tests/test_*.py)

                        │
                        v
                  pytest Runner
                        │
                        ├─> Execute test
                        ├─> Make real API call
                        ├─> Validate response
                        └─> Report results
```

---

## File Structure & Responsibilities

```
rebatedor/
├── api_test_framework.py           # Core testing framework
├── test_generator.py                # Test generation engine
├── pyproject.toml                   # Poetry dependencies
├── docker-compose-record.yml        # Recording mode config
├── docker-compose-simulate.yml      # Simulation mode config
├── record-then-generate.ps1         # PowerShell workflow script
├── test_api_examples.py             # Manual test examples
├── README.md                        # This file
├── tests/                           # Generated tests (auto-created)
│   ├── test_get_users_*.py
│   ├── test_post_posts.py
│   └── test_*.py
└── wiremock/
    ├── mappings/                    # Request/response mappings
    │   └── mapping-*.json
    ├── __files/                     # Response body files
    │   └── body-*.json
    └── logs/                        # WireMock logs
        ├── wiremock-record.log
        └── wiremock-simulate.log
```

### File Responsibilities

#### Core Framework Files

**`api_test_framework.py`** - RestAssured-style Testing Framework
- **Purpose**: Provides fluent API for writing API tests
- **Classes**:
  - `ApiTest`: Request builder with method chaining
  - `ResponseValidator`: Response assertion engine
- **Key Methods**:
  - `given()`: Start building request
  - `base_uri()`: Set base URL
  - `header()`, `content_type()`: Add headers
  - `body()`: Set request payload
  - `when()`: Transition to execution
  - `get()`, `post()`, `put()`, `delete()`, `patch()`: HTTP methods
  - `then()`: Start validations
  - `status_code()`: Assert status
  - `body()`: Assert JSON fields
  - `extract()`: Get response object
- **Dependencies**: `requests` library
- **Used By**: All test files (manual and generated)

**`test_generator.py`** - Automatic Test Generator
- **Purpose**: Generate pytest tests from WireMock mappings
- **Classes**:
  - `WireMockTestGenerator`: Main generator class
- **Key Methods**:
  - `generate_all_tests()`: Process all mappings
  - `_generate_single_test_file()`: Create one test file
  - `_generate_test_body()`: Build test code
  - `_generate_test_name()`: Create test function name
- **Features**:
  - Reads `mappings/*.json` files
  - Reads `__files/*.json` response bodies
  - Generates one `.py` file per endpoint
  - Includes request payload in test
  - Includes response payload assertions
  - Adds print statements for debugging
- **Command Line**:
  ```bash
  python test_generator.py \
    --mappings-dir ./wiremock/mappings \
    --output-dir ./tests \
    --base-url https://api.example.com
  ```

**`pyproject.toml`** - Poetry Configuration
- **Purpose**: Defines project dependencies and scripts
- **Dependencies**:
  - `requests`: HTTP client library
  - `pytest`: Testing framework
- **Scripts**:
  - `generate-tests`: Run test generator
- **Configuration**:
  ```toml
  [tool.poetry]
  name = "api-test-framework"
  version = "0.1.0"

  [tool.poetry.dependencies]
  python = "^3.8"
  requests = "^2.31.0"

  [tool.poetry.group.dev.dependencies]
  pytest = "^7.4.0"

  [tool.poetry.scripts]
  generate-tests = "test_generator:main"
  ```

#### Docker Configuration Files

**`docker-compose-record.yml`** - Recording Mode
- **Purpose**: Run WireMock as recording proxy
- **Configuration**:
  - Image: `wiremock/wiremock:latest`
  - Port: `8080:8080`
  - Volumes:
    - `./wiremock/mappings:/home/wiremock/mappings`
    - `./wiremock/__files:/home/wiremock/__files`
    - `./wiremock/logs:/var/log/wiremock`
  - Flags:
    - `--record-mappings`: Save API calls as mappings
    - `--proxy-all=https://jsonplaceholder.typicode.com`: Proxy target
    - `--verbose`: Detailed logging
    - `--enable-browser-proxying`: Support browser requests
- **Command**: `docker-compose -f docker-compose-record.yml up -d`
- **Behavior**:
  - Acts as transparent proxy
  - Forwards all requests to real API
  - Records request/response pairs
  - Saves mappings and response bodies
  - Logs to `wiremock/logs/wiremock-record.log`

**`docker-compose-simulate.yml`** - Simulation Mode
- **Purpose**: Run WireMock as stub server (no real API calls)
- **Configuration**:
  - Image: `wiremock/wiremock:latest`
  - Port: `8080:8080`
  - Volumes: Same as recording mode
  - Flags:
    - `--verbose`: Detailed logging
    - `--global-response-templating`: Dynamic responses
    - NO `--record-mappings`: Read-only mode
    - NO `--proxy-all`: Use stubs only
- **Command**: `docker-compose -f docker-compose-simulate.yml up -d`
- **Behavior**:
  - Returns recorded responses from mappings
  - No internet connection needed
  - Fast (no network latency)
  - Consistent test data
  - Logs to `wiremock/logs/wiremock-simulate.log`

#### WireMock Data Files

**`wiremock/mappings/mapping-*.json`** - Request/Response Rules
- **Purpose**: Define how WireMock matches requests and returns responses
- **Structure**:
  ```json
  {
    "id": "unique-id",
    "request": {
      "url": "/posts",
      "method": "POST",
      "bodyPatterns": [{
        "equalToJson": "{\"title\":\"Test\",\"body\":\"Content\",\"userId\":10}"
      }]
    },
    "response": {
      "status": 201,
      "bodyFileName": "body-posts-xyz.json",
      "headers": {
        "Content-Type": "application/json"
      }
    }
  }
  ```
- **Created By**: WireMock during recording
- **Used By**:
  - WireMock simulation mode (match incoming requests)
  - test_generator.py (generate tests)

**`wiremock/__files/body-*.json`** - Response Bodies
- **Purpose**: Store actual response payloads
- **Example**: `body-posts-xyz.json`
  ```json
  {
    "title": "Test",
    "body": "Content",
    "userId": 10,
    "id": 101
  }
  ```
- **Created By**: WireMock during recording
- **Referenced By**: Mapping files via `bodyFileName`
- **Used By**:
  - WireMock (return response)
  - test_generator.py (create assertions)

**`wiremock/logs/`** - Execution Logs
- **Files**:
  - `wiremock-record.log`: Recording mode logs
  - `wiremock-simulate.log`: Simulation mode logs
- **Contains**:
  - Request details (URL, method, headers, body)
  - Matching results
  - Response details
  - Errors and warnings
- **Used For**: Debugging match failures

#### Generated Test Files

**`tests/test_*.py`** - Generated Pytest Files
- **Naming Convention**: `test_{method}_{endpoint}.py`
  - `test_get_users_1.py` - GET /users/1
  - `test_post_posts.py` - POST /posts
  - `test_put_posts_1.py` - PUT /posts/1
- **Structure**:
  ```python
  import json
  import pytest
  from api_test_framework import given

  BASE_URL = "https://jsonplaceholder.typicode.com"

  def test_post_posts():
      response = (
          given()
          .base_uri(BASE_URL)
          .content_type("application/json")
          .body({"title": "Test", "body": "Content", "userId": 10})
          .when()
          .post("/posts")
          .then()
          .status_code(201)
          .content_type("application/json")
          .body_not_empty()
          .extract()
      )

      # Request payload
      print("\nRequest Body:")
      print(json.dumps(...))

      # Assert response payload
      response_json = response.json()
      print("\nResponse Body:")
      print(json.dumps(response_json, indent=4))

      assert response_json["title"] == "Test"
      assert response_json["body"] == "Content"
      assert response_json["userId"] == 10
      assert response_json["id"] == 101
      assert response.status_code == 201
  ```
- **Created By**: `test_generator.py`
- **Can Be Modified**: Yes, customize assertions and add more tests

---

## Complete Command Reference

### Installation Commands

```bash
# Install Poetry
pip install poetry

# Install project dependencies
poetry install

# Alternative: Install with pip
pip install requests pytest
```

### Recording Mode Commands

```bash
# Start WireMock in recording mode
docker-compose -f docker-compose-record.yml up -d

# Check if WireMock is running
docker ps

# View WireMock logs
docker logs rebatedor-wiremock-record

# Stop recording
docker-compose -f docker-compose-record.yml down

# Clean up recordings before new session
rm -rf wiremock/mappings/* wiremock/__files/* tests/*
```

### Making API Calls (during recording)

```bash
# GET request
curl http://localhost:8080/users/1

# GET with query parameters
curl "http://localhost:8080/posts?userId=1&_limit=5"

# POST request
curl -X POST http://localhost:8080/posts \
  -H "Content-Type: application/json" \
  -d '{"title":"My Post","body":"Post content","userId":10}'

# PUT request
curl -X PUT http://localhost:8080/posts/1 \
  -H "Content-Type: application/json" \
  -d '{"id":1,"title":"Updated","body":"Updated content","userId":10}'

# DELETE request
curl -X DELETE http://localhost:8080/posts/1

# PATCH request
curl -X PATCH http://localhost:8080/posts/1 \
  -H "Content-Type: application/json" \
  -d '{"title":"Patched Title"}'
```

### Test Generation Commands

```bash
# Generate tests with default settings
python test_generator.py

# Generate tests with custom paths
python test_generator.py \
  --mappings-dir ./wiremock/mappings \
  --output-dir ./tests \
  --base-url https://jsonplaceholder.typicode.com

# Generate tests for different environment
python test_generator.py \
  --mappings-dir ./wiremock/mappings \
  --output-dir ./tests \
  --base-url https://api.mycompany.com

# Using Poetry script
poetry run generate-tests \
  --mappings-dir ./wiremock/mappings \
  --output-dir ./tests
```

### Test Execution Commands

```bash
# Run all tests
poetry run pytest tests/ -v

# Run all tests and see request/response payloads
poetry run pytest tests/ -v -s

# Run specific test file
poetry run pytest tests/test_post_posts.py -v -s

# Run very verbose
poetry run pytest tests/ -vv -s

# Run and stop on first failure
poetry run pytest tests/ -v -s -x

# Run with coverage
poetry run pytest tests/ -v --cov

# Run tests matching pattern
poetry run pytest tests/ -k "post" -v -s

# Run specific test function
poetry run pytest tests/test_post_posts.py::test_post_posts -v -s

# Alternative: Without poetry
python -m pytest tests/ -v -s
```

### Simulation Mode Commands

```bash
# Start WireMock in simulation mode
docker-compose -f docker-compose-simulate.yml up -d

# Run tests against simulation
poetry run pytest tests/ -v -s

# View simulation logs
cat wiremock/logs/wiremock-simulate.log

# Check for matching issues
docker logs rebatedor-wiremock-simulate

# Stop simulation
docker-compose -f docker-compose-simulate.yml down
```

### Debugging Commands

```bash
# List recorded mappings
ls -la wiremock/mappings/

# View mapping file
cat wiremock/mappings/mapping-posts-xyz.json

# List response bodies
ls -la wiremock/__files/

# View response body
cat wiremock/__files/body-posts-xyz.json

# View recording logs
cat wiremock/logs/wiremock-record.log

# View simulation logs
cat wiremock/logs/wiremock-simulate.log

# Check generated tests
ls -la tests/
cat tests/test_post_posts.py
```

### Cleanup Commands

```bash
# Clean all recordings and tests
rm -rf wiremock/mappings/* wiremock/__files/* tests/*

# Clean only tests
rm -rf tests/*

# Clean only WireMock data
rm -rf wiremock/mappings/* wiremock/__files/*

# Clean logs
rm -rf wiremock/logs/*
```

### Docker Management Commands

```bash
# View running containers
docker ps

# View all containers (including stopped)
docker ps -a

# Stop all WireMock containers
docker stop rebatedor-wiremock-record rebatedor-wiremock-simulate

# Remove containers
docker rm rebatedor-wiremock-record rebatedor-wiremock-simulate

# View container logs
docker logs rebatedor-wiremock-record
docker logs rebatedor-wiremock-simulate

# Follow logs in real-time
docker logs -f rebatedor-wiremock-record
```

---

## Manual Test Writing

You can write tests manually using the RestAssured-style API.

> **📚 For comprehensive testing examples, see [TESTING_GUIDE.md](TESTING_GUIDE.md)**
>
> The Testing Guide includes:
> - Complete API testing examples (GET, POST, PUT, PATCH, DELETE)
> - Authentication & Authorization patterns
> - Request body patterns (JSON, nested objects, arrays)
> - Response validation techniques
> - Headers and query parameters
> - Error handling tests (400, 401, 403, 404, 409, 422, 429, 500)
> - Complete CRUD workflows
> - Real-world scenarios (e-commerce, user registration, search)
> - Best practices with fixtures, parametrization, and helpers
> - Direct comparison with Java RestAssured

### Quick Examples

### Example 1: Simple GET Request

```python
from api_test_framework import given

def test_get_user():
    (
        given()
        .base_uri("https://jsonplaceholder.typicode.com")
        .when()
        .get("/users/1")
        .then()
        .status_code(200)
        .body("name", "Leanne Graham")
        .body("email", "Sincere@april.biz")
    )
```

### Example 2: POST with Body

```python
def test_create_post():
    (
        given()
        .base_uri("https://jsonplaceholder.typicode.com")
        .content_type("application/json")
        .body({
            "title": "New Post",
            "body": "This is my post content",
            "userId": 1
        })
        .when()
        .post("/posts")
        .then()
        .status_code(201)
        .body("title", "New Post")
        .body_not_empty()
    )
```

### Example 3: Extract and Validate

```python
def test_extract_response():
    response = (
        given()
        .base_uri("https://jsonplaceholder.typicode.com")
        .when()
        .get("/posts/1")
        .then()
        .status_code(200)
        .extract()
    )

    # Custom assertions
    json_data = response.json()
    assert json_data["id"] == 1
    assert len(json_data["title"]) > 0
```

### Example 4: Authentication with Bearer Token

```python
def test_with_authentication():
    token = "your-access-token"

    (
        given()
        .base_uri("https://api.example.com")
        .header("Authorization", f"Bearer {token}")
        .when()
        .get("/protected/profile")
        .then()
        .status_code(200)
        .body_not_empty()
    )
```

**👉 See [TESTING_GUIDE.md](TESTING_GUIDE.md) for 50+ more examples and complete workflows!**

---

## WireMock Workflows

### Complete Recording Workflow

```bash
# 1. Clean previous recordings
rm -rf wiremock/mappings/* wiremock/__files/* tests/*

# 2. Start recording mode
docker-compose -f docker-compose-record.yml up -d

# 3. Make API calls
curl http://localhost:8080/users/1
curl -X POST http://localhost:8080/posts \
  -H "Content-Type: application/json" \
  -d '{"title":"Test","body":"Content","userId":10}'

# 4. Stop recording
docker-compose -f docker-compose-record.yml down

# 5. Generate tests
python test_generator.py \
  --mappings-dir ./wiremock/mappings \
  --output-dir ./tests \
  --base-url https://jsonplaceholder.typicode.com

# 6. Run tests against real API
poetry run pytest tests/ -v -s
```

### Recording Workflow with Custom Headers

WireMock doesn't record request headers by default. Use the header injection script to add them:

```bash
# 1. Clean previous recordings
rm -rf wiremock/mappings/* wiremock/__files/* tests/*

# 2. Start recording mode
docker-compose -f docker-compose-record.yml up -d

# 3. Make API calls (headers won't be recorded yet)
curl -X POST http://localhost:8080/posts \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer my-token" \
  -H "X-API-Key: key-123" \
  -d '{"title":"Test","body":"Content","userId":10}'

# 4. Stop recording
docker-compose -f docker-compose-record.yml down

# 5. Add headers to mappings
python add_headers_to_mappings.py \
  --mappings-dir ./wiremock/mappings \
  --header "Authorization:Bearer my-token" \
  --header "X-API-Key:key-123"

# 6. Generate tests (now includes headers!)
python test_generator.py \
  --mappings-dir ./wiremock/mappings \
  --output-dir ./tests \
  --base-url https://jsonplaceholder.typicode.com

# 7. Run tests
poetry run pytest tests/ -v -s
```

### Interactive Header Injection

```bash
# Use interactive mode for easier header input
python add_headers_to_mappings.py \
  --mappings-dir ./wiremock/mappings \
  --interactive
```

**Interactive mode will:**
1. Show all mapping files with their details
2. Prompt you to enter headers one by one
3. Confirm before applying changes
4. Add headers to all mappings

### Header Injection Script Options

```bash
# Add single header
python add_headers_to_mappings.py \
  --mappings-dir ./wiremock/mappings \
  --header "Authorization:Bearer token123"

# Add multiple headers
python add_headers_to_mappings.py \
  --mappings-dir ./wiremock/mappings \
  --header "Authorization:Bearer token" \
  --header "X-API-Key:api-key-456" \
  --header "X-Custom-Header:value"

# Interactive mode
python add_headers_to_mappings.py \
  --mappings-dir ./wiremock/mappings \
  --interactive
```

### Simulation Workflow

```bash
# 1. Start simulation mode (after recording)
docker-compose -f docker-compose-simulate.yml up -d

# 2. Run tests against WireMock (no internet needed)
poetry run pytest tests/ -v -s

# 3. Stop simulation
docker-compose -f docker-compose-simulate.yml down
```

---

## Generated Test Examples

### Test with Custom Headers

```python
"""
Auto-generated test from WireMock mapping
"""

import json
import pytest
from api_test_framework import given


BASE_URL = "https://api.example.com"


def test_post_posts():
    response = (
        given()
        .base_uri(BASE_URL)
        .header("Authorization", "Bearer my-token")  # Custom header
        .header("X-API-Key", "key-123")              # Custom header
        .content_type("application/json")
        .body({"title": "Test", "body": "Content", "userId": 10})
        .when()
        .post("/posts")
        .then()
        .status_code(201)
        .body_not_empty()
        .extract()
    )

    # Assert response payload
    response_json = response.json()
    assert response_json["title"] == "Test"
    assert response.status_code == 201
```

---

## Generated Test Examples

### GET Request Test

```python
"""
Auto-generated test from WireMock mapping
Mapping: mapping-users-1-abc123.json
Method: GET /users/1
Expected Status: 200
"""

import json
import pytest
from api_test_framework import given


BASE_URL = "https://jsonplaceholder.typicode.com"


def test_get_users_1():
    """
    Test: GET /users/1
    Expected Status: 200
    """
    response = (
        given()
        .base_uri(BASE_URL)
        .when()
        .get("/users/1")
        .then()
        .status_code(200)
        .content_type("application/json")
        .body_not_empty()
        .extract()
    )

    # Assert response payload
    response_json = response.json()
    print("\nResponse Body:")
    print(json.dumps(response_json, indent=4))

    assert response_json["id"] == 1
    assert response_json["name"] == "Leanne Graham"
    assert response.status_code == 200
```

### POST Request Test

```python
"""
Auto-generated test from WireMock mapping
Mapping: mapping-posts-xyz789.json
Method: POST /posts
Expected Status: 201
"""

import json
import pytest
from api_test_framework import given


BASE_URL = "https://jsonplaceholder.typicode.com"


def test_post_posts():
    """
    Test: POST /posts
    Expected Status: 201
    """
    response = (
        given()
        .base_uri(BASE_URL)
        .content_type("application/json")
        .body({
            "title": "Testing POST Method",
            "body": "This is a complete workflow test",
            "userId": 10
        })
        .when()
        .post("/posts")
        .then()
        .status_code(201)
        .content_type("application/json")
        .body_not_empty()
        .extract()
    )

    # Request payload
    print("\nRequest Body:")
    print(json.dumps({
        "title": "Testing POST Method",
        "body": "This is a complete workflow test",
        "userId": 10
    }, indent=4))

    # Assert response payload
    response_json = response.json()
    print("\nResponse Body:")
    print(json.dumps(response_json, indent=4))

    assert response_json["title"] == "Testing POST Method"
    assert response_json["body"] == "This is a complete workflow test"
    assert response_json["userId"] == 10
    assert response_json["id"] == 101
    assert response.status_code == 201
```

---

## Simulation Mode

### What is Simulation Mode?

Simulation mode replays recorded responses without making real API calls. Benefits:

- **Fast**: No network latency
- **Offline**: Works without internet
- **Consistent**: Same responses every time
- **No Rate Limits**: Test as much as you want
- **Deterministic**: Predictable test data

### How to Use

```bash
# 1. Record API calls first (see Recording Workflow above)

# 2. Start simulation mode
docker-compose -f docker-compose-simulate.yml up -d

# 3. Run tests
poetry run pytest tests/ -v -s

# 4. Stop simulation
docker-compose -f docker-compose-simulate.yml down
```

### Differences: Record vs Simulate

| Feature | Recording Mode | Simulation Mode |
|---------|---------------|----------------|
| Internet | Required | Not required |
| API Calls | Forwards to real API | Uses stubs only |
| Response | From real API | From recordings |
| Speed | Network latency | Instant |
| Mappings | Created | Read-only |
| Logs | `wiremock-record.log` | `wiremock-simulate.log` |

---

## Advanced Features

### See Request/Response Payloads

```bash
# Use -s flag to see print statements
poetry run pytest tests/ -v -s
```

Output:
```
Request Body:
{
    "title": "Testing POST Method",
    "body": "This is a complete workflow test",
    "userId": 10
}

Response Body:
{
    "title": "Testing POST Method",
    "body": "This is a complete workflow test",
    "userId": 10,
    "id": 101
}
PASSED
```

### Parametrized Tests

```python
import pytest

@pytest.mark.parametrize("user_id", [1, 2, 3, 4, 5])
def test_get_users_parametrized(user_id):
    (
        given()
        .base_uri("https://jsonplaceholder.typicode.com")
        .when()
        .get(f"/users/{user_id}")
        .then()
        .status_code(200)
        .body("id", user_id)
    )
```

### Custom Assertions

```python
def test_custom_validation():
    response = (
        given()
        .base_uri("https://jsonplaceholder.typicode.com")
        .when()
        .get("/posts/1")
        .then()
        .status_code(200)
        .extract_json()
    )

    # Custom validation logic
    assert len(response["title"]) > 5
    assert response["userId"] in [1, 2, 3]
    assert "body" in response
```

### Performance Testing

```python
def test_response_time():
    (
        given()
        .base_uri("https://jsonplaceholder.typicode.com")
        .when()
        .get("/posts")
        .then()
        .time_less_than(1000)  # Must respond under 1 second
    )
```

---

## Allure Reporting

### What is Allure?

Allure is a powerful test reporting framework that generates beautiful, detailed HTML reports with:
- Test execution history and trends
- Step-by-step test execution with screenshots
- Request/response attachments (headers, bodies, status codes)
- Test categorization by features and stories
- Test severity levels and descriptions
- Execution time metrics

### Prerequisites

Install the Allure pytest plugin:

```bash
# Using Poetry (recommended)
poetry add --group dev allure-pytest

# Or using pip
pip install allure-pytest
```

**Note**: You don't need to install Java or Allure CLI - we provide a simple HTML report generator that works with just Python!

### Running Tests with Allure

```bash
# Run tests and generate Allure results
poetry run pytest tests/ -v -s --alluredir=allure-results

# Alternative: Without Poetry
python -m pytest tests/ -v -s --alluredir=allure-results
```

**What happens:**
- Tests execute normally
- Allure creates `allure-results/` directory
- Test results saved as JSON files
- Request headers, bodies, and responses saved as attachments

### Generated Test Features

All generated tests automatically include rich Allure annotations:

#### Decorators

```python
@allure.feature("API Testing")
@allure.story("POST /posts")
@allure.title("Test POST request to /posts")
@allure.description("Verify POST request to /posts returns status 201")
@allure.severity(allure.severity_level.NORMAL)
def test_post_posts():
    # Test implementation
```

#### Allure Steps with Attachments

**Request Headers** (JSON):
```python
with allure.step("Request Headers"):
    headers_dict = {
        "Authorization": "Bearer test-token-xyz",
        "X-API-Key": "api-key-12345",
        "X-Client-ID": "client-abc"
    }
    allure.attach(json.dumps(headers_dict, indent=2),
                  "Request Headers",
                  allure.attachment_type.JSON)
```

**Request Body** (JSON) - for POST/PUT requests:
```python
with allure.step("Request Body"):
    allure.attach(json.dumps(request_data, indent=2),
                  "Request Payload",
                  allure.attachment_type.JSON)
```

**Response Body** (JSON):
```python
with allure.step("Response Body"):
    allure.attach(json.dumps(response_json, indent=2),
                  "Response Payload",
                  allure.attachment_type.JSON)
```

**Response Status** (Text):
```python
with allure.step("Response Status"):
    allure.attach(str(response.status_code),
                  "Status Code",
                  allure.attachment_type.TEXT)
```

### Viewing Allure Reports

#### Option 1: Simple HTML Report (No Java Required!)

We provide a simple HTML report generator that works with just Python:

```bash
# Generate HTML report from Allure results
python generate_simple_report.py

# Report automatically opens in your browser
```

**Features:**
- Beautiful gradient design
- Test statistics (passed/failed/skipped)
- Total duration
- Test details with status badges
- No Java or Allure CLI required
- Works on Windows, Linux, macOS

**Example Output:**
```
Test Report - Rebatedor API Test Framework
==========================================
Total Tests: 3
Passed: 3
Failed: 0
Skipped: 0
Duration: 0.45s

✓ Test GET request to /users/1 - PASSED (0.076s)
✓ Test POST request to /posts - PASSED (0.201s)
✓ Test PUT request to /posts/1 - PASSED (0.176s)
```

#### Option 2: Full Allure Report (Requires Java)

If you want the full Allure experience with interactive features:

**Install Allure CLI:**

```bash
# Windows - Using Scoop
scoop install allure

# Windows - Using Chocolatey
choco install allure

# macOS
brew install allure

# Linux
wget https://github.com/allure-framework/allure2/releases/download/2.25.0/allure-2.25.0.tgz
tar -zxvf allure-2.25.0.tgz
export PATH=$PATH:$PWD/allure-2.25.0/bin
```

**Generate and View Report:**

```bash
# Generate HTML report from Allure results
allure generate allure-results --clean -o allure-report

# Open report in browser
allure open allure-report

# Or combine both commands
allure serve allure-results
```

**Full Allure Report Features:**
- Interactive test execution timeline
- Test retry history
- Trend charts over multiple runs
- Test categorization by features/stories
- Click to view request/response attachments
- Test duration graphs
- Failed test screenshots (if configured)

### Complete Workflow with Allure

```bash
# 1. Clean previous data
rm -rf wiremock/mappings/* wiremock/__files/* tests/* allure-results/*

# 2. Start WireMock recording
docker-compose -f docker-compose-record.yml up -d

# 3. Make API calls
curl http://localhost:8080/users/1
curl -X POST http://localhost:8080/posts \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer test-token-xyz" \
  -H "X-API-Key: api-key-12345" \
  -H "X-Client-ID: client-abc" \
  -d '{"title":"API Testing Report","body":"Creating test suite","userId":25}'

curl -X PUT http://localhost:8080/posts/1 \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer test-token-xyz" \
  -H "X-API-Key: api-key-12345" \
  -H "X-Client-ID: client-abc" \
  -d '{"id":1,"title":"Updated Report","body":"Test completed","userId":30}'

# 4. Stop recording
docker-compose -f docker-compose-record.yml down

# 5. Add custom headers to mappings (if needed)
python add_headers_to_mappings.py \
  --mappings-dir ./wiremock/mappings \
  --header "Authorization:Bearer test-token-xyz" \
  --header "X-API-Key:api-key-12345" \
  --header "X-Client-ID:client-abc"

# 6. Generate tests with Allure annotations
python test_generator.py \
  --mappings-dir ./wiremock/mappings \
  --output-dir ./tests \
  --base-url https://jsonplaceholder.typicode.com

# 7. Run tests with Allure
poetry run pytest tests/ -v -s --alluredir=allure-results

# 8. View simple HTML report
python generate_simple_report.py

# 9. Or view full Allure report (if Java installed)
allure serve allure-results
```

### Allure Results Structure

After running tests, the `allure-results/` directory contains:

```
allure-results/
├── <uuid>-result.json           # Test result metadata
├── <uuid>-attachment.json       # Request headers
├── <uuid>-attachment.json       # Request body
├── <uuid>-attachment.json       # Response body
├── <uuid>-attachment.txt        # Status code
└── ...                          # More test results
```

**Example Result JSON:**
```json
{
  "uuid": "c877864e-9d51-4283-ba9e-7b35cdc256ca",
  "fullName": "tests.test_get_users_1#test_get_users_1",
  "labels": [
    {"name": "feature", "value": "API Testing"},
    {"name": "story", "value": "GET /users/1"},
    {"name": "severity", "value": "normal"}
  ],
  "status": "passed",
  "steps": [
    {
      "name": "Request Headers",
      "status": "passed",
      "attachments": [{
        "name": "Request Headers",
        "type": "application/json"
      }]
    },
    {
      "name": "Response Body",
      "status": "passed",
      "attachments": [{
        "name": "Response Payload",
        "type": "application/json"
      }]
    }
  ]
}
```

**Example Attachment:**
```json
{
  "Authorization": "Bearer test-token-xyz",
  "X-API-Key": "api-key-12345",
  "X-Client-ID": "client-abc"
}
```

### Customizing Allure Annotations

You can manually edit generated tests to customize Allure annotations:

**Change Severity:**
```python
@allure.severity(allure.severity_level.CRITICAL)  # or BLOCKER, NORMAL, MINOR, TRIVIAL
```

**Add More Steps:**
```python
with allure.step("Validate user data"):
    assert response_json["id"] > 0
    assert "@" in response_json["email"]
```

**Add Custom Attachments:**
```python
with allure.step("Environment Info"):
    allure.attach(f"Base URL: {BASE_URL}", "Environment", allure.attachment_type.TEXT)
```

**Categorize Tests:**
```python
@allure.feature("User Management")
@allure.story("Create User")
@allure.tag("smoke", "regression")
@allure.link("https://jira.example.com/TEST-123")
@allure.issue("BUG-456")
```

### Writing Manual Tests with Allure

When writing manual tests, include Allure decorators:

```python
import allure
from api_test_framework import given

@allure.feature("Authentication")
@allure.story("User Login")
@allure.title("Test successful login with valid credentials")
@allure.description("Verify that user can login with correct username and password")
@allure.severity(allure.severity_level.CRITICAL)
def test_login_success():
    with allure.step("Send login request"):
        response = (
            given()
            .base_uri("https://api.example.com")
            .content_type("application/json")
            .body({"username": "testuser", "password": "secret123"})
            .when()
            .post("/auth/login")
            .then()
            .status_code(200)
            .extract()
        )

    with allure.step("Verify response contains token"):
        response_json = response.json()
        assert "token" in response_json
        assert len(response_json["token"]) > 0

        allure.attach(
            json.dumps(response_json, indent=2),
            "Login Response",
            allure.attachment_type.JSON
        )
```

### CI/CD Integration with Allure

**GitHub Actions Example:**

```yaml
name: API Tests with Allure

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest

    steps:
      - uses: actions/checkout@v3

      - name: Set up Python
        uses: actions/setup-python@v4
        with:
          python-version: '3.10'

      - name: Install Poetry
        run: pip install poetry

      - name: Install dependencies
        run: poetry install

      - name: Run tests with Allure
        run: poetry run pytest tests/ -v --alluredir=allure-results

      - name: Generate simple HTML report
        if: always()
        run: python generate_simple_report.py

      - name: Upload Allure results
        if: always()
        uses: actions/upload-artifact@v3
        with:
          name: allure-results
          path: allure-results/

      - name: Upload HTML report
        if: always()
        uses: actions/upload-artifact@v3
        with:
          name: test-report
          path: test-report.html

      - name: Publish Allure Report (optional)
        if: always()
        uses: simple-elf/allure-report-action@master
        with:
          allure_results: allure-results
          allure_history: allure-history
```

### Allure Best Practices

1. **Always Use Descriptive Titles**: Make test titles clear and actionable
   ```python
   @allure.title("Test user creation with all required fields")
   ```

2. **Group Related Tests**: Use features and stories consistently
   ```python
   @allure.feature("User Management")
   @allure.story("Create User")
   ```

3. **Set Appropriate Severity**: Help prioritize test failures
   - `BLOCKER`: Tests that block entire feature
   - `CRITICAL`: Core functionality tests
   - `NORMAL`: Standard feature tests (default)
   - `MINOR`: Edge cases
   - `TRIVIAL`: UI/cosmetic tests

4. **Add Context with Attachments**: Include request/response data
   ```python
   allure.attach(request_data, "API Request", allure.attachment_type.JSON)
   ```

5. **Use Steps for Clarity**: Break complex tests into logical steps
   ```python
   with allure.step("Step 1: Create user"):
       # creation code
   with allure.step("Step 2: Verify user exists"):
       # verification code
   ```

### Troubleshooting Allure

**Problem**: `allure-results/` directory is empty after test run

**Solution**:
- Make sure you used `--alluredir=allure-results` flag
- Check that tests actually ran: `poetry run pytest tests/ -v`
- Verify allure-pytest is installed: `poetry show allure-pytest`

**Problem**: "No module named 'allure'" error

**Solution**:
```bash
poetry add --group dev allure-pytest
poetry install
```

**Problem**: Simple HTML report shows no tests

**Solution**:
- Make sure `allure-results/` contains JSON files
- Check that tests passed: `poetry run pytest tests/ -v`
- Verify path in script: `python generate_simple_report.py`

**Problem**: Attachments not showing in report

**Solution**:
- Verify `allure.attach()` is being called
- Check attachment types match content: `JSON` for JSON data, `TEXT` for strings
- Ensure `allure-results/` contains `*-attachment.*` files

---

## Troubleshooting

### Tests Not Generated

**Problem**: No test files created after running `test_generator.py`

**Check**:
```bash
# Are mappings created?
ls -la wiremock/mappings/

# Are response bodies saved?
ls -la wiremock/__files/

# Check logs
cat wiremock/logs/wiremock-record.log
```

**Solution**:
- Make sure WireMock was in recording mode
- Verify API calls went through localhost:8080
- Check that docker-compose-record.yml has `--record-mappings`

### WireMock Match Failures in Simulation

**Problem**: Tests fail in simulation mode but work in recording

**Debug**:
```bash
# Check simulation logs
cat wiremock/logs/wiremock-simulate.log

# Look for matching errors
docker logs rebatedor-wiremock-simulate
```

**Common Issues**:
- Request body doesn't match exactly
- URL path differences
- Method mismatch (GET vs POST)
- Missing headers

**Solution**:
- Edit mapping files to be less strict
- Use `ignoreExtraElements: true` in bodyPatterns
- Check URL paths match exactly

### Import Errors

**Problem**: `ModuleNotFoundError: No module named 'api_test_framework'`

**Solution**:
```bash
# Install dependencies
poetry install

# Or with pip
pip install requests pytest

# Make sure you're in correct directory
cd rebatedor
```

### Docker Issues

**Problem**: `Cannot connect to Docker daemon`

**Solution**:
- Start Docker Desktop
- Wait for Docker to fully initialize
- Try command again

**Problem**: Port 8080 already in use

**Solution**:
```bash
# Find process using port 8080
netstat -ano | findstr :8080  # Windows
lsof -i :8080  # Linux/Mac

# Stop that process or change port in docker-compose
```

---

## CI/CD Integration

### GitHub Actions Example

```yaml
name: API Tests

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest

    steps:
      - uses: actions/checkout@v3

      - name: Set up Python
        uses: actions/setup-python@v4
        with:
          python-version: '3.10'

      - name: Install Poetry
        run: pip install poetry

      - name: Install dependencies
        run: poetry install

      - name: Run tests
        run: poetry run pytest tests/ -v

      - name: Upload test results
        if: always()
        uses: actions/upload-artifact@v3
        with:
          name: pytest-results
          path: pytest-results.xml
```

---

## Summary

### Key Capabilities

✅ **3-Step Workflow**: Record → Generate → Test
✅ **RestAssured Syntax**: Familiar Java-like fluent API
✅ **Auto-Generate Tests**: From WireMock recordings
✅ **Request/Response Validation**: Automatic payload assertions
✅ **Payload Visibility**: See data during test execution with `-s` flag
✅ **Allure Reporting**: Beautiful HTML reports with headers, request/response attachments
✅ **Separate Test Files**: One file per endpoint
✅ **Fully Customizable**: Edit generated tests
✅ **WireMock Integration**: Record and simulate modes
✅ **Offline Testing**: Simulation mode works without internet
✅ **CI/CD Ready**: Works in pipelines

### Quick Reference

```bash
# Complete workflow
docker-compose -f docker-compose-record.yml up -d
curl -X POST http://localhost:8080/posts -H "Content-Type: application/json" -d '{"title":"Test"}'
docker-compose -f docker-compose-record.yml down
python test_generator.py --mappings-dir ./wiremock/mappings --output-dir ./tests
poetry run pytest tests/ -v -s

# See request/response payloads
poetry run pytest tests/ -v -s

# Generate Allure reports
poetry run pytest tests/ -v -s --alluredir=allure-results
python generate_simple_report.py
```

---

## License

MIT License

---

## Documentation

- **[README.md](README.md)** - Main documentation with setup, commands, and workflow
- **[TESTING_GUIDE.md](TESTING_GUIDE.md)** - Comprehensive testing guide with 50+ examples
- **[QUICK_REFERENCE.md](QUICK_REFERENCE.md)** - Quick reference card for common patterns
- **[CLAUDE.md](CLAUDE.md)** - Technical context for AI assistants

## Contributing

Contributions welcome! Areas for enhancement:
- OAuth/JWT authentication helpers
- GraphQL support
- File upload support
- Additional assertions
- Custom matchers

See [TESTING_GUIDE.md](TESTING_GUIDE.md) for examples of the current API patterns.
