# Enterprise AI-Powered Student Assistance Assistant ("Campus Intelligence Engine")

An advanced, enterprise-grade AI chatbot platform designed for university helpdesks. Integrates n-gram TF-IDF intent classification, Levenshtein spell-correction, multi-entity extraction, multi-turn session memory, dynamic campus database lookups, voice recognition (STT/TTS), real-time analytics monitoring, and a sleek interactive dashboard UI.

---

## 🌟 Key Features & Pro Architecture

1. **Dynamic Campus Database Resolution (`campus_db.py`)**:
   - Replaces hardcoded answers with dynamic data lookups (Attendance %, Fee Balances, Exam Timetables, Grades/GPA, Library Loans).
   - Includes built-in student profiles (`CS202401` Alex Johnson, `EC202305` Priya Sharma, `ME202412` Rahul Verma) with interactive profile switching.

2. **Advanced NLP Pipeline & Typo Resilience (`preprocess.py`)**:
   - **Spell Correction**: Auto-repairs student typos (e.g. `attendence` -> `attendance`, `exm` -> `exam`, `libary` -> `library`).
   - **Multi-Entity Extraction**: Extracts Student IDs, Course Codes (`CS101`, `MATH201`), Semesters, and Dates using regex patterns.

3. **High-Coverage Intent Engine (`intents.json` & `train_model.py`)**:
   - Features **20+ campus intents** (Exams, Attendance, Fees, GPA, Library, Scholarships, Placements, IT/WiFi, Hostel/Mess, Transcripts, etc.).
   - Utilizes bi-gram (`ngram_range=(1, 2)`) TF-IDF vectorization with sublinear scaling and Logistic Regression.

4. **Multi-Turn Session & Context Memory (`chatbot.py`)**:
   - Maintains conversation history and active student ID context across turns.
   - Generates structured UI card payloads (Progress bars, Fee receipts, Timetables, Grades table).

5. **Executive Web Dashboard UI (`templates/index.html`)**:
   - Light & Dark mode glassmorphic UI.
   - Interactive Student Selector with real-time GPA and Attendance header badges.
   - Voice Input (Speech-to-Text) and Text-to-Speech audio reader.
   - Real-time Analytics Modal Drawer tracking model accuracy, satisfaction ratings, and unhandled query logs.

---

## 📁 Project Structure

```
student_chatbot/
├── app.py                  # Enterprise Flask REST Web Server
├── chatbot.py              # Core NLP & Context Engine + Card Generator
├── campus_db.py            # Mock Student Database Engine
├── preprocess.py           # Spell correction, tokenization, entity extraction
├── train_model.py          # N-gram ML model training pipeline
├── intents.json           # 20+ Campus Intents dataset with 200+ pattern phrases
├── model.pkl               # Saved trained classification model & vectorizer
├── requirements.txt        # Python dependencies
├── unanswered_queries.log  # Low-confidence query log for analytics
└── templates/
    └── index.html          # Executive Web Dashboard UI
```

---

## 🚀 Quick Setup & Execution Guide

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Train / Retrain the Model
```bash
python train_model.py
```

### 3. Run the Web Dashboard
```bash
python app.py
```
Open **`http://127.0.0.1:5000`** in your web browser.

---

## 🌐 REST API Reference

| Endpoint | Method | Description |
| :--- | :--- | :--- |
| `POST /chat` | `POST` | Send message `{ message, student_id, session_id }`, returns reply, intent, confidence, and card widget payload |
| `GET /api/students` | `GET` | List all available demo student profiles |
| `GET /api/student/<id>` | `GET` | Fetch detailed record for a specific student ID |
| `GET /api/analytics` | `GET` | Retrieve real-time accuracy, satisfaction rates, and unhandled query logs |
| `POST /api/feedback` | `POST` | Record user satisfaction ratings (`up` / `down`) |
| `GET /health` | `GET` | System health check |

---

## 🎓 Viva & Project Presentation Highlights

- **Machine Learning Architecture**: TF-IDF (Unigrams + Bigrams) + Calibrated Logistic Regression classifier.
- **Dynamic Data Synthesis**: Rule-based intent prediction combined with relational database query resolution.
- **Robustness**: Resilient against spelling mistakes, typos, and phrasing variations via Levenshtein dictionary distance.
- **Accessibility & UX**: Voice recognition (Speech-to-Text), Speech Synthesis (TTS), dark mode support, and contextual UI cards.
