"""
Auto-generated API tests from WireMock mappings
Generated using test_generator.py
"""

import pytest
from api_test_framework import given


BASE_URL = "https://jsonplaceholder.typicode.com"


def test_post_posts():
    """
    Test: POST /posts
    Expected Status: 201
    Mapping: mapping-posts-L79dX.json
    """
    response = (
        given()
        .base_uri(BASE_URL)
        .content_type("application/json")
        .body({
        "title": "Test Post",
        "body": "Testing POST with WireMock",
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

    # Additional custom assertions can be added here
    assert response.status_code == 201

def test_get_users_999():
    """
    Test: GET /users/999
    Expected Status: 404
    Mapping: mapping-users-42-iroa7.json
    """
    response = (
        given()
        .base_uri(BASE_URL)
        .when()
        .get("/users/999")
        .then()
        .status_code(404)
        .content_type("application/json")
        .extract()
    )

    # Additional custom assertions can be added here
    assert response.status_code == 404

