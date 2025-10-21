# Rebatedor - Quick Reference Card

## Basic Syntax

```python
from api_test_framework import given

(
    given()
    .base_uri("https://api.example.com")
    # Request setup
    .when()
    # HTTP method
    .then()
    # Assertions
)
```

---

## Request Building

### Base Configuration
```python
.base_uri("https://api.example.com")  # Set base URL
```

### Headers
```python
.header("Authorization", "Bearer token123")     # Single header
.header("X-API-Key", "key-12345")
.content_type("application/json")               # Content-Type header
.accept("application/json")                      # Accept header
```

### Request Body
```python
.body({"key": "value"})                # JSON object
.body([1, 2, 3])                       # JSON array
.body("plain text")                     # Plain text
```

### Query Parameters
```python
.query_param("page", 1)                          # Single parameter
.query_param("limit", 10)
.query_params({"page": 1, "limit": 10})          # Multiple parameters
```

---

## HTTP Methods

```python
.when().get("/users")                  # GET
.when().post("/users")                 # POST
.when().put("/users/1")                # PUT
.when().patch("/users/1")              # PATCH
.when().delete("/users/1")             # DELETE
```

---

## Response Validation

### Status Code
```python
.then().status_code(200)               # Assert status code
```

### Headers
```python
.header("Content-Type", "application/json")      # Assert header value
.header_exists("X-Request-ID")                   # Check header exists
.content_type("application/json")                 # Assert Content-Type
```

### Body Validation
```python
.body("name", "John Doe")              # Assert field equals value
.body("age", 30)
.body("profile.city", "New York")      # Nested field (dot notation)
.body_contains("id")                   # Check field exists
.body_not_empty()                      # Assert body not empty
```

### Response Time
```python
.time_less_than(1000)                  # Must respond under 1 second (ms)
```

---

## Extract Response

### Get Response Object
```python
response = (
    given()
    .base_uri(BASE_URL)
    .when()
    .get("/users/1")
    .then()
    .status_code(200)
    .extract()                         # Returns requests.Response object
)

# Access response data
status = response.status_code
headers = response.headers
json_data = response.json()
text = response.text
```

### Get JSON Directly
```python
json_data = (
    given()
    .base_uri(BASE_URL)
    .when()
    .get("/users/1")
    .then()
    .status_code(200)
    .extract_json()                    # Returns dict directly
)

print(json_data["name"])
```

---

## Common Patterns

### GET Request
```python
(
    given()
    .base_uri(BASE_URL)
    .when()
    .get("/users/1")
    .then()
    .status_code(200)
    .body("id", 1)
)
```

### POST Request
```python
(
    given()
    .base_uri(BASE_URL)
    .content_type("application/json")
    .body({"name": "John", "email": "john@example.com"})
    .when()
    .post("/users")
    .then()
    .status_code(201)
    .body_not_empty()
)
```

### PUT Request
```python
(
    given()
    .base_uri(BASE_URL)
    .content_type("application/json")
    .body({"id": 1, "name": "John Updated", "email": "john@example.com"})
    .when()
    .put("/users/1")
    .then()
    .status_code(200)
)
```

### DELETE Request
```python
(
    given()
    .base_uri(BASE_URL)
    .when()
    .delete("/users/1")
    .then()
    .status_code(204)
)
```

### With Authentication
```python
token = "your-access-token"

(
    given()
    .base_uri(BASE_URL)
    .header("Authorization", f"Bearer {token}")
    .when()
    .get("/protected/resource")
    .then()
    .status_code(200)
)
```

### With Query Parameters
```python
(
    given()
    .base_uri(BASE_URL)
    .query_param("page", 1)
    .query_param("limit", 10)
    .query_param("sort", "name")
    .when()
    .get("/users")
    .then()
    .status_code(200)
)
```

### Extract and Validate
```python
response = (
    given()
    .base_uri(BASE_URL)
    .when()
    .get("/users/1")
    .then()
    .status_code(200)
    .body("name", "John Doe")
    .extract_json()
)

# Custom assertions
assert response["id"] > 0
assert "@" in response["email"]
assert len(response["posts"]) > 0
```

---

## Allure Reporting

### Decorators
```python
import allure

@allure.feature("User Management")
@allure.story("Create User")
@allure.title("Test user creation with valid data")
@allure.description("Verify that user can be created with all required fields")
@allure.severity(allure.severity_level.CRITICAL)
def test_create_user():
    # Test implementation
```

### Steps and Attachments
```python
with allure.step("Send login request"):
    response = (
        given()
        .base_uri(BASE_URL)
        .body({"email": "user@example.com", "password": "pass123"})
        .when()
        .post("/auth/login")
        .then()
        .status_code(200)
        .extract_json()
    )

with allure.step("Verify response contains token"):
    assert "token" in response
    allure.attach(
        json.dumps(response, indent=2),
        "Login Response",
        allure.attachment_type.JSON
    )
```

### Run Tests with Allure
```bash
# Run tests and generate Allure results
poetry run pytest tests/ -v -s --alluredir=allure-results

# Generate simple HTML report
python generate_simple_report.py

# Or generate full Allure report (requires Java)
allure serve allure-results
```

---

## Pytest Fixtures

```python
import pytest

@pytest.fixture
def base_url():
    return "https://api.example.com"

@pytest.fixture
def admin_token():
    # Login and get token
    response = (
        given()
        .base_uri("https://api.example.com")
        .body({"email": "admin@example.com", "password": "admin123"})
        .when()
        .post("/auth/login")
        .then()
        .status_code(200)
        .extract_json()
    )
    return response["token"]

def test_with_fixtures(base_url, admin_token):
    (
        given()
        .base_uri(base_url)
        .header("Authorization", f"Bearer {admin_token}")
        .when()
        .get("/admin/users")
        .then()
        .status_code(200)
    )
```

