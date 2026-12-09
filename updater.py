import os
import pyodbc
from dotenv import load_dotenv

# Charge le fichier .env
load_dotenv()

dsn = os.getenv("DSN")
uid = os.getenv("UID")
password = os.getenv("PASSWORD")

conn = pyodbc.connect(
    f"DSN={dsn};"
    f"UID={uid};"
    f"PWD={password};"
)

cursor = conn.cursor()

cursor.execute("""
SELECT TOP 10
    BPCNUM_0,
    BPCNAM_0
FROM EXPLOIT.BPCUSTOMER
""")

for row in cursor.fetchall():
    print(f"{row.BPCNUM_0} - {row.BPCNAM_0}")

conn.close()