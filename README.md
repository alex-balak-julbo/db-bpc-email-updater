# Sage X3 Customer Email Updater

A Python utility to export and update customer email addresses stored in the Sage X3 database.

## Features

- Export customer emails from Sage X3 SQL Server.
- Filter customers belonging to a specific customer group.
- Update customer email addresses from a CSV file.
- Skip records where the email is already up-to-date.
- Display update statistics.
- Read database connection settings from a `.env` file.
- Uses the existing Windows ODBC DSN configuration.

---

## Requirements

- Python 3.10+
- SQL Server ODBC Driver
- Configured Windows ODBC DSN
- Access to the Sage X3 database

## Python Packages

Install dependencies:

```bash
pip install pyodbc pandas python-dotenv
```

---

## Project Structure

```text
db-bpc-email-updater/
│
├── .env
├── generate_csv.py
├── updater.py
├── check_adress.py
├── emails_clients.csv
├── sql/
│   ├── select.sql
│   ├── get_email.sql
│   ├── check.sql
│   └── update.sql
├── requirements.txt
└── README.md
```

---

## Environment Configuration

Create a `.env` file:

```env
DSN=SAGEV12-TEST
UID=X3
PASSWORD=YourPassword
```

### Parameters

| Variable | Description |
|-----------|-------------|
| DSN | Windows ODBC DSN name |
| UID | SQL Server username |
| PASSWORD | SQL Server password |

---

## Export Customer Emails

### SQL Query

The export retrieves:

- Customer Number
- Member Number
- Customer Name
- Address Code
- Email Address

Only active customers from group `994024` are exported.
Set `address_code` in `generate_csv.py` to `"1"` or `"2"` to export that address code, or to `""` to export all address codes.

### Run

```bash
python generate_csv.py
```

### Generated CSV

```csv
NUMERO_CLIENT;NUMERO_ADHERANT;NOM_CLIENT;CODE_ADRESSE;EMAIL
99104480;282;FIELMANN AG & CO. OBERHAUSEN OHG;MAIN;ndl0282-buero@fielmann.com
99104859;352;FIELMANN AG & CO. OHG;MAIN;ndl0352-buero@fielmann.com
```

---

## Modify Emails

Open:

```text
emails_clients.csv
```

Update the values in the `EMAIL` column.

Example:

```csv
NUMERO_CLIENT;NUMERO_ADHERANT;NOM_CLIENT;EMAIL
99104480;282;FIELMANN AG & CO. OBERHAUSEN OHG;new.email@fielmann.com
```

Save the file.

---

## Update Emails in Sage X3

### Run

```bash
python updater.py
```

### Update Logic

The script:

1. Reads each line of the CSV.
2. Finds the customer's default address.
3. Retrieves the current email.
4. Compares it with the CSV value.
5. Updates only if the email has changed.
6. Commits all modifications.

### Address Selection

The update targets the customer's default address using:

```sql
BPADDRESS.BPANUM_0 = BPCUSTOMER.BPCNUM_0
AND BPADDRESS.BPAADD_0 = BPCUSTOMER.BPAADD_0
```

### Update Statement

```sql
UPDATE BPA
SET BPA.WEB_0 = ?
FROM EXPLOIT.BPADDRESS BPA
INNER JOIN EXPLOIT.BPCUSTOMER BPC
    ON BPA.BPANUM_0 = BPC.BPCNUM_0
   AND BPA.BPAADD_0 = BPC.BPAADD_0
WHERE BPC.BPCNUM_0 = ?
```

---

## Output Example

```text
[UPDATED] Customer 99104480
old.email@fielmann.com
    ->
new.email@fielmann.com

[SKIP] Customer 99104859 already contains the correct email

Summary
Updated : 14
Skipped : 152
Not Found : 0
```

---

## Safety Recommendations

Before running against production:

1. Test in the Sage X3 TEST environment.
2. Backup the affected records.

Example backup:

```sql
SELECT *
INTO BPADDRESS_BACKUP_20261209
FROM EXPLOIT.BPADDRESS
WHERE BPANUM_0 IN (
    SELECT YBPCNUM_0
    FROM EXPLOIT.YCLIGRP
    WHERE YGROUPE_0 = 994024
);
```

3. Verify the generated CSV.
4. Review the update log.
5. Execute the script in production only after validation.

---

## Troubleshooting

### ODBC Connection Error

Check that the Windows DSN exists:

```text
ODBC Data Sources (64-bit)
```

Expected DSN:

```text
SAGEV12-TEST
```

### Test Connection

```python
import pyodbc

conn = pyodbc.connect(
    "DSN=SAGEV12-TEST;"
    "UID=X3;"
    "PWD=password"
)

print("Connection successful")
```

### Display Available ODBC Drivers

```python
import pyodbc

print(pyodbc.drivers())
```

---

## Author

Internal utility for Sage X3 customer email maintenance.

Environment:

- Sage X3 V12
- SQL Server
- Python
- pyodbc
- pandas