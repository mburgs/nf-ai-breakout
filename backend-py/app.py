import os
import json
import requests
from flask import Flask, request, jsonify
from datetime import datetime, timedelta, timezone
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
cache_lock = threading.Lock()

def process_appointment_data(data):
    result = data.copy()
    result['processed'] = True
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

@app.route("/patients/<patient_id>/update", methods=["POST"])
def update_patient(patient_id):
    data = request.json
    return jsonify({"status": "updated", "patient_id": patient_id})

@app.route("/patients/search", methods=["GET"])
def search_patients():
    name = request.args.get("name", "")
    query = "SELECT id, name FROM patients WHERE name LIKE %s"
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute(query, (f'%{name}%',))
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return jsonify({"patients": rows})

@app.route("/appointments", methods=["POST"])
def create_appointment():
    data = request.json
    try:
        date_str = data["datetime"]  # e.g. "2025-12-01 10:00"
        appointment_dt = datetime.strptime(date_str, "%Y-%m-%d %H:%M")
        appointment_dt = appointment_dt.replace(tzinfo=timezone.utc)
    except Exception:
        return jsonify({"error": "Invalid date format"}), 400

    def add_to_cache():
        with cache_lock:
            GLOBAL_APPOINTMENTS_CACHE.append(data)

    t = threading.Thread(target=add_to_cache)
    t.start()
    t.join()

    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("INSERT INTO appointments (patient_id, provider_id, scheduled_at) VALUES (%s, %s, %s)",
                (data["patient_id"], data["provider_id"], appointment_dt))
    conn.commit()
    cur.close()
    conn.close()

    try:
        ms_url = "http://microservice-csharp:8080/notify"
        requests.post(ms_url, json={"provider_id": data["provider_id"]})
    except:
        pass

    return jsonify({"status": "created"}), 201

@app.route("/appointments", methods=["GET"])
def get_appointments():
    start = request.args.get("start")  # e.g. "2025-01-01"
    end = request.args.get("end")      # e.g. "2025-01-07"
    if start and end:
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("""
            SELECT id, patient_id, provider_id, scheduled_at
            FROM appointments
            WHERE scheduled_at >= %s AND scheduled_at <= %s
        """, (start, end))
        rows = cur.fetchall()
        cur.close()
        conn.close()
        return jsonify({"result": rows})
    else:
        return jsonify({"error": "Missing date range"}), 400

@app.route("/providers/availability", methods=["GET"])
def get_provider_availability():
    return jsonify({"available": True})

@app.route("/appointments/<appointment_id>", methods=["DELETE"])
def delete_appointment(appointment_id):
    user_id = request.args.get("user_id")
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM appointments WHERE id = %s AND patient_id = %s", (appointment_id, user_id))
    conn.commit()
    cur.close()
    conn.close()
    return jsonify({"status": "deleted"})

@app.route("/appointments/<appointment_id>/reschedule", methods=["PUT"])
def reschedule_appointment(appointment_id):
    data = request.json
    try:
        new_time_str = data["new_time"]
        new_time = datetime.fromisoformat(new_time_str.replace('Z', '+00:00'))
    except Exception as e:
        return jsonify({"error": f"Invalid timestamp format: {str(e)}"}), 400
    
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("UPDATE appointments SET scheduled_at = %s WHERE id = %s", (new_time, appointment_id))
    conn.commit()
    cur.close()
    conn.close()
    return jsonify({"status": "rescheduled", "start_time": new_time.isoformat()})

def bulk_update_providers(opts=None):
    if opts is None:
        opts = {}
    conn = get_db_connection()
    cur = conn.cursor()
    try:
        cur.execute("BEGIN")
        cur.execute("LOCK TABLE providers IN EXCLUSIVE MODE")
        conn.commit()
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        cur.close()
        conn.close()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
