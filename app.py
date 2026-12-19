
import os
from flask import Flask, render_template, request, redirect, url_for, session, flash
import mysql.connector
from dotenv import load_dotenv
from functools import wraps
from werkzeug.security import check_password_hash

load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET_KEY")

if not app.secret_key:
    raise RuntimeError("FLASK_SECRET_KEY is missing from .env")

# ---------------- DATABASE CONNECTION ----------------

db = mysql.connector.connect(
    host=os.getenv("DB_HOST"),
    user=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
    database=os.getenv("DB_NAME")
)

cursor = db.cursor()

# ---------------- ADMIN AUTHENTICATION ----------------

def admin_required(view_function):
    @wraps(view_function)
    def wrapper(*args, **kwargs):
        if not session.get("admin_logged_in"):
            return redirect(url_for("login"))
        return view_function(*args, **kwargs)
    return wrapper


# ---------------- HOME PAGE ----------------

@app.route("/")
def home():
    return render_template("home.html")


# ---------------- ADMIN LOGIN ----------------

@app.route("/admin_login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"].strip()
        password = request.form["password"]

        cursor.execute(
            "SELECT id, username, password FROM admin WHERE username = %s",
            (username,)
        )

        user = cursor.fetchone()

        if user and check_password_hash(user[2], password):
            session.clear()
            session["admin_logged_in"] = True
            session["admin_id"] = user[0]
            session["admin_username"] = user[1]

            return redirect(url_for("dashboard"))

        return render_template(
            "login.html",
            message="Invalid Username or Password"
        )

    return render_template("login.html")




# ---------------- BOOKS ----------------
@app.route("/books")
@admin_required
def books():
    search = request.args.get("search")

    if search:
        like = "%" + search + "%"

        cursor.execute("""
            SELECT *
            FROM books
            WHERE book_name LIKE %s
               OR author LIKE %s
               OR category LIKE %s
        """, (like, like, like))
    else:
        cursor.execute("SELECT * FROM books")

    books = cursor.fetchall()

    return render_template(
        "books.html",
        books=books,
        search=search
    )



@app.route("/add_book", methods=["GET", "POST"])
@admin_required
def add_book():
    if request.method == "POST":
        book_name = request.form.get("book_name", "").strip()
        author = request.form.get("author", "").strip()
        category = request.form.get("category", "").strip()
        quantity = request.form.get("quantity", "").strip()

        if not all([book_name, author, category, quantity]):
            flash("Please fill in all fields.", "error")
            return redirect(url_for("add_book"))

        if not quantity.isdigit() or int(quantity) <= 0:
            flash("Quantity must be a positive whole number.", "error")
            return redirect(url_for("add_book"))

        try:
            cursor.execute("""
                INSERT INTO books (book_name, author, category, quantity)
                VALUES (%s, %s, %s, %s)
            """, (book_name, author, category, int(quantity)))

            db.commit()
            flash("Book added successfully.", "success")
            return redirect(url_for("books"))

        except mysql.connector.Error:
            db.rollback()
            flash("A database error occurred while adding the book.", "error")
            return redirect(url_for("add_book"))

    return render_template("add_book.html")



@app.route("/edit_book/<int:id>", methods=["GET", "POST"])
@admin_required
def edit_book(id):
    if request.method == "POST":
        book_name = request.form.get("book_name", "").strip()
        author = request.form.get("author", "").strip()
        category = request.form.get("category", "").strip()
        quantity = request.form.get("quantity", "").strip()

        if not all([book_name, author, category, quantity]):
            flash("Please fill in all fields.", "error")
            return redirect(url_for("edit_book", id=id))

        if not quantity.isdigit() or int(quantity) <= 0:
            flash("Quantity must be a positive whole number.", "error")
            return redirect(url_for("edit_book", id=id))

        try:
            cursor.execute("""
                UPDATE books
                SET book_name = %s,
                    author = %s,
                    category = %s,
                    quantity = %s
                WHERE id = %s
            """, (book_name, author, category, int(quantity), id))

            db.commit()
            flash("Book details updated successfully.", "success")
            return redirect(url_for("books"))

        except mysql.connector.Error:
            db.rollback()
            flash("A database error occurred while updating the book.", "error")
            return redirect(url_for("edit_book", id=id))

    cursor.execute("SELECT * FROM books WHERE id = %s", (id,))
    book = cursor.fetchone()

    if book is None:
        return "Book not found.", 404

    return render_template("edit_book.html", book=book)


@app.route("/delete_book/<int:id>")
@admin_required
def delete_book(id):
    cursor = db.cursor()

    try:
        cursor.execute(
            "DELETE FROM books WHERE id=%s",
            (id,)
        )
        db.commit()
        flash("Book deleted successfully.", "success")

    except mysql.connector.IntegrityError:
        db.rollback()
        flash(
            "This book cannot be deleted because it has issue history.",
            "error"
        )

    finally:
        cursor.close()

    return redirect(url_for("books"))




