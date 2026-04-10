# RESULTS.md

## Test Results for 20 Questions

---

### 1. How many patients do we have?
SQL: SELECT COUNT(*) AS total_patients FROM patients  
Result: 200  
Status: Correct  

---

### 2. List all doctors and their specializations  
SQL: SELECT name, specialization FROM doctors  
Result: 16 doctors listed with correct specializations  
Status: Correct  

Sample Output:
- name,specialization
Cheryl Mcclain,General
Debra Johnston,Cardiology
Nathan Harris,Cardiology
Vanessa Gibbs,General
Austin Campbell,Cardiology
Monica Williams,Orthopedics
Ashley Orr,Dermatology
Lindsay Frye,General
Alan Maldonado,Pediatrics
Miranda Shannon,Dermatology
Jeffery Delacruz,Orthopedics
John Lee,Pediatrics
Mary King,Cardiology
Devon Snow,Cardiology
Wesley Bailey,General



### 3. Show me appointments for last month  
SQL: SELECT * FROM appointments WHERE appointment_date BETWEEN '2026-03-01' AND '2026-03-31'
Status: Correct  
id,patient_id,doctor_id,appointment_date,status,notes

45,120,14,2026-03-29 15:11:00,Scheduled,
60,28,1,2026-03-07 05:21:00,No-Show,Fill always hard candidate management we happen.
65,103,10,2026-03-28 21:34:10,No-Show,
85,144,7,2026-03-17 11:56:15,Cancelled,Yourself property foreign throw throw.
93,25,12,2026-03-25 05:12:19,Cancelled,Heavy might police wish strong speak list with.
120,166,3,2026-03-10 16:14:10,Scheduled,
141,119,4,2026-03-10 01:03:05,No-Show,Relationship agreement shoulder marriage which establish improve.
144,96,13,2026-03-07 16:59:19,Scheduled,Heart hospital behind.
149,41,14,2026-03-22 03:12:03,No-Show,
153,134,6,2026-03-14 01:40:29,No-Show,Above technology actually scientist music agent ten.
158,115,10,2026-03-25 17:17:32,Cancelled,Develop one new similar sport particularly price ask.
159,68,6,2026-03-04 12:32:55,Cancelled,
162,196,12,2026-03-11 02:03:44,No-Show,Leave receive still you fast time.
168,140,10,2026-03-02 11:54:48,No-Show,
199,42,5,2026-03-27 00:36:39,Cancelled,
200,80,4,2026-03-11 21:07:56,Cancelled,Apply along color test professor.
204,68,9,2026-03-06 19:01:59,No-Show,Free pressure exist person sister conference put.
214,61,7,2026-03-07 00:01:31,Completed,Security black American bill particularly.
234,87,4,2026-03-29 21:45:54,Completed,President modern compare soldier agency.
265,94,10,2026-03-17 02:51:09,No-Show,Past place task white.
273,198,8,2026-03-03 20:04:49,Completed,Fly current voice generation phone.
275,196,10,2026-03-25 06:21:27,Cancelled,Practice whose material special growth foot drive.
279,76,6,2026-03-08 21:16:39,Completed,
295,93,14,2026-03-22 23:37:28,No-Show,
304,58,8,2026-03-21 13:27:57,No-Show,Debate market agency threat story discussion size.
318,25,11,2026-03-04 03:51:05,Cancelled,
320,121,4,2026-03-10 22:51:23,Scheduled,
332,13,7,2026-03-11 05:10:23,Scheduled,Contain loss ready assume song.
338,35,9,2026-03-12 17:08:34,Scheduled,
382,117,3,2026-03-16 06:59:10,Scheduled,In something check responsibility church receive.
383,73,3,2026-03-07 19:39:00,Scheduled,
389,56,1,2026-03-27 04:25:33,Scheduled,
402,118,12,2026-03-20 14:18:06,Cancelled,Main anything something.
416,51,1,2026-03-27 08:53:39,No-Show,Piece east red get provide.
418,132,15,2026-03-12 20:39:08,No-Show,
432,195,9,2026-03-20 21:23:41,Cancelled,
447,97,4,2026-03-13 00:09:52,Scheduled,Rich statement keep south.
452,43,2,2026-03-26 01:49:06,Scheduled,Control visit child land every identify size.
454,76,4,2026-03-09 00:09:31,Scheduled,
457,29,6,2026-03-19 22:08:04,Cancelled,Bag soon crime artist personal laugh thought.
475,49,8,2026-03-13 03:07:59,No-Show,Wish support house fill back woman.
486,49,4,2026-03-03 08:08:39,Scheduled,
489,138,4,2026-03-08 23:04:45,Cancelled,
498,121,13,2026-03-12 11:25:06,Cancelled,Forward management partner option modern.

