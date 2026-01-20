"""
Database initialization script for Task Manager.
Creates all required tables if they don't exist.

Usage:
    python init_db.py
"""
import os
import sys
import mysql.connector
from dotenv import load_dotenv

load_dotenv()


def get_db_connection():
    """Create and return a database connection."""
    return mysql.connector.connect(
        host=os.getenv("DB_HOST", "localhost"),
        user=os.getenv("DB_USER", "root"),
        password=os.getenv("DB_PASSWORD", ""),
        database=os.getenv("DB_NAME", "task_manager"),
        port=int(os.getenv("DB_PORT", 3306))
    )


def create_users_table(cursor):
    """Create the Users table."""
    sql = """
    CREATE TABLE IF NOT EXISTS Users (
        id INT AUTO_INCREMENT PRIMARY KEY,
        username VARCHAR(255) UNIQUE NOT NULL,
        hashed_password VARCHAR(255) NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """
    cursor.execute(sql)
    print("✓ Users table ready")


def create_tasks_table(cursor):
    """Create the Tasks table with foreign key references to Users."""
    sql = """
    CREATE TABLE IF NOT EXISTS Tasks (
        id INT AUTO_INCREMENT PRIMARY KEY,
        title VARCHAR(255) NOT NULL,
        description TEXT,
        due_date DATETIME,
        status VARCHAR(50) DEFAULT 'Pending',
        remarks TEXT,
        created_on TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        last_updated_on TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
        created_by_id INT,
        last_updated_by_id INT,
        FOREIGN KEY (created_by_id) REFERENCES Users(id),
        FOREIGN KEY (last_updated_by_id) REFERENCES Users(id)
    )
    """
    cursor.execute(sql)
    print("✓ Tasks table ready")


def init_database():
    """Initialize all database tables."""
    print("Initializing database...")
    print(f"  Host: {os.getenv('DB_HOST', 'localhost')}")
    print(f"  Database: {os.getenv('DB_NAME', 'task_manager')}")
    print()
    
    try:
        connection = get_db_connection()
        cursor = connection.cursor()
        
        # Create tables in order (Users first due to foreign key constraints)
        create_users_table(cursor)
        create_tasks_table(cursor)
        
        connection.commit()
        cursor.close()
        connection.close()
        
        print()
        print("Database initialization complete!")
        return True
        
    except mysql.connector.Error as err:
        print(f"✗ Database error: {err}")
        return False
    except Exception as e:
        print(f"✗ Unexpected error: {e}")
        return False


if __name__ == "__main__":
    success = init_database()
    sys.exit(0 if success else 1)
