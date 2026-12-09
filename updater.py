import pyodbc
from dotenv import load_dotenv
import os

# Load the .env
load_dotenv()

driver = os.getenv("DRIVER")
server = os.getenv("SERVER")
database = os.getenv("DATABASE")
uid = os.getenv("UID")
password = os.getenv("PASSWORD")

connection_string = (
    f"DRIVER={{{driver}}};"
    f"SERVER={server};"
    f"DATABASE={database};"
    f"UID={uid};"
    f"PWD={password};"
)

conn = pyodbc.connect(connection_string)

cursor = conn.cursor()

cursor.execute("""
SELECT TOP 10
    BPCNUM_0,
    BPCNAM_0
FROM EXPLOIT.BPCUSTOMER
""")

for row in cursor.fetchall():
    print(row)

conn.close()