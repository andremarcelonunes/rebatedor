"""
RestAssured-style API Testing Framework for Python
Provides a fluent interface for API testing similar to Java's RestAssured
"""

import requests
import json
from typing import Any, Dict, Optional, Union
from requests import Response


class ApiTest:
    """Fluent API test builder similar to RestAssured"""

    def __init__(self):
        self.base_url = ""
        self.headers = {}
        self.query_params = {}
        self.body_data = None
        self.response: Optional[Response] = None

    @staticmethod
    def given() -> 'ApiTest':
        """Start building an API test - similar to RestAssured's given()"""
        return ApiTest()

    def base_uri(self, url: str) -> 'ApiTest':
        """Set the base URL for the request"""
        self.base_url = url
        return self

    def header(self, key: str, value: str) -> 'ApiTest':
        """Add a header to the request"""
        self.headers[key] = value
        return self

    def headers(self, headers_dict: Dict[str, str]) -> 'ApiTest':
        """Add multiple headers at once"""
        self.headers.update(headers_dict)
        return self

    def content_type(self, content_type: str) -> 'ApiTest':
        """Set Content-Type header"""
        return self.header("Content-Type", content_type)

    def accept(self, accept_type: str) -> 'ApiTest':
        """Set Accept header"""
        return self.header("Accept", accept_type)

    def query_param(self, key: str, value: Any) -> 'ApiTest':
        """Add a query parameter"""
        self.query_params[key] = value
        return self

    def query_params(self, params_dict: Dict[str, Any]) -> 'ApiTest':
        """Add multiple query parameters at once"""
        self.query_params.update(params_dict)
        return self

    def body(self, body: Union[Dict, str]) -> 'ApiTest':
        """Set the request body"""
        self.body_data = body
        return self

    def when(self) -> 'ApiTest':
        """Transition word for readability - does nothing"""
        return self

    def get(self, path: str = "") -> 'ApiTest':
        """Execute GET request"""
        url = f"{self.base_url}{path}"
        self.response = requests.get(
            url,
            headers=self.headers,
            params=self.query_params
        )
        return self

    def post(self, path: str = "") -> 'ApiTest':
        """Execute POST request"""
        url = f"{self.base_url}{path}"

        # Determine how to send the body
        if isinstance(self.body_data, dict):
            if self.headers.get("Content-Type") == "application/json":
                self.response = requests.post(url, json=self.body_data, headers=self.headers, params=self.query_params)
            else:
                self.response = requests.post(url, data=self.body_data, headers=self.headers, params=self.query_params)
        elif isinstance(self.body_data, str):
            self.response = requests.post(url, data=self.body_data, headers=self.headers, params=self.query_params)
        else:
            self.response = requests.post(url, headers=self.headers, params=self.query_params)

        return self

    def put(self, path: str = "") -> 'ApiTest':
        """Execute PUT request"""
        url = f"{self.base_url}{path}"

        if isinstance(self.body_data, dict):
            if self.headers.get("Content-Type") == "application/json":
                self.response = requests.put(url, json=self.body_data, headers=self.headers, params=self.query_params)
            else:
                self.response = requests.put(url, data=self.body_data, headers=self.headers, params=self.query_params)
        else:
            self.response = requests.put(url, data=self.body_data, headers=self.headers, params=self.query_params)

        return self

    def delete(self, path: str = "") -> 'ApiTest':
        """Execute DELETE request"""
        url = f"{self.base_url}{path}"
        self.response = requests.delete(
            url,
            headers=self.headers,
            params=self.query_params
        )
        return self

    def patch(self, path: str = "") -> 'ApiTest':
        """Execute PATCH request"""
        url = f"{self.base_url}{path}"

        if isinstance(self.body_data, dict):
            if self.headers.get("Content-Type") == "application/json":
                self.response = requests.patch(url, json=self.body_data, headers=self.headers, params=self.query_params)
            else:
                self.response = requests.patch(url, data=self.body_data, headers=self.headers, params=self.query_params)
        else:
            self.response = requests.patch(url, data=self.body_data, headers=self.headers, params=self.query_params)

        return self

    def then(self) -> 'ResponseValidator':
        """Start validating the response"""
        if self.response is None:
            raise ValueError("No request has been made yet. Call a request method (get, post, etc.) first.")
        return ResponseValidator(self.response)


