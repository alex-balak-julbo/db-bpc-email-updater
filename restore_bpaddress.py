import os

import pandas as pd
import pyodbc
from dotenv import load_dotenv

load_dotenv()

CSV_FILE = "bpaddress_backup.csv"

df = pd.read_csv(
    CSV_FILE,
    sep=";",
    dtype=str,
    encoding="utf-8-sig"
)

conn = pyodbc.connect(
    f"DSN={os.getenv('DSN')};"
    f"UID={os.getenv('UID')};"
    f"PWD={os.getenv('PASSWORD')};"
)

cursor = conn.cursor()

update_sql = """
UPDATE EXPLOIT.BPADDRESS
SET WEB_0 = ?
WHERE BPATYP_0 = ?
  AND BPANUM_0 = ?
  AND BPAADD_0 = ?
"""

updated = 0

for _, row in df.iterrows():

    cursor.execute(
        update_sql,
        row["WEB_0"],
        row["BPATYP_0"],
        row["BPANUM_0"],
        row["BPAADD_0"]
    )

    updated += 1

conn.commit()

print(f"Rows restored: {updated}")

cursor.close()
conn.close()