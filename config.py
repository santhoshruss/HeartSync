import os

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY', 'heartsync_ultra_secret_key_2026')
    
    # MySQL Database Configuration
    MYSQL_HOST = os.environ.get('MYSQL_HOST', 'localhost')
    MYSQL_USER = os.environ.get('MYSQL_USER', 'root')
    MYSQL_PASSWORD = os.environ.get('MYSQL_PASSWORD', 'Sandy@118')
    MYSQL_DB = os.environ.get('MYSQL_DB', 'heartsync_db')
    MYSQL_PORT = int(os.environ.get('MYSQL_PORT', 3306))