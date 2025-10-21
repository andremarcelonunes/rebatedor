"""
Auto-generated test from WireMock mapping
Mapping: mapping-users-1-t8KPh.json
Method: GET /users/1
Expected Status: 200
"""

import json
import pytest
import allure
from api_test_framework import given


BASE_URL = "https://jsonplaceholder.typicode.com"


@allure.feature("API Testing")
@allure.story("GET /users/1")
@allure.title("Test GET request to /users/1")
@allure.description("Verify GET request to /users/1 returns status 200")
@allure.severity(allure.severity_level.NORMAL)
def test_get_users_1():
    """
    Test: GET /users/1
    Expected Status: 200
    Mapping: mapping-users-1-t8KPh.json
    """
    response = (
        given()
        .base_uri(BASE_URL)
        .header("Authorization", "Bearer test-token-xyz")
        .header("X-API-Key", "api-key-12345")
        .header("X-Client-ID", "client-abc")
        .when()
        .get("/users/1")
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
    assert response_json["name"] == "Leanne Graham"
    assert response_json["username"] == "Bret"
    assert response_json["email"] == "Sincere@april.biz"
    assert response_json["address"] == {"street": "Kulas Light", "suite": "Apt. 556", "city": "Gwenborough", "zipcode": "92998-3874", "geo": {"lat": "-37.3159", "lng": "81.1496"}}
    assert response_json["phone"] == "1-770-736-8031 x56442"
    assert response_json["website"] == "hildegard.org"
    assert response_json["company"] == {"name": "Romaguera-Crona", "catchPhrase": "Multi-layered client-server neural-net", "bs": "harness real-time e-markets"}
    assert response.status_code == 200
