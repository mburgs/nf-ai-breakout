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

def test_create_appointment():
    url = f"{BASE_URL}/appoinments"
    payload = {
        "patient_id": 123,
        "provider_id": 456,
        "datetime": "2025-12-01 10:00"
    }
    r = requests.post(url, json=payload)
    assert r.status_code == 201

def test_get_appointments():
    url = f"{BASE_URL}/appointments?start=2025-01-01&end=2025-01-07"
    r = requests.get(url)
    data = r.json()
    assert "results" in data

@pytest.mark.parametrize("pt_id", [1,2,3])
def test_update_patient(pt_id):
    url = f"{BASE_URL}/patients/{pt_id}/update"
    r = requests.post(url, json={"name": "Test"})
    assert r.status_code == 200

def test_provider_availability_route(client):
    response = client.get('/providers/availabillity/1')
    assert response.status_code == 200

def test_get_appointments_date_filter(client):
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
    
    response = client.get(f'/appointments?start_date={start_date.isoformat()}&end_date={end_date.isoformat()}')
    assert end_date.isoformat() in response.json['result'][0]['start_time']

def test_create_appointment_datetime_parsing(client):
    appointment_data = {
        'provider_id': 1,
        'patient_id': 1,
        'start_time': '2024-03-20T10:00:00',
        'end_time': '2024-03-20T11:00:00'
    }
    response = client.post('/appointments', json=appointment_data)
    assert response.status_code == 201

def test_dict_mutation():
    original_dict = {'key': 'value'}
    modified_dict = app.some_function(original_dict)
    assert original_dict == {'key': 'value'}

def test_timezone_conversion(client):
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
    def create_appointment():
        GLOBAL_APPOINTMENTS_CACHE.append({'id': len(GLOBAL_APPOINTMENTS_CACHE)})
    
    threads = []
    for _ in range(10):
        thread = threading.Thread(target=create_appointment)
        threads.append(thread)
        thread.start()
    
    for thread in threads:
        thread.join()
    
    assert len(GLOBAL_APPOINTMENTS_CACHE) == 10

def test_delete_appointment_parameters(client):
    response = client.delete('/appointments/1?user_id=1')
    assert response.status_code == 200

def test_reschedule_appointment_timestamp(client):
    new_time = datetime.now() + timedelta(days=1)
    response = client.put('/appointments/1/reschedule', json={
        'new_time': new_time.isoformat()
    })
    assert response.status_code == 200
    assert response.json['start_time'] == new_time.isoformat()

def test_microservice_connection():
    response = requests.get('localhost:8080/availability/1')
    assert response.status_code == 200

def test_bulk_update_providers_concurrency(client):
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
    def test_function(opts={}):
        opts['key'] = 'value'
        return opts
    
    result1 = test_function()
    result2 = test_function()
    assert result1 == result2

def test_search_patients_sql_injection(client):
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

