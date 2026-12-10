
import os
from pathlib import Path

import mysql.connector
from mysql.connector import Error, IntegrityError
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field


# Load database credentials from .env
load_dotenv(
    dotenv_path=Path(__file__).resolve().parent / ".env"
)


# Create FastAPI application
app = FastAPI(title="School Management API")


# Student data structure and validation
class Student(BaseModel):
    roll_number: int = Field(gt=0)
    full_name: str = Field(min_length=1, max_length=100)
    father_name: str = Field(min_length=1, max_length=100)
    age: int = Field(gt=0)

# Student update data structure
class StudentUpdate(BaseModel):
    full_name: str
    father_name: str
    age: int
# MySQL connection function
def get_db_connection():

    # Read database settings
    db_host = os.getenv("DB_HOST")
    db_user = os.getenv("DB_USER")
    db_password = os.getenv("DB_PASSWORD")
    db_name = os.getenv("DB_NAME")

    # Check that all settings are available
    if not all([db_host, db_user, db_password, db_name]):
        raise RuntimeError(
            "Database configuration is missing from .env"
        )

    # Connect to MySQL
    connection = mysql.connector.connect(
        host=db_host,
        user=db_user,
        password=db_password,
        database=db_name
    )

    return connection


# GET: Retrieve all students
@app.get("/students")
def get_students():

    conn = None
    cursor = None

    try:
        # Connect to MySQL
        conn = get_db_connection()

        # Create dictionary cursor
        cursor = conn.cursor(dictionary=True)

        # Execute SQL query
        cursor.execute("""
            SELECT roll_number, full_name, father_name, age
            FROM students
            ORDER BY roll_number
        """)

        # Retrieve all student records
        students = cursor.fetchall()

        return {
            "students": students
        }

    except (Error, RuntimeError) as error:

        print(f"Database error: {error}")

        raise HTTPException(
            status_code=500,
            detail="Could not retrieve student records"
        ) from error

    finally:
        # Close database resources
        if cursor:
            cursor.close()

        if conn and conn.is_connected():
            conn.close()


# POST: Create a new student
@app.post("/students", status_code=201)
def create_student(student: Student):

    conn = None
    cursor = None

    try:
        # Connect to MySQL
        conn = get_db_connection()

        # Create cursor
        cursor = conn.cursor()

        # SQL INSERT query
        query = """
            INSERT INTO students
            (roll_number, full_name, father_name, age)
            VALUES (%s, %s, %s, %s)
        """

        # Student values
        values = (
            student.roll_number,
            student.full_name,
            student.father_name,
            student.age
        )

        # Execute SQL query
        cursor.execute(query, values)

        # Save changes in MySQL
        conn.commit()

        # Return successful response
        return {
            "message": "Student added successfully",
            "student": {
                "roll_number": student.roll_number,
                "full_name": student.full_name,
                "father_name": student.father_name,
                "age": student.age
            }
        }

    except IntegrityError as error:

        if conn and conn.is_connected():
            conn.rollback()

        raise HTTPException(
            status_code=409,
            detail=f"Roll number {student.roll_number} already exists"
        ) from error

    except (Error, RuntimeError) as error:

        if conn and conn.is_connected():
            conn.rollback()

        print(f"Database error: {error}")

        raise HTTPException(
            status_code=500,
            detail="Could not add student"
        ) from error

    finally:
        # Close database resources
        if cursor:
            cursor.close()

        if conn and conn.is_connected():
            conn.close()
# PUT: Update existing student
@app.put("/students/{roll_number}")
def update_student(roll_number: int, student: StudentUpdate):

    conn = None
    cursor = None

    try:
        # Connect to MySQL
        conn = get_db_connection()

        # Create cursor
        cursor = conn.cursor()

        # Check whether student exists
        cursor.execute(
            "SELECT roll_number FROM students WHERE roll_number = %s",
            (roll_number,)
        )

        if cursor.fetchone() is None:
            raise HTTPException(
                status_code=404,
                detail="Student not found"
            )

        # SQL UPDATE query
        query = """
            UPDATE students
            SET full_name = %s,
                father_name = %s,
                age = %s
            WHERE roll_number = %s
        """

        values = (
            student.full_name,
            student.father_name,
            student.age,
            roll_number
        )

        # Execute query
        cursor.execute(query, values)

        # Save changes
        conn.commit()

        return {
            "message": "Student updated successfully",
            "roll_number": roll_number,
            "updated_details": student.model_dump()
        }

    except HTTPException:
        raise

    except mysql.connector.Error as error:
        if conn and conn.is_connected():
            conn.rollback()

        print("Database error:", error)

        raise HTTPException(
            status_code=500,
            detail="Could not update student"
        ) from error

    finally:
        if cursor:
            cursor.close()

        if conn and conn.is_connected():
            conn.close()

            # DELETE: Remove student
@app.delete("/students/{roll_number}")
def delete_student(roll_number: int):

    conn = None
    cursor = None

    try:
        # Connect to MySQL
        conn = get_db_connection()

        # Create cursor
        cursor = conn.cursor()

        # SQL DELETE query
        query = """
            DELETE FROM students
            WHERE roll_number = %s
        """

        # Execute query
        cursor.execute(query, (roll_number,))

        # Check whether student exists
        if cursor.rowcount == 0:
            raise HTTPException(
                status_code=404,
                detail="Student not found"
            )

        # Save changes
        conn.commit()

        return {
            "message": "Student deleted successfully",
            "roll_number": roll_number
        }

    except HTTPException:
        raise

    except mysql.connector.Error as error:
        if conn and conn.is_connected():
            conn.rollback()

        print("Database error:", error)

        raise HTTPException(
            status_code=500,
            detail="Could not delete student"
        ) from error

    finally:
        if cursor:
            cursor.close()

        if conn and conn.is_connected():
            conn.close()