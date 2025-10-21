"""
Auto-generated test from WireMock mapping
Mapping: mapping-posts-GO78I.json
Method: POST /posts
Expected Status: 201
"""

import json
import pytest
import allure
from api_test_framework import given


BASE_URL = "https://jsonplaceholder.typicode.com"


@allure.feature("API Testing")
@allure.story("POST /posts")
@allure.title("Test POST request to /posts")
@allure.description("Verify POST request to /posts returns status 201")
@allure.severity(allure.severity_level.NORMAL)
def test_post_posts():
    """
    Test: POST /posts
    Expected Status: 201
    Mapping: mapping-posts-GO78I.json
    """
    response = (
        given()
        .base_uri(BASE_URL)
        .header("Authorization", "Bearer test-token-xyz")
        .header("X-API-Key", "api-key-12345")
        .header("X-Client-ID", "client-abc")
        .content_type("application/json")
        .body({
        "title": "API Testing Report",
        "body": "Creating comprehensive test suite",
        "userId": 25
})
        .when()
        .post("/posts")
        .then()
        .status_code(201)
        .content_type("application/json")
        .body_not_empty()
        .extract()
    )

    # Attach request headers to Allure
    with allure.step("Request Headers"):
        headers_dict = {
            "Authorization": "Bearer test-token-xyz",
            "X-API-Key": "api-key-12345",
            "X-Client-ID": "client-abc",
        }
        allure.attach(json.dumps(headers_dict, indent=2), "Request Headers", allure.attachment_type.JSON)

    # Request payload
    request_data = {"title": "API Testing Report", "body": "Creating comprehensive test suite", "userId": 25}
    print("\nRequest Body:")
    print(json.dumps(request_data, indent=4))
    
    # Attach request body to Allure
    with allure.step("Request Body"):
        allure.attach(json.dumps(request_data, indent=2), "Request Payload", allure.attachment_type.JSON)
    
    # Assert response payload
    response_json = response.json()
    print("\nResponse Body:")
    print(json.dumps(response_json, indent=4))
    
    # Attach response to Allure
    with allure.step("Response Body"):
        allure.attach(json.dumps(response_json, indent=2), "Response Payload", allure.attachment_type.JSON)
    
    # Attach status code
    with allure.step("Response Status"):
        allure.attach(str(response.status_code), "Status Code", allure.attachment_type.TEXT)
    
    assert response_json["title"] == "API Testing Report"
    assert response_json["body"] == "Creating comprehensive test suite"
    assert response_json["userId"] == 25
    assert response_json["id"] == 101
    assert response.status_code == 201
