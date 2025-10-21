"""
Simple HTML Test Report Generator
Generates a basic HTML report from Allure JSON results without needing Java/Allure CLI
"""

import json
import os
from pathlib import Path
from datetime import datetime


def generate_html_report(results_dir="allure-results", output_file="test-report.html"):
    """Generate simple HTML report from Allure JSON results"""

    results_path = Path(results_dir)

    if not results_path.exists():
        print(f"Error: Directory {results_dir} does not exist")
        return

    # Read all JSON result files
    test_results = []
    for json_file in results_path.glob("*-result.json"):
        try:
            with open(json_file, 'r', encoding='utf-8') as f:
                result = json.load(f)
                test_results.append(result)
        except Exception as e:
            print(f"Error reading {json_file}: {e}")

    if not test_results:
        print(f"No test results found in {results_dir}")
        return

    # Count statistics
    total_tests = len(test_results)
    passed = sum(1 for r in test_results if r.get('status') == 'passed')
    failed = sum(1 for r in test_results if r.get('status') == 'failed')
    skipped = sum(1 for r in test_results if r.get('status') == 'skipped')

    # Calculate total duration
    total_duration = sum(
        (r.get('stop', 0) - r.get('start', 0)) / 1000
        for r in test_results
    )

    # Generate HTML
    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Test Report - Rebatedor API Test Framework</title>
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}

        body {{
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            padding: 20px;
            color: #333;
        }}

        .container {{
            max-width: 1200px;
            margin: 0 auto;
            background: white;
            border-radius: 10px;
            box-shadow: 0 10px 40px rgba(0,0,0,0.2);
            overflow: hidden;
        }}

        .header {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 30px;
            text-align: center;
        }}

        .header h1 {{
            font-size: 2.5em;
            margin-bottom: 10px;
        }}

        .header p {{
            font-size: 1.1em;
            opacity: 0.9;
        }}

        .stats {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 20px;
            padding: 30px;
            background: #f8f9fa;
        }}

        .stat-card {{
            background: white;
            padding: 20px;
            border-radius: 8px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
            text-align: center;
        }}

        .stat-card h3 {{
            font-size: 2em;
            margin-bottom: 10px;
        }}

        .stat-card p {{
            color: #666;
            font-size: 1.1em;
        }}

        .stat-card.passed h3 {{ color: #28a745; }}
        .stat-card.failed h3 {{ color: #dc3545; }}
        .stat-card.skipped h3 {{ color: #ffc107; }}
        .stat-card.total h3 {{ color: #667eea; }}
        .stat-card.duration h3 {{ color: #17a2b8; }}

        .tests {{
            padding: 30px;
        }}

        .test-item {{
            background: white;
            border: 1px solid #e0e0e0;
            border-radius: 8px;
            padding: 20px;
            margin-bottom: 20px;
            transition: box-shadow 0.3s;
        }}

        .test-item:hover {{
            box-shadow: 0 4px 15px rgba(0,0,0,0.1);
        }}

        .test-header {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 15px;
        }}

        .test-name {{
            font-size: 1.3em;
            font-weight: bold;
            color: #333;
        }}

        .test-status {{
            padding: 5px 15px;
            border-radius: 20px;
            font-weight: bold;
            text-transform: uppercase;
            font-size: 0.9em;
        }}

        .status-passed {{
            background: #d4edda;
            color: #155724;
        }}

        .status-failed {{
            background: #f8d7da;
            color: #721c24;
        }}

        .status-skipped {{
            background: #fff3cd;
            color: #856404;
        }}

        .test-description {{
            color: #666;
            margin-bottom: 10px;
            white-space: pre-line;
        }}

        .test-details {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 10px;
            margin-top: 15px;
            padding-top: 15px;
            border-top: 1px solid #e0e0e0;
        }}

        .test-detail {{
            display: flex;
            align-items: center;
            gap: 10px;
        }}

        .test-detail-label {{
            font-weight: bold;
            color: #666;
        }}

        .test-detail-value {{
            color: #333;
        }}

        .footer {{
            background: #f8f9fa;
            padding: 20px;
            text-align: center;
            color: #666;
            border-top: 1px solid #e0e0e0;
        }}

        .footer a {{
            color: #667eea;
            text-decoration: none;
        }}

        .footer a:hover {{
            text-decoration: underline;
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🚀 API Test Report</h1>
            <p>Rebatedor - RestAssured for Python</p>
            <p>{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
        </div>

        <div class="stats">
            <div class="stat-card total">
                <h3>{total_tests}</h3>
                <p>Total Tests</p>
            </div>
            <div class="stat-card passed">
                <h3>{passed}</h3>
                <p>Passed</p>
            </div>
            <div class="stat-card failed">
                <h3>{failed}</h3>
                <p>Failed</p>
            </div>
            <div class="stat-card skipped">
                <h3>{skipped}</h3>
                <p>Skipped</p>
            </div>
            <div class="stat-card duration">
                <h3>{total_duration:.2f}s</h3>
                <p>Duration</p>
            </div>
        </div>

        <div class="tests">
            <h2 style="margin-bottom: 20px;">Test Results</h2>
"""

    # Add test results
    for result in test_results:
        status = result.get('status', 'unknown')
        name = result.get('name', 'Unknown Test')
        description = result.get('description', '')
        full_name = result.get('fullName', '')

        # Calculate duration
        start = result.get('start', 0)
        stop = result.get('stop', 0)
        duration = (stop - start) / 1000 if start and stop else 0

        # Get labels
        labels = {label['name']: label['value'] for label in result.get('labels', [])}
        suite = labels.get('suite', 'N/A')
        package = labels.get('package', 'N/A')

        status_class = f"status-{status}"

        html += f"""
            <div class="test-item">
                <div class="test-header">
                    <div class="test-name">{name}</div>
                    <div class="test-status {status_class}">{status}</div>
                </div>
                <div class="test-description">{description}</div>
                <div class="test-details">
                    <div class="test-detail">
                        <span class="test-detail-label">Suite:</span>
                        <span class="test-detail-value">{suite}</span>
                    </div>
                    <div class="test-detail">
                        <span class="test-detail-label">Package:</span>
                        <span class="test-detail-value">{package}</span>
                    </div>
                    <div class="test-detail">
                        <span class="test-detail-label">Duration:</span>
                        <span class="test-detail-value">{duration:.3f}s</span>
                    </div>
                    <div class="test-detail">
                        <span class="test-detail-label">Full Name:</span>
                        <span class="test-detail-value">{full_name}</span>
                    </div>
                </div>
            </div>
"""

    html += """
        </div>

        <div class="footer">
            <p>Generated by <a href="https://github.com/rebatedor" target="_blank">Rebatedor API Test Framework</a></p>
            <p>RestAssured-style testing for Python with automatic test generation</p>
        </div>
    </div>
</body>
</html>
"""

    # Write HTML file
    output_path = Path(output_file)
    output_path.write_text(html, encoding='utf-8')

    print(f"[OK] Report generated: {output_path.absolute()}")
    print(f"[OK] Total tests: {total_tests} (Passed: {passed}, Failed: {failed}, Skipped: {skipped})")
    print(f"[OK] Total duration: {total_duration:.2f}s")
    print(f"\nOpen the report in your browser:")
    print(f"  {output_path.absolute()}")


if __name__ == '__main__':
    generate_html_report()
