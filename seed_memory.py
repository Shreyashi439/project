import asyncio
import uuid
import logging
import time
from vanna_setup import get_agent
from vanna.core.user import User
from vanna.core.tool import ToolContext

# ---------------------------------------------------------
# LOGGING SETUP
# ---------------------------------------------------------
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger("ClinicAI-Seeder")

# ---------------------------------------------------------
# THE "KNOWN GOOD" 15+ PAIRS (Covering all Requirements)
# ---------------------------------------------------------
seed_data = [

    # 1. Patient Count
    {
        "question": "How many patients are registered?",
        "sql": "SELECT COUNT(*) FROM patients;"
    },
    {
        "question": "List all patients",
        "sql": "SELECT * FROM patients;"
    },
    {
        "question": "Show patients from Bangalore",
        "sql": "SELECT * FROM patients WHERE city = 'Bangalore';"
    },
    {
        "question": "How many male patients are there?",
        "sql": "SELECT COUNT(*) FROM patients WHERE gender = 'M';"
    },
    {
        "question": "Total number of patients",
        "sql": "SELECT COUNT(*) FROM patients;"
    },

    # 2. Doctors
    {
        "question": "List all doctors and their specialization",
        "sql": "SELECT name, specialization FROM doctors;"
    },
    {
        "question": "How many appointments does each doctor have?",
        "sql": """
        SELECT d.name, COUNT(a.id)
        FROM doctors d
        LEFT JOIN appointments a ON d.id = a.doctor_id
        GROUP BY d.name;
        """
    },
    {
        "question": "Which doctor is the busiest?",
        "sql": """
        SELECT d.name, COUNT(a.id) AS total_appointments
        FROM doctors d
        JOIN appointments a ON d.id = a.doctor_id
        GROUP BY d.name
        ORDER BY total_appointments DESC
        LIMIT 1;
        """
    },

    # 3. Appointments last month
    {
        "question": "Show all cancelled appointments",
        "sql": "SELECT * FROM appointments WHERE status = 'Cancelled';"
    },
     {
        "question": "Show appointments by doctor",
        "sql": """
        SELECT d.name, a.*
        FROM appointments a
        JOIN doctors d ON a.doctor_id = d.id;
        """
    },
     {
        "question": "Show appointments by month",
        "sql": """
        SELECT strftime('%Y-%m', appointment_date) AS month, COUNT(*)
        FROM appointments
        GROUP BY month;
        """
    },
    {
        "question": "Show appointments from last month",
        "sql": "SELECT * FROM appointments WHERE appointment_date >= date('now','-1 month');"
    },

    # 4. Doctor with most appointments
    {
        "question": "Which doctor has the most appointments?",
        "sql": """
        SELECT d.name, COUNT(a.id)
        FROM doctors d
        JOIN appointments a ON d.id = a.doctor_id
        GROUP BY d.name
        ORDER BY COUNT(a.id) DESC
        LIMIT 1;
        """
    },

    # 5. Total Revenue (🔥 critical)
    {
        "question": "What is the total revenue?",
        "sql": "SELECT SUM(paid_amount) FROM invoices;"
    },
    {
        "question": "Total earnings",
        "sql": "SELECT SUM(paid_amount) FROM invoices;"
    },
    {
        "question": "How much money did we make?",
        "sql": "SELECT SUM(paid_amount) FROM invoices;"
    },

    # 6. Revenue by doctor
    {
        "question": "Show revenue by doctor",
        "sql": """
        SELECT d.name, SUM(t.cost)
        FROM doctors d
        JOIN appointments a ON d.id = a.doctor_id
        JOIN treatments t ON a.id = t.appointment_id
        GROUP BY d.name;
        """
    },

    # 7. Cancelled appointments
    {
        "question": "How many cancelled appointments last quarter?",
        "sql": """
        SELECT COUNT(*) 
        FROM appointments 
        WHERE status = 'Cancelled' 
        AND appointment_date >= date('now','-3 months');
        """
    },
     {
        "question": "Show unpaid invoices",
        "sql": "SELECT * FROM invoices WHERE status != 'Paid';"
    },
    {
        "question": "What is the average treatment cost?",
        "sql": "SELECT AVG(cost) FROM treatments;"
    },

    # 8. Top patients
    {
        "question": "Top 5 patients by spending",
        "sql": """
        SELECT p.first_name, p.last_name, SUM(i.paid_amount)
        FROM patients p
        JOIN invoices i ON p.id = i.patient_id
        GROUP BY p.id
        ORDER BY SUM(i.paid_amount) DESC
        LIMIT 5;
        """
    },

    # 9. Avg treatment cost
    {
        "question": "Average treatment cost by specialization",
        "sql": """
        SELECT d.specialization, AVG(t.cost)
        FROM treatments t
        JOIN appointments a ON t.appointment_id = a.id
        JOIN doctors d ON a.doctor_id = d.id
        GROUP BY d.specialization;
        """
    },

    # 10. Monthly appointments
    {
        "question": "Monthly appointment count",
        "sql": """
        SELECT strftime('%Y-%m', appointment_date), COUNT(*)
        FROM appointments
        GROUP BY 1;
        """
    },

    # 11. Patients by city
    {
        "question": "Which city has the most patients?",
        "sql": """
        SELECT city, COUNT(*)
        FROM patients
        GROUP BY city
        ORDER BY COUNT(*) DESC
        LIMIT 1;
        """
    },

    # 12. Frequent patients
    {
        "question": "Patients who visited more than 3 times",
        "sql": """
        SELECT p.first_name, p.last_name, COUNT(a.id)
        FROM patients p
        JOIN appointments a ON p.id = a.patient_id
        GROUP BY p.id
        HAVING COUNT(a.id) > 3;
        """
    },

    # 13. Unpaid invoices
    {
        "question": "Show unpaid invoices",
        "sql": "SELECT * FROM invoices WHERE status != 'Paid';"
    },

    # 14. No-show %
    {
        "question": "What percentage of appointments are no-shows?",
        "sql": """
        SELECT 
        (COUNT(CASE WHEN status='No-Show' THEN 1 END) * 100.0) / COUNT(*)
        FROM appointments;
        """
    },

    # 15. Busiest day
    {
        "question": "Busiest day of the week",
        "sql": """
        SELECT strftime('%w', appointment_date), COUNT(*)
        FROM appointments
        GROUP BY 1
        ORDER BY COUNT(*) DESC
        LIMIT 1;
        """
    },

    # 16. Revenue trend
    {
        "question": "Revenue trend by month",
        "sql": """
        SELECT strftime('%Y-%m', invoice_date), SUM(paid_amount)
        FROM invoices
        GROUP BY 1;
        """
    },

    # 17. Avg duration
    {
        "question": "Average appointment duration by doctor",
        "sql": """
        SELECT d.name, AVG(t.duration_minutes)
        FROM doctors d
        JOIN appointments a ON d.id = a.doctor_id
        JOIN treatments t ON a.id = t.appointment_id
        GROUP BY d.name;
        """
    },

    # 18. Overdue invoices
    {
        "question": "Patients with overdue invoices",
        "sql": """
        SELECT p.first_name, p.last_name, i.*
        FROM patients p
        JOIN invoices i ON p.id = i.patient_id
        WHERE i.status = 'Overdue';
        """
    },

    # 19. Revenue by department
    {
        "question": "Revenue by department",
        "sql": """
        SELECT d.department, SUM(t.cost)
        FROM doctors d
        JOIN appointments a ON d.id = a.doctor_id
        JOIN treatments t ON a.id = t.appointment_id
        GROUP BY d.department;
        """
    },

    # 20. Registration trend
    {
        "question": "Patient registration trend",
        "sql": """
        SELECT strftime('%Y-%m', registered_date), COUNT(*)
        FROM patients
        GROUP BY 1;
        """
    },
    {
        "question": "Show monthly revenue trend",
        "sql": """
        SELECT strftime('%Y-%m', invoice_date), SUM(paid_amount)
        FROM invoices
        GROUP BY 1;
        """
    },
]

