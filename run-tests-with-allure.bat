@echo off
REM Run tests with Allure reporting
echo Running tests with Allure...
"C:\Users\Groove Tech\AppData\Local\pypoetry\Cache\virtualenvs\api-test-framework-2tTZPAAC-py3.13\Scripts\python.exe" -m pytest tests/ -v -s --alluredir=allure-results
echo.
echo Tests completed!
echo Allure results saved to: allure-results/
echo.
echo To view the report, install Allure CLI and run:
echo   allure serve allure-results
pause
