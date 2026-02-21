# Testing Guide

This guide explains how to run and maintain the test suite for the Query Handler API.

## Setup

1. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```
   This installs:
   - boto3 v1.26.137 (AWS SDK)
   - pytest v7.3.1 (Testing framework)
   - pytest-cov v4.1.0 (Coverage reporting)
   - moto v4.1.11 (AWS service mocking)

## Test Structure

```
test/
├── conftest.py              # Test configuration and fixtures
├── test_query_by_tags.py    # Tests for tag-based querying
├── test_query_by_file.py    # Tests for file-based querying
├── test_tag_operations.py   # Tests for tag management
├── test_file_operations.py  # Tests for file operations
└── test_delet_file.py      # Tests for file deletion
```

## Running Tests

1. **Run All Tests**
   ```bash
   python -m pytest test/
   ```

2. **Run with Coverage Report**
   ```bash
   # Basic coverage
   python -m pytest --cov=module test/

   # Detailed coverage with missing lines
   python -m pytest --cov=module --cov-report=term-missing test/

   # HTML coverage report
   python -m pytest --cov=module --cov-report=html test/
   ```

3. **Run Specific Test File**
   ```bash
   python -m pytest test/test_query_by_tags.py
   ```

4. **Run with Verbose Output**
   ```bash
   python -m pytest -v test/
   ```

5. **Show Print Statements**
   ```bash
   python -m pytest -s test/
   ```

## Test Coverage

Each module's tests cover:

1. **Query by Tags (test_query_by_tags.py)**
   - Tag and count queries
   - Tag-only queries
   - Different input formats
   - Error handling

2. **Query by File (test_query_by_file.py)**
   - File submission
   - Tag extraction
   - Rekognition integration
   - Error handling

3. **Tag Operations (test_tag_operations.py)**
   - Adding tags
   - Removing tags
   - Tag count updates
   - Error handling

4. **File Operations (test_file_operations.py)**
   - Thumbnail to full-size mapping
   - URL validation
   - Media type handling
   - Error handling

5. **File Deletion (test_delet_file.py)**
   - Single file deletion
   - Multiple file deletion
   - Metadata cleanup
   - Error handling

## Mock AWS Services

The test suite uses moto to mock AWS services:

1. **DynamoDB**
   - Media metadata table
   - Tags table
   - Query operations
   - Update operations

2. **S3**
   - File storage
   - URL generation
   - File operations

3. **Rekognition**
   - Image analysis
   - Tag extraction

## Test Configuration

The `conftest.py` file provides:

1. **AWS Credentials**
   - Mock credentials for testing
   - Region configuration

2. **Service Fixtures**
   - DynamoDB mock
   - S3 mock
   - Rekognition mock

## Best Practices

1. **Writing New Tests**
   - Follow existing test patterns
   - Mock all AWS service calls
   - Test both success and error cases
   - Verify all response fields

2. **Running Tests**
   - Always run full suite before commits
   - Check coverage reports
   - Fix any failing tests immediately

3. **Maintaining Tests**
   - Update mocks when changing AWS interactions
   - Keep test data consistent
   - Document complex test scenarios

## Troubleshooting

1. **Import Errors**
   - Verify all dependencies are installed
   - Check Python path includes project root
   - Ensure correct moto version

2. **AWS Errors**
   - Verify mock setup in conftest.py
   - Check AWS credential configuration
   - Ensure correct region setting

3. **Failed Tests**
   - Use -v flag for verbose output
   - Check mock configurations
   - Verify test data setup
