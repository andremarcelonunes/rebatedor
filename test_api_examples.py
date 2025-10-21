"""
Example API tests using RestAssured-style framework
This demonstrates manual test creation with the fluent API
"""

import pytest
from api_test_framework import given


BASE_URL = "https://jsonplaceholder.typicode.com"


def test_get_all_posts():
    """Test fetching all posts"""
    (
        given()
        .base_uri(BASE_URL)
        .when()
        .get("/posts")
        .then()
        .status_code(200)
        .content_type("application/json")
        .body_not_empty()
    )


def test_get_single_post():
    """Test fetching a single post by ID"""
    response = (
        given()
        .base_uri(BASE_URL)
        .when()
        .get("/posts/1")
        .then()
        .status_code(200)
        .content_type("application/json")
        .body("userId", 1)
        .body("id", 1)
        .extract_json()
    )

    # Custom assertions on the response
    assert "title" in response
    assert "body" in response
    assert len(response["title"]) > 0


def test_create_post():
    """Test creating a new post"""
    new_post = {
        "title": "My Test Post",
        "body": "This is a test post body",
        "userId": 1
    }

    response = (
        given()
        .base_uri(BASE_URL)
        .content_type("application/json")
        .body(new_post)
        .when()
        .post("/posts")
        .then()
        .status_code(201)
        .content_type("application/json")
        .body("title", "My Test Post")
        .body("body", "This is a test post body")
        .body("userId", 1)
        .extract_json()
    )

    # Verify the post was created with an ID
    assert "id" in response
    assert response["id"] == 101  # JSONPlaceholder returns 101 for created posts


def test_update_post():
    """Test updating an existing post"""
    updated_post = {
        "id": 1,
        "title": "Updated Title",
        "body": "Updated body content",
        "userId": 1
    }

    (
        given()
        .base_uri(BASE_URL)
        .content_type("application/json")
        .body(updated_post)
        .when()
        .put("/posts/1")
        .then()
        .status_code(200)
        .body("title", "Updated Title")
        .body("body", "Updated body content")
    )


def test_delete_post():
    """Test deleting a post"""
    (
        given()
        .base_uri(BASE_URL)
        .when()
        .delete("/posts/1")
        .then()
        .status_code(200)
    )


def test_get_user_posts():
    """Test fetching posts for a specific user with query params"""
    (
        given()
        .base_uri(BASE_URL)
        .query_param("userId", 1)
        .when()
        .get("/posts")
        .then()
        .status_code(200)
        .content_type("application/json")
        .body_not_empty()
    )


def test_response_time():
    """Test that API responds within acceptable time"""
    (
        given()
        .base_uri(BASE_URL)
        .when()
        .get("/posts/1")
        .then()
        .status_code(200)
        .time_less_than(2000)  # Response should be under 2 seconds
    )


def test_non_existent_resource():
    """Test fetching a non-existent resource returns 404"""
    (
        given()
        .base_uri(BASE_URL)
        .when()
        .get("/posts/99999")
        .then()
        .status_code(404)
    )


def test_with_custom_headers():
    """Test request with custom headers"""
    (
        given()
        .base_uri(BASE_URL)
        .header("X-Custom-Header", "test-value")
        .accept("application/json")
        .when()
        .get("/posts/1")
        .then()
        .status_code(200)
    )


def test_extract_and_validate():
    """Test extracting response for complex validation"""
    json_response = (
        given()
        .base_uri(BASE_URL)
        .when()
        .get("/users/1")
        .then()
        .status_code(200)
        .extract_json()
    )

    # Complex assertions on extracted data
    assert json_response["id"] == 1
    assert "name" in json_response
    assert "email" in json_response
    assert "@" in json_response["email"]
    assert "address" in json_response
    assert "geo" in json_response["address"]


@pytest.mark.parametrize("post_id", [1, 2, 3, 4, 5])
def test_multiple_posts_parametrized(post_id):
    """Test fetching multiple posts using parametrization"""
    (
        given()
        .base_uri(BASE_URL)
        .when()
        .get(f"/posts/{post_id}")
        .then()
        .status_code(200)
        .body("id", post_id)
    )
