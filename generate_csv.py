import os
from pathlib import Path

import pandas as pd
import pyodbc

from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Connect to SQL Server
connection = pyodbc.connect(
    f"DSN={os.getenv('DSN')};"
    f"UID={os.getenv('UID')};"
    f"PWD={os.getenv('PASSWORD')};"
)

address_code = "2"

query = (Path(__file__).resolve().parent / "sql" / "select.sql").read_text(
    encoding="utf-8"
)

# Execute query and load into DataFrame
df = pd.read_sql(query, connection, params=[address_code, address_code])

# Export to CSV
output_file = "emails_clients.csv"

df.to_csv(
    output_file,
    sep=";",
    index=False,
    header=True,
    encoding="utf-8-sig"
)

print(f"Export completed: {output_file}")
print(f"Rows exported: {len(df)}")

connection.close()