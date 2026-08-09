from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    session,
    flash,
    send_file
)
 
from flask_sqlalchemy import SQLAlchemy

from werkzeug.security import (
    generate_password_hash,
    check_password_hash
)

import os
from datetime import date
from openpyxl import Workbook
from reportlab.platypus import (
    SimpleDocTemplate,
    Table,
    TableStyle
)
from reportlab.lib import colors
app = Flask(__name__)


app.secret_key = "employee_onboarding_secret_key"

app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///database.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

app.config["UPLOAD_FOLDER"] = "static/uploads"
app.config["DOCUMENT_FOLDER"] = "static/documents"

db = SQLAlchemy(app)
# -----------------------------
# User Model
# -----------------------------
class User(db.Model):

    id = db.Column(db.Integer, primary_key=True)

    username = db.Column(
        db.String(100),
        unique=True,
        nullable=False
    )

    password = db.Column(
        db.String(200),
        nullable=False
    )

    role = db.Column(
        db.String(20),
        default="HR"
    )
# -----------------------------
# Employee Model
# -----------------------------
class Employee(db.Model):

    id = db.Column(db.Integer, primary_key=True)

    first_name = db.Column(db.String(100), nullable=False)

    last_name = db.Column(db.String(100), nullable=False)

    email = db.Column(
        db.String(120),
        unique=True,
        nullable=False
    )

    phone = db.Column(db.String(20), nullable=False)

    department = db.Column(db.String(100), nullable=False)

    designation = db.Column(db.String(100), nullable=False)

    joining_date = db.Column(db.String(20), nullable=False)

    status = db.Column(
        db.String(20),
        default="Active"
    )

    role = db.Column(
        db.String(20),
        default="Employee"
    )

    photo = db.Column(db.String(200))

    document = db.Column(db.String(200))
    # -----------------------------
# Attendance Model
# -----------------------------
class Attendance(db.Model):

    id = db.Column(db.Integer, primary_key=True)

    employee_id = db.Column(
        db.Integer,
        db.ForeignKey("employee.id"),
        nullable=False
    )

    date = db.Column(
        db.String(20),
        nullable=False
    )

    status = db.Column(
        db.String(20),
        nullable=False
    )

    employee = db.relationship(
        "Employee",
        backref="attendance"
    )
    # -----------------------------
# Leave Model
# -----------------------------
class Leave(db.Model):

    id = db.Column(db.Integer, primary_key=True)

    employee_id = db.Column(
        db.Integer,
        db.ForeignKey("employee.id"),
        nullable=False
    )

    leave_type = db.Column(
        db.String(50),
        nullable=False
    )

    from_date = db.Column(
        db.String(20),
        nullable=False
    )

    to_date = db.Column(
        db.String(20),
        nullable=False
    )

    reason = db.Column(db.String(300))

    status = db.Column(
        db.String(20),
        default="Pending"
    )

    employee = db.relationship(
        "Employee",
        backref="leaves"
    )
# -----------------------------
# Notification Model
# -----------------------------
class Notification(db.Model):

    id = db.Column(db.Integer, primary_key=True)

    message = db.Column(db.String(300), nullable=False)

    created_at = db.Column(
        db.DateTime,
        default=db.func.now()
    )

    is_read = db.Column(
        db.Boolean,
        default=False
    )
    # -----------------------------
# Department Model
# -----------------------------
class Department(db.Model):

    id = db.Column(db.Integer, primary_key=True)
     
    department_name = db.Column(
        db.String(100),
        unique=True,
        nullable=False
    )

    manager = db.Column(
        db.String(100),
        nullable=False
    )

    location = db.Column(
        db.String(100),
        nullable=False
    )
# -----------------------------
# Admin Permission
# -----------------------------
def admin_required():

    if "username" not in session:
        return False

    return session.get("role") == "Admin"
# -----------------------------
# Login
# -----------------------------
@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        username = request.form.get("username")
        password = request.form.get("password")

        user = User.query.filter_by(username=username).first()

        if user:

            if check_password_hash(user.password, password):

                session["username"] = user.username
                session["role"] = user.role

                flash("Login Successful!", "success")

                return redirect(url_for("home"))

            else:

                flash("Wrong Password!", "danger")

        else:

            flash("User not found!", "danger")

    return render_template("login.html")