### 4. Which doctor has the most appointments?  
SQL:
SELECT doctor_id, COUNT(*) as num_appointments FROM appointments GROUP BY doctor_id ORDER BY num_appointments DESC LIMIT 1;
Result:10, 41 
Status: Correct  
---

### 5. What is the total revenue?  
Summary: Logic found, but execution failed: Execution failed on sql 'SELECT SUM(revenue) AS total_revenue FROM revenue_table': no such table: revenue_table
SQL Query:
SELECT SUM(revenue) AS total_revenue FROM revenue_table 
Status: Incorrect
---

### 6. Show revenue by doctor  
Summary:Logic found, but execution failed: Execution failed on sql 'SELECT doctor_name, SUM(bill_amount) AS total_revenue FROM patient_appointment_details GROUP BY doctor_name ORDER BY total_revenue DESC;': no such table: patient_appointment_details
SQL Query:
SELECT doctor_name, SUM(bill_amount) AS total_revenue FROM patient_appointment_details GROUP BY doctor_name ORDER BY total_revenue DESC;
Status: Incorrect

---
### 7. How many cancelled appointments last quarter?  
Symmary:Logic found, but execution failed: Execution failed on sql 'SELECT COUNT(*) FROM appointments WHERE status = 'cancelled' AND date >= DATE_SUB(CURRENT_DATE, INTERVAL 3 MONTH)': near "3": syntax error
SQL Query:
SELECT COUNT(*) FROM appointments WHERE status = 'cancelled' AND date >= DATE_SUB(CURRENT_DATE, INTERVAL 3 MONTH)  
Status: Incorrect
---

### 8. Top 5 patients by spending  
Summary:Logic found, but execution failed: Execution failed on sql 'SELECT patient_id, SUM(amount) as total_spending FROM payments GROUP BY patient_id ORDER BY total_spending DESC LIMIT 5;': no such table: payments
SQL Query:
SELECT patient_id, SUM(amount) as total_spending FROM payments GROUP BY patient_id ORDER BY total_spending DESC LIMIT 5; 
Status: Incorrect
---

### 9. Average treatment cost by specialization  
Summary:Logic found, but execution failed: Execution failed on sql 'SELECT specialty, AVG(cost) as average_cost FROM treatments GROUP BY specialty;': no such column: specialty
SQL Query:
SELECT specialty, AVG(cost) as average_cost FROM treatments GROUP BY specialty; 
Status: Incorrect

---

### 10. Show monthly appointment count  
Summary:Logic found, but execution failed: Execution failed on sql 'SELECT DATE_PART('month', appointment_date) AS month, COUNT(*) AS count FROM appointments GROUP BY DATE_PART('month', appointment_date)': no such function: DATE_PART
SQL Query:
SELECT DATE_PART('month', appointment_date) AS month, COUNT(*) AS count FROM appointments GROUP BY DATE_PART('month', appointment_date) 
Status: Incorrect
---

### 11. Which city has the most patients?  
The city with the most patients is Bangalore.
SQL Query:
SELECT city FROM patients GROUP BY city ORDER BY COUNT(*) DESC LIMIT 1 
Status: Correct  
---

### 12. List patients who visited more than 3 times  
Summary: Logic found, but execution failed: Execution failed on sql 'SELECT patient_id FROM visits GROUP BY patient_id HAVING COUNT(visit_id) > 3;': no such table: visits
SQL Query:
SELECT patient_id FROM visits GROUP BY patient_id HAVING COUNT(visit_id) > 3;
Status:  Incorrect
---

