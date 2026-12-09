import csv
import os
from pathlib import Path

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

sql_dir = Path(__file__).resolve().parent / "sql"
select_sql = (sql_dir / "get_email.sql").read_text(encoding="utf-8")
update_sql = (sql_dir / "update.sql").read_text(encoding="utf-8")

updated_count = 0
skipped_count = 0
not_found_count = 0

with open("emails_clients.csv", "r", encoding="utf-8-sig") as file:

    reader = csv.reader(file, delimiter=";")
    next(reader, None)

    for row in reader:

        if len(row) < 5:
            print(f"Skipping invalid row: {row}")
            continue

        customer_number = row[0].strip()
        address_code = row[3].strip()
        new_email = row[4].strip()

        # Get current email
        cursor.execute(select_sql, customer_number, address_code)
        result = cursor.fetchone()

        if result is None:
            print(
                f"[NOT FOUND] Customer {customer_number}, "
                f"address {address_code}"
            )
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
            customer_number,
            address_code
        )

        print(
            f"[UPDATED] Customer {customer_number}, address {address_code} "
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