# -----------------------------
# Logout
# -----------------------------
@app.route("/logout")
def logout():

    session.clear()

    flash("Logged out successfully!", "success")

    return redirect(url_for("login"))
# -----------------------------
# Home / Dashboard
# -----------------------------
@app.route("/")
def home():

    if "username" not in session:
        return redirect(url_for("login"))

    total_employees = Employee.query.count()

    total_departments = Department.query.count()

    active_employees = Employee.query.filter_by(
        status="Active"
    ).count()

    recent_employees = Employee.query.order_by(
        Employee.id.desc()
    ).limit(5).all()

    today = date.today()

    active_count = Employee.query.filter_by(
        status="Active"
    ).count()

    inactive_count = Employee.query.filter_by(
        status="Inactive"
    ).count()

    department_data = db.session.query(
        Employee.department,
        db.func.count(Employee.id)
    ).group_by(Employee.department).all()

    department_names = [item[0] for item in department_data]

    department_counts = [item[1] for item in department_data]

    new_employees = Employee.query.filter(
        Employee.joining_date.like(
            date.today().strftime("%Y-%m") + "%"
        )
    ).count()

    top_department = "N/A"

    if department_data:
        top_department = max(
            department_data,
            key=lambda x: x[1]
        )[0]

    return render_template(
        "dashboard.html",
        total_employees=total_employees,
        total_departments=total_departments,
        active_employees=active_employees,
        recent_employees=recent_employees,
        username=session.get("username"),
        role=session.get("role"),
        today=today,
        active_count=active_count,
        inactive_count=inactive_count,
        department_names=department_names,
        department_counts=department_counts,
        new_employees=new_employees,
        top_department=top_department
    )
# -----------------------------
# Add Employee
# -----------------------------
 # -----------------------------
# Add Employee
# -----------------------------
@app.route("/add_employee", methods=["GET", "POST"])
def add_employee():

    if not admin_required():
        flash("Only Admin can access this page.", "danger")
        return redirect(url_for("home"))

    if request.method == "POST":

        # Login Details
        username = request.form.get("username")
        password = request.form.get("password")

        if User.query.filter_by(username=username).first():
            flash("Username already exists!", "danger")
            return redirect(url_for("add_employee"))

        hashed_password = generate_password_hash(password)

        # Photo Upload
        photo = request.files.get("photo")
        filename = ""

        if photo and photo.filename:
            filename = photo.filename
            photo.save(
                os.path.join(
                    app.config["UPLOAD_FOLDER"],
                    filename
                )
            )

        # Document Upload
        document = request.files.get("document")
        document_filename = ""

        if document and document.filename:
            document_filename = document.filename
            document.save(
                os.path.join(
                    app.config["DOCUMENT_FOLDER"],
                    document_filename
                )
            )

        # Save Employee
        employee = Employee(
            first_name=request.form.get("first_name"),
            last_name=request.form.get("last_name"),
            email=request.form.get("email"),
            phone=request.form.get("phone"),
            department=request.form.get("department"),
            designation=request.form.get("designation"),
            joining_date=request.form.get("joining_date"),
            status=request.form.get("status"),
            role=request.form.get("role"),
            photo=filename,
            document=document_filename
        )

        db.session.add(employee)

        # Create Login User
        user = User(
            username=username,
            password=hashed_password,
            role=request.form.get("role")
        )

        db.session.add(user)

        # Create Notification
        notification = Notification(
            message=f"{employee.first_name} {employee.last_name} joined the company."
        )

        db.session.add(notification)

        db.session.commit()

        flash("Employee added successfully!", "success")

        return redirect(url_for("employees"))

    return render_template("add_employee.html")
 
# -----------------------------
# Employee List + Search + Pagination
# -----------------------------
@app.route("/employees")
def employees():

    if "username" not in session:
        return redirect(url_for("login"))

    search = request.args.get("search", "").strip()

    page = request.args.get("page", 1, type=int)

    query = Employee.query

    if search:
        query = query.filter(
            db.or_(
                Employee.first_name.ilike(f"%{search}%"),
                Employee.last_name.ilike(f"%{search}%"),
                Employee.email.ilike(f"%{search}%"),
                Employee.department.ilike(f"%{search}%"),
                Employee.designation.ilike(f"%{search}%")
            )
        )

    employees = query.order_by(
        Employee.id.desc()
    ).paginate(page=page, per_page=10)

    return render_template(
        "employees.html",
        employees=employees,
        search=search
    )
 
