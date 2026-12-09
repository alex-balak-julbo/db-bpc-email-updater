import os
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

# SQL query
query = """
SELECT
    BPC.BPCNUM_0 AS NUMERO_CLIENT,
    YCG.YNUMADH_0 AS NUMERO_ADHERANT,
    BPC.BPCNAM_0 AS NOM_CLIENT,
    BPA.WEB_0 AS EMAIL
FROM EXPLOIT.YCLIGRP YCG
INNER JOIN EXPLOIT.BPARTNER BPR
    ON BPR.BPRNUM_0 = YCG.YBPCNUM_0
INNER JOIN EXPLOIT.BPCUSTOMER BPC
    ON BPC.BPCNUM_0 = YCG.YBPCNUM_0
LEFT JOIN EXPLOIT.BPADDRESS BPA
    ON BPA.BPANUM_0 = BPC.BPCNUM_0
   AND BPA.BPAADD_0 = BPC.BPAADD_0
WHERE YCG.YGROUPE_0 = 994024
  AND BPC.BPCSTA_0 = 2
  AND YCG.DATDEB_0 <= CAST(GETDATE() AS DATE)
  AND YCG.DATFIN_0 >= CAST(GETDATE() AS DATE)
  AND BPA.WEB_0 IS NOT NULL
  AND BPA.WEB_0 <> ''
ORDER BY BPC.BPCNAM_0
"""

# Execute query and load into DataFrame
df = pd.read_sql(query, connection)

# Export to CSV
output_file = "emails_clients.csv"

df.to_csv(
    output_file,
    sep=";",
    index=False,
    encoding="utf-8-sig"
)

print(f"Export completed: {output_file}")
print(f"Rows exported: {len(df)}")

connection.close()