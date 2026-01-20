"""
Task Manager API - Main Application Module

A FastAPI-based REST API for task management with user authentication.
"""
import logging
import os
from datetime import timedelta
from typing import List, Optional

import mysql.connector
from dotenv import load_dotenv
from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from jose import JWTError, jwt
from pydantic import BaseModel

from auth import (
    ALGORITHM,
    SECRET_KEY,
    create_access_token,
    get_password_hash,
    verify_password,
)


def convert_iso_to_mysql_datetime(iso_string: str) -> str:
    """
    Convert ISO 8601 datetime string to MySQL datetime format.
    E.g., '2026-01-31T00:00:00.000Z' -> '2026-01-31 00:00:00'
    """
    if not iso_string:
        return None
    # Remove the 'Z' suffix and replace 'T' with space
    # Also handle milliseconds by removing them
    cleaned = iso_string.replace('Z', '').replace('T', ' ')
    # Remove milliseconds if present (e.g., .000)
    if '.' in cleaned:
        cleaned = cleaned.split('.')[0]
    return cleaned

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="Task Manager API",
    description="A REST API for managing tasks with user authentication",
    version="1.0.0",
)

# CORS Configuration
# In production, replace with your actual frontend domain(s)
ALLOWED_ORIGINS = os.getenv("ALLOWED_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173").split(",")

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# OAuth2 configuration
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")


# =============================================================================
# Database Connection
# =============================================================================

def get_db_connection():
    """
    Create and return a database connection.
    Raises HTTPException on connection failure.
    """
    try:
        connection = mysql.connector.connect(
            host=os.getenv("DB_HOST", "localhost"),
            user=os.getenv("DB_USER", "root"),
            password=os.getenv("DB_PASSWORD", ""),
            database=os.getenv("DB_NAME", "task_manager"),
            port=int(os.getenv("DB_PORT", 3306))
        )
        return connection
    except mysql.connector.Error as err:
        logger.error(f"Database connection failed: {err}")
        raise HTTPException(status_code=500, detail="Database connection failed")


# =============================================================================
# Pydantic Models
# =============================================================================

# --- Auth Models ---
class UserRegister(BaseModel):
    username: str
    password: str


class UserLogin(BaseModel):
    username: str
    password: str


class Token(BaseModel):
    access_token: str
    token_type: str


class User(BaseModel):
    id: int
    username: str


# --- Task Models ---
class TaskBase(BaseModel):
    title: str
    description: Optional[str] = None
    due_date: Optional[str] = None
    status: Optional[str] = "Pending"
    remarks: Optional[str] = None


class TaskUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    due_date: Optional[str] = None
    status: Optional[str] = None
    remarks: Optional[str] = None


class TaskResponse(BaseModel):
    id: int
    title: str
    description: Optional[str] = None
    due_date: Optional[str] = None
    status: Optional[str] = "Pending"
    remarks: Optional[str] = None
    created_on: Optional[str] = None
    last_updated_on: Optional[str] = None
    created_by_name: Optional[str] = "Unknown"
    last_updated_by_name: Optional[str] = "Unknown"
    created_by_id: int
    last_updated_by_id: int


# =============================================================================
# Authentication Dependency
# =============================================================================