# -----------------------------
# Edit Employee
# -----------------------------
@app.route("/edit_employee/<int:id>", methods=["GET", "POST"])
def edit_employee(id):

    if not admin_required():
        flash("Only Admin can access this page.", "danger")
        return redirect(url_for("home"))

    employee = Employee.query.get_or_404(id)

    if request.method == "POST":

        employee.first_name = request.form.get("first_name")
        employee.last_name = request.form.get("last_name")
        employee.email = request.form.get("email")
        employee.phone = request.form.get("phone")
        employee.department = request.form.get("department")
        employee.designation = request.form.get("designation")
        employee.joining_date = request.form.get("joining_date")
        employee.status = request.form.get("status")
        employee.role = request.form.get("role")

        # Update Photo
        photo = request.files.get("photo")

        if photo and photo.filename:
            filename = photo.filename
            photo.save(
                os.path.join(
                    app.config["UPLOAD_FOLDER"],
                    filename
                )
            )
            employee.photo = filename

        # Update Document
        document = request.files.get("document")

        if document and document.filename:
            document_filename = document.filename
            document.save(
                os.path.join(
                    app.config["DOCUMENT_FOLDER"],
                    document_filename
                )
            )
            employee.document = document_filename

        db.session.commit()

        flash("Employee updated successfully!", "success")

        return redirect(url_for("employees"))

    return render_template(
        "edit_employee.html",
        employee=employee
    )

# -----------------------------
# View Employee
# -----------------------------
@app.route("/view_employee/<int:id>")
def view_employee(id):

    if "username" not in session:
        return redirect(url_for("login"))

    employee = Employee.query.get_or_404(id)

    return render_template(
        "view_employee.html",
        employee=employee
    )
# -----------------------------
# Delete Employee
# -----------------------------
@app.route("/delete_employee/<int:id>")
def delete_employee(id):

    if not admin_required():
        flash("Only Admin can access this page.", "danger")
        return redirect(url_for("home"))

    employee = Employee.query.get_or_404(id)

    db.session.delete(employee)
    db.session.commit()

    flash("Employee deleted successfully!", "success")

    return redirect(url_for("employees"))
 # -----------------------------
# Departments
# -----------------------------
@app.route("/departments")
def departments():

    if "username" not in session:
        return redirect(url_for("login"))

    departments = Department.query.all()

    for department in departments:

        department.employee_count = Employee.query.filter_by(
            department=department.department_name
        ).count()

    return render_template(
        "departments.html",
        departments=departments
    )
# -----------------------------
# Add Department
# -----------------------------
@app.route("/add_department", methods=["GET", "POST"])
def add_department():

    if "username" not in session:
        return redirect(url_for("login"))

    if session.get("role") != "Admin":
        flash("Only Admin can add departments.", "danger")
        return redirect(url_for("home"))

    if request.method == "POST":

        department_name = request.form.get("department", "").strip()
        manager = request.form.get("manager", "").strip()
        location = request.form.get("location", "").strip()

        print("Department:", department_name)
        print("Manager:", manager)
        print("Location:", location)

        if not department_name:
            flash("Please enter department name.", "danger")
            return redirect(url_for("add_department"))

        if not manager:
            flash("Please enter manager name.", "danger")
            return redirect(url_for("add_department"))

        if not location:
            flash("Please enter location.", "danger")
            return redirect(url_for("add_department"))

        existing = Department.query.filter_by(
            department_name=department_name
        ).first()

        if existing:
            flash("Department already exists!", "danger")
            return redirect(url_for("add_department"))

        new_department = Department(
            department_name=department_name,
            manager=manager,
            location=location
        )

        db.session.add(new_department)
        db.session.commit()

        flash("Department added successfully!", "success")

        return redirect(url_for("departments"))

    return render_template("add_department.html")
