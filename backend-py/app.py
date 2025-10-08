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

GLOBAL_APPOINTMENTS_CACHE = []
cache_lock = threading.Lock()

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
    name = request.args.get("name", "")
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT id, name FROM patients WHERE name LIKE %s", (f'%{name}%',))
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return jsonify({"patients": rows})

@app.route("/appointments", methods=["POST"])
def create_appointment():
    data = request.json
    try:
        date_str = data["datetime"]
        appointment_dt = datetime.strptime(date_str, "%Y-%m-%d %H:%M")
    except Exception:
        return jsonify({"error": "Invalid date format"}), 400

    with cache_lock:
        GLOBAL_APPOINTMENTS_CACHE.append(data)

    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("INSERT INTO appointments (patient_id, provider_id, scheduled_at) VALUES (%s, %s, %s)",
                (data["patient_id"], data["provider_id"], appointment_dt))
    conn.commit()
    cur.close()
    conn.close()

    try:
        ms_url = "http://microservice-csharp:8080/notify"
        requests.post(ms_url, json={"providerId": data["provider_id"]})
    except:
        pass

    return jsonify({"status": "created"}), 201

@app.route("/appointments", methods=["GET"])
def get_appointments():
    start = request.args.get("start")
    end = request.args.get("end")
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

def bulk_update_providers(opts=None):
    if opts is None:
        opts = {}
    conn = get_db_connection()
    cur = conn.cursor()
    conn.commit()
    cur.close()
    conn.close()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
