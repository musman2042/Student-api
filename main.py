	
from fastapi import FastAPI
from pydantic import BaseModel
import mysql.connector

# Create FastAPI application
app = FastAPI()


# MySQL connection function
def get_db_connection():
    connection = mysql.connector.connect(
        host="localhost",
        user="schoolapi",
        password="School@12345",
        database="school"
    )

    return connection

# Student data structure
class Student(BaseModel):
    roll_number: int
    full_name: str
    father_name: str
    age: int


# Get all students API
@app.get("/students")
def get_students():

    # Connect to MySQL
    conn = get_db_connection()

    # Create cursor
    cursor = conn.cursor(dictionary=True)

    # Execute SQL query
    cursor.execute("SELECT * FROM students")

    # Fetch all records
    students = cursor.fetchall()

    # Close connection
    cursor.close()
    conn.close()

    return {
        "students": students
    }

# Create student API
@app.post("/students")
def create_student(student: Student):

    # Connect to MySQL
    conn = get_db_connection()

    # Create cursor
    cursor = conn.cursor()

    # SQL query
    query = """
        INSERT INTO students
        (roll_number, full_name, father_name, age)
        VALUES (%s, %s, %s, %s)
    """

    # Execute query
    values = (
        student.roll_number,
        student.full_name,
        student.father_name,
        student.age
    )

    cursor.execute(query, values)

    # Save changes
    conn.commit()

    # Get inserted student ID
    student_id = cursor.lastrowid

    # Close connections
    cursor.close()
    conn.close()

    return {
        "message": "Student added successfully",
        "student_id": student_id
    }
