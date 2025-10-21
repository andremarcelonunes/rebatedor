"""
Auto-generated test from WireMock mapping
Mapping: mapping-posts-1-uRj7C.json
Method: PUT /posts/1
Expected Status: 200
"""

import json
import pytest
import allure
from api_test_framework import given


BASE_URL = "https://jsonplaceholder.typicode.com"


@allure.feature("API Testing")
@allure.story("PUT /posts/1")
@allure.title("Test PUT request to /posts/1")
@allure.description("Verify PUT request to /posts/1 returns status 200")
@allure.severity(allure.severity_level.NORMAL)
def test_put_posts_1():
    """
    Test: PUT /posts/1
    Expected Status: 200
    Mapping: mapping-posts-1-uRj7C.json
    """
    response = (
        given()
        .base_uri(BASE_URL)
        .header("Authorization", "Bearer test-token-xyz")
        .header("X-API-Key", "api-key-12345")
        .header("X-Client-ID", "client-abc")
        .content_type("application/json")
        .body({
        "id": 1,
        "title": "Updated Test Report",
        "body": "Final test suite completed",
        "userId": 30
})
        .when()
        .put("/posts/1")
        .then()
        .status_code(200)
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
    request_data = {"id": 1, "title": "Updated Test Report", "body": "Final test suite completed", "userId": 30}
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
    
    assert response_json["id"] == 1
    assert response_json["title"] == "Updated Test Report"
    assert response_json["body"] == "Final test suite completed"
    assert response_json["userId"] == 30
    assert response.status_code == 200
