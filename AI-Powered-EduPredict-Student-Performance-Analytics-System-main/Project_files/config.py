# config.py - AWS RDS PostgreSQL Configuration

# Replace these placeholders with your actual AWS RDS PostgreSQL details
AWS_RDS_CONFIG = {
    'host': 'database-1.can6ukaage65.us-east-1.rds.amazonaws.com',  # e.g., 'myinstance.123456789012.us-east-1.rds.amazonaws.com'
    'database': 'database-1',  # e.g., 'student_performance_db'
    'username': 'postgres',  # e.g., 'adminuser'
    'password': 'Smmg12345',  # e.g., 'StrongPassword123!'
    'port': 5432  # Default PostgreSQL port
}

# Connection string for psycopg2
CONNECTION_STRING = f"host={AWS_RDS_CONFIG['host']} dbname={AWS_RDS_CONFIG['database']} user={AWS_RDS_CONFIG['username']} password={AWS_RDS_CONFIG['password']} port={AWS_RDS_CONFIG['port']}"