# -----------------------------
# Edit Department
# -----------------------------
@app.route("/edit_department/<int:id>", methods=["GET", "POST"])
def edit_department(id):

    if not admin_required():
        flash("Only Admin can access this page.", "danger")
        return redirect(url_for("home"))

    department = Department.query.get_or_404(id)

    if request.method == "POST":

        department.department_name = request.form.get("department_name")
        department.manager = request.form.get("manager")
        department.location = request.form.get("location")

        db.session.commit()

        flash("Department updated successfully!", "success")

        return redirect(url_for("departments"))

    return render_template(
        "edit_department.html",
        department=department
    )
 # -----------------------------
# Delete Department
# -----------------------------
@app.route("/delete_department/<int:id>")
def delete_department(id):

    if "username" not in session:
        return redirect(url_for("login"))

    if session.get("role") != "Admin":
        flash("Only Admin can delete departments.", "danger")
        return redirect(url_for("home"))

    department = Department.query.get_or_404(id)

    db.session.delete(department)
    db.session.commit()

    flash("Department deleted successfully!", "success")

    return redirect(url_for("departments"))

# -----------------------------
# Attendance
# -----------------------------
 # -----------------------------
# Attendance
# -----------------------------
@app.route("/attendance", methods=["GET", "POST"])
def attendance():

    if "username" not in session:
        return redirect(url_for("login"))

    employees = Employee.query.all()

    if request.method == "POST":

        employee_id = request.form.get("employee_id")
        attendance_date = request.form.get("date")
        status = request.form.get("status")

        existing = Attendance.query.filter_by(
            employee_id=employee_id,
            date=attendance_date
        ).first()

        if existing:
            existing.status = status

        else:
            record = Attendance(
                employee_id=employee_id,
                date=attendance_date,
                status=status
            )

            db.session.add(record)

        db.session.commit()

        flash("Attendance saved successfully!", "success")

        return redirect(url_for("attendance"))

    records = Attendance.query.order_by(
        Attendance.date.desc()
    ).all()

    return render_template(
        "attendance_calendar.html",
        employees=employees,
        records=records
    )
# -----------------------------
# Edit Attendance
# -----------------------------
@app.route("/edit_attendance/<int:id>", methods=["GET", "POST"])
def edit_attendance(id):

    if not admin_required():
        flash("Only Admin can access this page.", "danger")
        return redirect(url_for("home"))

    attendance = Attendance.query.get_or_404(id)

    if request.method == "POST":

        attendance.employee_id = request.form.get("employee_id")
        attendance.date = request.form.get("date")
        attendance.status = request.form.get("status")

        db.session.commit()

        flash("Attendance updated successfully!", "success")

        return redirect(url_for("attendance"))

    employees = Employee.query.all()

    return render_template(
        "edit_attendance.html",
        attendance=attendance,
        employees=employees
    )
# -----------------------------
# Delete Attendance
# -----------------------------
@app.route("/delete_attendance/<int:id>")
def delete_attendance(id):

    if not admin_required():
        flash("Only Admin can access this page.", "danger")
        return redirect(url_for("home"))

    attendance = Attendance.query.get_or_404(id)

    db.session.delete(attendance)

    db.session.commit()

    flash("Attendance deleted successfully!", "success")

    return redirect(url_for("attendance"))
# -----------------------------
# Leave Management
# -----------------------------
@app.route("/leave", methods=["GET", "POST"])
def leave():

    if "username" not in session:
        return redirect(url_for("login"))

    if request.method == "POST":

        leave = Leave(

            employee_id=request.form.get("employee_id"),

            leave_type=request.form.get("leave_type"),

            from_date=request.form.get("from_date"),

            to_date=request.form.get("to_date"),

            reason=request.form.get("reason"),

            status="Pending"

        )

        db.session.add(leave)

        db.session.commit()

        flash("Leave applied successfully!", "success")

        return redirect(url_for("leave"))

    employees = Employee.query.all()

    leave_list = Leave.query.order_by(
        Leave.id.desc()
    ).all()

    return render_template(
        "leave.html",
        employees=employees,
        leave_list=leave_list
    )
# -----------------------------
# Approve Leave
# -----------------------------
@app.route("/approve_leave/<int:id>")
def approve_leave(id):

    if not admin_required():
        flash("Only Admin can approve leave.", "danger")
        return redirect(url_for("leave"))

    leave = Leave.query.get_or_404(id)

    leave.status = "Approved"

    db.session.commit()

    flash("Leave Approved!", "success")

    return redirect(url_for("leave"))

