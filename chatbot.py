"""
chatbot.py
-----------
Core AI Chatbot Engine for Campus Student Assistance.

Features:
  - TF-IDF + Logistic Regression Intent Classification
  - Spell-correction & fuzzy keyword resilience
  - Dynamic Campus DB record resolution (Attendance, Fees, Exams, Grades, Library)
  - Multi-turn session context (remembers student ID across messages)
  - Rich UI Card Payload Generation (Widgets for dashboard rendering)
  - Automated low-confidence query logging for analytics
"""

import pickle
import random
import logging
from datetime import datetime

from preprocess import preprocess, extract_entities
from campus_db import get_student, get_all_demo_students

CONFIDENCE_THRESHOLD = 0.28  # below this -> fallback response
LOG_FILE = "unanswered_queries.log"

logging.basicConfig(
    filename=LOG_FILE,
    level=logging.INFO,
    format="%(asctime)s | %(message)s",
)


class StudentChatbot:
    def __init__(self, model_path="model.pkl"):
        self.load_model(model_path)
        # Session store: session_id -> { "student_id": ..., "history": [...] }
        self.sessions = {}
        self.query_logs = []

    def load_model(self, model_path="model.pkl"):
        """Load trained classification pipeline."""
        with open(model_path, "rb") as f:
            saved = pickle.load(f)

        self.vectorizer = saved["vectorizer"]
        self.classifier = saved["classifier"]
        self.intents_data = saved["intents_data"]
        self.model_accuracy = saved.get("accuracy", 0.85)

        self.responses = {
            intent["tag"]: intent["responses"] for intent in self.intents_data["intents"]
        }

    def get_session(self, session_id: str = "default"):
        """Get or initialize session state."""
        if session_id not in self.sessions:
            self.sessions[session_id] = {
                "student_id": "CS202401",  # Default demo student
                "history": [],
            }
        return self.sessions[session_id]

    def predict_intent(self, text: str):
        """Returns (tag, confidence) for input message."""
        cleaned = preprocess(text)
        if not cleaned.strip():
            return "fallback", 0.0

        X = self.vectorizer.transform([cleaned])
        probs = self.classifier.predict_proba(X)[0]
        best_idx = probs.argmax()
        tag = str(self.classifier.classes_[best_idx])
        confidence = float(probs[best_idx])
        return tag, confidence

    def build_card(self, tag: str, student: dict, course_code: str = None):
        """Construct structured widget data cards for interactive UI rendering."""
        if not student:
            return None

        if tag == "attendance_check":
            if course_code and course_code in student["attendance"]:
                cinfo = student["attendance"][course_code]
                return {
                    "type": "attendance_single",
                    "title": f"Attendance: {course_code} - {cinfo['course_name']}",
                    "overall": cinfo["percentage"],
                    "details": f"{cinfo['attended']} out of {cinfo['total']} classes attended.",
                    "status": "Good" if cinfo["percentage"] >= 75 else "Warning: Shortage!",
                }
            return {
                "type": "attendance_summary",
                "title": f"Overall Attendance: {student['overall_attendance']}%",
                "overall": student["overall_attendance"],
                "courses": [
                    {"code": code, "name": item["course_name"], "pct": item["percentage"]}
                    for code, item in student["attendance"].items()
                ],
                "status": "Eligible" if student["overall_attendance"] >= 75 else "Detention Risk",
            }

        elif tag == "fee_status":
            f = student["fees"]
            return {
                "type": "fee_card",
                "title": f"Fee Status: {f['status']}",
                "balance": f["balance"],
                "paid": f["paid"],
                "total": f["total_tuition"],
                "due_date": f["due_date"],
                "receipt": f["last_receipt"],
            }

        elif tag == "exam_schedule":
            return {
                "type": "exam_card",
                "title": "Semester Examination Timetable",
                "exams": student["exams"],
            }

        elif tag == "grades_gpa":
            return {
                "type": "grades_card",
                "title": f"Academic Transcript Summary - GPA: {student['gpa']}",
                "gpa": student["gpa"],
                "grades": student["grades"],
            }

        elif tag == "library_info":
            lib = student["library"]
            return {
                "type": "library_card",
                "title": f"Library Loans ({lib['borrowed_count']}/{lib['max_allowed']} Books)",
                "books": lib["books"],
            }

        elif tag == "student_profile":
            return {
                "type": "profile_card",
                "title": f"Student Profile: {student['name']}",
                "student_id": student["student_id"],
                "department": student["department"],
                "semester": student["semester"],
                "email": student["email"],
                "advisor": student["advisor"],
                "gpa": student["gpa"],
                "attendance": f"{student['overall_attendance']}%",
            }

        return None

    def get_response(self, user_message: str, session_id: str = "default", requested_student_id: str = None) -> dict:
        """
        Main engine pipeline:
          1. Retrieve session & context
          2. Extract entities (Student ID, Course Code, etc.)
          3. Classify intent & calculate confidence
          4. Resolve dynamic data from Campus DB
          5. Generate structured UI payload
        """
        session = self.get_session(session_id)
        entities = extract_entities(user_message)

        # Update session student ID if explicitly provided in API or message
        if requested_student_id and get_student(requested_student_id):
            session["student_id"] = requested_student_id.upper()
        elif entities.get("student_id") and get_student(entities["student_id"]):
            session["student_id"] = entities["student_id"]

        current_student_id = session.get("student_id", "CS202401")
        student_data = get_student(current_student_id)

        tag, confidence = self.predict_intent(user_message)

        # Handle fallback for unrecognized queries
        if confidence < CONFIDENCE_THRESHOLD:
            log_msg = f"UNRECOGNIZED QUERY: '{user_message}' (best tag: {tag}, conf: {confidence:.2f})"
            logging.info(log_msg)
            self.query_logs.append({
                "query": user_message,
                "best_tag": tag,
                "confidence": round(confidence, 3),
                "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            })
            tag = "fallback"

        # Select random base response phrase
        base_reply = random.choice(self.responses.get(tag, self.responses["fallback"]))
        dynamic_note = ""

        # Personalize base text reply when student context is active
        if student_data:
            if tag == "greeting":
                dynamic_note = f" Welcome back, {student_data['name']} ({student_data['student_id']})!"
            elif tag == "attendance_check":
                dynamic_note = f" [Student: {student_data['name']}, Overall Attendance: {student_data['overall_attendance']}%]"
            elif tag == "fee_status":
                dynamic_note = f" [Student: {student_data['name']}, Balance Due: ${student_data['fees']['balance']}]"
            elif tag == "grades_gpa":
                dynamic_note = f" [Student: {student_data['name']}, Cumulative GPA: {student_data['gpa']}]"
            elif tag == "student_profile":
                dynamic_note = f" Showing details for {student_data['name']} ({student_data['student_id']})."

        full_reply = base_reply + dynamic_note

        # Generate structured card payload for interactive dashboard UI
        course_code = entities.get("course_code")
        card = self.build_card(tag, student_data, course_code)

        # Contextual follow-up suggestions
        suggestions_map = {
            "greeting": ["What is my attendance?", "When is my next exam?", "Check my fee status", "Show my GPA"],
            "attendance_check": ["Check fee status", "Show my exam timetable", "View my GPA"],
            "fee_status": ["Download fee receipt", "Check my attendance", "When are my exams?"],
            "exam_schedule": ["View subject attendance", "Library timings", "Contact faculty"],
            "grades_gpa": ["Check my attendance", "Scholarship eligibility", "View exam dates"],
            "fallback": ["Exam schedule", "Check attendance", "Fee payment", "Library timings"],
        }
        suggestions = suggestions_map.get(tag, ["Attendance", "Exams", "Fee Status", "Library Info"])

        record = {
            "user_message": user_message,
            "intent": tag,
            "confidence": round(confidence, 3),
            "entities": entities,
            "response": full_reply,
            "card": card,
            "active_student": {
                "id": student_data["student_id"],
                "name": student_data["name"],
                "dept": student_data["department"]
            } if student_data else None,
            "suggestions": suggestions,
            "timestamp": datetime.now().strftime("%I:%M %p"),
        }

        session["history"].append(record)
        return record

    def get_analytics(self):
        """Return real-time analytics data for the admin drawer."""
        return {
            "model_accuracy": round(self.model_accuracy * 100, 1),
            "total_intents": len(self.responses),
            "total_demo_students": len(get_all_demo_students()),
            "unanswered_count": len(self.query_logs),
            "recent_unanswered": self.query_logs[-10:][::-1],
        }


def run_cli():
    """CLI test interface."""
    bot = StudentChatbot()
    print("=== Campus Assistance AI Assistant (CLI) ===")
    print("Active Student ID: CS202401 (Alex Johnson)")
    print("Type 'quit' to exit.\n")

    while True:
        user_input = input("You: ").strip()
        if user_input.lower() in ("quit", "exit"):
            print("Bot: Good luck with your studies!")
            break
        result = bot.get_response(user_input)
        print(f"Bot: {result['response']}")
        print(f"     [Intent: {result['intent']} | Confidence: {result['confidence'] * 100:.1f}%]")
        if result.get("card"):
            print(f"     [Card Widget Payload]: {result['card']['type']} -> {result['card']['title']}")


if __name__ == "__main__":
    run_cli()
