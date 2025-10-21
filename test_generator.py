"""
Automatic Test Generator from WireMock Mappings
Generates pytest tests from recorded WireMock stubs
"""

import json
import os
from pathlib import Path
from typing import List, Dict, Any


class WireMockTestGenerator:
    """Generates pytest tests from WireMock mapping files"""

    def __init__(self, mappings_dir: str, base_url: str):
        self.mappings_dir = Path(mappings_dir)
        self.base_url = base_url
        self.generated_tests = []

    def generate_all_tests(self, output_file: str = "tests"):
        """Generate pytest tests for all WireMock mappings"""

        if not self.mappings_dir.exists():
            raise ValueError(f"Mappings directory does not exist: {self.mappings_dir}")

        mapping_files = list(self.mappings_dir.glob("mapping-*.json"))

        if not mapping_files:
            raise ValueError(f"No mapping files found in {self.mappings_dir}")

        print(f"Found {len(mapping_files)} mapping files")

        # Create output directory
        output_dir = Path(output_file)
        output_dir.mkdir(parents=True, exist_ok=True)

        # Generate individual test files
        for mapping_file in mapping_files:
            try:
                test_code = self._generate_single_test_file(mapping_file)
                if test_code:
                    test_filename = self._generate_test_filename_from_mapping(mapping_file)
                    test_path = output_dir / test_filename
                    test_path.write_text(test_code, encoding='utf-8')
                    self.generated_tests.append(test_filename)
                    print(f"[OK] Generated: {test_filename}")
            except Exception as e:
                print(f"[ERROR] Failed to generate test from {mapping_file.name}: {e}")

        print(f"\nGenerated {len(self.generated_tests)} test files")
        print(f"Tests written to: {output_dir.absolute()}")

        return output_dir

    def _generate_header(self) -> str:
        """Generate the test file header with imports"""
        return f'''"""
Auto-generated API tests from WireMock mappings
Generated using test_generator.py
"""

import pytest
from api_test_framework import given


BASE_URL = "{self.base_url}"


'''

    def _generate_test_from_mapping(self, mapping_file: Path) -> str:
        """Generate a pytest test method from a WireMock mapping file"""

        with open(mapping_file, 'r', encoding='utf-8') as f:
            mapping = json.load(f)

        request = mapping.get("request", {})
        response = mapping.get("response", {})

        # Extract request details
        method = request.get("method", "GET").upper()
        url = request.get("url", "/")
        body_patterns = request.get("bodyPatterns", [])
        request_headers = request.get("headers", {})

        # Extract response details
        status = response.get("status", 200)
        response_headers = response.get("headers", {})

        # Load response body from __files if available
        response_body = None
        body_file_name = response.get("bodyFileName")
        if body_file_name:
            body_file_path = self.mappings_dir.parent / "__files" / body_file_name
            if body_file_path.exists():
                try:
                    with open(body_file_path, 'r', encoding='utf-8') as f:
                        response_body = json.load(f)
                except Exception as e:
                    print(f"[WARN] Could not load response body from {body_file_name}: {e}")

        # Generate test name
        test_name = self._generate_test_name(method, url, mapping_file.stem)

        # Generate test body
        test_body = self._generate_test_body(
            method=method,
            url=url,
            body_patterns=body_patterns,
            request_headers=request_headers,
            expected_status=status,
            response_headers=response_headers,
            mapping_id=mapping.get("id", ""),
            response_body=response_body
        )

        return f'''@allure.feature("API Testing")
@allure.story("{method} {url}")
@allure.title("Test {method} request to {url}")
@allure.description("Verify {method} request to {url} returns status {status}")
@allure.severity(allure.severity_level.NORMAL)
def {test_name}():
    """
    Test: {method} {url}
    Expected Status: {status}
    Mapping: {mapping_file.name}
    """
{test_body}'''

    def _generate_single_test_file(self, mapping_file: Path) -> str:
        """Generate a complete test file for a single mapping"""
        with open(mapping_file, 'r', encoding='utf-8') as f:
            mapping = json.load(f)

        request = mapping.get("request", {})
        response = mapping.get("response", {})

        method = request.get("method", "GET").upper()
        url = request.get("url", "/")
        status = response.get("status", 200)

        # Generate test method
        test_method = self._generate_test_from_mapping(mapping_file)

        return f'''"""
Auto-generated test from WireMock mapping
Mapping: {mapping_file.name}
Method: {method} {url}
Expected Status: {status}
"""

import json
import pytest
import allure
from api_test_framework import given


BASE_URL = "{self.base_url}"


{test_method}
'''

    def _generate_test_filename_from_mapping(self, mapping_file: Path) -> str:
        """Generate test filename from mapping file"""
        with open(mapping_file, 'r', encoding='utf-8') as f:
            mapping = json.load(f)

        request = mapping.get("request", {})
        method = request.get("method", "GET").upper()
        url = request.get("url", "/")

        return self._generate_test_filename(method, url, mapping_file.stem)

    def _generate_test_filename(self, method: str, url: str, file_stem: str) -> str:
        """Generate test filename"""
        clean_url = url.replace("/", "_").replace("-", "_").replace("{", "").replace("}", "")
        clean_url = clean_url.strip("_")

        if not clean_url:
            clean_url = "root"

        return f"test_{method.lower()}_{clean_url}.py"

    def _generate_test_name(self, method: str, url: str, file_stem: str = "") -> str:
        """Generate a valid Python test method name"""
        # Remove special characters and create a valid name
        clean_url = url.replace("/", "_").replace("-", "_").replace("{", "").replace("}", "")
        clean_url = clean_url.strip("_")

        if not clean_url:
            clean_url = "root"

        return f"test_{method.lower()}_{clean_url}"

    def _generate_test_body(
        self,
        method: str,
        url: str,
        body_patterns: List[Dict],
        request_headers: Dict,
        expected_status: int,
        response_headers: Dict,
        mapping_id: str,
        response_body: Dict = None
    ) -> str:
        """Generate the test method body"""

        lines = []
        indent = "    "

        # Build the request
        lines.append(f"{indent}response = (")
        lines.append(f"{indent}    given()")
        lines.append(f'{indent}    .base_uri(BASE_URL)')

        # Add custom headers from request
        headers_to_skip = {'Content-Type', 'Host', 'User-Agent', 'Accept-Encoding', 'Connection'}
        if request_headers:
            for header_name, header_value in request_headers.items():
                # Skip common headers that will be set automatically or are not needed
                if header_name not in headers_to_skip:
                    # Handle header patterns (equalTo, contains, etc.)
                    if isinstance(header_value, dict):
                        if "equalTo" in header_value:
                            lines.append(f'{indent}    .header("{header_name}", "{header_value["equalTo"]}")')
                        elif "matches" in header_value:
                            # For regex patterns, use a placeholder
                            lines.append(f'{indent}    .header("{header_name}", "PLACEHOLDER")  # Pattern: {header_value["matches"]}')
                    else:
                        lines.append(f'{indent}    .header("{header_name}", "{header_value}")')

        # Add Content-Type header
        if "Content-Type" in request_headers or body_patterns:
            lines.append(f'{indent}    .content_type("application/json")')

        # Add body if present
        if body_patterns:
            for pattern in body_patterns:
                if "equalToJson" in pattern:
                    json_body = pattern["equalToJson"]
                    # Parse and reformat for better readability
                    try:
                        body_dict = json.loads(json_body)
                        body_str = json.dumps(body_dict, indent=8)
                        lines.append(f'{indent}    .body({body_str})')
                    except:
                        lines.append(f'{indent}    .body({json_body})')

        lines.append(f'{indent}    .when()')

        # Add HTTP method
        method_lower = method.lower()
        lines.append(f'{indent}    .{method_lower}("{url}")')

        # Add assertions
        lines.append(f'{indent}    .then()')
        lines.append(f'{indent}    .status_code({expected_status})')

        # Add content type assertion if present
        if "Content-Type" in response_headers:
            content_type = response_headers["Content-Type"]
            if "application/json" in content_type:
                lines.append(f'{indent}    .content_type("application/json")')

        # Add body validation hint
        if expected_status in [200, 201]:
            lines.append(f'{indent}    .body_not_empty()')

        lines.append(f'{indent}    .extract()')
        lines.append(f'{indent})')
        lines.append(f'')

        # Add Allure step for request headers
        if request_headers:
            lines.append(f'{indent}# Attach request headers to Allure')
            lines.append(f'{indent}with allure.step("Request Headers"):')
            lines.append(f'{indent}    headers_dict = {{')
            for header_name, header_value in request_headers.items():
                if header_name not in {'Host', 'User-Agent', 'Accept-Encoding', 'Connection'}:
                    if isinstance(header_value, dict) and "equalTo" in header_value:
                        lines.append(f'{indent}        "{header_name}": "{header_value["equalTo"]}",')
                    elif not isinstance(header_value, dict):
                        lines.append(f'{indent}        "{header_name}": "{header_value}",')
            lines.append(f'{indent}    }}')
            lines.append(f'{indent}    allure.attach(json.dumps(headers_dict, indent=2), "Request Headers", allure.attachment_type.JSON)')
            lines.append(f'')

        # Add request/response logging info
        lines.append(f'{indent}# Request payload')
        if body_patterns:
            for pattern in body_patterns:
                if "equalToJson" in pattern:
                    try:
                        body_dict = json.loads(pattern["equalToJson"])
                        body_str = json.dumps(body_dict, indent=4)
                        lines.append(f'{indent}request_data = {json.dumps(body_dict)}')
                        lines.append(f'{indent}print("\\nRequest Body:")')
                        lines.append(f'{indent}print(json.dumps(request_data, indent=4))')
                        lines.append(f'{indent}')
                        lines.append(f'{indent}# Attach request body to Allure')
                        lines.append(f'{indent}with allure.step("Request Body"):')
                        lines.append(f'{indent}    allure.attach(json.dumps(request_data, indent=2), "Request Payload", allure.attachment_type.JSON)')
                        lines.append(f'{indent}')
                    except:
                        pass

        # Add response body assertions if available
        if response_body:
            lines.append(f'{indent}# Assert response payload')
            lines.append(f'{indent}response_json = response.json()')
            lines.append(f'{indent}print("\\nResponse Body:")')
            lines.append(f'{indent}print(json.dumps(response_json, indent=4))')
            lines.append(f'{indent}')
            lines.append(f'{indent}# Attach response to Allure')
            lines.append(f'{indent}with allure.step("Response Body"):')
            lines.append(f'{indent}    allure.attach(json.dumps(response_json, indent=2), "Response Payload", allure.attachment_type.JSON)')
            lines.append(f'{indent}')
            lines.append(f'{indent}# Attach status code')
            lines.append(f'{indent}with allure.step("Response Status"):')
            lines.append(f'{indent}    allure.attach(str(response.status_code), "Status Code", allure.attachment_type.TEXT)')
            lines.append(f'{indent}')

            for key, value in response_body.items():
                if isinstance(value, str):
                    lines.append(f'{indent}assert response_json["{key}"] == "{value}"')
                elif isinstance(value, int):
                    lines.append(f'{indent}assert response_json["{key}"] == {value}')
                elif isinstance(value, bool):
                    lines.append(f'{indent}assert response_json["{key}"] is {value}')
                else:
                    lines.append(f'{indent}assert response_json["{key}"] == {json.dumps(value)}')
        else:
            lines.append(f'{indent}# Additional custom assertions can be added here')

        lines.append(f'{indent}assert response.status_code == {expected_status}')

        return "\n".join(lines)


def main():
    """Main entry point for test generation"""
    import argparse

    parser = argparse.ArgumentParser(description='Generate pytest tests from WireMock mappings')
    parser.add_argument(
        '--mappings-dir',
        default='./wiremock/mappings',
        help='Directory containing WireMock mapping files'
    )
    parser.add_argument(
        '--base-url',
        default='https://jsonplaceholder.typicode.com',
        help='Base URL for the API tests'
    )
    parser.add_argument(
        '--output-dir',
        default='tests',
        help='Output directory for generated tests'
    )

    args = parser.parse_args()

    generator = WireMockTestGenerator(args.mappings_dir, args.base_url)
    output_dir = generator.generate_all_tests(args.output_dir)

    print(f"\nSuccess! Run tests with:")
    print(f"  pytest {output_dir} -v")


if __name__ == '__main__':
    main()
