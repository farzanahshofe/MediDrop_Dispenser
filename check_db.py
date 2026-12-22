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

# Check current pharmacist codes
cursor.execute('SELECT pharmacistID, pharmacistCode FROM pharmacists LIMIT 5')
results = cursor.fetchall()
print('Pharmacist codes:')
for pid, code in results:
    print(f'  ID {pid}: {code}')

# Check users table
cursor.execute('SELECT userID, username FROM users WHERE role = "Pharmacist" LIMIT 5')
results = cursor.fetchall()
print('Usernames:')
for uid, username in results:
    print(f'  User {uid}: {username}')

cursor.close()
conn.close()
