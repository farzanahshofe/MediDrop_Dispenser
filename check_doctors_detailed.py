import mysql.connector
import os
from dotenv import load_dotenv

load_dotenv()
DB_HOST = os.getenv('DB_HOST')
DB_USER = os.getenv('DB_USER')
DB_PASSWORD = os.getenv('DB_PASSWORD')
DB_NAME = os.getenv('DB_NAME')

conn = mysql.connector.connect(host=DB_HOST, user=DB_USER, password=DB_PASSWORD, database=DB_NAME)
cursor = conn.cursor()

# Check doctors table with userID
cursor.execute('SELECT doctorID, doctorCode, name, email, userID FROM doctors LIMIT 10')
results = cursor.fetchall()
print('Doctors table:')
for did, code, name, email, uid in results:
    print(f'  ID {did}: {code} - {name} - {email} - userID {uid}')

# Check users table
cursor.execute('SELECT userID, username, role FROM users WHERE role = "Doctor" LIMIT 10')
results = cursor.fetchall()
print('Users table (Doctors):')
for uid, username, role in results:
    print(f'  User {uid}: {username} - {role}')

cursor.close()
conn.close()
