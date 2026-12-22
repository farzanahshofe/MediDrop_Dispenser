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

# Check current doctor codes
cursor.execute('SELECT doctorID, doctorCode, name, email FROM doctors LIMIT 10')
results = cursor.fetchall()
print('Doctor codes:')
for did, code, name, email in results:
    print(f'  ID {did}: {code} - {name} - {email}')

# Check users table for doctors
cursor.execute('SELECT userID, username FROM users WHERE role = "Doctor" LIMIT 10')
results = cursor.fetchall()
print('Doctor usernames:')
for uid, username in results:
    print(f'  User {uid}: {username}')

cursor.close()
conn.close()
