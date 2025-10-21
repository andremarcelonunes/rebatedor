"""
Add Request Headers to WireMock Mapping Files

This script adds custom request headers to WireMock mapping files after recording.
WireMock doesn't record request headers by default, so this script helps you
add them manually for test generation.

Usage:
    python add_headers_to_mappings.py --mappings-dir ./wiremock/mappings

    With custom headers:
    python add_headers_to_mappings.py \
        --mappings-dir ./wiremock/mappings \
        --header "Authorization:Bearer token123" \
        --header "X-API-Key:api-key-456"

    Interactive mode:
    python add_headers_to_mappings.py --mappings-dir ./wiremock/mappings --interactive
"""

import json
import argparse
from pathlib import Path
from typing import Dict, List


class HeaderInjector:
    """Adds request headers to WireMock mapping files"""

    def __init__(self, mappings_dir: str):
        self.mappings_dir = Path(mappings_dir)

    def add_headers_to_all_mappings(self, headers: Dict[str, str], interactive: bool = False):
        """Add headers to all mapping files in directory"""

        if not self.mappings_dir.exists():
            raise ValueError(f"Mappings directory does not exist: {self.mappings_dir}")

        mapping_files = list(self.mappings_dir.glob("mapping-*.json"))

        if not mapping_files:
            print(f"No mapping files found in {self.mappings_dir}")
            return

        print(f"Found {len(mapping_files)} mapping files")

        for mapping_file in mapping_files:
            try:
                if interactive:
                    print(f"\n[FILE] {mapping_file.name}")
                    choice = input("Add headers to this file? (y/n/skip all): ").lower()
                    if choice == 'skip all':
                        break
                    if choice != 'y':
                        print("Skipped")
                        continue

                updated = self._add_headers_to_mapping(mapping_file, headers)
                if updated:
                    print(f"[OK] Updated: {mapping_file.name}")
                else:
                    print(f"[INFO] Already has headers: {mapping_file.name}")
            except Exception as e:
                print(f"[ERROR] Failed to update {mapping_file.name}: {e}")

        print(f"\nDone! Process completed.")

    def _add_headers_to_mapping(self, mapping_file: Path, headers: Dict[str, str]) -> bool:
        """Add headers to a single mapping file"""

        with open(mapping_file, 'r', encoding='utf-8') as f:
            mapping = json.load(f)

        request = mapping.get("request", {})

        # Check if headers already exist
        if "headers" in request and request["headers"]:
            # Merge new headers with existing ones
            existing_headers = request["headers"]
            for header_name, header_value in headers.items():
                if header_name not in existing_headers:
                    existing_headers[header_name] = {"equalTo": header_value}
        else:
            # Add new headers section
            request["headers"] = {
                name: {"equalTo": value}
                for name, value in headers.items()
            }

        # Save updated mapping
        with open(mapping_file, 'w', encoding='utf-8') as f:
            json.dump(mapping, f, indent=2, ensure_ascii=False)

        return True

    def show_mapping_info(self, mapping_file: Path):
        """Display information about a mapping file"""

        with open(mapping_file, 'r', encoding='utf-8') as f:
            mapping = json.load(f)

        request = mapping.get("request", {})
        method = request.get("method", "UNKNOWN")
        url = request.get("url", "UNKNOWN")
        existing_headers = request.get("headers", {})

        print(f"\n{'='*60}")
        print(f"File: {mapping_file.name}")
        print(f"Method: {method}")
        print(f"URL: {url}")

        if existing_headers:
            print(f"Existing Headers:")
            for name, value in existing_headers.items():
                if isinstance(value, dict):
                    print(f"  - {name}: {value.get('equalTo', value)}")
                else:
                    print(f"  - {name}: {value}")
        else:
            print("Existing Headers: None")
        print(f"{'='*60}")


