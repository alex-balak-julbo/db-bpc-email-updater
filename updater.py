import csv
import os

import pyodbc
from dotenv import load_dotenv

# Load environment variables from .env
load_dotenv()

# Create SQL Server connection
conn = pyodbc.connect(
    f"DSN={os.getenv('DSN')};"
    f"UID={os.getenv('UID')};"
    f"PWD={os.getenv('PASSWORD')};"
)

cursor = conn.cursor()

# SQL statement used to update the email address
update_sql = """
UPDATE BPA
SET BPA.WEB_0 = ?
FROM EXPLOIT.BPADDRESS BPA
INNER JOIN EXPLOIT.BPCUSTOMER BPC
    ON BPA.BPANUM_0 = BPC.BPCNUM_0
   AND BPA.BPAADD_0 = BPC.BPAADD_0
WHERE BPC.BPCNUM_0 = ?
"""

# Read CSV file
with open("emails_clients.csv", "r", encoding="utf-8") as file:

    reader = csv.reader(file)

    for row in reader:

        # Skip invalid rows
        if len(row) < 4:
            print(f"Skipping invalid row: {row}")
            continue

        customer_number = row[0].strip()
        email = row[3].strip()

        print(
            f"Updating customer {customer_number} "
            f"with email '{email}'"
        )

        cursor.execute(
            update_sql,
            email,
            customer_number
        )

        print(f"Rows affected: {cursor.rowcount}")

# Commit all changes
conn.commit()

print("Update completed successfully.")

# Close database resources
cursor.close()
conn.close()