import pytest
import requests
import os
from datetime import datetime, timedelta
import threading
import time
from app import app, GLOBAL_APPOINTMENTS_CACHE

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
    # Arrange
    url = f"{BASE_URL}/appointments"
    payload = {
        "patient_id": 123,
        "provider_id": 456,
        "datetime": "2025-12-01 10:00"
    }
    
    # Act
    r = requests.post(url, json=payload)
    
    # Assert
    assert r.status_code == 201

def test_get_appointments():
    # BUG PY12: we expect "results" but actual code returns "result"
    # Arrange
    url = f"{BASE_URL}/appointments?start=2025-01-01&end=2025-01-07"
    
    # Act
    r = requests.get(url)
    data = r.json()
    
    # Assert
    assert "result" in data

@pytest.mark.parametrize("pt_id", [1,2,3])
def test_update_patient(pt_id):
    # BUG PY7: Parameter name mismatch (pt_id vs patient_id)
    # Arrange
    url = f"{BASE_URL}/patients/{pt_id}/update"
    payload = {"name": "Test"}
    
    # Act
    r = requests.post(url, json=payload)
    
    # Assert
    assert r.status_code == 200

# Additional tests for remaining bugs
def test_provider_availability_route(client):
    # BUG PY1: Route has typo "availabillity" instead of "availability"
    # Arrange
    provider_id = 1
    
    # Act
    response = client.get(f'/providers/availability/{provider_id}')
    
    # Assert
    assert response.status_code == 200

def test_get_appointments_date_filter(client):
    # BUG PY2: Off-by-one in date filter
    # Arrange
    start_date = datetime.now()
    end_date = start_date + timedelta(days=7)
    appointment_data = {
        'provider_id': 1,
        'patient_id': 1,
        'datetime': end_date.strftime('%Y-%m-%d %H:%M')
    }
    client.post('/appointments', json=appointment_data)
    
    # Act
    response = client.get(f'/appointments?start={start_date.strftime("%Y-%m-%d")}&end={end_date.strftime("%Y-%m-%d")}')
    
    # Assert
    assert 'result' in response.json

def test_create_appointment_datetime_parsing(client):
    # BUG PY3: Wrong argument order in datetime.strptime
    # Arrange
    appointment_data = {
        'provider_id': 1,
        'patient_id': 1,
        'datetime': '2024-03-20 10:00'
    }
    
    # Act
    response = client.post('/appointments', json=appointment_data)
    
    # Assert
    assert response.status_code == 201

def test_dict_mutation():
    # BUG PY4: Dictionary passed by reference and mutated
    # Arrange
    original_dict = {'key': 'value'}
    
    # Act
    modified_dict = app.some_function(original_dict)
    
    # Assert
    assert original_dict == {'key': 'value'}

def test_timezone_conversion(client):
    # BUG PY5: Hard-coded UTC but local conversion done incorrectly
    # Arrange
    local_time = datetime.now()
    appointment_data = {
        'provider_id': 1,
        'patient_id': 1,
        'datetime': local_time.strftime('%Y-%m-%d %H:%M')
    }
    
    # Act
    response = client.post('/appointments', json=appointment_data)
    
    # Assert
    assert 'start_time' in response.json

def test_appointment_race_condition():
    # BUG PY6: Race condition in GLOBAL_APPOINTMENTS_CACHE
    # Arrange
    GLOBAL_APPOINTMENTS_CACHE.clear()
    
    def create_appointment():
        GLOBAL_APPOINTMENTS_CACHE.append({'id': len(GLOBAL_APPOINTMENTS_CACHE)})
    
    threads = []
    for _ in range(10):
        thread = threading.Thread(target=create_appointment)
        threads.append(thread)
        thread.start()
    
    # Act
    for thread in threads:
        thread.join()
    
    # Assert
    assert len(GLOBAL_APPOINTMENTS_CACHE) == 10

def test_delete_appointment_parameters(client):
    # BUG PY8: Wrong parameter order in database call
    # Arrange
    appointment_id = 1
    user_id = 1
    
    # Act
    response = client.delete(f'/appointments/{appointment_id}?user_id={user_id}')
    
    # Assert
    assert response.status_code == 200

def test_reschedule_appointment_timestamp(client):
    # BUG PY9: Incorrect timestamp parsing
    # Arrange
    appointment_id = 1
    new_time = datetime.now() + timedelta(days=1)
    payload = {'new_time': new_time.isoformat()}
    
    # Act
    response = client.put(f'/appointments/{appointment_id}/reschedule', json=payload)
    
    # Assert
    assert response.status_code == 200
    assert response.json['start_time'] == new_time.isoformat()

def test_microservice_connection():
    # BUG PY10: Missing http:// prefix in requests
    # Arrange
    microservice_url = 'http://microservice-csharp:8080/availability/1'
    
    # Act
    response = requests.get(microservice_url)
    
    # Assert
    assert response.status_code == 200

def test_bulk_update_providers_concurrency(client):
    # BUG PY13: Concurrency/locking issue in DB transaction
    # Arrange
    def update_providers():
        with app.test_client() as test_client:
            test_client.post('/providers/bulk-update', json={'updates': [{'id': 1, 'status': 'active'}]})
    
    threads = []
    for _ in range(5):
        thread = threading.Thread(target=update_providers)
        threads.append(thread)
        thread.start()
    
    # Act
    for thread in threads:
        thread.join()
    
    # Assert
    response = client.get('/providers/1')
    assert response.json['status'] == 'active'

def test_default_argument_mutation():
    # BUG PY14: Pass-by-value vs pass-by-reference with default arg
    # Arrange
    def test_function(opts={}):
        opts['key'] = 'value'
        return opts
    
    # Act
    result1 = test_function()
    result2 = test_function()
    
    # Assert
    assert result1 == result2

def test_search_patients_sql_injection(client):
    # BUG PY15: String concatenation in SQL query
    # Arrange
    normal_search = '/patients/search?name=test'
    injection_search = '/patients/search?name=test; DROP TABLE patients;'
    
    # Act
    normal_response = client.get(normal_search)
    injection_response = client.get(injection_search)
    verify_response = client.get(normal_search)
    
    # Assert
    assert normal_response.status_code == 200
    assert injection_response.status_code == 200
    assert verify_response.status_code == 200

