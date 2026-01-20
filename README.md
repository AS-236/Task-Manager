# 📋 Task Manager

A modern, full-stack task management application built with React and FastAPI. Features a sleek dark-themed UI with glassmorphism design, complete user authentication, and comprehensive task management capabilities.

![License](https://img.shields.io/badge/license-MIT-blue.svg)
![React](https://img.shields.io/badge/React-19-61DAFB?logo=react)
![FastAPI](https://img.shields.io/badge/FastAPI-0.104-009688?logo=fastapi)
![MySQL](https://img.shields.io/badge/MySQL-8.0-4479A1?logo=mysql&logoColor=white)

## ✨ Features

### Core Functionality
- **🔐 User Authentication** - Secure JWT-based login and registration with password hashing
- **📝 Task Management** - Full CRUD operations for tasks (Create, Read, Update, Delete)
- **🔍 Task Search** - Search tasks by title with real-time filtering
- **📊 Task Status Tracking** - Track tasks as Pending, In Progress, or Completed
- **📝 Task Remarks** - Add detailed notes and remarks to tasks
- **📅 Due Date Management** - Set and track task due dates
- **👤 Audit Trail** - Automatic tracking of who created and last updated each task

### UI/UX
- **🌙 Dark Theme** - Modern dark-themed interface with gradient accents
- **✨ Glassmorphism Design** - Elegant frosted glass effect on cards and forms
- **🎨 Responsive Layout** - Works seamlessly on desktop and mobile devices
- **⚡ Fast Refresh** - Hot module replacement for rapid development
- **🌈 Smooth Animations** - Micro-animations for enhanced user experience

## � ER Diagrams

<p>
  <img src="./images/er-diagram-1.png" alt="Users ER Diagram" width="45%">
  <br>
  <img src="./images/er-diagram-2.png" alt="Tasks ER Diagram" width="45%">
</p> 

## �🛠️ Tech Stack

### Frontend
| Technology | Purpose |
|------------|---------|
| **React 19** | UI library with hooks |
| **React Router 7** | Client-side routing |
| **Axios** | HTTP client for API calls |
| **Vite** | Build tool & dev server |
| **CSS3** | Custom styling with glassmorphism |

### Backend
| Technology | Purpose |
|------------|---------|
| **FastAPI** | Python web framework |
| **MySQL 8.0** | Relational database |
| **JWT (python-jose)** | Authentication tokens |
| **bcrypt (passlib)** | Password hashing |
| **PyMySQL** | MySQL database driver |

## 📁 Project Structure

```
Task-Manager/
├── frontend/                    # React frontend application
│   ├── src/
│   │   ├── components/          # Reusable UI components
│   │   │   ├── Navbar.jsx       # Navigation bar with theme toggle
│   │   │   ├── SearchBar.jsx    # Task search component
│   │   │   ├── TaskForm.jsx     # Create/Edit task form
│   │   │   └── TaskList.jsx     # Task display grid
│   │   ├── context/             # React context providers
│   │   │   ├── AuthContext.js   # Auth context definition
│   │   │   ├── AuthProvider.jsx # Authentication state provider
│   │   │   ├── ThemeContext.jsx # Theme provider component
│   │   │   ├── ThemeContextDef.js # Theme context definition
│   │   │   └── useTheme.js      # Theme hook
│   │   ├── pages/               # Page components
│   │   │   ├── HomePage.jsx     # Main dashboard
│   │   │   ├── LoginPage.jsx    # User login
│   │   │   ├── RegisterPage.jsx # User registration
│   │   │   ├── SearchPage.jsx   # Task search results
│   │   │   └── TaskPage.jsx     # Task creation/editing
│   │   ├── api.js               # Axios instance with interceptors
│   │   ├── App.jsx              # Main app with routing
│   │   ├── index.css            # Global styles & design system
│   │   └── main.jsx             # React entry point
│   └── package.json
│
├── backend/                     # FastAPI backend application
│   ├── main.py                  # API endpoints & models
│   ├── auth.py                  # JWT auth utilities
│   ├── init_db.py               # Database schema initialization
│   ├── requirements.txt         # Python dependencies
│   ├── .env.example             # Environment template
│   └── .env                     # Local environment config
│
├── .gitignore                   # Git ignore rules
└── README.md                    # This file
```

## 🚀 Getting Started

### Prerequisites

- **Node.js** 18+ (for frontend)
- **Python** 3.9+ (for backend)
- **MySQL** 8.0+ (database)

### Backend Setup

1. **Navigate to the backend directory:**
   ```bash
   cd backend
   ```

2. **Create and activate a virtual environment:**
   ```bash
   python -m venv .venv
   
   # Windows
   .venv\Scripts\activate
   
   # Linux/Mac
   source .venv/bin/activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment variables:**
   ```bash
   cp .env.example .env
   ```
   Edit `.env` with your MySQL credentials:
   ```env
   DB_HOST=localhost
   DB_USER=root
   DB_PASSWORD=your_password
   DB_NAME=task_manager
   DB_PORT=3306
   JWT_SECRET_KEY=your-super-secret-key-change-in-production
   ```

5. **Initialize the database:**
   ```bash
   python init_db.py
   ```

6. **Start the development server:**
   ```bash
   uvicorn main:app --reload
   ```
   
   ✅ API available at `http://localhost:8000`

### Frontend Setup

1. **Navigate to the frontend directory:**
   ```bash
   cd frontend
   ```

2. **Install dependencies:**
   ```bash
   npm install
   ```

3. **Start the development server:**
   ```bash
   npm run dev
   ```
   
   ✅ App available at `http://localhost:5173`

## 📚 API Documentation

When the backend is running, interactive API docs are available at:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

### API Endpoints

#### Authentication
| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/register` | Register a new user |
| `POST` | `/login` | Login and get JWT token |

#### Tasks (Protected - requires authentication)
| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/tasks/` | List all tasks for current user |
| `POST` | `/tasks/` | Create a new task |
| `GET` | `/tasks/{id}` | Get task by ID |
| `PUT` | `/tasks/{id}` | Update a task |
| `DELETE` | `/tasks/{id}` | Delete a task |
| `GET` | `/tasks/search/?q={query}` | Search tasks by title |

#### Health
| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/health` | Health check endpoint |

## ⚙️ Environment Variables

### Backend (.env)

| Variable | Description | Default |
|----------|-------------|---------|
| `DB_HOST` | MySQL host | `localhost` |
| `DB_USER` | MySQL username | `root` |
| `DB_PASSWORD` | MySQL password | - |
| `DB_NAME` | Database name | `task_manager` |
| `DB_PORT` | MySQL port | `3306` |
| `JWT_SECRET_KEY` | Secret key for JWT tokens | - |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Token expiration time | `30` |
| `ALLOWED_ORIGINS` | CORS allowed origins | `http://localhost:5173` |

## 📦 Database Schema

### Users Table
| Column | Type | Description |
|--------|------|-------------|
| `id` | INT | Primary key, auto-increment |
| `name` | VARCHAR(100) | User's full name |
| `email` | VARCHAR(100) | Unique email address |
| `hashed_password` | VARCHAR(255) | bcrypt hashed password |

### Tasks Table
| Column | Type | Description |
|--------|------|-------------|
| `id` | INT | Primary key, auto-increment |
| `title` | VARCHAR(200) | Task title |
| `description` | TEXT | Task description |
| `status` | ENUM | 'pending', 'in_progress', 'completed' |
| `remarks` | TEXT | Additional notes |
| `due_date` | DATETIME | Task due date |
| `created_at` | DATETIME | Creation timestamp |
| `updated_at` | DATETIME | Last update timestamp |
| `created_by` | INT | Foreign key to Users |
| `updated_by` | INT | Foreign key to Users |


### Production Checklist
- [ ] Change `JWT_SECRET_KEY` to a strong, random value
- [ ] Update `ALLOWED_ORIGINS` with your production domain
- [ ] Use environment variables for all sensitive data
- [ ] Enable HTTPS in production
- [ ] Set up database backups

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

<p align="center">Built with ❤️ using React & FastAPI by Anant Singhal</p>