# -----------------------------
# Reject Leave
# -----------------------------
@app.route("/reject_leave/<int:id>")
def reject_leave(id):

    if not admin_required():
        flash("Only Admin can reject leave.", "danger")
        return redirect(url_for("leave"))

    leave = Leave.query.get_or_404(id)

    leave.status = "Rejected"

    db.session.commit()

    flash("Leave Rejected!", "warning")

    return redirect(url_for("leave"))

# -----------------------------
# Delete Leave
# -----------------------------
@app.route("/delete_leave/<int:id>")
def delete_leave(id):

    if not admin_required():
        flash("Only Admin can delete leave.", "danger")
        return redirect(url_for("leave"))

    leave = Leave.query.get_or_404(id)

    db.session.delete(leave)

    db.session.commit()

    flash("Leave deleted successfully!", "success")

    return redirect(url_for("leave"))
# -----------------------------
# Reports Page
# -----------------------------
@app.route("/reports")
def reports():

    if "username" not in session:
        return redirect(url_for("login"))

    return render_template("reports.html")
import shutil

@app.route("/backup")
def backup():

    if not admin_required():
        return redirect(url_for("home"))

    shutil.copy(
        "instance/database.db",
        "database_backup.db"
    )

    flash("Database backup created.", "success")

    return send_file(
        "database_backup.db",
        as_attachment=True
    )
# -----------------------------
# Export Employees PDF
# -----------------------------
@app.route("/export_pdf")
def export_pdf():

    if "username" not in session:
        return redirect(url_for("login"))

    employees = Employee.query.all()

    pdf_file = "employees_report.pdf"

    document = SimpleDocTemplate(pdf_file)

    data = [["ID", "Name", "Department", "Designation", "Status"]]

    for employee in employees:

        data.append([
            employee.id,
            employee.first_name + " " + employee.last_name,
            employee.department,
            employee.designation,
            employee.status
        ])

    table = Table(data)

    table.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,0), colors.grey),
        ("TEXTCOLOR", (0,0), (-1,0), colors.whitesmoke),
        ("GRID", (0,0), (-1,-1), 1, colors.black),
        ("BACKGROUND", (0,1), (-1,-1), colors.beige),
        ("ALIGN", (0,0), (-1,-1), "CENTER")
    ]))

    document.build([table])

    return send_file(pdf_file, as_attachment=True)
# -----------------------------
# Export Employees Excel
# -----------------------------
@app.route("/export_excel")
def export_excel():

    if "username" not in session:
        return redirect(url_for("login"))

    workbook = Workbook()

    sheet = workbook.active

    sheet.title = "Employees"

    sheet.append([
        "ID",
        "First Name",
        "Last Name",
        "Department",
        "Designation",
        "Status"
    ])
  
    employees = Employee.query.all()

    for employee in employees:

        sheet.append([
            employee.id,
            employee.first_name,
            employee.last_name,
            employee.department,
            employee.designation,
            employee.status
        ])

    excel_file = "employees_report.xlsx"

    workbook.save(excel_file)

    return send_file(excel_file, as_attachment=True)
# -----------------------------
# Profile
# -----------------------------
@app.route("/profile")
def profile():

    if "username" not in session:
        return redirect(url_for("login"))

    user = User.query.filter_by(
        username=session["username"]
    ).first()

    return render_template(
        "profile.html",
        user=user
    )
# -----------------------------
# Change Password
# -----------------------------
@app.route("/change_password", methods=["GET", "POST"])
def change_password():

    if "username" not in session:
        return redirect(url_for("login"))

    user = User.query.filter_by(
        username=session["username"]
    ).first()

    if request.method == "POST":

        current_password = request.form.get("current_password")
        new_password = request.form.get("new_password")
        confirm_password = request.form.get("confirm_password")

        if not check_password_hash(
            user.password,
            current_password
        ):

            flash("Current password is incorrect.", "danger")

            return redirect(
                url_for("change_password")
            )

        if new_password != confirm_password:

            flash("Passwords do not match.", "danger")

            return redirect(
                url_for("change_password")
            )

        user.password = generate_password_hash(
            new_password
        )

        db.session.commit()

        flash(
            "Password changed successfully.",
            "success"
        )

        return redirect(url_for("profile"))

    return render_template(
        "change_password.html"
    )
