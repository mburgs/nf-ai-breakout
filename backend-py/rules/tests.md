# Backend Python Test Rules

## Test Structure

All backend Python tests must follow the **Arrange-Act-Assert** pattern for clarity and maintainability.

### Structure

Each test should be organized into three distinct sections:

```python
def test_example():
    # Arrange
    # Set up test data, mock objects, and initial state
    
    # Act
    # Execute the function or method being tested
    
    # Assert
    # Verify the expected outcome
```

### Guidelines

1. **Arrange**: Prepare all preconditions and inputs
   - Create test data
   - Set up mock objects
   - Configure the initial state
   - Prepare database records if needed

2. **Act**: Execute the code under test
   - Call the function/method being tested
   - Perform the action that triggers the behavior
   - Keep this section minimal - typically one or two lines

3. **Assert**: Verify the results
   - Check the return value
   - Verify state changes
   - Confirm side effects (e.g., database changes, API calls)
   - Use descriptive assertion messages when helpful

### Example

```python
def test_create_appointment():
    # Arrange
    client = app.test_client()
    payload = {
        "patient_id": 123,
        "provider_id": 456,
        "datetime": "2025-01-15 10:00"
    }
    
    # Act
    response = client.post('/appointments', json=payload)
    
    # Assert
    assert response.status_code == 201
    assert response.json['status'] == 'created'
    assert 'start_time' in response.json
```

### Best Practices

- Use comments to clearly mark each section (`# Arrange`, `# Act`, `# Assert`)
- Keep the Act section focused on a single action
- Make assertions specific and meaningful
- Use descriptive test names that explain what is being tested
- One logical assertion per test when possible (multiple technical assertions for one logical check is okay)