# ---------------- STUDENTS ----------------

@app.route("/students")
@admin_required
def students():
    cursor = db.cursor()

    query = request.args.get("query", "").strip()

    if query:
        search_query = f"%{query}%"

        cursor.execute("""
            SELECT id, student_name, roll_no, department, year, phone
            FROM students
            WHERE student_name LIKE %s
               OR roll_no LIKE %s
               OR department LIKE %s
            ORDER BY id DESC
        """, (search_query, search_query, search_query))

    else:
        cursor.execute("""
            SELECT id, student_name, roll_no, department, year, phone
            FROM students
            ORDER BY id DESC
        """)

    students = cursor.fetchall()
    cursor.close()

    return render_template(
        "students.html",
        students=students
    )



@app.route("/delete_student/<int:id>")
@admin_required
def delete_student(id):
    try:
        cursor.execute(
            "DELETE FROM students WHERE id = %s",
            (id,)
        )
        db.commit()

        flash("Student deleted successfully.", "success")

    except mysql.connector.IntegrityError:
        db.rollback()
        flash(
            "Cannot delete this student because they have library transaction records.",
            "error"
        )

    except mysql.connector.Error:
        db.rollback()
        flash("A database error occurred while deleting the student.", "error")

    return redirect(url_for("students"))



@app.route("/add_student", methods=["GET", "POST"])
@admin_required
def add_student():

    if request.method == "POST":
        student_name = request.form.get("student_name", "").strip()
        roll_no = request.form.get("roll_no", "").strip()
        department = request.form.get("department", "").strip()
        year = request.form.get("year", "").strip()
        phone = request.form.get("phone", "").strip()
        if not phone.isdigit() or len(phone) != 10:
            flash("Phone number must contain exactly 10 digits.", "error")
            return redirect(url_for("add_student"))

        if not all([student_name, roll_no, department, year, phone]):
            flash("Please fill in all fields.", "error")
            return redirect(url_for("add_student"))

        try:
            cursor.execute("""
                INSERT INTO students
                (student_name, roll_no, department, year, phone)
                VALUES (%s, %s, %s, %s, %s)
            """, (
                student_name,
                roll_no,
                department,
                year,
                phone
            ))

            db.commit()
            flash("Student registered successfully.", "success")
            return redirect(url_for("students"))

        except mysql.connector.IntegrityError:
            db.rollback()
            flash("This roll number is already registered.", "error")
            return redirect(url_for("add_student"))

        except mysql.connector.Error:
            db.rollback()
            flash("A database error occurred. Please try again.", "error")
            return redirect(url_for("add_student"))

    return render_template("add_student.html")


# ---------------- ISSUE BOOK ----------------

@app.route("/issue_book", methods=["GET", "POST"])
@admin_required
def issue_book():
    if request.method == "POST":
        student_id = request.form.get("student_id")
        book_id = request.form.get("book_id")
        issue_date = request.form.get("issue_date")

        # Validate submitted fields
        if not student_id or not book_id or not issue_date:
            flash("Please fill in all required fields.", "error")
            return redirect(url_for("issue_book"))

        try:
            # Check whether the student exists
            cursor.execute(
                "SELECT id FROM students WHERE id = %s",
                (student_id,)
            )
            student = cursor.fetchone()

            if student is None:
                flash("Selected student does not exist.", "error")
                return redirect(url_for("issue_book"))

            # Lock the book row and check available quantity
            cursor.execute("""
                SELECT quantity
                FROM books
                WHERE id = %s
                FOR UPDATE
            """, (book_id,))

            book = cursor.fetchone()

            if book is None:
                db.rollback()
                flash("Selected book does not exist.", "error")
                return redirect(url_for("issue_book"))

            if book[0] <= 0:
                db.rollback()
                flash("This book is currently unavailable.", "error")
                return redirect(url_for("issue_book"))

            # Create issue record
            cursor.execute("""
                INSERT INTO issued_books
                (student_id, book_id, issue_date, status)
                VALUES (%s, %s, %s, %s)
            """, (student_id, book_id, issue_date, "Issued"))

            # Reduce available quantity
            cursor.execute("""
                UPDATE books
                SET quantity = quantity - 1
                WHERE id = %s AND quantity > 0
            """, (book_id,))

            if cursor.rowcount != 1:
                db.rollback()
                flash("Unable to issue this book.", "error")
                return redirect(url_for("issue_book"))

            db.commit()
            flash("Book issued successfully.", "success")
            return redirect(url_for("dashboard"))

        except mysql.connector.Error:
            db.rollback()
            flash("A database error occurred while issuing the book.", "error")
            return redirect(url_for("issue_book"))

    cursor.execute("SELECT id, student_name FROM students")
    students = cursor.fetchall()

    cursor.execute("""
        SELECT id, book_name
        FROM books
        WHERE quantity > 0
    """)
    books = cursor.fetchall()

    return render_template(
        "issue_book.html",
        students=students,
        books=books
    )


