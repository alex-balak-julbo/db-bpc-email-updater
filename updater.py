import csv
import os

import pyodbc
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Connect to SQL Server
conn = pyodbc.connect(
    f"DSN={os.getenv('DSN')};"
    f"UID={os.getenv('UID')};"
    f"PWD={os.getenv('PASSWORD')};"
)

cursor = conn.cursor()

# Get current email from the customer's default address
select_sql = """
SELECT
    BPA.BPAADD_0,
    BPA.WEB_0
FROM EXPLOIT.BPADDRESS BPA
INNER JOIN EXPLOIT.BPCUSTOMER BPC
    ON BPA.BPANUM_0 = BPC.BPCNUM_0
   AND BPA.BPAADD_0 = BPC.BPAADD_0
WHERE BPC.BPCNUM_0 = ?
"""

# Update email on the customer's default address
update_sql = """
UPDATE BPA
SET BPA.WEB_0 = ?
FROM EXPLOIT.BPADDRESS BPA
INNER JOIN EXPLOIT.BPCUSTOMER BPC
    ON BPA.BPANUM_0 = BPC.BPCNUM_0
   AND BPA.BPAADD_0 = BPC.BPAADD_0
WHERE BPC.BPCNUM_0 = ?
  AND BPA.BPAADD_0 = BPC.BPAADD_0
"""

updated_count = 0
skipped_count = 0
not_found_count = 0

with open("emails_clients.csv", "r", encoding="utf-8") as file:

    reader = csv.reader(file)

    for row in reader:

        if len(row) < 4:
            print(f"Skipping invalid row: {row}")
            continue

        customer_number = row[0].strip()
        new_email = row[3].strip()

        # Get current email
        cursor.execute(select_sql, customer_number)
        result = cursor.fetchone()

        if result is None:
            print(f"[NOT FOUND] Customer {customer_number}")
            not_found_count += 1
            continue

        current_email = result[0] or ""

        # Compare emails
        if current_email.strip().lower() == new_email.strip().lower():
            print(
                f"[SKIP] Customer {customer_number} "
                f"already has email '{current_email}'"
            )
            skipped_count += 1
            continue

        # Update email
        cursor.execute(
            update_sql,
            new_email,
            customer_number
        )

        print(
            f"[UPDATED] Customer {customer_number} "
            f"'{current_email}' -> '{new_email}'"
        )

        updated_count += 1

# Commit all updates
conn.commit()

print("\nSummary")
print(f"Updated : {updated_count}")
print(f"Skipped : {skipped_count}")
print(f"Not found : {not_found_count}")

cursor.close()
conn.close()