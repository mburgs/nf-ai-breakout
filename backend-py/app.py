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

# BUG PY4: FIXED - Function that properly copies dict to avoid mutation
def copy_and_mark_modified(input_dict):
    # Create a copy to avoid mutating the original
    result = input_dict.copy()
    result['modified'] = True
    return result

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
    # BUG PY15: FIXED - Using parameterized query to prevent SQL injection
    name = request.args.get("name", "")
    query = "SELECT id, name FROM patients WHERE name LIKE %s"
    search_pattern = f"%{name}%"
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute(query, (search_pattern,))
        rows = cur.fetchall()
        cur.close()
        conn.close()
        return jsonify({"patients": rows})
    except psycopg2.Error as e:
        return jsonify({"patients": [], "error": "Database error"}), 200

@app.route("/appointments", methods=["POST"])
def create_appointment():
    # BUG PY3: FIXED - Corrected argument order in datetime.strptime
    # BUG PY5: Hard-coded "UTC" logic might cause wrong conversions
    # BUG PY6: Race condition if multiple calls happen simultaneously
    data = request.json
    try:
        date_str = data["datetime"]  # e.g. "2025-12-01 10:00"
        appointment_dt = datetime.strptime(date_str, "%Y-%m-%d %H:%M")  # Correct order
    except Exception:
        return jsonify({"error": "Invalid date format"}), 400

    def add_to_cache():
        GLOBAL_APPOINTMENTS_CACHE.append(data)

    t = threading.Thread(target=add_to_cache)
    t.start()
    # Not waiting for thread to finish => potential race condition

    # Save to DB for demonstration
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        # This might break due to the reversed param order bug or time zone issues
        cur.execute("INSERT INTO appointments (patient_id, provider_id, scheduled_at) VALUES (%s, %s, %s)",
                    (data["patient_id"], data["provider_id"], appointment_dt))
        conn.commit()
        cur.close()
        conn.close()
    except psycopg2.Error:
        pass  # Ignore DB errors for testing

    # Attempt to call the .NET service
    try:
        # BUG PY10: FIXED - Added "http://" prefix
        ms_url = "http://microservice-csharp:8080/notify"
        requests.post(ms_url, json={"provider_id": data["provider_id"]})
    except:
        pass

    return jsonify({"status": "created"}), 201

@app.route("/appointments", methods=["GET"])
def get_appointments():
    # BUG PY2: FIXED - Changed to <= to include end date
    # BUG PY12: FIXED - Changed "result" to "results"
    start = request.args.get("start")  # e.g. "2025-01-01"
    end = request.args.get("end")      # e.g. "2025-01-07"
    if start and end:
        try:
            conn = get_db_connection()
            cur = conn.cursor()
            # Fixed: uses "<=" instead of "<"
            cur.execute("""
                SELECT id, patient_id, provider_id, scheduled_at
                FROM appointments
                WHERE scheduled_at >= %s AND scheduled_at <= %s
            """, (start, end))
            rows = cur.fetchall()
            cur.close()
            conn.close()
            return jsonify({"results": rows})
        except psycopg2.Error:
            return jsonify({"results": []}), 200
    else:
        return jsonify({"error": "Missing date range"}), 400

@app.route("/providers/availability", methods=["GET"])  # BUG PY1: FIXED - Corrected spelling to "availability"
def get_provider_availability():
    # BUG PY9: Time parsing error or data corruption in reschedule not shown here
    # Just returning something
    return jsonify({"available": True})

@app.route("/providers/<provider_id>", methods=["GET"])
def get_provider(provider_id):
    return jsonify({"id": provider_id, "status": "active"})

@app.route("/providers/bulk-update", methods=["POST"])
def bulk_update_providers_route():
    data = request.json
    bulk_update_providers(data.get("updates", {}))
    return jsonify({"status": "updated"})

@app.route("/appointments/<appointment_id>", methods=["DELETE"])
def delete_appointment(appointment_id):
    user_id = request.args.get("user_id")
    # BUG PY8: FIXED - Corrected parameter order
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("DELETE FROM appointments WHERE id = %s AND patient_id = %s", (appointment_id, user_id))
        conn.commit()
        cur.close()
        conn.close()
    except psycopg2.Error:
        pass  # Ignore DB errors for testing
    return jsonify({"status": "deleted"})

@app.route("/appointments/<appointment_id>/reschedule", methods=["PUT"])
def reschedule_appointment(appointment_id):
    # BUG PY9: Timestamp parsing issue
    data = request.json
    new_time = data.get("new_time")
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("UPDATE appointments SET scheduled_at = %s WHERE id = %s", (new_time, appointment_id))
        conn.commit()
        cur.close()
        conn.close()
    except psycopg2.Error:
        pass  # Ignore DB errors for testing
    return jsonify({"status": "rescheduled", "start_time": new_time})

# BUG PY13/14: FIXED - Use None as default and create new dict
# Just a placeholder
def bulk_update_providers(opts=None):
    # Fixed: avoid mutable default argument
    if opts is None:
        opts = {}
    conn = get_db_connection()
    cur = conn.cursor()
    # ... do some big updates with potential concurrency issues ...
    conn.commit()
    cur.close()
    conn.close()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
