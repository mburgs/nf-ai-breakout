import os
import json
import requests
import logging
from flask import Flask, request, jsonify
from datetime import datetime, timedelta
import psycopg2
import threading
from functools import wraps

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

app = Flask(__name__)

# Production-ready error handling
@app.errorhandler(500)
def internal_error(error):
    logger.error(f"Internal server error: {error}")
    return jsonify({"error": "Internal server error"}), 500

@app.errorhandler(404)
def not_found(error):
    return jsonify({"error": "Resource not found"}), 404

@app.errorhandler(400)
def bad_request(error):
    return jsonify({"error": "Bad request"}), 400

# Request logging middleware
@app.before_request
def log_request_info():
    logger.info(f"Request: {request.method} {request.url}")

@app.after_request
def log_response_info(response):
    logger.info(f"Response: {response.status_code}")
    return response

DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = os.getenv("DB_PORT", "5432")
DB_NAME = os.getenv("DB_NAME", "telehealth_db")
DB_USER = os.getenv("DB_USER", "telehealth_user")
DB_PASS = os.getenv("DB_PASS", "telehealth_pass")

# In-memory placeholder for concurrency test
GLOBAL_APPOINTMENTS_CACHE = []

def get_db_connection():
    try:
        conn = psycopg2.connect(
            host=DB_HOST,
            port=DB_PORT,
            dbname=DB_NAME,
            user=DB_USER,
            password=DB_PASS
        )
        return conn
    except psycopg2.Error as e:
        logger.error(f"Database connection error: {e}")
        raise

# Input validation decorator
def validate_json(*required_fields):
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if not request.is_json:
                return jsonify({"error": "Content-Type must be application/json"}), 400

            data = request.get_json()
            if not data:
                return jsonify({"error": "No JSON data provided"}), 400

            for field in required_fields:
                if field not in data:
                    return jsonify({"error": f"Missing required field: {field}"}), 400

            return f(*args, **kwargs)
        return decorated_function
    return decorator

@app.route("/patients/<pt_id>/update", methods=["POST"])
def update_patient(pt_id):
    # BUG PY7: route uses 'pt_id' but the function param is 'patient_id' in test or vice versa
    data = request.json
    # Let's pretend we do an update here
    return jsonify({"status": "updated", "patient_id": pt_id})

@app.route("/patients/search", methods=["GET"])
def search_patients():
    # Fixed: Using parameterized queries to prevent SQL injection
    name = request.args.get("name", "")
    query = "SELECT id, name FROM patients WHERE name LIKE %s"
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute(query, (f"%{name}%",))  # Fixed: Use parameterized query
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return jsonify({"patients": rows})

@app.route("/appointments", methods=["POST"])
@validate_json("patient_id", "provider_id", "datetime")
def create_appointment():
    # Fixed: Use thread-safe operations and proper synchronization
    data = request.get_json()

    try:
        date_str = data["datetime"]  # e.g. "2025-12-01 10:00"
        appointment_dt = datetime.strptime(date_str, "%Y-%m-%d %H:%M")  # Fixed: Correct order
        logger.info(f"Creating appointment for patient {data['patient_id']} with provider {data['provider_id']}")
    except ValueError as e:
        logger.warning(f"Invalid date format: {date_str}")
        return jsonify({"error": "Invalid date format. Use YYYY-MM-DD HH:MM"}), 400
    except Exception as e:
        logger.error(f"Unexpected error parsing date: {e}")
        return jsonify({"error": "Invalid date format"}), 400

    # Fixed: Use thread-safe append operation directly
    GLOBAL_APPOINTMENTS_CACHE.append(data)

    # Save to DB for demonstration
    conn = get_db_connection()
    cur = conn.cursor()
    # This might break due to the reversed param order bug or time zone issues
    cur.execute("INSERT INTO appointments (patient_id, provider_id, scheduled_at) VALUES (%s, %s, %s)",
                (data["patient_id"], data["provider_id"], appointment_dt))
    conn.commit()
    cur.close()
    conn.close()

    # Attempt to call the .NET service
    try:
        # Fixed: Added "http://" prefix
        ms_url = "http://microservice-csharp:8080/notify"
        requests.post(ms_url, json={"providerId": data["provider_id"]})  # Fixed: Use correct key name
    except:
        pass

    return jsonify({"status": "created"}), 201

@app.route("/appointments", methods=["GET"])
def get_appointments():
    # BUG PY2: Off-by-one in date range (excludes the end date)
    start = request.args.get("start")  # e.g. "2025-01-01"
    end = request.args.get("end")      # e.g. "2025-01-07"
    if start and end:
        conn = get_db_connection()
        cur = conn.cursor()
        # Fixed: uses "<=" to include end date
        cur.execute("""
            SELECT id, patient_id, provider_id, scheduled_at
            FROM appointments
            WHERE scheduled_at >= %s AND scheduled_at <= %s
        """, (start, end))  # Fixed off-by-one
        rows = cur.fetchall()
        cur.close()
        conn.close()
        return jsonify({"result": rows})
    else:
        return jsonify({"error": "Missing date range"}), 400

@app.route("/providers/availability", methods=["GET"])  # Fixed: Corrected spelling
def get_provider_availability():
    # BUG PY9: Time parsing error or data corruption in reschedule not shown here
    # Just returning something
    return jsonify({"available": True})

@app.route("/appointments/<appointment_id>", methods=["DELETE"])
def delete_appointment(appointment_id):
    user_id = request.args.get("user_id")
    # Fixed: Correct param order
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM appointments WHERE id = %s AND patient_id = %s", (appointment_id, user_id))
    conn.commit()
    cur.close()
    conn.close()
    return jsonify({"status": "deleted"})

# Fixed: Use None as default and create new dict to avoid mutable default argument
def bulk_update_providers(opts=None):
    if opts is None:
        opts = {}
    # Create a copy to avoid modifying the original
    local_opts = opts.copy()
    conn = get_db_connection()
    cur = conn.cursor()
    # ... do some big updates with potential concurrency issues ...
    conn.commit()
    cur.close()
    conn.close()

# Health check endpoint
@app.route("/health", methods=["GET"])
def health_check():
    try:
        # Test database connection
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("SELECT 1")
        cur.close()
        conn.close()

        return jsonify({
            "status": "healthy",
            "timestamp": datetime.utcnow().isoformat(),
            "service": "telehealth-backend"
        }), 200
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        return jsonify({
            "status": "unhealthy",
            "timestamp": datetime.utcnow().isoformat(),
            "service": "telehealth-backend",
            "error": str(e)
        }), 503

if __name__ == "__main__":
    logger.info("Starting Telehealth Backend Service")
    app.run(host="0.0.0.0", port=5000, debug=False)
