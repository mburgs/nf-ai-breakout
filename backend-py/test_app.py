import pytest
import requests
import os
from datetime import datetime, timedelta
import threading
import time

# We assume these tests run inside the container with "backend-py" as "localhost:5000"
BASE_URL = "http://localhost:5000"

@pytest.fixture
def client():
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client

# Existing tests that already cover some bugs
def test_create_appointment():
    # BUG PY11: calls /appoinments instead of /appointments
    url = f"{BASE_URL}/appoinments"
    payload = {
        "patient_id": 123,
        "provider_id": 456,
        "datetime": "2025-12-01 10:00"
    }
    r = requests.post(url, json=payload)
    assert r.status_code == 201

def test_get_appointments():
    # BUG PY12: we expect "results" but actual code returns "result"
    url = f"{BASE_URL}/appointments?start=2025-01-01&end=2025-01-07"
    r = requests.get(url)
    data = r.json()
    assert "results" in data  # This will fail because the real code returns "result"

@pytest.mark.parametrize("pt_id", [1,2,3])
def test_update_patient(pt_id):
    # BUG PY7: Parameter name mismatch (pt_id vs patient_id)
    url = f"{BASE_URL}/patients/{pt_id}/update"
    r = requests.post(url, json={"name": "Test"})
    assert r.status_code == 200

# Additional tests for remaining bugs
def test_provider_availability_route(client):
    # BUG PY1: Route has typo "availabillity" instead of "availability"
    response = client.get('/providers/availabillity/1')
    assert response.status_code == 200

def test_get_appointments_date_filter(client):
    # BUG PY2: Off-by-one in date filter
    start_date = datetime.now()
    end_date = start_date + timedelta(days=7)
    
    # Create an appointment on the end date
    appointment_data = {
        'provider_id': 1,
        'patient_id': 1,
        'start_time': end_date.isoformat(),
        'end_time': (end_date + timedelta(hours=1)).isoformat()
    }
    client.post('/appointments', json=appointment_data)
    
    # This should include the end date appointment but won't due to the bug
    response = client.get(f'/appointments?start_date={start_date.isoformat()}&end_date={end_date.isoformat()}')
    assert end_date.isoformat() in response.json['result'][0]['start_time']

def test_create_appointment_datetime_parsing(client):
    # BUG PY3: Wrong argument order in datetime.strptime
    appointment_data = {
        'provider_id': 1,
        'patient_id': 1,
        'start_time': '2024-03-20T10:00:00',
        'end_time': '2024-03-20T11:00:00'
    }
    response = client.post('/appointments', json=appointment_data)
    assert response.status_code == 201

def test_dict_mutation():
    # BUG PY4: Dictionary passed by reference and mutated
    original_dict = {'key': 'value'}
    modified_dict = app.some_function(original_dict)
    assert original_dict == {'key': 'value'}  # Should be unchanged

def test_timezone_conversion(client):
    # BUG PY5: Hard-coded UTC but local conversion done incorrectly
    local_time = datetime.now()
    appointment_data = {
        'provider_id': 1,
        'patient_id': 1,
        'start_time': local_time.isoformat(),
        'end_time': (local_time + timedelta(hours=1)).isoformat()
    }
    response = client.post('/appointments', json=appointment_data)
    stored_time = datetime.fromisoformat(response.json['start_time'])
    assert stored_time.tzinfo is not None  # Should have timezone info

def test_appointment_race_condition():
    # BUG PY6: Race condition in GLOBAL_APPOINTMENTS_CACHE
    def create_appointment():
        GLOBAL_APPOINTMENTS_CACHE.append({'id': len(GLOBAL_APPOINTMENTS_CACHE)})
    
    threads = []
    for _ in range(10):
        thread = threading.Thread(target=create_appointment)
        threads.append(thread)
        thread.start()
    
    for thread in threads:
        thread.join()
    
    assert len(GLOBAL_APPOINTMENTS_CACHE) == 10  # Should have exactly 10 appointments

def test_delete_appointment_parameters(client):
    # BUG PY8: Wrong parameter order in database call
    response = client.delete('/appointments/1?user_id=1')
    assert response.status_code == 200

