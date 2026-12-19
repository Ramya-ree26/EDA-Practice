from flask import Flask, jsonify, request
from flask_cors import CORS
import mysql.connector

app = Flask(__name__)
CORS(app)

# MySQL connection
def get_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="BuradaRamya@26",
        database="ramya"
    )

# Home
@app.route("/")
def home():
    return "Student REST API is running!"

# GET - Get all students
@app.route("/students", methods=["GET"])
def get_students():
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)
    try:
        cursor.execute("SELECT * FROM students")
        students = cursor.fetchall()
        return jsonify(students), 200
    finally:
        cursor.close()
        connection.close()

# GET - Get one student by ID
@app.route("/students/<int:student_id>", methods=["GET"])
def get_student(student_id):
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)
    try:
        cursor.execute(
            "SELECT * FROM students WHERE std_id = %s",
            (student_id,)
        )
        student = cursor.fetchone()
        if student:
            return jsonify(student), 200
        return jsonify({"message": "Student not found"}), 404
    finally:
        cursor.close()
        connection.close()

# POST - Add a student
@app.route("/students", methods=["POST"])
def add_student():
    data = request.get_json(silent=True)
    if not data:
        return jsonify({"message": "Please send valid JSON data"}), 400

    required = ["std_name", "marks", "dept_id", "age"]
    if not all(key in data for key in required):
        return jsonify({
            "message": "Missing required fields",
            "required_fields": required
        }), 400

    connection = get_connection()
    cursor = connection.cursor()
    try:
        sql = """
            INSERT INTO students (std_name, marks, dept_id, age)
            VALUES (%s, %s, %s, %s)
        """
        values = (
            data["std_name"],
            data["marks"],
            data["dept_id"],
            data["age"]
        )
        cursor.execute(sql, values)
        connection.commit()
        new_student_id = cursor.lastrowid
        return jsonify({
            "message": "Student added successfully",
            "std_id": new_student_id
        }), 201
    except mysql.connector.Error as error:
        connection.rollback()
        return jsonify({"error": str(error)}), 500
    finally:
        cursor.close()
        connection.close()

if __name__ == "__main__":
    app.run(debug=True, use_reloader=False)
