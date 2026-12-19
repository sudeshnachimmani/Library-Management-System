# Library Management System

## Description
A web-based Library Management System built using Flask and MySQL. It helps an administrator manage books, students, issuing and returning books.

## Features
- Admin Login
- Dashboard
- Add, Edit, Delete Books# Library Management System

## About the Project

A web-based application developed to simplify basic library operations. It allows an administrator to manage books and student records, issue books, and process book returns.

## Features

- Admin login and logout
- Dashboard with library statistics
- Add, edit, delete, and search books
- Add, edit, and search student records
- Issue books to students
- Return issued books
- Automatic book quantity updates
- Recent issue and return activity
- Login protection for administrative pages

## Technologies Used

- **Programming Language:** Python
- **Backend Framework:** Flask
- **Database:** MySQL
- **Frontend:** HTML, CSS, Bootstrap

## Project Structure

```text
LibraryManagementSystem/
│
├── app.py
├── config.py
├── requirements.txt
├── README.md
├── .gitignore
│
├── database/
│   └── library.sql
│
├── static/
│   ├── css/
│   ├── images/
│   └── js/
│
└── templates/
    ├── home.html
    ├── login.html
    ├── dashboard.html
    ├── books.html
    ├── students.html
    ├── add_book.html
    ├── edit_book.html
    ├── add_student.html
    ├── edit_student.html
    ├── issue_book.html
    └── return_book.html
```

## Setup Instructions

### 1. Clone the Repository

```bash
git clone <your-repository-url>
cd LibraryManagementSystem
```

### 2. Create a Virtual Environment

```bash
python -m venv .venv
```

Activate it on Windows:

```powershell
.venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure the Database

- Install and start MySQL.
- Create a database named `library_management`.
- Configure the database connection using environment variables in a local `.env` file.

Example `.env` variable names:

```env
FLASK_SECRET_KEY=your_secret_key
DB_HOST=localhost
DB_USER=your_mysql_username
DB_PASSWORD=your_mysql_password
DB_NAME=library_management
```

Do not upload your `.env` file or actual credentials to GitHub.

### 5. Run the Application

```bash
python app.py
```

Open the following address in your browser:

```text
http://127.0.0.1:5000
```

## Author

Sudeshna Chimmani
- Search Books
- Add and Edit Students
- Issue Books
- Return Books
- Dashboard Statistics
- Logout

## Technologies Used
- Python
- Flask
- MySQL
- HTML
- CSS
- Bootstrap

## Project Structure

```
LibraryManagementSystem/
│── app.py
│── requirements.txt
│── README.md
│── .gitignore
│── static/
│── templates/
```

## Installation

1. Clone the repository.
2. Install dependencies:

```bash
pip install -r requirements.txt
```


3. Create a MySQL database named `library_management`.

4. Create a `.env` file in the project root and configure the database credentials and Flask secret key. Refer to the environment variable examples above.

5. Install the dependencies and run the application:

```bash
python app.py
```

6. Open `http://127.0.0.1:5000` in your browser.


```bash
python app.py
```

## Author

Sudeshna Chimmani