---

## Parametrized Tests

```python
@pytest.mark.parametrize("user_id,expected_name", [
    (1, "Alice"),
    (2, "Bob"),
    (3, "Charlie")
])
def test_multiple_users(user_id, expected_name):
    (
        given()
        .base_uri(BASE_URL)
        .when()
        .get(f"/users/{user_id}")
        .then()
        .status_code(200)
        .body("name", expected_name)
    )
```

---

## Error Testing

```python
# 400 Bad Request
.then().status_code(400)

# 401 Unauthorized
.then().status_code(401)

# 403 Forbidden
.then().status_code(403)

# 404 Not Found
.then().status_code(404)

# 409 Conflict
.then().status_code(409)

# 422 Unprocessable Entity
.then().status_code(422)

# 500 Internal Server Error
.then().status_code(500)
```

---

## Complete Test Example

```python
import json
import pytest
import allure
from api_test_framework import given

BASE_URL = "https://api.example.com"

@allure.feature("User Management")
@allure.story("Create User")
@allure.severity(allure.severity_level.CRITICAL)
def test_create_user_complete():
    """Complete test with all features"""

    # Request data
    new_user = {
        "name": "John Doe",
        "email": "john@example.com",
        "role": "user"
    }

    with allure.step("Create new user"):
        response = (
            given()
            .base_uri(BASE_URL)
            .header("Authorization", "Bearer admin-token-123")
            .header("X-Request-ID", "test-request-001")
            .content_type("application/json")
            .body(new_user)
            .when()
            .post("/users")
            .then()
            .status_code(201)
            .content_type("application/json")
            .body("name", "John Doe")
            .body("email", "john@example.com")
            .body_contains("id")
            .time_less_than(1000)
            .extract_json()
        )

    with allure.step("Verify user was created"):
        assert response["id"] > 0
        assert response["name"] == "John Doe"
        assert "@" in response["email"]

        allure.attach(
            json.dumps(response, indent=2),
            "Created User",
            allure.attachment_type.JSON
        )

    with allure.step("Retrieve created user"):
        (
            given()
            .base_uri(BASE_URL)
            .when()
            .get(f"/users/{response['id']}")
            .then()
            .status_code(200)
            .body("id", response["id"])
            .body("name", "John Doe")
        )
```

---

## RestAssured Comparison

### Java (RestAssured)
```java
given()
    .baseUri("https://api.example.com")
    .header("Authorization", "Bearer token123")
    .contentType("application/json")
    .body(userData)
.when()
    .post("/users")
.then()
    .statusCode(201)
    .body("name", equalTo("John Doe"));
```

### Python (Rebatedor)
```python
(
    given()
    .base_uri("https://api.example.com")
    .header("Authorization", "Bearer token123")
    .content_type("application/json")
    .body(user_data)
    .when()
    .post("/users")
    .then()
    .status_code(201)
    .body("name", "John Doe")
)
```

**Nearly identical syntax! 🎉**

---

## WireMock Integration

### Record API Calls
```bash
# Start recording
docker-compose -f docker-compose-record.yml up -d

# Make API calls through WireMock (port 8080)
curl http://localhost:8080/users/1

# Stop recording
docker-compose -f docker-compose-record.yml down
```

### Generate Tests
```bash
# Generate pytest tests from recordings
python test_generator.py \
  --mappings-dir ./wiremock/mappings \
  --output-dir ./tests \
  --base-url https://api.example.com
```

### Run Tests
```bash
# Run against real API
poetry run pytest tests/ -v -s

# Or run in simulation mode (no internet needed)
docker-compose -f docker-compose-simulate.yml up -d
poetry run pytest tests/ -v -s
docker-compose -f docker-compose-simulate.yml down
```

---

## Useful Commands

```bash
# Install dependencies
poetry install

# Run all tests
poetry run pytest tests/ -v

# Run with output (see request/response)
poetry run pytest tests/ -v -s

# Run specific test
poetry run pytest tests/test_users.py::test_create_user -v -s

# Run tests with Allure
poetry run pytest tests/ -v -s --alluredir=allure-results

# Generate HTML report
python generate_simple_report.py

# Run tests matching pattern
poetry run pytest tests/ -k "create" -v

# Stop on first failure
poetry run pytest tests/ -v -x
```

---

## Environment Variables

```python
import os

BASE_URL = os.getenv("API_BASE_URL", "https://api.example.com")
API_KEY = os.getenv("API_KEY", "default-key")
ENVIRONMENT = os.getenv("TEST_ENV", "dev")
```

```bash
# Set environment variables
export API_BASE_URL="https://api-staging.example.com"
export API_KEY="staging-key-12345"
export TEST_ENV="staging"

# Run tests
poetry run pytest tests/ -v
```

---

## Common Issues

### Import Error
```bash
# Solution: Install dependencies
poetry install
```

### Connection Error
```bash
# Solution: Check base URL is correct
# Verify API is accessible
curl https://api.example.com/health
```

### Assertion Failed
```python
# Solution: Extract response and debug
response = (
    given()
    .base_uri(BASE_URL)
    .when()
    .get("/users/1")
    .then()
    .extract_json()
)

print(json.dumps(response, indent=2))  # View actual response
```

---

## Resources

- **[README.md](README.md)** - Complete documentation
- **[TESTING_GUIDE.md](TESTING_GUIDE.md)** - 50+ examples and patterns
- **[CLAUDE.md](CLAUDE.md)** - Technical architecture

---

**Happy Testing! 🚀**

For more examples and detailed explanations, see [TESTING_GUIDE.md](TESTING_GUIDE.md)
