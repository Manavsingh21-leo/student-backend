from fastapi import FastAPI, HTTPException
import psycopg2
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
import os

load_dotenv()


app = FastAPI()


# ---------------- CORS ----------------

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ---------------- DATABASE CONNECTION ----------------

connection = psycopg2.connect(os.getenv('DATABASE_URL'))

cursor = connection.cursor()


# ---------------- VALIDATION CLASS ----------------

class Student(BaseModel):
    id: int = None
    name: str = None
    course: str = None


# ---------------- GET ALL STUDENTS ----------------

@app.get("/students")
def get_all_students():

    cursor.execute("SELECT * FROM students")

    rows = cursor.fetchall()

    result = []

    for row in rows:
        result.append({
            "id": row[0],
            "name": row[1],
            "course": row[2]
        })

    return result


# ---------------- GET SINGLE STUDENT ----------------

@app.get("/students/{id}")
def get_single_student(id: int):

    cursor.execute(
        "SELECT * FROM students WHERE id=%s",
        (id,)
    )

    row = cursor.fetchone()

    if row is None:
        raise HTTPException(
            status_code=404,
            detail="Student record not found"
        )

    return {
        "id": row[0],
        "name": row[1],
        "course": row[2]
    }


# ---------------- CREATE STUDENT ----------------

@app.post("/students")
def create_students_record(student: Student):

    try:

        cursor.execute(
            "INSERT INTO students VALUES (%s, %s, %s)",
            (student.id, student.name, student.course)
        )

        connection.commit()

        return {
            "message": "Student Record Created Successfully"
        }

    except psycopg2.IntegrityError:

        connection.rollback()

        raise HTTPException(
            status_code=400,
            detail="Student record already exists"
        )


# ---------------- PUT / REPLACE STUDENT ----------------

@app.put("/students/{id}")
def replace_student_record(id: int, student: Student):

    try:

        cursor.execute(
            """
            UPDATE students
            SET id=%s, name=%s, course=%s
            WHERE id=%s
            """,
            (
                student.id,
                student.name,
                student.course,
                id
            )
        )

        connection.commit()

        if cursor.rowcount == 0:
            raise HTTPException(
                status_code=404,
                detail="Student id not found"
            )

        return {
            "message": "Student record updated successfully!"
        }

    except psycopg2.IntegrityError:

        connection.rollback()

        raise HTTPException(
            status_code=400,
            detail="New student id already exists"
        )


# ---------------- PATCH / PARTIAL UPDATE ----------------

@app.patch("/students/{id}")
def partially_update_students_record(
    id: int,
    student: Student
):

    # Check student exists
    cursor.execute(
        "SELECT * FROM students WHERE id=%s",
        (id,)
    )

    existing_student = cursor.fetchone()

    if existing_student is None:
        raise HTTPException(
            status_code=404,
            detail="Student id not found"
        )


    if student.id is not None:

        cursor.execute(
            "UPDATE students SET id=%s WHERE id=%s",
            (student.id, id)
        )


    if student.name is not None:

        cursor.execute(
            "UPDATE students SET name=%s WHERE id=%s",
            (student.name, id)
        )


    if student.course is not None:

        cursor.execute(
            "UPDATE students SET course=%s WHERE id=%s",
            (student.course, id)
        )


    connection.commit()

    return {
        "message": "Student record partially updated!"
    }


# ---------------- DELETE STUDENT ----------------

@app.delete("/students/{id}")
def delete_student_record(id: int):

    cursor.execute(
        "DELETE FROM students WHERE id=%s",
        (id,)
    )

    connection.commit()

    if cursor.rowcount == 0:

        raise HTTPException(
            status_code=404,
            detail="Student id not found"
        )

    return {
        "message": "Student record deleted successfully!"
    }
