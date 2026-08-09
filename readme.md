
# Employee Onboarding Management System

A Flask-based Employee Onboarding and Management System designed to manage employees, departments, attendance, leave, reports, notifications, announcements, and other HR activities.

## 🚀 Features

### 🔐 Authentication
- Admin Login
- User Login
- Logout
- Password Hashing
- Role-based access

### 👨‍💼 Employee Management
- Add Employee
- View Employee
- Edit Employee
- Delete Employee
- Employee Search
- Employee Pagination
- Employee ID Card
- Employee Profile Photo
- Employee Document Upload

### 🏢 Department Management
- Add Departments
- View Departments
- Manage Departments

### 📅 Attendance
- Employee Attendance
- Attendance Calendar
- Present / Absent / Leave Status

### 📝 Leave Management
- Apply for Leave
- View Leave Requests
- Approve / Reject Leave

### 📊 Reports
- Employee Reports
- Department Reports
- PDF Reports
- Excel Reports

### 🔔 Notifications
- Employee Notifications
- New Employee Notifications

### 📢 Announcements
- Admin can create announcements
- Users can view announcements

### 💬 Feedback
- Submit Employee Feedback
- View Feedback

### 📜 Activity Logs
- Track important system activities
- Username
- Action
- Date and Time

### ⚙️ Settings
- System Settings
- User Settings

## 🛠️ Technologies Used

- Python
- Flask
- Flask-SQLAlchemy
- Flask-Mail
- SQLite
- HTML
- CSS
- Bootstrap
- JavaScript
- Chart.js
- ReportLab
- OpenPyXL

## 📁 Project Structure

```text
Employee-Onboarding-System/
│
├── app.py
├── requirements.txt
├── README.md
│
├── templates/
│   ├── base.html
│   ├── login.html
│   ├── dashboard.html
│   ├── employees.html
│   ├── add_employee.html
│   ├── edit_employee.html
│   ├── view_employee.html
│   ├── employee_card.html
│   ├── departments.html
│   ├── leave.html
│   ├── reports.html
│   ├── notifications.html
│   ├── settings.html
│   ├── activity_logs.html
│   ├── attendance_calendar.html
│   ├── announcements.html
│   └── feedback.html
│
└── static/
    ├── css/
    ├── js/
    └── uploads/