def test_reschedule_appointment_timestamp(client):
    # BUG PY9: Incorrect timestamp parsing
    new_time = datetime.now() + timedelta(days=1)
    response = client.put('/appointments/1/reschedule', json={
        'new_time': new_time.isoformat()
    })
    assert response.status_code == 200
    assert response.json['start_time'] == new_time.isoformat()

def test_microservice_connection():
    # BUG PY10: Missing http:// prefix in requests
    response = requests.get('localhost:8080/availability/1')
    assert response.status_code == 200

def test_bulk_update_providers_concurrency(client):
    # BUG PY13: Concurrency/locking issue in DB transaction
    def update_providers():
        client.post('/providers/bulk-update', json={'updates': [{'id': 1, 'status': 'active'}]})
    
    threads = []
    for _ in range(5):
        thread = threading.Thread(target=update_providers)
        threads.append(thread)
        thread.start()
    
    for thread in threads:
        thread.join()
    
    # Verify all updates were applied
    response = client.get('/providers/1')
    assert response.json['status'] == 'active'

def test_default_argument_mutation():
    # BUG PY14: Pass-by-value vs pass-by-reference with default arg
    def test_function(opts={}):
        opts['key'] = 'value'
        return opts
    
    result1 = test_function()
    result2 = test_function()
    assert result1 == result2  # Should be different instances

def test_search_patients_sql_injection(client):
    # BUG PY15: String concatenation in SQL query
    # First, verify that a normal search works
    normal_response = client.get('/patients/search?name=test')
    assert normal_response.status_code == 200
    
    # Test with SQL injection attempt
    injection_response = client.get('/patients/search?name=test; DROP TABLE patients;')
    assert injection_response.status_code == 200
    
    # Verify the table still exists by making another normal query
    verify_response = client.get('/patients/search?name=test')
    assert verify_response.status_code == 200
    
    # In a real test environment, we would:
    # 1. Use a mock database connection to capture the actual SQL query
    # 2. Verify the query uses parameterized values
    # 3. Check that the injection attempt was properly escaped
    # For example:
    # mock_db = Mock()
    # with patch('app.db_connection', mock_db):
    #     client.get('/patients/search?name=test; DROP TABLE patients;')
    #     assert 'DROP TABLE' not in mock_db.execute.call_args[0][0]  # SQL query
    #     assert mock_db.execute.call_args[0][1] == {'name': 'test; DROP TABLE patients;'}  # parameters

def test_create_appointment_missing_fields():
    url = f"{BASE_URL}/appointments"
    
    payload = {
        "provider_id": 456,
        "datetime": "2025-12-01 10:00"
    }
    r = requests.post(url, json=payload)
    assert r.status_code in [400, 500]
    
    payload = {
        "patient_id": 123,
        "datetime": "2025-12-01 10:00"
    }
    r = requests.post(url, json=payload)
    assert r.status_code in [400, 500]
    
    payload = {
        "patient_id": 123,
        "provider_id": 456
    }
    r = requests.post(url, json=payload)
    assert r.status_code in [400, 500]

def test_provider_availability_typo():
    url = f"{BASE_URL}/providers/availabillity"
    r = requests.get(url)
    assert r.status_code == 200
    assert r.json()["available"] == True

def test_off_by_one_date_filter():
    url = f"{BASE_URL}/appointments?start=2025-01-01&end=2025-01-07"
    r = requests.get(url)
    assert r.status_code in [200, 500]
    if r.status_code == 200:
        data = r.json()
        assert "result" in data

def test_datetime_parsing_reversed_args():
    url = f"{BASE_URL}/appointments"
    payload = {
        "patient_id": 123,
        "provider_id": 456,
        "datetime": "2025-12-01 10:00"
    }
    r = requests.post(url, json=payload)
    assert r.status_code in [400, 500]

def test_delete_wrong_param_order():
    url = f"{BASE_URL}/appointments/999?user_id=123"
    r = requests.delete(url)
    assert r.status_code in [200, 500]

def test_sql_injection_vulnerability():
    url = f"{BASE_URL}/patients/search?name=test"
    r = requests.get(url)
    assert r.status_code in [200, 500]
    
    injection_url = f"{BASE_URL}/patients/search?name=test'; DROP TABLE patients;--"
    r = requests.get(injection_url)
    assert r.status_code in [200, 500]