# -----------------------------
# Settings
# -----------------------------
@app.route("/settings")
def settings():

    if "username" not in session:
        return redirect(url_for("login"))

    return render_template("settings.html")
# -----------------------------
# Employee ID Card
# -----------------------------
@app.route("/employee_id/<int:id>")
def employee_id(id):

    if "username" not in session:
        return redirect(url_for("login"))

    employee = Employee.query.get_or_404(id)

    return render_template(
        "employee_id.html",
        employee=employee
    )

# -----------------------------
# Create Database
# -----------------------------
with app.app_context():

    db.create_all()

    admin = User.query.filter_by(
        username="admin"
    ).first()

    if not admin:

        admin = User(
            username="admin",
            password=generate_password_hash("admin123"),
            role="Admin"
        )

        db.session.add(admin)

        db.session.commit()

        # -----------------------------
# Notifications
# -----------------------------
@app.route("/notifications")
def notifications():

    if "username" not in session:
        return redirect(url_for("login"))

    notifications = Notification.query.order_by(
        Notification.created_at.desc()
    ).all()

    return render_template(
        "notifications.html",
        notifications=notifications
    )
class ActivityLog(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100))
    action = db.Column(db.String(300))
    created_at = db.Column(db.DateTime, default=db.func.now())


@app.route("/activity_logs")
def activity_logs():

    if "username" not in session:
        return redirect(url_for("login"))

    logs = ActivityLog.query.order_by(
        ActivityLog.created_at.desc()
    ).all()

    return render_template(
        "activity_logs.html",
        logs=logs
    )

# -----------------------------
# Announcement Model
# -----------------------------
class Announcement(db.Model):

    id = db.Column(db.Integer, primary_key=True)

    title = db.Column(db.String(200), nullable=False)

    message = db.Column(db.Text, nullable=False)

    created_at = db.Column(
        db.DateTime,
        default=db.func.now()
    )


# -----------------------------
# Feedback Model
# -----------------------------
class Feedback(db.Model):

    id = db.Column(db.Integer, primary_key=True)

    employee_name = db.Column(db.String(100))

    email = db.Column(db.String(120))

    subject = db.Column(db.String(200))

    message = db.Column(db.Text)

    created_at = db.Column(
        db.DateTime,
        default=db.func.now()
    )    
# -----------------------------
# Attendance Calendar
# -----------------------------
@app.route("/attendance_calendar")
def attendance_calendar():

    if "username" not in session:
        return redirect(url_for("login"))

    attendance = Attendance.query.all()

    return render_template(
        "attendance_calendar.html",
        attendance=attendance
    )
# -----------------------------
# Feedback
# -----------------------------
@app.route("/feedback", methods=["GET", "POST"])
def feedback():

    if "username" not in session:
        return redirect(url_for("login"))

    if request.method == "POST":

        feedback = Feedback(
            employee_name=request.form.get("employee_name"),
            email=request.form.get("email"),
            subject=request.form.get("subject"),
            message=request.form.get("message")
        )

        db.session.add(feedback)
        db.session.commit()

        flash("Feedback submitted successfully!", "success")

        return redirect(url_for("feedback"))

    feedbacks = Feedback.query.order_by(
        Feedback.created_at.desc()
    ).all()

    return render_template(
        "feedback.html",
        feedbacks=feedbacks
    )
# -----------------------------
# Announcements
# -----------------------------
@app.route("/announcements")
def announcements():

    if "username" not in session:
        return redirect(url_for("login"))

    announcements = Announcement.query.order_by(
        Announcement.created_at.desc()
    ).all()

    return render_template(
        "announcements.html",
        announcements=announcements
    )


@app.route("/add_announcement", methods=["GET", "POST"])
def add_announcement():

    if session.get("role") != "Admin":
        flash("Only Admin can add announcements.", "danger")
        return redirect(url_for("announcements"))

    if request.method == "POST":

        announcement = Announcement(
            title=request.form.get("title"),
            message=request.form.get("message")
        )

        db.session.add(announcement)
        db.session.commit()

        flash("Announcement added successfully!", "success")

        return redirect(url_for("announcements"))

    return render_template("add_announcement.html")

with app.app_context():
    db.create_all()
# -----------------------------
# Run Application
# -----------------------------
if __name__ == "__main__":

    app.run(debug=True)
 