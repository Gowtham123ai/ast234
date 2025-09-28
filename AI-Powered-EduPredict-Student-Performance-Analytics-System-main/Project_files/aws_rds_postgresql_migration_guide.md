# AWS RDS PostgreSQL Migration Guide

This guide explains how to set up AWS RDS for PostgreSQL and migrate your existing SQLite data to AWS.

## Prerequisites
- AWS account with active subscription.
- Python environment with updated dependencies (`pip install -r Requirements.txt`).
- Basic knowledge of AWS RDS.

## Step 1: Create AWS RDS PostgreSQL Instance
1. Go to the [AWS Management Console](https://console.aws.amazon.com).
2. Navigate to RDS > Databases > Create database.
3. Choose:
   - **Engine**: PostgreSQL.
   - **Version**: Latest (e.g., 15).
   - **Template**: Free tier (for testing) or Production.
4. Settings:
   - **DB instance identifier**: e.g., `student-performance-db`.
   - **Master username**: e.g., `adminuser`.
   - **Master password**: Choose a strong password.
   - **DB instance class**: db.t3.micro (free tier).
   - **Storage**: 20 GB (default).
5. Connectivity:
   - **VPC**: Default.
   - **Subnet group**: Default.
   - **Public access**: Yes (for testing; secure later).
   - **VPC security group**: Create new, allow inbound on port 5432 from your IP.
6. Click "Create database".
7. Wait for creation (10-15 minutes). Note the endpoint (e.g., `student-performance-db.123456789012.us-east-1.rds.amazonaws.com`).

## Step 2: Update config.py
Edit `config.py` with your AWS RDS details:
```python
AWS_RDS_CONFIG = {
    'host': 'your-rds-endpoint.rds.amazonaws.com',  # Replace with your endpoint
    'database': 'postgres',  # Default DB name, or create custom
    'username': 'adminuser',  # Replace with your username
    'password': 'yourpassword',  # Replace with your password
    'port': 5432
}
```

## Step 3: Migrate Existing Data (Optional)
If you have data in the local SQLite DB (`school_system.db`), export and import to AWS RDS.

### Export from SQLite
Use Python script:
```python
import sqlite3
import pandas as pd

# Connect to SQLite
conn_sqlite = sqlite3.connect('school_system.db')

# Export users
users_df = pd.read_sql_query("SELECT * FROM users", conn_sqlite)
users_df.to_csv('users.csv', index=False)

# Export predictions
predictions_df = pd.read_sql_query("SELECT * FROM predictions", conn_sqlite)
predictions_df.to_csv('predictions.csv', index=False)

conn_sqlite.close()
```

### Import to AWS RDS PostgreSQL
Use psycopg2:
```python
import psycopg2
import pandas as pd
from config import CONNECTION_STRING

conn = psycopg2.connect(CONNECTION_STRING)
cursor = conn.cursor()

# Import users
users_df = pd.read_csv('users.csv')
for _, row in users_df.iterrows():
    cursor.execute("""
        INSERT INTO users (username, password_hash, role, subject)
        VALUES (%s, %s, %s, %s)
        ON CONFLICT (username) DO NOTHING
    """, (row['username'], row['password_hash'], row['role'], row['subject']))

# Import predictions
predictions_df = pd.read_csv('predictions.csv')
for _, row in predictions_df.iterrows():
    cursor.execute("""
        INSERT INTO predictions (username, student_name, input_json, result, probability, explanation, timestamp)
        VALUES (%s, %s, %s, %s, %s, %s, %s)
    """, (row['username'], row['student_name'], row['input_json'], row['result'], row['probability'], row['explanation'], row['timestamp']))

conn.commit()
conn.close()
```

Alternatively, use AWS Database Migration Service (DMS) for automated migration.

## Step 4: Test the Connection
Run `python init_db.py` to create tables and add sample users in AWS RDS.

Then, run `streamlit run app.py` and test login/predictions.

## Troubleshooting
- **Connection errors**: Ensure security group allows your IP, and config.py has correct details.
- **Permission issues**: Use master credentials.
- **Data types**: PostgreSQL is flexible with TEXT.
- **Costs**: Monitor AWS billing; free tier has limits.

For more help, refer to [AWS RDS PostgreSQL documentation](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/CHAP_PostgreSQL.html).
