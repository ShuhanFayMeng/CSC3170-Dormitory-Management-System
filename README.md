🏠 Dormitory Management System

A Course Project for CSC3170 – Database Systems

📌 Overview

This project implements a functional Dormitory Management System supporting student and administrator operations.
It features:

✅ SQLite for data storage
✅ Flask-based backend REST API
✅ Tkinter-based GUI client
✅ Password hashing
✅ Full workflow for dorm allocation, maintenance requests, and adjustment requests

This system simulates a real university dormitory workflow, including automated dorm assignment, maintenance reporting, and admin-approved dorm changes.

✨ Features
👨‍🎓 Student

✅ Register (auto-assign dorm with vacancy)
✅ Login
✅ View dorm information
✅ View roommates
✅ Submit maintenance requests
✅ Request dorm adjustment
✅ View dormitory fee and payment status
✅ Update personal information (phone, password)

👩‍💼 Administrator

✅ Login
✅ View all dormitory information
✅ Approve / Reject dorm adjustment requests
✅ Process maintenance requests
✅ Update admin password

🏗 System Architecture
Component	Technology
Database	SQLite
Backend	Flask (REST API)
Frontend	Tkinter
Communication	HTTP + JSON

All communication between GUI and database is routed through Flask API —
the GUI never directly accesses SQLite.

🗂 Database Schema
Main Tables
Table	Description
Dormitory_Information	Dorm info including bed counts & fees
Student_Information	Registered student records
Administrator	Admin login info
Maintenance_Request	Maintenance tickets
Adjustment_Request	Dorm change requests

Key constraints include PKs + FKs to ensure data consistency.

🔒 Password Security

All passwords are hashed using SHA-256 before storage to improve security.

✅ Defensive Validations

✔ Reject registration if no dorm vacancies
✔ Deny adjustment when requesting same dorm
✔ Verify dorm existence on adjustment
✔ Recheck vacancy when admin approves request
✔ Prevent race conditions via server-side checks

🚀 Getting Started
✅ Prerequisites

Python 3.x

Required libraries:

Flask
requests
tkinter
sqlite3


Install Flask if needed:

pip install flask

🔧 Setup & Run
1️⃣ Initialize database
python create_db.py

2️⃣ Start backend server
python server.py

3️⃣ Start client UI

In another terminal:

python client_gui.py

🎮 Usage
👨‍🎓 Student

Register → Auto dorm assignment

Login

Available actions:

View dorm information & roommates

Submit maintenance requests

Request to move to another dorm

View payment status

Update profile info

👩‍💼 Administrator

Login

Available actions:

View all dormitory data

Process adjustment requests

Process maintenance tickets

Change password

🔌 Backend API Endpoints

All endpoints use JSON request/response format.

/student_register
/student_login
/get_dorm_info
/submit_maintenance
/submit_adjustment
/get_my_dorm_fee
/admin_login
/get_all_dorms
/get_adjustments
/get_maintenance
/update_adjustment
/update_maintenance
/update_admin_password

📂 File Structure
project/
│
├── create_db.py       # Database initialization
├── server.py          # Flask backend
├── client_gui.py      # Tkinter client
├── README.md          # Project documentation
└── ...                # Additional assets/resources

✅ Example Workflow
Student adjustment flow

Student submits a dorm change request

Request is recorded as Pending

Admin reviews:

Checks vacancy

Approves → Update student + dorm info

Rejects → Mark as Rejected

Data integrity preserved via multi-step validation.

🔮 Possible Extensions

Online fee payment

Email or SMS notification

Room type/dorm pricing difference

Cross-platform client (web / mobile)

📜 License

This project is created for CSC3170 coursework.
Feel free to reference, but please adhere to academic honesty guidelines.

✏️ Author

Shuhan Meng
CSC3170 – Fall 2025