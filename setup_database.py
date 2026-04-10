import sqlite3
import random
from datetime import datetime, timedelta
from faker import Faker

fake = Faker()

DB_NAME = "clinic.db"

def create_tables(conn):
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS patients (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        first_name TEXT NOT NULL,
        last_name TEXT NOT NULL,
        email TEXT,
        phone TEXT,
        date_of_birth DATE,
        gender TEXT,
        city TEXT,
        registered_date DATE
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS doctors (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        specialization TEXT,
        department TEXT,
        phone TEXT
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS appointments (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        patient_id INTEGER,
        doctor_id INTEGER,
        appointment_date DATETIME,
        status TEXT,
        notes TEXT
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS treatments (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        appointment_id INTEGER,
        treatment_name TEXT,
        cost REAL,
        duration_minutes INTEGER
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS invoices (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        patient_id INTEGER,
        invoice_date DATE,
        total_amount REAL,
        paid_amount REAL,
        status TEXT
    )
    """)

    conn.commit()


def insert_data(conn):
    cursor = conn.cursor()

    cities = ["Mumbai", "Delhi", "Bangalore", "Hyderabad", "Chennai",
              "Pune", "Kolkata", "Ahmedabad"]

    specializations = [
        ("Dermatology", "Skin"),
        ("Cardiology", "Heart"),
        ("Orthopedics", "Bones"),
        ("General", "General"),
        ("Pediatrics", "Child Care")
    ]

    # ---------------- Doctors ----------------
    doctors = []
    for _ in range(15):
        spec = random.choice(specializations)
        doctors.append((
            fake.name(),
            spec[0],
            spec[1],
            fake.phone_number() if random.random() > 0.2 else None
        ))

    cursor.executemany("""
    INSERT INTO doctors (name, specialization, department, phone)
    VALUES (?, ?, ?, ?)
    """, doctors)

    # ---------------- Patients ----------------
    patients = []
    for _ in range(200):
        patients.append((
            fake.first_name(),
            fake.last_name(),
            fake.email() if random.random() > 0.2 else None,
            fake.phone_number() if random.random() > 0.2 else None,
            fake.date_of_birth(minimum_age=1, maximum_age=80),
            random.choice(["M", "F"]),
            random.choice(cities),
            fake.date_between(start_date="-2y", end_date="today")
        ))

    cursor.executemany("""
    INSERT INTO patients 
    (first_name, last_name, email, phone, date_of_birth, gender, city, registered_date)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, patients)

    # ---------------- Appointments ----------------
    statuses = ["Scheduled", "Completed", "Cancelled", "No-Show"]

    appointments = []
    for _ in range(500):
        appointments.append((
            random.randint(1, 200),
            random.randint(1, 15),
            fake.date_time_between(start_date="-12M", end_date="now"),
            random.choice(statuses),
            fake.sentence() if random.random() > 0.3 else None
        ))

    cursor.executemany("""
    INSERT INTO appointments 
    (patient_id, doctor_id, appointment_date, status, notes)
    VALUES (?, ?, ?, ?, ?)
    """, appointments)

    # ---------------- Treatments ----------------
    treatments = []
    for i in range(1, 350):
        treatments.append((
            random.randint(1, 500),
            random.choice(["X-Ray", "Blood Test", "MRI", "Consultation"]),
            round(random.uniform(50, 5000), 2),
            random.randint(10, 120)
        ))

    cursor.executemany("""
    INSERT INTO treatments 
    (appointment_id, treatment_name, cost, duration_minutes)
    VALUES (?, ?, ?, ?)
    """, treatments)

    # ---------------- Invoices ----------------
    invoice_status = ["Paid", "Pending", "Overdue"]

    invoices = []
    for _ in range(300):
        total = round(random.uniform(100, 5000), 2)
        paid = total if random.random() > 0.3 else round(random.uniform(0, total), 2)

        invoices.append((
            random.randint(1, 200),
            fake.date_between(start_date="-12M", end_date="today"),
            total,
            paid,
            random.choice(invoice_status)
        ))

    cursor.executemany("""
    INSERT INTO invoices 
    (patient_id, invoice_date, total_amount, paid_amount, status)
    VALUES (?, ?, ?, ?, ?)
    """, invoices)

    conn.commit()

    print("✅ Database created successfully!")
    print("Patients: 200")
    print("Doctors: 15")
    print("Appointments: 500")
    print("Treatments: 350")
    print("Invoices: 300")


def main():
    conn = sqlite3.connect(DB_NAME)

    create_tables(conn)
    insert_data(conn)

    conn.close()


if __name__ == "__main__":
    main()