async def get_current_user(token: str = Depends(oauth2_scheme)) -> User:
    """
    Validate JWT token and return the current user.
    Raises HTTPException if token is invalid or user not found.
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception
    
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute("SELECT id, username FROM Users WHERE username = %s", (username,))
        user = cursor.fetchone()
        if user is None:
            raise credentials_exception
        return User(**user)
    finally:
        cursor.close()
        conn.close()


# =============================================================================
# Auth Routes
# =============================================================================

@app.post("/register", status_code=status.HTTP_201_CREATED)
def register(user: UserRegister):
    """Register a new user."""
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        hashed_password = get_password_hash(user.password)
        sql = "INSERT INTO Users (username, hashed_password) VALUES (%s, %s)"
        cursor.execute(sql, (user.username, hashed_password))
        conn.commit()
        logger.info(f"New user registered: {user.username}")
        return {"message": "User created successfully"}
    except mysql.connector.IntegrityError:
        raise HTTPException(status_code=400, detail="Username already registered")
    except mysql.connector.Error as err:
        conn.rollback()
        logger.error(f"Registration error: {err}")
        raise HTTPException(status_code=500, detail="Registration failed")
    finally:
        cursor.close()
        conn.close()


@app.post("/login", response_model=Token)
def login(form_data: OAuth2PasswordRequestForm = Depends()):
    """Authenticate user and return access token."""
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute("SELECT * FROM Users WHERE username = %s", (form_data.username,))
        user_record = cursor.fetchone()
        
        if not user_record or not verify_password(form_data.password, user_record['hashed_password']):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Incorrect username or password",
                headers={"WWW-Authenticate": "Bearer"},
            )
        
        access_token_expires = timedelta(minutes=30)
        access_token = create_access_token(
            data={"sub": user_record['username']}, expires_delta=access_token_expires
        )
        logger.info(f"User logged in: {form_data.username}")
        return {"access_token": access_token, "token_type": "bearer"}
    finally:
        cursor.close()
        conn.close()


# =============================================================================
# Task Routes (Protected)
# =============================================================================

@app.post("/tasks/", response_model=TaskResponse, status_code=status.HTTP_201_CREATED)
def create_task(task: TaskBase, current_user: User = Depends(get_current_user)):
    """Create a new task."""
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        sql = """
        INSERT INTO Tasks (title, description, due_date, status, remarks, created_by_id, last_updated_by_id)
        VALUES (%s, %s, %s, %s, %s, %s, %s)
        """
        due_date_mysql = convert_iso_to_mysql_datetime(task.due_date) if task.due_date else None
        val = (task.title, task.description, due_date_mysql, task.status, task.remarks, current_user.id, current_user.id)
        cursor.execute(sql, val)
        conn.commit()
        new_task_id = cursor.lastrowid
        
        # Fetch the created task with creator name
        cursor.execute("""
            SELECT t.*, u.username as created_by_name, u2.username as last_updated_by_name 
            FROM Tasks t 
            LEFT JOIN Users u ON t.created_by_id = u.id
            LEFT JOIN Users u2 ON t.last_updated_by_id = u2.id
            WHERE t.id = %s
        """, (new_task_id,))
        new_task = cursor.fetchone()
        
        # Convert datetime objects to strings
        if new_task:
            for key in ['due_date', 'created_on', 'last_updated_on']:
                if new_task.get(key):
                    new_task[key] = str(new_task[key])
        
        return new_task
    except mysql.connector.Error as err:
        conn.rollback()
        logger.error(f"Task creation error: {err}")
        raise HTTPException(status_code=500, detail="Failed to create task")
    finally:
        cursor.close()
        conn.close()


@app.get("/tasks/", response_model=List[TaskResponse])
def read_tasks(current_user: User = Depends(get_current_user)):
    """Get all tasks."""
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        sql = """
            SELECT t.*, u.username as created_by_name, u2.username as last_updated_by_name 
            FROM Tasks t 
            LEFT JOIN Users u ON t.created_by_id = u.id
            LEFT JOIN Users u2 ON t.last_updated_by_id = u2.id
            ORDER BY t.created_on DESC
        """
        cursor.execute(sql)
        tasks = cursor.fetchall()
        
        # Convert datetime objects to strings
        for task in tasks:
            for key in ['due_date', 'created_on', 'last_updated_on']:
                if task.get(key):
                    task[key] = str(task[key])
        
        return tasks
    except mysql.connector.Error as err:
        logger.error(f"Error fetching tasks: {err}")
        raise HTTPException(status_code=500, detail="Failed to fetch tasks")
    finally:
        cursor.close()
        conn.close()


@app.get("/tasks/{task_id}", response_model=TaskResponse)
def read_task(task_id: int, current_user: User = Depends(get_current_user)):
    """Get a specific task by ID."""
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        sql = """
            SELECT t.*, u.username as created_by_name, u2.username as last_updated_by_name 
            FROM Tasks t 
            LEFT JOIN Users u ON t.created_by_id = u.id
            LEFT JOIN Users u2 ON t.last_updated_by_id = u2.id
            WHERE t.id = %s
        """
        cursor.execute(sql, (task_id,))
        task = cursor.fetchone()
        if not task:
            raise HTTPException(status_code=404, detail="Task not found")
        
        # Convert datetime objects to strings
        for key in ['due_date', 'created_on', 'last_updated_on']:
            if task.get(key):
                task[key] = str(task[key])
        
        return task
    except mysql.connector.Error as err:
        logger.error(f"Error fetching task {task_id}: {err}")
        raise HTTPException(status_code=500, detail="Failed to fetch task")
    finally:
        cursor.close()
        conn.close()


@app.get("/tasks/search/", response_model=List[TaskResponse])
def search_tasks(q: str, current_user: User = Depends(get_current_user)):
    """Search tasks by title."""
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        sql = """
            SELECT t.*, u.username as created_by_name, u2.username as last_updated_by_name 
            FROM Tasks t 
            LEFT JOIN Users u ON t.created_by_id = u.id
            LEFT JOIN Users u2 ON t.last_updated_by_id = u2.id
            WHERE t.title LIKE %s 
            ORDER BY t.created_on DESC
        """
        search_pattern = f"%{q}%"
        cursor.execute(sql, (search_pattern,))
        tasks = cursor.fetchall()
        
        # Convert datetime objects to strings
        for task in tasks:
            for key in ['due_date', 'created_on', 'last_updated_on']:
                if task.get(key):
                    task[key] = str(task[key])
        
        return tasks
    except mysql.connector.Error as err:
        logger.error(f"Error searching tasks: {err}")
        raise HTTPException(status_code=500, detail="Failed to search tasks")
    finally:
        cursor.close()
        conn.close()


@app.put("/tasks/{task_id}", response_model=TaskResponse)
def update_task(task_id: int, task: TaskUpdate, current_user: User = Depends(get_current_user)):
    """Update an existing task."""
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute("SELECT * FROM Tasks WHERE id = %s", (task_id,))
        existing_task = cursor.fetchone()
        if not existing_task:
            raise HTTPException(status_code=404, detail="Task not found")

        update_fields = []
        val = []
        
        if task.title is not None:
            update_fields.append("title = %s")
            val.append(task.title)
        if task.description is not None:
            update_fields.append("description = %s")
            val.append(task.description)
        if task.due_date is not None:
            update_fields.append("due_date = %s")
            due_date_mysql = convert_iso_to_mysql_datetime(task.due_date)
            val.append(due_date_mysql)
        if task.status is not None:
            update_fields.append("status = %s")
            val.append(task.status)
        if task.remarks is not None:
            update_fields.append("remarks = %s")
            val.append(task.remarks)
        
        # Automatically set last_updated_by to the current user
        update_fields.append("last_updated_by_id = %s")
        val.append(current_user.id)

        if len(update_fields) <= 1:  # Only last_updated_by_id
            # Convert datetime for response
            for key in ['due_date', 'created_on', 'last_updated_on']:
                if existing_task.get(key):
                    existing_task[key] = str(existing_task[key])
            return existing_task

        sql = f"UPDATE Tasks SET {', '.join(update_fields)} WHERE id = %s"
        val.append(task_id)
        
        cursor.execute(sql, tuple(val))
        conn.commit()
        
        # Return updated task with names
        cursor.execute("""
            SELECT t.*, u.username as created_by_name, u2.username as last_updated_by_name 
            FROM Tasks t 
            LEFT JOIN Users u ON t.created_by_id = u.id
            LEFT JOIN Users u2 ON t.last_updated_by_id = u2.id
            WHERE t.id = %s
        """, (task_id,))
        updated_task = cursor.fetchone()
        
        # Convert datetime objects to strings
        if updated_task:
            for key in ['due_date', 'created_on', 'last_updated_on']:
                if updated_task.get(key):
                    updated_task[key] = str(updated_task[key])
        
        return updated_task
    except mysql.connector.Error as err:
        conn.rollback()
        logger.error(f"Error updating task {task_id}: {err}")
        raise HTTPException(status_code=500, detail="Failed to update task")
    finally:
        cursor.close()
        conn.close()


@app.delete("/tasks/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(task_id: int, current_user: User = Depends(get_current_user)):
    """Delete a task."""
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT * FROM Tasks WHERE id = %s", (task_id,))
        if not cursor.fetchone():
            raise HTTPException(status_code=404, detail="Task not found")

        cursor.execute("DELETE FROM Tasks WHERE id = %s", (task_id,))
        conn.commit()
        logger.info(f"Task {task_id} deleted by user {current_user.username}")
    except mysql.connector.Error as err:
        conn.rollback()
        logger.error(f"Error deleting task {task_id}: {err}")
        raise HTTPException(status_code=500, detail="Failed to delete task")
    finally:
        cursor.close()
        conn.close()


# =============================================================================
# Health Check
# =============================================================================

@app.get("/health")
def health_check():
    """Health check endpoint for monitoring."""
    return {"status": "healthy", "version": "1.0.0"}
