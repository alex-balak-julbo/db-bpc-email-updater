import os
from datetime import datetime

import pandas as pd
import pyodbc
from dotenv import load_dotenv

load_dotenv()

connection = pyodbc.connect(
    f"DSN={os.getenv('DSN')};"
    f"UID={os.getenv('UID')};"
    f"PWD={os.getenv('PASSWORD')};"
)

query = """
SELECT *
FROM EXPLOIT.BPADDRESS
"""

df = pd.read_sql(query, connection)

timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

backup_file = f"bpaddress_backup_{timestamp}.csv"

df.to_csv(
    backup_file,
    sep=";",
    index=False,
    encoding="utf-8-sig"
)

print(f"Backup created: {backup_file}")
print(f"Rows exported: {len(df)}")

connection.close()