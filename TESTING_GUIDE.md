# Complete Testing Guide - Rebatedor API Test Framework

## Introduction

This guide provides comprehensive examples for writing API tests using Rebatedor, a Python alternative to Java's RestAssured. Whether you're new to API testing or migrating from RestAssured, this guide will help you write effective API tests.

---

## Table of Contents

1. [Getting Started](#getting-started)
2. [Basic API Tests](#basic-api-tests)
3. [Authentication & Authorization](#authentication--authorization)
4. [Request Body Patterns](#request-body-patterns)
5. [Response Validation](#response-validation)
6. [Headers Management](#headers-management)
7. [Query Parameters](#query-parameters)
8. [Advanced Assertions](#advanced-assertions)
9. [Error Handling Tests](#error-handling-tests)
10. [CRUD Operations](#crud-operations)
11. [Real-World Scenarios](#real-world-scenarios)
12. [Best Practices](#best-practices)

---

## Getting Started

### Setup Your Test File

```python
import json
import pytest
import allure
from api_test_framework import given

# Base URL for your API
BASE_URL = "https://api.example.com"

# You can also use environment variables
import os
BASE_URL = os.getenv("API_BASE_URL", "https://api.example.com")
```

### Your First Test

```python
def test_simple_get_request():
    """
    The simplest API test - just verify the endpoint responds
    """
    (
        given()
        .base_uri(BASE_URL)
        .when()
        .get("/health")
        .then()
        .status_code(200)
    )
```

---

## Basic API Tests

### GET Request - Retrieve Resource

```python
@allure.feature("User Management")
@allure.story("Get User by ID")
def test_get_user_by_id():
    """
    Test retrieving a specific user by ID
    RestAssured equivalent:
        given()
          .baseUri("https://api.example.com")
        .when()
          .get("/users/1")
        .then()
          .statusCode(200)
    """
    (
        given()
        .base_uri(BASE_URL)
        .when()
        .get("/users/1")
        .then()
        .status_code(200)
        .content_type("application/json")
        .body("id", 1)
        .body("email", "user@example.com")
    )
```

### GET Request - List Resources

```python
def test_get_all_users():
    """
    Test retrieving a list of users
    """
    response = (
        given()
        .base_uri(BASE_URL)
        .when()
        .get("/users")
        .then()
        .status_code(200)
        .content_type("application/json")
        .extract_json()
    )

    # Custom assertions on list
    assert len(response) > 0
    assert all("id" in user for user in response)
    assert all("email" in user for user in response)
```

### POST Request - Create Resource

```python
@allure.feature("User Management")
@allure.story("Create User")
@allure.severity(allure.severity_level.CRITICAL)
def test_create_user():
    """
    Test creating a new user
    RestAssured equivalent:
        given()
          .baseUri("https://api.example.com")
          .contentType("application/json")
          .body(userJson)
        .when()
          .post("/users")
        .then()
          .statusCode(201)
    """
    new_user = {
        "name": "John Doe",
        "email": "john.doe@example.com",
        "role": "user"
    }

    response = (
        given()
        .base_uri(BASE_URL)
        .content_type("application/json")
        .body(new_user)
        .when()
        .post("/users")
        .then()
        .status_code(201)
        .content_type("application/json")
        .body("name", "John Doe")
        .body("email", "john.doe@example.com")
        .extract_json()
    )

    # Verify response contains generated ID
    assert "id" in response
    assert response["id"] > 0

    # Attach to Allure report
    with allure.step("Verify created user"):
        allure.attach(
            json.dumps(response, indent=2),
            "Created User",
            allure.attachment_type.JSON
        )
```

### PUT Request - Update Resource

```python
def test_update_user():
    """
    Test updating an existing user (full update)
    """
    updated_user = {
        "id": 1,
        "name": "John Doe Updated",
        "email": "john.updated@example.com",
        "role": "admin"
    }

    (
        given()
        .base_uri(BASE_URL)
        .content_type("application/json")
        .body(updated_user)
        .when()
        .put("/users/1")
        .then()
        .status_code(200)
        .body("name", "John Doe Updated")
        .body("role", "admin")
    )
```

### PATCH Request - Partial Update

```python
def test_patch_user():
    """
    Test partially updating a user (only specific fields)
    """
    partial_update = {
        "role": "moderator"
    }

    (
        given()
        .base_uri(BASE_URL)
        .content_type("application/json")
        .body(partial_update)
        .when()
        .patch("/users/1")
        .then()
        .status_code(200)
        .body("role", "moderator")
    )
```

### DELETE Request

```python
def test_delete_user():
    """
    Test deleting a user
    """
    (
        given()
        .base_uri(BASE_URL)
        .when()
        .delete("/users/999")
        .then()
        .status_code(204)  # No Content
    )
```

---

## Authentication & Authorization

### Bearer Token Authentication

```python
@allure.feature("Authentication")
@allure.story("Access Protected Resource")
def test_with_bearer_token():
    """
    Test accessing a protected endpoint with Bearer token
    RestAssured equivalent:
        given()
          .header("Authorization", "Bearer " + token)
        .when()
          .get("/protected/resource")
        .then()
          .statusCode(200)
    """
    token = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."

    (
        given()
        .base_uri(BASE_URL)
        .header("Authorization", f"Bearer {token}")
        .when()
        .get("/protected/profile")
        .then()
        .status_code(200)
        .body_not_empty()
    )
```

### API Key Authentication

```python
def test_with_api_key():
    """
    Test using API Key in header
    """
    (
        given()
        .base_uri(BASE_URL)
        .header("X-API-Key", "your-api-key-12345")
        .when()
        .get("/api/data")
        .then()
        .status_code(200)
    )
```

### Basic Authentication

```python
def test_with_basic_auth():
    """
    Test using Basic Authentication
    Note: You'll need to encode credentials in base64
    """
    import base64

    credentials = base64.b64encode(b"username:password").decode("utf-8")

    (
        given()
        .base_uri(BASE_URL)
        .header("Authorization", f"Basic {credentials}")
        .when()
        .get("/secure/data")
        .then()
        .status_code(200)
    )
```

### OAuth2 Flow

```python
@allure.feature("Authentication")
@allure.story("OAuth2 Login")
def test_oauth2_login():
    """
    Test OAuth2 client credentials flow
    """
    # Step 1: Get access token
    token_response = (
        given()
        .base_uri(BASE_URL)
        .content_type("application/x-www-form-urlencoded")
        .body("grant_type=client_credentials&client_id=your_client_id&client_secret=your_secret")
        .when()
        .post("/oauth/token")
        .then()
        .status_code(200)
        .body_contains("access_token")
        .extract_json()
    )

    access_token = token_response["access_token"]

    # Step 2: Use access token
    (
        given()
        .base_uri(BASE_URL)
        .header("Authorization", f"Bearer {access_token}")
        .when()
        .get("/api/protected/resource")
        .then()
        .status_code(200)
    )
```

### Test Unauthorized Access

```python
def test_unauthorized_access():
    """
    Test that protected endpoint returns 401 without authentication
    """
    (
        given()
        .base_uri(BASE_URL)
        .when()
        .get("/protected/profile")
        .then()
        .status_code(401)
    )
```

### Test Forbidden Access

```python
def test_forbidden_access():
    """
    Test that user without proper role gets 403
    """
    user_token = "token_for_regular_user"

    (
        given()
        .base_uri(BASE_URL)
        .header("Authorization", f"Bearer {user_token}")
        .when()
        .delete("/admin/users/1")  # Admin-only endpoint
        .then()
        .status_code(403)
    )
```

---

## Request Body Patterns

### JSON Body

```python
def test_json_request_body():
    """
    Test with JSON request body
    """
    payload = {
        "title": "Learn API Testing",
        "description": "Master RestAssured patterns",
        "tags": ["testing", "api", "automation"],
        "metadata": {
            "priority": "high",
            "estimated_hours": 10
        }
    }

    (
        given()
        .base_uri(BASE_URL)
        .content_type("application/json")
        .body(payload)
        .when()
        .post("/tasks")
        .then()
        .status_code(201)
        .body("title", "Learn API Testing")
        .body("tags", ["testing", "api", "automation"])
    )
```

### Nested JSON Objects

```python
def test_nested_json():
    """
    Test with deeply nested JSON
    """
    order = {
        "customer": {
            "name": "Alice Smith",
            "contact": {
                "email": "alice@example.com",
                "phone": "+1-555-0100"
            }
        },
        "items": [
            {"product_id": 1, "quantity": 2, "price": 29.99},
            {"product_id": 2, "quantity": 1, "price": 49.99}
        ],
        "shipping_address": {
            "street": "123 Main St",
            "city": "Springfield",
            "country": "USA"
        }
    }

    (
        given()
        .base_uri(BASE_URL)
        .content_type("application/json")
        .body(order)
        .when()
        .post("/orders")
        .then()
        .status_code(201)
        .body("customer.name", "Alice Smith")
        .body("customer.contact.email", "alice@example.com")
    )
```

### Array in Request Body

```python
def test_array_request_body():
    """
    Test with array as request body
    """
    user_ids = [1, 2, 3, 4, 5]

    response = (
        given()
        .base_uri(BASE_URL)
        .content_type("application/json")
        .body(user_ids)
        .when()
        .post("/users/batch-details")
        .then()
        .status_code(200)
        .extract_json()
    )

    assert len(response) == 5
```

### Empty Body

```python
def test_empty_body():
    """
    Test endpoint that accepts empty body
    """
    (
        given()
        .base_uri(BASE_URL)
        .content_type("application/json")
        .body({})
        .when()
        .post("/events/trigger")
        .then()
        .status_code(202)
    )
```

### String Body

```python
def test_text_body():
    """
    Test with plain text body
    """
    (
        given()
        .base_uri(BASE_URL)
        .content_type("text/plain")
        .body("This is plain text content")
        .when()
        .post("/notes")
        .then()
        .status_code(201)
    )
```

---

## Response Validation

### Validate Single Field

```python
def test_validate_single_field():
    """
    Test validating a single response field
    """
    (
        given()
        .base_uri(BASE_URL)
        .when()
        .get("/users/1")
        .then()
        .status_code(200)
        .body("username", "johndoe")
    )
```

### Validate Nested Field

```python
def test_validate_nested_field():
    """
    Test validating nested response fields using dot notation
    """
    (
        given()
        .base_uri(BASE_URL)
        .when()
        .get("/users/1")
        .then()
        .status_code(200)
        .body("profile.age", 30)
        .body("profile.address.city", "New York")
        .body("profile.preferences.theme", "dark")
    )
```

### Validate Multiple Fields

```python
def test_validate_multiple_fields():
    """
    Test validating multiple response fields
    """
    response = (
        given()
        .base_uri(BASE_URL)
        .when()
        .get("/products/1")
        .then()
        .status_code(200)
        .body("name", "Laptop")
        .body("price", 999.99)
        .body("in_stock", True)
        .extract_json()
    )

    # Additional custom validations
    assert response["price"] < 1000
    assert response["sku"] is not None
    assert len(response["description"]) > 10
```

### Validate Array Response

```python
def test_validate_array_response():
    """
    Test validating array responses
    """
    response = (
        given()
        .base_uri(BASE_URL)
        .when()
        .get("/products")
        .then()
        .status_code(200)
        .extract_json()
    )

    # Validate array properties
    assert isinstance(response, list)
    assert len(response) > 0
    assert all("id" in item for item in response)
    assert all("price" in item for item in response)

    # Find specific item
    laptop = next((p for p in response if p["name"] == "Laptop"), None)
    assert laptop is not None
    assert laptop["price"] > 0
```

### Validate Field Exists

```python
def test_field_exists():
    """
    Test that certain fields exist in response
    """
    response = (
        given()
        .base_uri(BASE_URL)
        .when()
        .get("/users/1")
        .then()
        .status_code(200)
        .body_contains("id")
        .body_contains("email")
        .body_contains("created_at")
        .extract_json()
    )

    # Verify fields exist
    assert "id" in response
    assert "email" in response
    assert "created_at" in response
```

### Validate Response Not Empty

```python
def test_response_not_empty():
    """
    Test that response body is not empty
    """
    (
        given()
        .base_uri(BASE_URL)
        .when()
        .get("/users/1")
        .then()
        .status_code(200)
        .body_not_empty()
    )
```

### Validate Response Schema

```python
def test_validate_response_schema():
    """
    Test validating complete response structure
    """
    response = (
        given()
        .base_uri(BASE_URL)
        .when()
        .get("/users/1")
        .then()
        .status_code(200)
        .extract_json()
    )

    # Validate schema structure
    expected_keys = {"id", "username", "email", "profile", "created_at"}
    assert set(response.keys()) == expected_keys

    # Validate data types
    assert isinstance(response["id"], int)
    assert isinstance(response["username"], str)
    assert isinstance(response["email"], str)
    assert isinstance(response["profile"], dict)
```

---

## Headers Management

### Set Single Header

```python
def test_single_header():
    """
    Test setting a single custom header
    """
    (
        given()
        .base_uri(BASE_URL)
        .header("X-Request-ID", "req-12345")
        .when()
        .get("/users")
        .then()
        .status_code(200)
    )
```

### Set Multiple Headers

```python
def test_multiple_headers():
    """
    Test setting multiple custom headers
    """
    (
        given()
        .base_uri(BASE_URL)
        .header("X-Request-ID", "req-12345")
        .header("X-Client-Version", "1.0.0")
        .header("X-Device-Type", "mobile")
        .header("Accept-Language", "en-US")
        .when()
        .get("/users")
        .then()
        .status_code(200)
    )
```

### Content Type Headers

```python
def test_content_type_json():
    """
    Test with JSON content type
    """
    (
        given()
        .base_uri(BASE_URL)
        .content_type("application/json")
        .body({"name": "Test"})
        .when()
        .post("/items")
        .then()
        .status_code(201)
    )

def test_content_type_xml():
    """
    Test with XML content type
    """
    xml_data = """<?xml version="1.0"?>
    <user>
        <name>John Doe</name>
        <email>john@example.com</email>
    </user>"""

    (
        given()
        .base_uri(BASE_URL)
        .content_type("application/xml")
        .body(xml_data)
        .when()
        .post("/users")
        .then()
        .status_code(201)
    )
```

### Accept Headers

```python
def test_accept_json():
    """
    Test requesting JSON response format
    """
    (
        given()
        .base_uri(BASE_URL)
        .accept("application/json")
        .when()
        .get("/data")
        .then()
        .status_code(200)
        .content_type("application/json")
    )

def test_accept_xml():
    """
    Test requesting XML response format
    """
    (
        given()
        .base_uri(BASE_URL)
        .accept("application/xml")
        .when()
        .get("/data")
        .then()
        .status_code(200)
        .header_exists("Content-Type")
    )
```

### Custom Business Headers

```python
def test_custom_business_headers():
    """
    Test with custom business-specific headers
    """
    (
        given()
        .base_uri(BASE_URL)
        .header("X-Tenant-ID", "tenant-abc-123")
        .header("X-Correlation-ID", "corr-xyz-789")
        .header("X-User-Role", "admin")
        .header("Authorization", "Bearer token123")
        .when()
        .get("/tenant-data")
        .then()
        .status_code(200)
    )
```

### Validate Response Headers

```python
def test_validate_response_headers():
    """
    Test validating response headers
    """
    (
        given()
        .base_uri(BASE_URL)
        .when()
        .get("/users")
        .then()
        .status_code(200)
        .header("Content-Type", "application/json")
        .header_exists("X-Request-ID")
        .header_exists("X-RateLimit-Remaining")
    )
```

---

## Query Parameters

### Single Query Parameter

```python
def test_single_query_param():
    """
    Test with single query parameter
    RestAssured equivalent:
        given()
          .queryParam("page", 1)
        .when()
          .get("/users")
    """
    (
        given()
        .base_uri(BASE_URL)
        .query_param("page", 1)
        .when()
        .get("/users")
        .then()
        .status_code(200)
    )
```

### Multiple Query Parameters

```python
def test_multiple_query_params():
    """
    Test with multiple query parameters
    """
    (
        given()
        .base_uri(BASE_URL)
        .query_param("page", 2)
        .query_param("limit", 10)
        .query_param("sort", "name")
        .query_param("order", "asc")
        .when()
        .get("/users")
        .then()
        .status_code(200)
    )
```

### Query Parameters as Dictionary

```python
def test_query_params_dict():
    """
    Test with query parameters as dictionary
    """
    params = {
        "page": 1,
        "limit": 20,
        "category": "electronics",
        "min_price": 100,
        "max_price": 500,
        "in_stock": True
    }

    (
        given()
        .base_uri(BASE_URL)
        .query_params(params)
        .when()
        .get("/products")
        .then()
        .status_code(200)
    )
```

### Search with Query Parameters

```python
def test_search_with_query():
    """
    Test search functionality with query parameters
    """
    response = (
        given()
        .base_uri(BASE_URL)
        .query_param("q", "laptop")
        .query_param("category", "electronics")
        .query_param("sort", "price_asc")
        .when()
        .get("/search")
        .then()
        .status_code(200)
        .extract_json()
    )

    # Validate search results
    assert len(response["results"]) > 0
    assert all("laptop" in item["name"].lower() for item in response["results"])
```

### Filter with Query Parameters

```python
def test_filter_users():
    """
    Test filtering users with query parameters
    """
    response = (
        given()
        .base_uri(BASE_URL)
        .query_param("role", "admin")
        .query_param("active", True)
        .query_param("created_after", "2024-01-01")
        .when()
        .get("/users")
        .then()
        .status_code(200)
        .extract_json()
    )

    # Validate filtered results
    assert all(user["role"] == "admin" for user in response)
    assert all(user["active"] is True for user in response)
```

---

## Advanced Assertions

### Complex JSON Path Validation

```python
def test_complex_json_path():
    """
    Test validating complex JSON paths
    """
    response = (
        given()
        .base_uri(BASE_URL)
        .when()
        .get("/orders/1")
        .then()
        .status_code(200)
        .extract_json()
    )

    # Validate nested arrays
    assert len(response["items"]) > 0
    assert response["items"][0]["product"]["price"] > 0
    assert response["customer"]["billing_address"]["country"] == "USA"

    # Validate computed values
    total = sum(item["price"] * item["quantity"] for item in response["items"])
    assert response["total"] == total
```

### Date and Time Validation

```python
from datetime import datetime, timedelta

def test_datetime_validation():
    """
    Test validating date and time fields
    """
    response = (
        given()
        .base_uri(BASE_URL)
        .when()
        .get("/users/1")
        .then()
        .status_code(200)
        .extract_json()
    )

    # Parse and validate date
    created_at = datetime.fromisoformat(response["created_at"].replace("Z", "+00:00"))
    assert created_at < datetime.now()
    assert created_at > datetime.now() - timedelta(days=365)

    # Validate date format
    assert "T" in response["created_at"]  # ISO format
```

### Numeric Range Validation

```python
def test_numeric_ranges():
    """
    Test validating numeric values are within expected ranges
    """
    response = (
        given()
        .base_uri(BASE_URL)
        .when()
        .get("/products/1")
        .then()
        .status_code(200)
        .extract_json()
    )

    # Validate ranges
    assert 0 < response["price"] < 10000
    assert 0 <= response["discount_percentage"] <= 100
    assert response["stock_quantity"] >= 0
    assert 1 <= response["rating"] <= 5
```

### String Pattern Validation

```python
import re

def test_string_patterns():
    """
    Test validating string patterns (email, phone, etc.)
    """
    response = (
        given()
        .base_uri(BASE_URL)
        .when()
        .get("/users/1")
        .then()
        .status_code(200)
        .extract_json()
    )

    # Validate email format
    email_pattern = r'^[\w\.-]+@[\w\.-]+\.\w+$'
    assert re.match(email_pattern, response["email"])

    # Validate phone format (example: +1-555-0100)
    phone_pattern = r'^\+\d{1,3}-\d{3}-\d{4}$'
    assert re.match(phone_pattern, response["phone"])

    # Validate URL format
    url_pattern = r'^https?://[\w\.-]+\.\w+'
    assert re.match(url_pattern, response["website"])
```

### Collection Assertions

```python
def test_collection_assertions():
    """
    Test validating collections and arrays
    """
    response = (
        given()
        .base_uri(BASE_URL)
        .when()
        .get("/products")
        .then()
        .status_code(200)
        .extract_json()
    )

    # Collection size
    assert len(response) >= 10
    assert len(response) <= 100

    # All items have required fields
    assert all("id" in item for item in response)
    assert all("name" in item for item in response)

    # No duplicates
    ids = [item["id"] for item in response]
    assert len(ids) == len(set(ids))

    # Specific item exists
    assert any(item["id"] == 1 for item in response)

    # All items meet condition
    assert all(item["price"] > 0 for item in response)
```

### Response Time Validation

```python
def test_response_time():
    """
    Test that API responds within acceptable time
    """
    (
        given()
        .base_uri(BASE_URL)
        .when()
        .get("/users")
        .then()
        .status_code(200)
        .time_less_than(1000)  # Must respond in under 1 second
    )

def test_performance_critical_endpoint():
    """
    Test performance-critical endpoint
    """
    (
        given()
        .base_uri(BASE_URL)
        .when()
        .get("/search/autocomplete")
        .then()
        .status_code(200)
        .time_less_than(200)  # Must respond in under 200ms
    )
```

---

## Error Handling Tests

### 400 Bad Request

```python
def test_bad_request_missing_field():
    """
    Test that API returns 400 when required field is missing
    """
    invalid_user = {
        "name": "John Doe"
        # Missing required 'email' field
    }

    response = (
        given()
        .base_uri(BASE_URL)
        .content_type("application/json")
        .body(invalid_user)
        .when()
        .post("/users")
        .then()
        .status_code(400)
        .extract_json()
    )

    # Validate error message
    assert "error" in response
    assert "email" in response["error"].lower()

def test_bad_request_invalid_format():
    """
    Test that API returns 400 for invalid data format
    """
    invalid_user = {
        "name": "John Doe",
        "email": "not-an-email",  # Invalid email format
        "age": "not-a-number"     # Invalid age format
    }

    (
        given()
        .base_uri(BASE_URL)
        .content_type("application/json")
        .body(invalid_user)
        .when()
        .post("/users")
        .then()
        .status_code(400)
    )
```

### 401 Unauthorized

```python
def test_unauthorized_no_token():
    """
    Test that protected endpoint returns 401 without token
    """
    (
        given()
        .base_uri(BASE_URL)
        .when()
        .get("/protected/profile")
        .then()
        .status_code(401)
    )

def test_unauthorized_invalid_token():
    """
    Test that protected endpoint returns 401 with invalid token
    """
    (
        given()
        .base_uri(BASE_URL)
        .header("Authorization", "Bearer invalid-token-12345")
        .when()
        .get("/protected/profile")
        .then()
        .status_code(401)
    )

def test_unauthorized_expired_token():
    """
    Test that protected endpoint returns 401 with expired token
    """
    expired_token = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.expired..."

    (
        given()
        .base_uri(BASE_URL)
        .header("Authorization", f"Bearer {expired_token}")
        .when()
        .get("/protected/profile")
        .then()
        .status_code(401)
    )
```

### 403 Forbidden

```python
def test_forbidden_insufficient_permissions():
    """
    Test that user without proper permissions gets 403
    """
    user_token = "valid-token-for-regular-user"

    (
        given()
        .base_uri(BASE_URL)
        .header("Authorization", f"Bearer {user_token}")
        .when()
        .delete("/admin/users/1")  # Admin-only endpoint
        .then()
        .status_code(403)
    )

def test_forbidden_access_other_user_data():
    """
    Test that user cannot access another user's private data
    """
    user_1_token = "token-for-user-1"

    (
        given()
        .base_uri(BASE_URL)
        .header("Authorization", f"Bearer {user_1_token}")
        .when()
        .get("/users/2/private-data")  # User 2's data
        .then()
        .status_code(403)
    )
```

### 404 Not Found

```python
def test_not_found_invalid_id():
    """
    Test that API returns 404 for non-existent resource
    """
    (
        given()
        .base_uri(BASE_URL)
        .when()
        .get("/users/999999")
        .then()
        .status_code(404)
    )

def test_not_found_invalid_endpoint():
    """
    Test that API returns 404 for non-existent endpoint
    """
    (
        given()
        .base_uri(BASE_URL)
        .when()
        .get("/invalid-endpoint")
        .then()
        .status_code(404)
    )
```

### 409 Conflict

```python
def test_conflict_duplicate_email():
    """
    Test that API returns 409 when trying to create user with existing email
    """
    duplicate_user = {
        "name": "Jane Doe",
        "email": "existing@example.com"  # Email already exists
    }

    (
        given()
        .base_uri(BASE_URL)
        .content_type("application/json")
        .body(duplicate_user)
        .when()
        .post("/users")
        .then()
        .status_code(409)
    )
```

### 422 Unprocessable Entity

```python
def test_unprocessable_entity():
    """
    Test validation errors return 422
    """
    invalid_data = {
        "name": "A",  # Too short
        "email": "valid@example.com",
        "age": 150,   # Invalid age
        "phone": "123"  # Invalid phone format
    }

    response = (
        given()
        .base_uri(BASE_URL)
        .content_type("application/json")
        .body(invalid_data)
        .when()
        .post("/users")
        .then()
        .status_code(422)
        .extract_json()
    )

    # Validate error details
    assert "errors" in response
    assert len(response["errors"]) > 0
```

### 429 Rate Limit

```python
def test_rate_limit_exceeded():
    """
    Test that API returns 429 when rate limit is exceeded
    """
    # Make many rapid requests
    for i in range(101):  # Assuming limit is 100 requests
        response = (
            given()
            .base_uri(BASE_URL)
            .when()
            .get("/api/data")
        )

        if i < 100:
            assert response.status_code == 200
        else:
            assert response.status_code == 429
            break
```

### 500 Internal Server Error

```python
def test_server_error_handling():
    """
    Test handling of server errors
    Note: This usually requires a test environment where you can trigger errors
    """
    # Trigger a server error (example: invalid data that causes crash)
    malformed_data = {"exploit": "attempt"}

    response = (
        given()
        .base_uri(BASE_URL)
        .content_type("application/json")
        .body(malformed_data)
        .when()
        .post("/vulnerable-endpoint")
    )

    # Should either reject cleanly (400) or handle gracefully (500 with error message)
    assert response.status_code in [400, 500]
```

### 503 Service Unavailable

```python
def test_service_unavailable():
    """
    Test handling when service is temporarily unavailable
    """
    response = (
        given()
        .base_uri(BASE_URL)
        .when()
        .get("/health")
    )

    if response.status_code == 503:
        # Check for retry-after header
        assert "Retry-After" in response.headers
```

---

## CRUD Operations

### Complete CRUD Workflow

```python
@allure.feature("Product Management")
class TestProductCRUD:
    """
    Complete CRUD test suite for Product resource
    """

    product_id = None  # Store created product ID

    @allure.story("Create Product")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_01_create_product(self):
        """
        Test creating a new product (CREATE)
        """
        new_product = {
            "name": "Test Laptop",
            "description": "High-performance laptop for testing",
            "price": 1299.99,
            "category": "electronics",
            "stock": 50,
            "sku": "LAPTOP-TEST-001"
        }

        response = (
            given()
            .base_uri(BASE_URL)
            .header("Authorization", f"Bearer {self.get_admin_token()}")
            .content_type("application/json")
            .body(new_product)
            .when()
            .post("/products")
            .then()
            .status_code(201)
            .body("name", "Test Laptop")
            .body("price", 1299.99)
            .body_contains("id")
            .extract_json()
        )

        # Store ID for subsequent tests
        self.__class__.product_id = response["id"]
        assert self.product_id > 0

        with allure.step("Verify created product"):
            allure.attach(
                json.dumps(response, indent=2),
                "Created Product",
                allure.attachment_type.JSON
            )

    @allure.story("Read Product")
    def test_02_read_product(self):
        """
        Test retrieving the created product (READ)
        """
        assert self.product_id is not None, "Product must be created first"

        (
            given()
            .base_uri(BASE_URL)
            .when()
            .get(f"/products/{self.product_id}")
            .then()
            .status_code(200)
            .body("id", self.product_id)
            .body("name", "Test Laptop")
            .body("price", 1299.99)
            .body("sku", "LAPTOP-TEST-001")
        )

    @allure.story("Update Product")
    def test_03_update_product(self):
        """
        Test updating the product (UPDATE)
        """
        assert self.product_id is not None, "Product must be created first"

        updated_product = {
            "id": self.product_id,
            "name": "Test Laptop - Updated",
            "description": "Updated high-performance laptop",
            "price": 1199.99,  # Price reduced
            "category": "electronics",
            "stock": 45,  # Stock reduced
            "sku": "LAPTOP-TEST-001"
        }

        (
            given()
            .base_uri(BASE_URL)
            .header("Authorization", f"Bearer {self.get_admin_token()}")
            .content_type("application/json")
            .body(updated_product)
            .when()
            .put(f"/products/{self.product_id}")
            .then()
            .status_code(200)
            .body("name", "Test Laptop - Updated")
            .body("price", 1199.99)
            .body("stock", 45)
        )

    @allure.story("Partial Update Product")
    def test_04_partial_update_product(self):
        """
        Test partially updating the product (PATCH)
        """
        assert self.product_id is not None, "Product must be created first"

        partial_update = {
            "price": 1099.99,
            "stock": 40
        }

        (
            given()
            .base_uri(BASE_URL)
            .header("Authorization", f"Bearer {self.get_admin_token()}")
            .content_type("application/json")
            .body(partial_update)
            .when()
            .patch(f"/products/{self.product_id}")
            .then()
            .status_code(200)
            .body("price", 1099.99)
            .body("stock", 40)
            .body("name", "Test Laptop - Updated")  # Other fields unchanged
        )

    @allure.story("Delete Product")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_05_delete_product(self):
        """
        Test deleting the product (DELETE)
        """
        assert self.product_id is not None, "Product must be created first"

        # Delete the product
        (
            given()
            .base_uri(BASE_URL)
            .header("Authorization", f"Bearer {self.get_admin_token()}")
            .when()
            .delete(f"/products/{self.product_id}")
            .then()
            .status_code(204)
        )

        # Verify product is deleted (should return 404)
        (
            given()
            .base_uri(BASE_URL)
            .when()
            .get(f"/products/{self.product_id}")
            .then()
            .status_code(404)
        )

    @staticmethod
    def get_admin_token():
        """Helper method to get admin token"""
        return "admin-token-12345"
```

---

## Real-World Scenarios

### E-commerce Checkout Flow

```python
@allure.feature("E-commerce")
@allure.story("Checkout Flow")
class TestCheckoutFlow:
    """
    Test complete e-commerce checkout process
    """

    user_token = None
    cart_id = None
    order_id = None

    @classmethod
    def setup_class(cls):
        """Setup: Login and get user token"""
        response = (
            given()
            .base_uri(BASE_URL)
            .content_type("application/json")
            .body({"email": "test@example.com", "password": "password123"})
            .when()
            .post("/auth/login")
            .then()
            .status_code(200)
            .extract_json()
        )
        cls.user_token = response["token"]

    @allure.title("Create shopping cart")
    def test_01_create_cart(self):
        """Create empty shopping cart"""
        response = (
            given()
            .base_uri(BASE_URL)
            .header("Authorization", f"Bearer {self.user_token}")
            .when()
            .post("/cart")
            .then()
            .status_code(201)
            .extract_json()
        )

        self.__class__.cart_id = response["id"]
        assert self.cart_id is not None

    @allure.title("Add items to cart")
    def test_02_add_items_to_cart(self):
        """Add multiple products to cart"""
        items = [
            {"product_id": 1, "quantity": 2},
            {"product_id": 5, "quantity": 1},
            {"product_id": 10, "quantity": 3}
        ]

        for item in items:
            (
                given()
                .base_uri(BASE_URL)
                .header("Authorization", f"Bearer {self.user_token}")
                .content_type("application/json")
                .body(item)
                .when()
                .post(f"/cart/{self.cart_id}/items")
                .then()
                .status_code(201)
            )

    @allure.title("View cart")
    def test_03_view_cart(self):
        """View cart contents"""
        response = (
            given()
            .base_uri(BASE_URL)
            .header("Authorization", f"Bearer {self.user_token}")
            .when()
            .get(f"/cart/{self.cart_id}")
            .then()
            .status_code(200)
            .extract_json()
        )

        assert len(response["items"]) == 3
        assert response["total"] > 0

    @allure.title("Apply coupon code")
    def test_04_apply_coupon(self):
        """Apply discount coupon"""
        (
            given()
            .base_uri(BASE_URL)
            .header("Authorization", f"Bearer {self.user_token}")
            .content_type("application/json")
            .body({"coupon_code": "SAVE10"})
            .when()
            .post(f"/cart/{self.cart_id}/coupon")
            .then()
            .status_code(200)
            .body_contains("discount")
        )

    @allure.title("Proceed to checkout")
    def test_05_checkout(self):
        """Create order from cart"""
        checkout_data = {
            "shipping_address": {
                "street": "123 Main St",
                "city": "Springfield",
                "state": "IL",
                "zip": "62701",
                "country": "USA"
            },
            "payment_method": {
                "type": "credit_card",
                "card_number": "4111111111111111",
                "expiry": "12/25",
                "cvv": "123"
            }
        }

        response = (
            given()
            .base_uri(BASE_URL)
            .header("Authorization", f"Bearer {self.user_token}")
            .content_type("application/json")
            .body(checkout_data)
            .when()
            .post(f"/cart/{self.cart_id}/checkout")
            .then()
            .status_code(201)
            .body_contains("order_id")
            .extract_json()
        )

        self.__class__.order_id = response["order_id"]
        assert self.order_id is not None

    @allure.title("Verify order")
    def test_06_verify_order(self):
        """Verify order was created successfully"""
        (
            given()
            .base_uri(BASE_URL)
            .header("Authorization", f"Bearer {self.user_token}")
            .when()
            .get(f"/orders/{self.order_id}")
            .then()
            .status_code(200)
            .body("status", "pending")
            .body_contains("items")
            .body_contains("total")
        )
```

### User Registration and Profile Management

```python
@allure.feature("User Management")
class TestUserRegistrationFlow:
    """
    Test user registration and profile management
    """

    user_email = f"test_{int(time.time())}@example.com"
    user_token = None
    user_id = None

    @allure.title("Register new user")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_01_register_user(self):
        """Register a new user account"""
        registration_data = {
            "name": "Test User",
            "email": self.user_email,
            "password": "SecurePass123!",
            "password_confirmation": "SecurePass123!",
            "terms_accepted": True
        }

        response = (
            given()
            .base_uri(BASE_URL)
            .content_type("application/json")
            .body(registration_data)
            .when()
            .post("/auth/register")
            .then()
            .status_code(201)
            .body_contains("id")
            .body_contains("email")
            .body("email", self.user_email)
            .extract_json()
        )

        self.__class__.user_id = response["id"]

    @allure.title("Verify email sent")
    def test_02_verify_email_sent(self):
        """Verify that verification email was sent"""
        # In real scenario, you might check email service or database
        # For demo, we'll check user status
        (
            given()
            .base_uri(BASE_URL)
            .when()
            .get(f"/users/{self.user_id}")
            .then()
            .status_code(200)
            .body("email_verified", False)
            .body("verification_email_sent", True)
        )

    @allure.title("Login with new account")
    def test_03_login(self):
        """Login with newly created account"""
        login_data = {
            "email": self.user_email,
            "password": "SecurePass123!"
        }

        response = (
            given()
            .base_uri(BASE_URL)
            .content_type("application/json")
            .body(login_data)
            .when()
            .post("/auth/login")
            .then()
            .status_code(200)
            .body_contains("token")
            .body_contains("refresh_token")
            .extract_json()
        )

        self.__class__.user_token = response["token"]

    @allure.title("Update user profile")
    def test_04_update_profile(self):
        """Update user profile information"""
        profile_update = {
            "name": "Updated Test User",
            "bio": "This is my test bio",
            "phone": "+1-555-0100",
            "preferences": {
                "newsletter": True,
                "notifications": True
            }
        }

        (
            given()
            .base_uri(BASE_URL)
            .header("Authorization", f"Bearer {self.user_token}")
            .content_type("application/json")
            .body(profile_update)
            .when()
            .put(f"/users/{self.user_id}/profile")
            .then()
            .status_code(200)
            .body("name", "Updated Test User")
            .body("bio", "This is my test bio")
        )

    @allure.title("Upload profile picture")
    def test_05_upload_profile_picture(self):
        """Upload profile picture"""
        # Note: File upload would require multipart/form-data support
        # This is a simplified example
        image_data = {"image_url": "https://example.com/profile.jpg"}

        (
            given()
            .base_uri(BASE_URL)
            .header("Authorization", f"Bearer {self.user_token}")
            .content_type("application/json")
            .body(image_data)
            .when()
            .post(f"/users/{self.user_id}/profile/picture")
            .then()
            .status_code(200)
            .body_contains("profile_picture_url")
        )

    @allure.title("Change password")
    def test_06_change_password(self):
        """Change user password"""
        password_change = {
            "current_password": "SecurePass123!",
            "new_password": "NewSecurePass456!",
            "new_password_confirmation": "NewSecurePass456!"
        }

        (
            given()
            .base_uri(BASE_URL)
            .header("Authorization", f"Bearer {self.user_token}")
            .content_type("application/json")
            .body(password_change)
            .when()
            .post(f"/users/{self.user_id}/change-password")
            .then()
            .status_code(200)
        )

    @allure.title("Login with new password")
    def test_07_login_with_new_password(self):
        """Verify login works with new password"""
        login_data = {
            "email": self.user_email,
            "password": "NewSecurePass456!"
        }

        (
            given()
            .base_uri(BASE_URL)
            .content_type("application/json")
            .body(login_data)
            .when()
            .post("/auth/login")
            .then()
            .status_code(200)
            .body_contains("token")
        )
```

### Search and Filter Functionality

```python
@allure.feature("Search")
class TestSearchFunctionality:
    """
    Test search and filtering capabilities
    """

    @allure.title("Basic text search")
    def test_basic_search(self):
        """Test basic keyword search"""
        response = (
            given()
            .base_uri(BASE_URL)
            .query_param("q", "laptop")
            .when()
            .get("/search")
            .then()
            .status_code(200)
            .extract_json()
        )

        assert len(response["results"]) > 0
        assert all("laptop" in item["name"].lower() or
                   "laptop" in item["description"].lower()
                   for item in response["results"])

    @allure.title("Search with filters")
    def test_search_with_filters(self):
        """Test search with category and price filters"""
        response = (
            given()
            .base_uri(BASE_URL)
            .query_param("q", "laptop")
            .query_param("category", "electronics")
            .query_param("min_price", 500)
            .query_param("max_price", 2000)
            .query_param("in_stock", True)
            .when()
            .get("/search")
            .then()
            .status_code(200)
            .extract_json()
        )

        # Validate all results meet criteria
        for item in response["results"]:
            assert item["category"] == "electronics"
            assert 500 <= item["price"] <= 2000
            assert item["in_stock"] is True

    @allure.title("Search with sorting")
    def test_search_with_sorting(self):
        """Test search results sorting"""
        # Sort by price ascending
        response_asc = (
            given()
            .base_uri(BASE_URL)
            .query_param("q", "laptop")
            .query_param("sort", "price_asc")
            .when()
            .get("/search")
            .then()
            .status_code(200)
            .extract_json()
        )

        prices_asc = [item["price"] for item in response_asc["results"]]
        assert prices_asc == sorted(prices_asc)

        # Sort by price descending
        response_desc = (
            given()
            .base_uri(BASE_URL)
            .query_param("q", "laptop")
            .query_param("sort", "price_desc")
            .when()
            .get("/search")
            .then()
            .status_code(200)
            .extract_json()
        )

        prices_desc = [item["price"] for item in response_desc["results"]]
        assert prices_desc == sorted(prices_desc, reverse=True)

    @allure.title("Search with pagination")
    def test_search_with_pagination(self):
        """Test paginated search results"""
        page_size = 10

        # Get first page
        page1 = (
            given()
            .base_uri(BASE_URL)
            .query_param("q", "laptop")
            .query_param("page", 1)
            .query_param("limit", page_size)
            .when()
            .get("/search")
            .then()
            .status_code(200)
            .extract_json()
        )

        assert len(page1["results"]) <= page_size
        assert page1["pagination"]["current_page"] == 1

        # Get second page
        page2 = (
            given()
            .base_uri(BASE_URL)
            .query_param("q", "laptop")
            .query_param("page", 2)
            .query_param("limit", page_size)
            .when()
            .get("/search")
            .then()
            .status_code(200)
            .extract_json()
        )

        # Verify different results
        page1_ids = {item["id"] for item in page1["results"]}
        page2_ids = {item["id"] for item in page2["results"]}
        assert page1_ids.isdisjoint(page2_ids)  # No overlap

    @allure.title("Autocomplete search")
    def test_autocomplete(self):
        """Test search autocomplete suggestions"""
        response = (
            given()
            .base_uri(BASE_URL)
            .query_param("q", "lap")  # Partial query
            .when()
            .get("/search/autocomplete")
            .then()
            .status_code(200)
            .time_less_than(200)  # Autocomplete must be fast
            .extract_json()
        )

        assert len(response["suggestions"]) > 0
        assert all("lap" in suggestion.lower()
                   for suggestion in response["suggestions"])
```

---

## Best Practices

### Use Test Fixtures

```python
import pytest

@pytest.fixture(scope="session")
def base_url():
    """Fixture for base URL"""
    return os.getenv("API_BASE_URL", "https://api.example.com")

@pytest.fixture(scope="session")
def admin_token():
    """Fixture for admin authentication token"""
    response = (
        given()
        .base_uri(os.getenv("API_BASE_URL"))
        .content_type("application/json")
        .body({"email": "admin@example.com", "password": "admin123"})
        .when()
        .post("/auth/login")
        .then()
        .status_code(200)
        .extract_json()
    )
    return response["token"]

@pytest.fixture
def test_user(base_url):
    """Fixture that creates a test user and cleans up after"""
    # Setup: Create user
    user_data = {
        "name": "Test User",
        "email": f"test_{int(time.time())}@example.com",
        "password": "testpass123"
    }

    response = (
        given()
        .base_uri(base_url)
        .content_type("application/json")
        .body(user_data)
        .when()
        .post("/users")
        .then()
        .status_code(201)
        .extract_json()
    )

    user_id = response["id"]

    # Provide user to test
    yield {"id": user_id, "email": user_data["email"]}

    # Teardown: Delete user
    (
        given()
        .base_uri(base_url)
        .when()
        .delete(f"/users/{user_id}")
    )

# Use fixtures in tests
def test_with_fixtures(base_url, admin_token, test_user):
    """Test using fixtures"""
    (
        given()
        .base_uri(base_url)
        .header("Authorization", f"Bearer {admin_token}")
        .when()
        .get(f"/users/{test_user['id']}")
        .then()
        .status_code(200)
        .body("email", test_user["email"])
    )
```

### Parameterized Tests

```python
@pytest.mark.parametrize("user_id,expected_name", [
    (1, "Alice"),
    (2, "Bob"),
    (3, "Charlie"),
    (4, "Diana"),
    (5, "Eve")
])
def test_multiple_users(user_id, expected_name):
    """Test multiple users with parameterization"""
    (
        given()
        .base_uri(BASE_URL)
        .when()
        .get(f"/users/{user_id}")
        .then()
        .status_code(200)
        .body("name", expected_name)
    )

@pytest.mark.parametrize("search_term,expected_count", [
    ("laptop", 10),
    ("phone", 15),
    ("tablet", 5)
])
def test_search_results(search_term, expected_count):
    """Test search returns expected number of results"""
    response = (
        given()
        .base_uri(BASE_URL)
        .query_param("q", search_term)
        .when()
        .get("/search")
        .then()
        .status_code(200)
        .extract_json()
    )

    assert len(response["results"]) >= expected_count
```

### Data-Driven Tests

```python
import csv

def load_test_data(filename):
    """Load test data from CSV file"""
    with open(filename, 'r') as f:
        reader = csv.DictReader(f)
        return list(reader)

# test_data.csv:
# email,password,expected_status
# valid@example.com,correctpass,200
# invalid@example.com,wrongpass,401
# missing@example.com,,400

test_data = load_test_data('test_data.csv')

@pytest.mark.parametrize("test_case", test_data)
def test_login_scenarios(test_case):
    """Test various login scenarios from CSV data"""
    login_data = {
        "email": test_case["email"],
        "password": test_case["password"]
    }

    (
        given()
        .base_uri(BASE_URL)
        .content_type("application/json")
        .body(login_data)
        .when()
        .post("/auth/login")
        .then()
        .status_code(int(test_case["expected_status"]))
    )
```

### Environment Configuration

```python
import os
from enum import Enum

class Environment(Enum):
    DEV = "https://api-dev.example.com"
    STAGING = "https://api-staging.example.com"
    PROD = "https://api.example.com"

def get_base_url():
    """Get base URL based on environment variable"""
    env = os.getenv("TEST_ENV", "DEV")
    return Environment[env].value

# Use in tests
BASE_URL = get_base_url()

def test_environment_aware():
    """Test that works across environments"""
    (
        given()
        .base_uri(BASE_URL)
        .when()
        .get("/health")
        .then()
        .status_code(200)
    )
```

### Logging and Debugging

```python
import logging

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def test_with_logging():
    """Test with detailed logging"""
    logger.info("Starting test: test_with_logging")

    request_body = {"name": "Test", "email": "test@example.com"}
    logger.debug(f"Request body: {json.dumps(request_body, indent=2)}")

    response = (
        given()
        .base_uri(BASE_URL)
        .content_type("application/json")
        .body(request_body)
        .when()
        .post("/users")
        .then()
        .status_code(201)
        .log()  # Log response details
        .extract()
    )

    logger.info(f"Response status: {response.status_code}")
    logger.debug(f"Response body: {json.dumps(response.json(), indent=2)}")
    logger.info("Test completed successfully")
```

### Reusable Helper Functions

```python
class APIHelpers:
    """Reusable helper functions for API testing"""

    @staticmethod
    def login_as_admin():
        """Login and return admin token"""
        response = (
            given()
            .base_uri(BASE_URL)
            .content_type("application/json")
            .body({"email": "admin@example.com", "password": "admin123"})
            .when()
            .post("/auth/login")
            .then()
            .status_code(200)
            .extract_json()
        )
        return response["token"]

    @staticmethod
    def create_test_user(name="Test User", email=None):
        """Create a test user and return user data"""
        if email is None:
            email = f"test_{int(time.time())}@example.com"

        user_data = {
            "name": name,
            "email": email,
            "password": "testpass123"
        }

        response = (
            given()
            .base_uri(BASE_URL)
            .content_type("application/json")
            .body(user_data)
            .when()
            .post("/users")
            .then()
            .status_code(201)
            .extract_json()
        )

        return response

    @staticmethod
    def delete_user(user_id, admin_token):
        """Delete a user"""
        (
            given()
            .base_uri(BASE_URL)
            .header("Authorization", f"Bearer {admin_token}")
            .when()
            .delete(f"/users/{user_id}")
            .then()
            .status_code(204)
        )

# Use helpers in tests
def test_with_helpers():
    """Test using helper functions"""
    admin_token = APIHelpers.login_as_admin()
    user = APIHelpers.create_test_user(name="John Doe")

    # Test something with the user
    (
        given()
        .base_uri(BASE_URL)
        .header("Authorization", f"Bearer {admin_token}")
        .when()
        .get(f"/users/{user['id']}")
        .then()
        .status_code(200)
    )

    # Cleanup
    APIHelpers.delete_user(user["id"], admin_token)
```

---

## Comparison with RestAssured (Java)

### RestAssured (Java)
```java
import static io.restassured.RestAssured.*;
import static org.hamcrest.Matchers.*;

@Test
public void testGetUser() {
    given()
        .baseUri("https://api.example.com")
        .header("Authorization", "Bearer token123")
    .when()
        .get("/users/1")
    .then()
        .statusCode(200)
        .body("name", equalTo("John Doe"))
        .body("email", equalTo("john@example.com"));
}
```

### Rebatedor (Python)
```python
def test_get_user():
    (
        given()
        .base_uri("https://api.example.com")
        .header("Authorization", "Bearer token123")
        .when()
        .get("/users/1")
        .then()
        .status_code(200)
        .body("name", "John Doe")
        .body("email", "john@example.com")
    )
```

The syntax is nearly identical! Python developers can leverage their existing RestAssured knowledge.

---

## Conclusion

This guide covers the most common API testing scenarios you'll encounter. The Rebatedor framework provides a familiar RestAssured-style interface that makes API testing in Python clean, readable, and maintainable.

### Key Takeaways:

1. **Fluent API**: Use the given-when-then pattern for readable tests
2. **Comprehensive Assertions**: Validate status codes, headers, and response bodies
3. **Allure Integration**: Get beautiful reports automatically
4. **Fixtures & Helpers**: Create reusable components
5. **Data-Driven**: Use parametrization for thorough testing
6. **Real-World Scenarios**: Test complete workflows, not just endpoints

### Next Steps:

1. Set up your test environment with Poetry
2. Start with basic GET/POST tests
3. Add authentication to your tests
4. Build complete CRUD test suites
5. Implement real-world workflow tests
6. Generate beautiful Allure reports

Happy Testing! 🚀