async def seed_agent_memory():
    logger.info("Initializing Agent for seeding...")
    agent = get_agent()
    memory = agent.agent_memory
    admin_user = User(id="admin_preseed")
    
    start_time = time.time()
    logger.info(f"Targeting {type(memory).__name__}. Starting pre-seed of {len(seed_data)} examples.")

    for i, ex in enumerate(seed_data, 1):
        try:
            item_start = time.time()
            
            # Context setup for memory storage
            context = ToolContext(
                user=admin_user,
                conversation_id=f"seed-{uuid.uuid4()}",
                request_id=f"req-{uuid.uuid4()}",
                agent_memory=memory
            )

            # Store the "Known Good" pair
            await memory.save_tool_usage(
                question=ex["question"],
                tool_name="run_sql",
                args={"sql": ex["sql"]},
                context=context,
                success=True
            )
            
            duration = time.time() - item_start
            logger.info(f"[{i:02d}/{len(seed_data)}] SUCCESS: '{ex['question']}' (Stored in {duration:.2f}s)")
            
            
            await asyncio.sleep(0.1)

        except Exception as e:
            logger.error(f"[{i:02d}/{len(seed_data)}] FAILED: '{ex['question']}'. Error: {e}")

    total_time = time.time() - start_time
    logger.info(f"--- PRE-SEEDING COMPLETE ---")
    logger.info(f"Total entries processed: {len(seed_data)}")
    logger.info(f"Total time elapsed: {total_time:.2f}s")

if __name__ == "__main__":
    asyncio.run(seed_agent_memory())