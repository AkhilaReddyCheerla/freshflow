import mysql.connector

# Database connection
db = mysql.connector.connect(
    host="localhost",
    user="root",          # Replace with your MySQL username
    password="root",  # Replace with your MySQL password
    database="freshflow_new"  # Replace with the NEW database name
)

cursor = db.cursor()
print("Connected to MySQL database successfully!")
