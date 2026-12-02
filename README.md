# StaySync

**Hotel Booking Management System – CPP401 Final Project**

StaySync is a web-based Hotel Booking Management System developed as part of the CPP401 Final Project. The application is designed to simplify hotel room management, customer bookings, and payment verification through a centralized web platform.

## 1. Main Features

### Administrator
- Admin dashboard
- Room management
- Customer management
- Booking management
- Payment verification

### Customer
- Customer registration and login
- Browse available rooms
- Make room bookings
- View booking history
- Manage booking cancellations
- View customer profile

## 2. Technologies Used

- **Backend:** Python, Flask
- **Database:** MySQL
- **ORM:** Flask-SQLAlchemy
- **Frontend:** HTML, CSS, Bootstrap 5
- **Version Control:** Git and GitHub

## 3. Project Structure

```text
STAYSYNC/
├── app.py
├── config.py
├── decorators.py
├── extensions.py
├── forms.py
├── models.py
├── requirements.txt
├── database/
│   └── staysync.sql
├── static/
├── templates/
├── .gitignore
└── README.md
```

## 4. Requirements

Before running the application, make sure you have installed:

- Python 3
- MySQL Server 8.0
- pip

## 5. Installation Guide

### Step 1: Clone the Repository

```bash
git clone https://github.com/OGENCODER/STAYSYNC.git
cd STAYSYNC
```

### Step 2: Create a Virtual Environment

```bash
python -m venv .venv
```

Activate it on Windows:

```bash
.venv\Scripts\activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Create the Database

Import the database file located at:

```text
database/staysync.sql
```

The SQL file contains the database structure and initial project data.

### Step 5: Configure Environment Variables

Create a `.env` file in the project root directory:

```env
SECRET_KEY=your-secret-key
DB_USER=your-database-user
DB_PASSWORD=your-database-password
DB_HOST=localhost
DB_PORT=3306
DB_NAME=staysync
```

### Step 6: Run the Application

```bash
python app.py
```

Open your browser and access the local application using the address displayed in the terminal.

## 6. Database Information

The project uses a MySQL database named `staysync`.

Main database tables:

- users
- rooms
- bookings
- payments

## 7. Project Information

**Project Name:** StaySync  
**Course:** CPP401 Final Project  
**Project Type:** Web-Based Hotel Booking Management System  
**Database:** MySQL


Dummy Account
Admin: admin@staysync.com:tilentos
Customer: test@gmail.com:test123@