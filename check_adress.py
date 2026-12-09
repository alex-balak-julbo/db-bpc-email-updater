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

# Get the customer's default address and current email
check_sql = """
SELECT
    BPA.BPANUM_0,
    BPA.BPAADD_0,
    BPA.WEB_0
FROM EXPLOIT.BPCUSTOMER BPC
INNER JOIN EXPLOIT.BPADDRESS BPA
    ON BPA.BPANUM_0 = BPC.BPCNUM_0
   AND BPA.BPAADD_0 = BPC.BPAADD_0
WHERE BPC.BPCNUM_0 = ?
"""


valid_count = 0
missing_count = 0
duplicate_count = 0

# Read exported CSV
with open("emails_clients.csv", "r", encoding="utf-8-sig") as file:

    reader = csv.reader(file, delimiter=";")

    # Skip header row
    next(reader, None)

    for row in reader:

        if len(row) < 4:
            print(f"[INVALID CSV ROW] {row}")
            continue

        customer_number = row[0].strip()

        cursor.execute(check_sql, customer_number)

        rows = cursor.fetchall()

        if len(rows) == 0:
            print(
                f"[NOT FOUND] "
                f"Customer {customer_number} "
                f"has no default address."
            )

            missing_count += 1
            continue

        if len(rows) > 1:
            print(
                f"[DUPLICATE] "
                f"Customer {customer_number} "
                f"returned {len(rows)} default addresses."
            )

            for address in rows:
                print(
                    f"    Address={address.BPAADD_0} "
                    f"Email={address.WEB_0}"
                )

            duplicate_count += 1
            continue

        address = rows[0]

        print(
            f"[OK] "
            f"Customer={customer_number} "
            f"Address={address.BPAADD_0} "
            f"Email={address.WEB_0}"
        )

        valid_count += 1

print("\n========== SUMMARY ==========")
print(f"Valid customers   : {valid_count}")
print(f"Missing addresses : {missing_count}")
print(f"Duplicate results : {duplicate_count}")
print("=============================")

cursor.close()
conn.close()