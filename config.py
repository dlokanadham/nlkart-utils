"""Shared configuration for nlkart utility scripts."""
import pyodbc

DB_CONNECTION_STRING = (
    "DRIVER={ODBC Driver 17 for SQL Server};"
    "SERVER=localhost;"
    "DATABASE=nlkart_db;"
    "Trusted_Connection=yes;"
)


def get_connection():
    """Get a new database connection."""
    return pyodbc.connect(DB_CONNECTION_STRING)
