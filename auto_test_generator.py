"""
Automatic Test Generator with File Watching
Monitors WireMock mappings directory and auto-generates pytest tests
"""

import time
import json
import argparse
from pathlib import Path
from typing import Set
from test_generator import WireMockTestGenerator


class AutoTestGenerator:
    """Watches for new WireMock mappings and auto-generates tests"""

    def __init__(self, mappings_dir: str, output_dir: str, base_url: str):
        self.mappings_dir = Path(mappings_dir)
        self.output_dir = Path(output_dir)
        self.base_url = base_url
        self.processed_files: Set[str] = set()

        # Create output directory if it doesn't exist
        self.output_dir.mkdir(parents=True, exist_ok=True)

        print(f"Auto Test Generator Started")
        print(f"Watching: {self.mappings_dir.absolute()}")
        print(f"Output: {self.output_dir.absolute()}")
        print(f"Base URL: {self.base_url}")
        print("-" * 60)

    def watch(self, interval: int = 2):
        """Watch for new mapping files and generate tests"""
        print(f"Watching for new mappings (checking every {interval}s)...")
        print("Press Ctrl+C to stop\n")

        try:
            # Process existing files first
            self._process_existing_files()

            # Watch for new files
            while True:
                self._check_for_new_files()
                time.sleep(interval)

        except KeyboardInterrupt:
            print("\n\nStopped watching. Generated tests are in:", self.output_dir.absolute())

    def _process_existing_files(self):
        """Process all existing mapping files"""
        if not self.mappings_dir.exists():
            print(f"Warning: Mappings directory does not exist yet: {self.mappings_dir}")
            return

        mapping_files = list(self.mappings_dir.glob("mapping-*.json"))

        if mapping_files:
            print(f"Found {len(mapping_files)} existing mapping files")
            for mapping_file in mapping_files:
                self._generate_test_for_mapping(mapping_file)
        else:
            print("No existing mappings found, waiting for new recordings...")

    def _check_for_new_files(self):
        """Check for new mapping files and generate tests"""
        if not self.mappings_dir.exists():
            return

        mapping_files = list(self.mappings_dir.glob("mapping-*.json"))

        for mapping_file in mapping_files:
            file_name = mapping_file.name

            if file_name not in self.processed_files:
                self._generate_test_for_mapping(mapping_file)

    def _generate_test_for_mapping(self, mapping_file: Path):
        """Generate a test file for a single mapping"""
        try:
            file_name = mapping_file.name

            # Read the mapping
            with open(mapping_file, 'r', encoding='utf-8') as f:
                mapping = json.load(f)

            request = mapping.get("request", {})
            response = mapping.get("response", {})

            method = request.get("method", "GET").upper()
            url = request.get("url", "/")
            status = response.get("status", 200)

            # Generate test file name based on mapping
            test_file_name = self._generate_test_filename(method, url, file_name)
            output_file = self.output_dir / test_file_name

            # Generate the test
            test_code = self._generate_single_test(mapping, mapping_file.name)

            # Write the test file
            output_file.write_text(test_code, encoding='utf-8')

            # Mark as processed
            self.processed_files.add(file_name)

            print(f"[OK] Generated: {test_file_name} ({method} {url} -> {status})")

        except Exception as e:
            print(f"[ERROR] Failed to generate test from {mapping_file.name}: {e}")

    def _generate_test_filename(self, method: str, url: str, mapping_name: str) -> str:
        """Generate a test filename"""
        # Clean URL for filename
        clean_url = url.replace("/", "_").replace("-", "_").replace("{", "").replace("}", "")
        clean_url = clean_url.strip("_")

        if not clean_url:
            clean_url = "root"

        return f"test_{method.lower()}_{clean_url}.py"

    def _generate_single_test(self, mapping: dict, mapping_filename: str) -> str:
        """Generate test code for a single mapping"""
        request = mapping.get("request", {})
        response = mapping.get("response", {})

        method = request.get("method", "GET").upper()
        url = request.get("url", "/")
        body_patterns = request.get("bodyPatterns", [])
        request_headers = request.get("headers", {})

        status = response.get("status", 200)
        response_headers = response.get("headers", {})

        # Generate test name
        test_name = self._generate_test_name(method, url)

        # Generate test body
        test_body = self._generate_test_body(
            method=method,
            url=url,
            body_patterns=body_patterns,
            request_headers=request_headers,
            expected_status=status,
            response_headers=response_headers
        )

        # Generate full test file
        return f'''"""
Auto-generated test from WireMock mapping
Mapping: {mapping_filename}
Method: {method} {url}
Expected Status: {status}
"""

import pytest
from api_test_framework import given


BASE_URL = "{self.base_url}"


{test_name}
{test_body}
'''

    def _generate_test_name(self, method: str, url: str) -> str:
        """Generate test function name"""
        clean_url = url.replace("/", "_").replace("-", "_").replace("{", "").replace("}", "")
        clean_url = clean_url.strip("_")

        if not clean_url:
            clean_url = "root"

        return f"def test_{method.lower()}_{clean_url}():"

    def _generate_test_body(
        self,
        method: str,
        url: str,
        body_patterns: list,
        request_headers: dict,
        expected_status: int,
        response_headers: dict
    ) -> str:
        """Generate test method body"""
        lines = []
        indent = "    "

        lines.append(f'{indent}"""')
        lines.append(f'{indent}Test: {method} {url}')
        lines.append(f'{indent}Expected Status: {expected_status}')
        lines.append(f'{indent}"""')

        lines.append(f"{indent}response = (")
        lines.append(f"{indent}    given()")
        lines.append(f'{indent}    .base_uri(BASE_URL)')

        # Add headers
        if "Content-Type" in request_headers or body_patterns:
            lines.append(f'{indent}    .content_type("application/json")')

        # Add body if present
        if body_patterns:
            for pattern in body_patterns:
                if "equalToJson" in pattern:
                    json_body = pattern["equalToJson"]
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

        # Add content type assertion
        if "Content-Type" in response_headers:
            content_type = response_headers["Content-Type"]
            if "application/json" in content_type:
                lines.append(f'{indent}    .content_type("application/json")')

        # Add body validation
        if expected_status in [200, 201]:
            lines.append(f'{indent}    .body_not_empty()')

        lines.append(f'{indent}    .extract()')
        lines.append(f'{indent})')
        lines.append(f'')
        lines.append(f'{indent}assert response.status_code == {expected_status}')

        return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(
        description='Auto-generate pytest tests from WireMock mappings in real-time'
    )
    parser.add_argument(
        '--mappings-dir',
        default='./wiremock/mappings',
        help='Directory containing WireMock mapping files'
    )
    parser.add_argument(
        '--output-dir',
        default='./tests',
        help='Output directory for generated tests'
    )
    parser.add_argument(
        '--base-url',
        default='https://jsonplaceholder.typicode.com',
        help='Base URL for the API tests'
    )
    parser.add_argument(
        '--interval',
        type=int,
        default=2,
        help='Interval in seconds to check for new mappings (default: 2)'
    )

    args = parser.parse_args()

    generator = AutoTestGenerator(
        mappings_dir=args.mappings_dir,
        output_dir=args.output_dir,
        base_url=args.base_url
    )

    generator.watch(interval=args.interval)


if __name__ == '__main__':
    main()
