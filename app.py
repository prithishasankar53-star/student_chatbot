"""
app.py
-------
Enterprise Flask Web Server for the Campus Student Assistance AI Platform.

Endpoints:
    GET  /                    -> Modern Web Application (templates/index.html)
    POST /chat                 -> Main Chat API: { "message": "...", "student_id": "...", "session_id": "..." }
    GET  /api/students         -> List demo student profiles for quick switching
    GET  /api/student/<id>     -> Detailed profile for a specific student ID
    GET  /api/analytics       -> Real-time NLP model metrics & unanswered query logs
    POST /api/feedback        -> User feedback collection endpoint
    GET  /health               -> Health check endpoint
"""

from flask import Flask, render_template, request, jsonify
from chatbot import StudentChatbot
from campus_db import get_student, get_all_demo_students

app = Flask(__name__)
bot = StudentChatbot()  # Singleton bot engine loaded once at app startup

feedback_records = []


@app.route("/")
def home():
    """Render main executive chat dashboard UI."""
    return render_template("index.html")


@app.route("/chat", methods=["POST"])
def chat():
    """Chat API endpoint supporting active student context & structured cards."""
    data = request.get_json(silent=True) or {}
    user_message = data.get("message", "").strip()
    session_id = data.get("session_id", "default")
    student_id = data.get("student_id")

    if not user_message:
        return jsonify({"error": "Message cannot be empty."}), 400

    result = bot.get_response(user_message, session_id=session_id, requested_student_id=student_id)
    return jsonify(result)


@app.route("/api/students")
def list_students():
    """List demo student profiles for the frontend quick switcher."""
    return jsonify(get_all_demo_students())


@app.route("/api/student/<student_id>")
def get_student_info(student_id):
    """Retrieve full student record by ID."""
    student = get_student(student_id)
    if not student:
        return jsonify({"error": f"Student ID '{student_id}' not found."}), 404
    return jsonify(student)


@app.route("/api/analytics")
def analytics():
    """Return NLP performance statistics and unhandled query logs."""
    stats = bot.get_analytics()
    stats["total_feedback_count"] = len(feedback_records)
    positive_count = sum(1 for f in feedback_records if f.get("rating") == "up")
    stats["satisfaction_rate"] = round((positive_count / len(feedback_records) * 100), 1) if feedback_records else 100.0
    return jsonify(stats)


@app.route("/api/feedback", methods=["POST"])
def record_feedback():
    """Collect user feedback ratings."""
    data = request.get_json(silent=True) or {}
    rating = data.get("rating")  # "up" or "down"
    intent = data.get("intent")
    query = data.get("query")

    if rating in ("up", "down"):
        feedback_records.append({
            "rating": rating,
            "intent": intent,
            "query": query
        })
        return jsonify({"status": "success", "message": "Feedback recorded. Thank you!"})
    return jsonify({"error": "Invalid rating format."}), 400


@app.route("/health")
def health():
    return jsonify({"status": "healthy", "service": "Campus Assistance AI", "version": "2.0.0"})


if __name__ == "__main__":
    print("Starting Campus Assistance AI Assistant on http://127.0.0.1:5000")
    app.run(debug=True, host="0.0.0.0", port=5000)