class ResponseValidator:
    """Validates API responses with fluent interface"""

    def __init__(self, response: Response):
        self.response = response
        self._json_cache = None

    def status_code(self, expected_code: int) -> 'ResponseValidator':
        """Assert the status code"""
        actual = self.response.status_code
        assert actual == expected_code, \
            f"Expected status code {expected_code} but got {actual}"
        return self

    def status_code_is(self, expected_code: int) -> 'ResponseValidator':
        """Alias for status_code"""
        return self.status_code(expected_code)

    def header(self, header_name: str, expected_value: str) -> 'ResponseValidator':
        """Assert a header value"""
        actual = self.response.headers.get(header_name)
        assert actual == expected_value, \
            f"Expected header '{header_name}' to be '{expected_value}' but got '{actual}'"
        return self

    def header_exists(self, header_name: str) -> 'ResponseValidator':
        """Assert that a header exists"""
        assert header_name in self.response.headers, \
            f"Expected header '{header_name}' to exist but it doesn't"
        return self

    def content_type(self, expected_type: str) -> 'ResponseValidator':
        """Assert Content-Type header"""
        actual = self.response.headers.get("Content-Type", "")
        assert expected_type in actual, \
            f"Expected Content-Type to contain '{expected_type}' but got '{actual}'"
        return self

    def body(self, key: str, expected_value: Any) -> 'ResponseValidator':
        """Assert a value in the JSON response body"""
        json_data = self._get_json()

        # Support nested keys with dot notation (e.g., "user.name")
        keys = key.split(".")
        actual = json_data

        for k in keys:
            if isinstance(actual, dict):
                actual = actual.get(k)
            else:
                raise ValueError(f"Cannot access key '{k}' in non-dict value")

        assert actual == expected_value, \
            f"Expected body['{key}'] to be '{expected_value}' but got '{actual}'"
        return self

    def body_contains(self, key: str) -> 'ResponseValidator':
        """Assert that a key exists in the JSON response"""
        json_data = self._get_json()
        assert key in json_data, \
            f"Expected body to contain key '{key}' but it doesn't"
        return self

    def body_matches(self, expected_body: Dict) -> 'ResponseValidator':
        """Assert the entire response body matches"""
        json_data = self._get_json()
        assert json_data == expected_body, \
            f"Expected body to match but got differences:\nExpected: {expected_body}\nActual: {json_data}"
        return self

    def body_not_empty(self) -> 'ResponseValidator':
        """Assert that the response body is not empty"""
        assert self.response.text, "Expected response body to not be empty"
        return self

    def time_less_than(self, milliseconds: int) -> 'ResponseValidator':
        """Assert response time is less than specified milliseconds"""
        elapsed_ms = self.response.elapsed.total_seconds() * 1000
        assert elapsed_ms < milliseconds, \
            f"Expected response time to be less than {milliseconds}ms but got {elapsed_ms:.2f}ms"
        return self

    def extract(self) -> Any:
        """Extract the response for further processing"""
        return self.response

    def extract_json(self) -> Dict:
        """Extract the JSON response"""
        return self._get_json()

    def log(self) -> 'ResponseValidator':
        """Log the response details"""
        print(f"\n=== Response ===")
        print(f"Status Code: {self.response.status_code}")
        print(f"Headers: {dict(self.response.headers)}")
        print(f"Body: {self.response.text}")
        return self

    def _get_json(self) -> Dict:
        """Get JSON response with caching"""
        if self._json_cache is None:
            try:
                self._json_cache = self.response.json()
            except json.JSONDecodeError:
                raise ValueError(f"Response is not valid JSON: {self.response.text}")
        return self._json_cache


# Convenience alias similar to RestAssured
given = ApiTest.given
