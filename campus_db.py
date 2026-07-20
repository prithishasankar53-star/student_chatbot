"""
campus_db.py
------------
Mock campus database engine for the Student Assistance AI system.
Provides dynamic data resolution for student records, attendance,
fees, exam timetables, academic performance, and library loans.
"""

STUDENTS_DB = {
    "CS202401": {
        "name": "Alex Johnson",
        "student_id": "CS202401",
        "department": "Computer Science & Engineering",
        "semester": "4th Semester",
        "email": "alex.johnson@campus.edu",
        "advisor": "Dr. Sarah Jenkins",
        "gpa": 3.85,
        "overall_attendance": 88.5,
        "attendance": {
            "CS101": {"course_name": "Data Structures & Algorithms", "percentage": 92.0, "attended": 46, "total": 50},
            "CS102": {"course_name": "Database Management Systems", "percentage": 85.0, "attended": 34, "total": 40},
            "MATH201": {"course_name": "Discrete Mathematics", "percentage": 86.6, "attended": 26, "total": 30},
            "CS103": {"course_name": "Computer Networks", "percentage": 90.0, "attended": 36, "total": 40},
        },
        "fees": {
            "total_tuition": 4500,
            "paid": 4500,
            "balance": 0,
            "status": "Paid In Full",
            "due_date": "N/A",
            "last_receipt": "REC-2026-8821",
        },
        "exams": [
            {"course_code": "CS101", "course_name": "Data Structures", "date": "May 15, 2026", "time": "09:00 AM - 12:00 PM", "hall": "Auditorium Hall A"},
            {"course_code": "CS102", "course_name": "Database Systems", "date": "May 18, 2026", "time": "02:00 PM - 05:00 PM", "hall": "Lab Block 3"},
            {"course_code": "MATH201", "course_name": "Discrete Math", "date": "May 21, 2026", "time": "09:00 AM - 12:00 PM", "hall": "Hall B"},
            {"course_code": "CS103", "course_name": "Networks", "date": "May 25, 2026", "time": "02:00 PM - 05:00 PM", "hall": "Auditorium Hall A"},
        ],
        "grades": [
            {"code": "CS101", "name": "Data Structures", "grade": "A", "credits": 4},
            {"code": "CS102", "name": "DBMS", "grade": "A-", "credits": 4},
            {"code": "MATH201", "name": "Discrete Math", "grade": "A", "credits": 3},
        ],
        "library": {
            "borrowed_count": 2,
            "max_allowed": 4,
            "books": [
                {"title": "Clean Code by Robert C. Martin", "due_date": "May 30, 2026", "fine": 0},
                {"title": "Introduction to Algorithms (CLRS)", "due_date": "June 05, 2026", "fine": 0},
            ],
        },
    },
    "EC202305": {
        "name": "Priya Sharma",
        "student_id": "EC202305",
        "department": "Electronics & Communication",
        "semester": "6th Semester",
        "email": "priya.sharma@campus.edu",
        "advisor": "Prof. Robert Vance",
        "gpa": 3.42,
        "overall_attendance": 72.0,  # Below 75% warning!
        "attendance": {
            "EC301": {"course_name": "Digital Signal Processing", "percentage": 68.0, "attended": 34, "total": 50},
            "EC302": {"course_name": "VLSI Design & Architecture", "percentage": 75.0, "attended": 30, "total": 40},
            "EC303": {"course_name": "Communication Systems", "percentage": 73.3, "attended": 22, "total": 30},
        },
        "fees": {
            "total_tuition": 4800,
            "paid": 4350,
            "balance": 450,
            "status": "Partial Pending",
            "due_date": "August 15, 2026",
            "last_receipt": "REC-2026-4109",
        },
        "exams": [
            {"course_code": "EC301", "course_name": "DSP", "date": "May 14, 2026", "time": "09:00 AM - 12:00 PM", "hall": "Hall C"},
            {"course_code": "EC302", "course_name": "VLSI Design", "date": "May 17, 2026", "time": "09:00 AM - 12:00 PM", "hall": "Hall C"},
            {"course_code": "EC303", "course_name": "Comm Systems", "date": "May 20, 2026", "time": "02:00 PM - 05:00 PM", "hall": "Lab Block 1"},
        ],
        "grades": [
            {"code": "EC301", "name": "DSP", "grade": "B", "credits": 4},
            {"code": "EC302", "name": "VLSI", "grade": "B+", "credits": 4},
            {"code": "EC303", "name": "Comm Systems", "grade": "A-", "credits": 4},
        ],
        "library": {
            "borrowed_count": 1,
            "max_allowed": 4,
            "books": [
                {"title": "Digital Integrated Circuits by Jan M. Rabaey", "due_date": "May 22, 2026", "fine": 0},
            ],
        },
    },
    "ME202412": {
        "name": "Rahul Verma",
        "student_id": "ME202412",
        "department": "Mechanical Engineering",
        "semester": "2nd Semester",
        "email": "rahul.verma@campus.edu",
        "advisor": "Dr. Aris Thorne",
        "gpa": 3.91,
        "overall_attendance": 94.0,
        "attendance": {
            "ME101": {"course_name": "Engineering Thermodynamics", "percentage": 95.0, "attended": 38, "total": 40},
            "ME102": {"course_name": "Fluid Mechanics", "percentage": 93.0, "attended": 28, "total": 30},
        },
        "fees": {
            "total_tuition": 4200,
            "paid": 4200,
            "balance": 0,
            "status": "Paid In Full",
            "due_date": "N/A",
            "last_receipt": "REC-2026-9912",
        },
        "exams": [
            {"course_code": "ME101", "course_name": "Thermodynamics", "date": "May 16, 2026", "time": "09:00 AM - 12:00 PM", "hall": "Mechanical Lab A"},
            {"course_code": "ME102", "course_name": "Fluid Mechanics", "date": "May 19, 2026", "time": "02:00 PM - 05:00 PM", "hall": "Auditorium Hall B"},
        ],
        "grades": [
            {"code": "ME101", "name": "Thermodynamics", "grade": "A+", "credits": 4},
            {"code": "ME102", "name": "Fluid Mechanics", "grade": "A", "credits": 4},
        ],
        "library": {
            "borrowed_count": 0,
            "max_allowed": 4,
            "books": [],
        },
    },
}


def get_student(student_id: str):
    """Retrieve full student record by ID (case-insensitive)."""
    if not student_id:
        return None
    return STUDENTS_DB.get(student_id.upper().strip())


def get_all_demo_students():
    """Return key summary for demo student dropdown selection."""
    return [
        {"id": s["student_id"], "name": s["name"], "dept": s["department"], "sem": s["semester"]}
        for s in STUDENTS_DB.values()
    ]
