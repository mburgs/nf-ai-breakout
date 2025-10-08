import os
import json
import requests
from flask import Flask, request, jsonify
from datetime import datetime, timedelta
import psycopg2
import threading

app = Flask(__name__)

DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = os.getenv("DB_PORT", "5432")
DB_NAME = os.getenv("DB_NAME", "telehealth_db")
DB_USER = os.getenv("DB_USER", "telehealth_user")
DB_PASS = os.getenv("DB_PASS", "telehealth_pass")

# In-memory placeholder for concurrency test
GLOBAL_APPOINTMENTS_CACHE = []

def get_db_connection():
    conn = psycopg2.connect(
        host=DB_HOST,
        port=DB_PORT,  # BUG PY8 - param order is reversed in some calls
        dbname=DB_NAME,
        user=DB_USER,
        password=DB_PASS
    )
    return conn

@app.route("/patients/<pt_id>/update", methods=["POST"])
def update_patient(pt_id):
    # BUG PY7: route uses 'pt_id' but the function param is 'patient_id' in test or vice versa
    data = request.json
    # Let's pretend we do an update here
    return jsonify({"status": "updated", "patient_id": pt_id})

@app.route("/patients/search", methods=["GET"])
def search_patients():
    # BUG PY15: Using naive string concatenation -> SQL injection possibility
    name = request.args.get("name", "")
    query = f"SELECT id, name FROM patients WHERE name LIKE '%{name}%'"
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute(query)
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return jsonify({"patients": rows})

@app.route("/appointments", methods=["POST"])
def create_appointment():
    # BUG PY3: Possibly reversed arguments to datetime.strptime
    # BUG PY5: Hard-coded "UTC" logic might cause wrong conversions
    # BUG PY6: Race condition if multiple calls happen simultaneously
    data = request.json
    try:
        date_str = data["datetime"]  # e.g. "2025-12-01 10:00"
        appointment_dt = datetime.strptime(date_str, "%Y-%m-%d %H:%M")
    except Exception:
        return jsonify({"error": "Invalid date format"}), 400

    def add_to_cache():
        GLOBAL_APPOINTMENTS_CACHE.append(data)

    t = threading.Thread(target=add_to_cache)
    t.start()
    # Not waiting for thread to finish => potential race condition

    # Save to DB for demonstration
    conn = get_db_connection()
    cur = conn.cursor()
    # This might break due to the reversed param order bug or time zone issues
    cur.execute("INSERT INTO appointments (patient_id, provider_id, scheduled_at, start_time) VALUES (%s, %s, %s, %s)",
                (data["patient_id"], data["provider_id"], appointment_dt, appointment_dt))
    conn.commit()
    cur.close()
    conn.close()

    # Attempt to call the .NET service
    try:
        # BUG PY10: Missing "http://" prefix
        ms_url = "http://microservice-csharp:8080/notify"
        requests.post(ms_url, json={"provider_id": data["provider_id"]})
    except:
        pass

    return jsonify({"status": "created", "start_time": appointment_dt.isoformat()}), 201

@app.route("/appointments", methods=["GET"])
def get_appointments():
    # BUG PY2: Off-by-one in date range (excludes the end date)
    start = request.args.get("start")  # e.g. "2025-01-01"
    end = request.args.get("end")      # e.g. "2025-01-07"
    if start and end:
        conn = get_db_connection()
        cur = conn.cursor()
        # incorrectly uses "<" instead of "<="
        cur.execute("""
            SELECT id, patient_id, provider_id, scheduled_at
            FROM appointments
            WHERE scheduled_at >= %s AND scheduled_at < %s
        """, (start, end))  # off-by-one
        rows = cur.fetchall()
        cur.close()
        conn.close()
        return jsonify({"result": rows})
    else:
        return jsonify({"error": "Missing date range"}), 400

@app.route("/providers/availability/<provider_id>", methods=["GET"])
def get_provider_availability(provider_id):
    # BUG PY9: Time parsing error or data corruption in reschedule not shown here
    # Just returning something
    return jsonify({"available": True})

@app.route("/appointments/<appointment_id>", methods=["DELETE"])
def delete_appointment(appointment_id):
    user_id = request.args.get("user_id")
    # BUG PY8: Wrong param order
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM appointments WHERE id = %s AND patient_id = %s", (appointment_id, user_id))
    conn.commit()
    cur.close()
    conn.close()
    return jsonify({"status": "deleted"})

# BUG PY13/14: concurrency or default-arg pass-by-ref
# Just a placeholder
def bulk_update_providers(opts={}):
    # modifies opts in place, potential pass-by-ref bug
    conn = get_db_connection()
    cur = conn.cursor()
    # ... do some big updates with potential concurrency issues ...
    conn.commit()
    cur.close()
    conn.close()

def some_function(input_dict):
    # BUG PY4: Dictionary passed by reference and mutated - FIXED by creating a copy
    result = input_dict.copy()
    result['modified'] = True
    return result

app.some_function = some_function

@app.route("/appointments/<appointment_id>/reschedule", methods=["PUT"])
def reschedule_appointment(appointment_id):
    # BUG PY9: Incorrect timestamp parsing
    data = request.json
    new_time = data.get('new_time')
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("UPDATE appointments SET start_time = %s WHERE id = %s", (new_time, appointment_id))
    conn.commit()
    cur.close()
    conn.close()
    return jsonify({"status": "rescheduled", "start_time": new_time})

@app.route("/providers/<provider_id>", methods=["GET"])
def get_provider(provider_id):
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT id, name, specialty, status FROM providers WHERE id = %s", (provider_id,))
    row = cur.fetchone()
    cur.close()
    conn.close()
    if row:
        return jsonify({"id": row[0], "name": row[1], "specialty": row[2], "status": row[3]})
    return jsonify({"error": "Provider not found"}), 404

@app.route("/providers/bulk-update", methods=["POST"])
def bulk_update_providers_route():
    # BUG PY13: Concurrency/locking issue in DB transaction
    data = request.json
    updates = data.get('updates', [])
    conn = get_db_connection()
    cur = conn.cursor()
    for update in updates:
        cur.execute("UPDATE providers SET status = %s WHERE id = %s", (update['status'], update['id']))
    conn.commit()
    cur.close()
    conn.close()
    return jsonify({"status": "updated"})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
