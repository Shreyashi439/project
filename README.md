 Clinic AI Assistant

An AI-powered analytics assistant for clinic data that converts natural language questions into SQL queries, executes them securely, and returns insights with optional visualizations.

Built using **FastAPI + Vanna AI + SQLite + Plotly**.

---

Features

* Natural Language → SQL conversion using LLM (Llama 3 via Groq)
* Secure SQL execution (SELECT-only enforcement)
* Memory-based learning using Vanna Agent Memory
* FastAPI backend with interactive frontend dashboard
* Pre-seeded intelligent query examples

---

Project Structure


---

Final Project Structure
Ensure your folder looks like this to avoid import errors:
text
project/
├── .env                 # Secret keys
├── clinic.db            # Generated SQLite DB
├── index.html           # Dashboard UI
├── main.py              # FastAPI Server
├── requirements.txt     # Dependencies
├── seed_memory.py       # AI Training
├── setup_database.py    # Dummy Data Generator
├── vanna_setup.py       # AI Configuration
├── README.md            # Documentation
└── RESULTS.md           # QA Logs


---

Setup Instructions

1. Create Virtual Environment
First, isolate your project and install the necessary libraries. Open your terminal in the project root:

bash
python -m venv venv


Activate it:

* Windows

bash
venv\Scripts\activate


* Mac/Linux

bash
source venv/bin/activate


---

2. Install Requirements

bash
pip install -r requirements.txt


---

3. Set Environment Variables

Create a `.env` file:


GROQ_API_KEY=your_groq_api_key_here


---

Database Setup
Run the database setup script. This creates clinic.db and populates it with 200 patients, 15 doctors, and various records using the Faker library.

Run the following to create tables and insert dummy data:

bash
python setup_database.py

This will create:

* 200 patients
* 15 doctors
* 500 appointments
* 300 invoices
* 350 treatments

---

Seed Agent Memory

Before starting the app, you must "teach" the Vanna agent how to query your specific clinic schema. This script injects 34 reference Q&A pairs into the agent's memory.Pre-load the AI with known correct SQL examples:

bash
python seed_memory.py


This improves:

* Accuracy
* Query consistency
* Reduced hallucinations

Why this is important: It ensures the AI understands that "Total Revenue" refers to the paid_amount in the invoices table and knows how to join doctors to treatments.
---

Run the API Server

Start the FastAPI server using Uvicorn. The --reload flag is useful for development as it restarts the server whenever you change code.
bash
uvicorn main:app --reload


Server will start at:


http://127.0.0.1:8000


---

Access Dashboard

Open in browser:


http://127.0.0.1:8000/dashboard


---

API Documentation

Swagger UI:


http://127.0.0.1:8000/docs


---

API Usage

POST `http://127.0.0.1:8000/chat`
Request Body:

json
{
  "question": "Show monthly appointment count"
}

Response:

json

{
  "message": "Tool limit reached after 5 executions. Task may be incomplete.",
  "sql_query": "SELECT STRFTIME('%m', appointment_date) AS month, COUNT(*) AS count FROM appointments GROUP BY STRFTIME('%m', appointment_date)",
  "columns": [
    "month",
    "count"
  ],
  "rows": [
    [
      "01",
      38
    ],
    [
      "02",
      49
    ],
    [
      "03",
      40
    ],
    [
      "04",
      45
    ],
    [
      "05",
      49
    ],
    [
      "06",
      31
    ],
    [
      "07",
      38
    ],
    [
      "08",
      39
    ],
    [
      "09",
      40
    ],
    [
      "10",
      40
    ],
    [
      "11",
      45
    ],
    [
      "12",
      46
    ]
  ],
  "row_count": 12,
  "chart": null,
  "chart_type": null
}


---

GET `http://127.0.0.1:8000/health`

Response:

json
{
  "status": "ok",
  "database": "connected",
  "agent_memory_items": count
}


---

Architecture Overview

Tech Stack
- **Backend:** FastAPI (main.py)
- **AI Engine:** Vanna 2.0 with Groq (Llama 3.3-70b)
- **Database:** SQLite (Read-only for AI)
```
User (Frontend - index.html)
        ↓
FastAPI Backend (main.py)
        ↓
Vanna AI Agent (vanna_setup.py)
        ↓
Secure SQL Runner (SQLite)
        ↓
Database (clinic.db)
        ↓
    Response 


Key Components:

* Vanna Agent

  * Converts natural language → SQL
  * Uses memory for better accuracy

* SecureSqliteRunner

  * Blocks non-SELECT queries
  * Prevents SQL injection & unsafe operations

* FastAPI

  * Handles API requests
  * Streams AI responses



---

Security Features

* Only `SELECT` queries allowed
* Forbidden keywords blocked:

  * INSERT, UPDATE, DELETE, DROP, etc.
* No access to system tables (`sqlite_master`)
* Dual validation (Agent + Backend)


---

Testing

Refer to `RESULTS.md` for:

* 34 test queries
* SQL correctness
* Accuracy validation

---

Status

* Backend: Working
* Database: Populated
* AI Agent: Functional
* Security: Enforced

---

Future Improvements

* Add Rate Limiting
* Add caching layer

---