def parse_headers_from_args(header_args: List[str]) -> Dict[str, str]:
    """Parse headers from command line arguments

    Format: "Header-Name:Header-Value"
    Example: "Authorization:Bearer token123"
    """
    headers = {}

    for header_arg in header_args:
        if ':' not in header_arg:
            print(f"[WARN] Invalid header format (missing ':'): {header_arg}")
            continue

        parts = header_arg.split(':', 1)
        header_name = parts[0].strip()
        header_value = parts[1].strip()

        headers[header_name] = header_value

    return headers


def interactive_mode(injector: HeaderInjector):
    """Interactive mode to add headers"""

    print("\n=== Interactive Header Injection Mode ===\n")

    # Get list of mapping files
    mapping_files = list(injector.mappings_dir.glob("mapping-*.json"))

    if not mapping_files:
        print(f"No mapping files found in {injector.mappings_dir}")
        return

    print(f"Found {len(mapping_files)} mapping files\n")

    # Show all mappings
    for i, mapping_file in enumerate(mapping_files, 1):
        print(f"{i}. {mapping_file.name}")
        injector.show_mapping_info(mapping_file)

    # Get headers from user
    print("\nEnter headers to add (one per line)")
    print("Format: Header-Name: Header-Value")
    print("Example: Authorization: Bearer token123")
    print("Press Enter on empty line when done:\n")

    headers = {}
    while True:
        line = input("> ").strip()
        if not line:
            break

        if ':' not in line:
            print("Invalid format. Use: Header-Name: Header-Value")
            continue

        parts = line.split(':', 1)
        header_name = parts[0].strip()
        header_value = parts[1].strip()

        headers[header_name] = header_value
        print(f"Added: {header_name}")

    if not headers:
        print("\nNo headers entered. Exiting.")
        return

    # Confirm
    print(f"\nHeaders to add:")
    for name, value in headers.items():
        print(f"  {name}: {value}")

    confirm = input("\nAdd these headers to all mappings? (y/n): ").lower()
    if confirm != 'y':
        print("Cancelled")
        return

    # Add headers
    injector.add_headers_to_all_mappings(headers, interactive=False)


def main():
    parser = argparse.ArgumentParser(
        description='Add request headers to WireMock mapping files',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Interactive mode
  python add_headers_to_mappings.py --mappings-dir ./wiremock/mappings --interactive

  # Add single header to all mappings
  python add_headers_to_mappings.py \\
    --mappings-dir ./wiremock/mappings \\
    --header "Authorization:Bearer token123"

  # Add multiple headers
  python add_headers_to_mappings.py \\
    --mappings-dir ./wiremock/mappings \\
    --header "Authorization:Bearer token123" \\
    --header "X-API-Key:api-key-456" \\
    --header "X-Request-ID:req-123"
        """
    )

    parser.add_argument(
        '--mappings-dir',
        default='./wiremock/mappings',
        help='Directory containing WireMock mapping files'
    )

    parser.add_argument(
        '--header',
        action='append',
        dest='headers',
        help='Header to add (format: "Name:Value"). Can be used multiple times.'
    )

    parser.add_argument(
        '--interactive',
        action='store_true',
        help='Interactive mode - prompts for headers and confirmation'
    )

    args = parser.parse_args()

    injector = HeaderInjector(args.mappings_dir)

    if args.interactive:
        interactive_mode(injector)
    elif args.headers:
        headers = parse_headers_from_args(args.headers)
        if headers:
            print(f"\nAdding headers to mappings:")
            for name, value in headers.items():
                print(f"  {name}: {value}")
            print()
            injector.add_headers_to_all_mappings(headers)
        else:
            print("No valid headers provided")
    else:
        print("No headers specified. Use --header or --interactive mode.")
        print("\nExamples:")
        print('  python add_headers_to_mappings.py --mappings-dir ./wiremock/mappings --interactive')
        print('  python add_headers_to_mappings.py --mappings-dir ./wiremock/mappings --header "Authorization:Bearer token"')


if __name__ == '__main__':
    main()