# ---------------- RETURN BOOK ----------------
@app.route("/return_book", methods=["GET", "POST"])
@admin_required
def return_book():

    if request.method == "POST":

        issue_id = request.form.get("issue_id")
        return_date = request.form.get("return_date")

        if not issue_id or not return_date:
            return "Please select an issued book and return date."

        try:
            cursor.execute("""
                SELECT book_id
                FROM issued_books
                WHERE id = %s AND status = 'Issued'
            """, (issue_id,))

            book = cursor.fetchone()

            if book is None:
                return "This book is already returned or the issue record does not exist."

            book_id = book[0]

            cursor.execute("""
                UPDATE issued_books
                SET return_date = %s,
                    status = 'Returned'
                WHERE id = %s AND status = 'Issued'
            """, (return_date, issue_id))

            if cursor.rowcount != 1:
                db.rollback()
                return "Unable to return this book."

            cursor.execute("""
                UPDATE books
                SET quantity = quantity + 1
                WHERE id = %s
            """, (book_id,))

            db.commit()

        except mysql.connector.Error:
            db.rollback()
            return "A database error occurred while returning the book."

        return redirect(url_for("dashboard"))

    cursor.execute("""
        SELECT
            issued_books.id,
            students.student_name,
            students.roll_no,
            books.book_name,
            issued_books.issue_date
        FROM issued_books
        JOIN students
            ON issued_books.student_id = students.id
        JOIN books
            ON issued_books.book_id = books.id
        WHERE issued_books.status = 'Issued'
    """)

    issued_books = cursor.fetchall()

    return render_template(
        "return_book.html",
        issued_books=issued_books
    )


# ---------------- LOGOUT ----------------
@app.route("/logout")
@admin_required
def logout():
    session.clear()
    return redirect(url_for("login"))


@app.route("/edit_student/<int:id>", methods=["GET", "POST"])
@admin_required
def edit_student(id):

    if request.method == "POST":
        student_name = request.form.get("student_name", "").strip()
        roll_no = request.form.get("roll_no", "").strip()
        department = request.form.get("department", "").strip()
        year = request.form.get("year", "").strip()
        phone = request.form.get("phone", "").strip()

        if not all([student_name, roll_no, department, year, phone]):
            flash("Please fill in all fields.", "error")
            return redirect(url_for("edit_student", id=id))

        if not phone.isdigit() or len(phone) != 10:
            flash("Phone number must contain exactly 10 digits.", "error")
            return redirect(url_for("edit_student", id=id))

        try:
            cursor.execute("""
                UPDATE students
                SET student_name = %s,
                    roll_no = %s,
                    department = %s,
                    year = %s,
                    phone = %s
                WHERE id = %s
            """, (
                student_name,
                roll_no,
                department,
                year,
                phone,
                id
            ))

            db.commit()
            flash("Student details updated successfully.", "success")
            return redirect(url_for("students"))

        except mysql.connector.IntegrityError:
            db.rollback()
            flash("This roll number is already registered.", "error")
            return redirect(url_for("edit_student", id=id))

        except mysql.connector.Error:
            db.rollback()
            flash("A database error occurred.", "error")
            return redirect(url_for("edit_student", id=id))

    cursor.execute("SELECT * FROM students WHERE id = %s", (id,))
    student = cursor.fetchone()

    if student is None:
        return "Student not found.", 404

    return render_template("edit_student.html", student=student)

@app.route("/dashboard")
@admin_required
def dashboard():

    cursor.execute("SELECT COUNT(*) FROM books")
    total_books = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM students")
    total_students = cursor.fetchone()[0]

    cursor.execute("""
        SELECT COUNT(*)
        FROM issued_books
        WHERE status = 'Issued'
    """)
    issued_books = cursor.fetchone()[0]

    cursor.execute("""
        SELECT COALESCE(SUM(quantity), 0)
        FROM books
    """)
    available_books = cursor.fetchone()[0]

    # Get the latest 5 library transactions
    cursor.execute("""
        SELECT
            students.student_name,
            books.book_name,
            issued_books.issue_date,
            issued_books.return_date,
            issued_books.status
        FROM issued_books
        JOIN students
            ON issued_books.student_id = students.id
        JOIN books
            ON issued_books.book_id = books.id
        ORDER BY issued_books.id DESC
        LIMIT 5
    """)

    recent_activity = cursor.fetchall()

    return render_template(
        "dashboard.html",
        total_books=total_books,
        total_students=total_students,
        issued_books=issued_books,
        available_books=available_books,
        recent_activity=recent_activity
    )

# ---------------- APPLICATION START ----------------
if __name__ == "__main__":
    app.run(debug=True)