### 13. Show unpaid invoices  
SQL: SELECT * FROM invoices WHERE status = 'paid'; 
Result: It is not equal to Pending + overdue invoices  
Status: Incorrect  

---

### 14. What percentage of appointments are no-shows?  
The percentage of appointments that are no-shows is 0.0%. This means that there are no no-show appointments in the data.
SQL Query:
SELECT (COUNT(CASE WHEN status = 'no-show' THEN 1 END) * 1.0 / COUNT(*)) * 100 AS no_show_percentage FROM appointments; 
Status: Correct  

---

### 15. Show the busiest day of the week  
Summary: Logic found, but execution failed: Execution failed on sql 'SELECT DAYOFWEEK(date) as day, COUNT(*) as count FROM records GROUP BY day ORDER BY count DESC LIMIT 1': no such table: records
SQL Query:
SELECT DAYOFWEEK(date) as day, COUNT(*) as count FROM records GROUP BY day ORDER BY count DESC LIMIT 1
Status: Incorrect  

---

### 16. Revenue trend by month  
Summary: Logic found, but execution failed: Execution failed on sql 'SELECT MONTH(date) AS month, SUM(amount) AS total_revenue FROM transactions GROUP BY MONTH(date) ORDER BY month;': no such table: transactions
SQL Query:
SELECT MONTH(date) AS month, SUM(amount) AS total_revenue FROM transactions GROUP BY MONTH(date) ORDER BY month;  
Status: Incorrect  

---

### 17. Average appointment duration by doctor  
Summary:Logic found, but execution failed: Execution failed on sql 'SELECT doctor, AVG(duration) AS average_duration FROM appointments GROUP BY doctor ORDER BY average_duration DESC;': no such column: doctor
SQL Query:
SELECT doctor, AVG(duration) AS average_duration FROM appointments GROUP BY doctor ORDER BY average_duration DESC;
Status: Incorrect
---

### 18. List patients with overdue invoices  
Logic found, but execution failed: Execution failed on sql 'SELECT patients.* FROM patients JOIN invoices ON patients.patient_id = invoices.patient_id WHERE invoices.due_date < CURRENT_DATE AND invoices.paid = FALSE;': no such column: invoices.due_date
SQL Query:
SELECT patients.* FROM patients JOIN invoices ON patients.patient_id = invoices.patient_id WHERE invoices.due_date < CURRENT_DATE AND invoices.paid = FALSE; 
Status: Incorrect
---

### 19. Compare revenue between departments  
Logic found, but execution failed: Execution failed on sql 'SELECT department, SUM(revenue) as total_revenue FROM revenue_table GROUP BY department ORDER BY total_revenue DESC;': no such table: revenue_table
SQL Query:
SELECT department, SUM(revenue) as total_revenue FROM revenue_table GROUP BY department ORDER BY total_revenue DESC;
Status: Incorrect

---

### 20. Show patient registration trend by month  
Summary: Logic found, but execution failed: Execution failed on sql 'SELECT MONTH(registration_datetime) AS month, COUNT(*) AS num_registrations FROM patients GROUP BY MONTH(registration_datetime) ORDER BY month;': no such column: registration_datetime
SQL Query:
SELECT MONTH(registration_datetime) AS month, COUNT(*) AS num_registrations FROM patients GROUP BY MONTH(registration_datetime) ORDER BY month; 
Status: Incorrect
---
Performance Summary
Total Questions Tested: 20

Passed: 6

Failed: 14

Success Rate: 30%

Root Cause Analysis
Schema Mismatch (Primary Issue): The LLM often defaulted to "standard" medical database naming conventions (like payments or visits) rather than sticking strictly to the 5 tables defined in the provided schema.

SQL Dialect Confusion: The agent frequently attempted to use PostgreSQL or MySQL specific functions (DATE_PART, DATE_SUB, MONTH()) which caused execution errors in the SQLite environment.

Memory Volatility: Using DemoAgentMemory meant that the agent was not consistently "remembering" the specific table mappings between sessions, leading to a loss of grounding in the custom clinic schema.
